# -*- coding: utf-8 -*-
"""
Enhanced Connection Monitor for STM32F103RCT6
실시간 연결 상태 모니터링 및 피드백 시스템
"""

import serial
import time
import threading
import queue
from typing import Dict, Optional, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta

@dataclass
class ConnectionMetrics:
    """연결 상태 지표"""
    total_commands: int = 0
    successful_responses: int = 0
    failed_responses: int = 0
    average_response_time: float = 0.0
    last_successful_time: Optional[datetime] = None
    connection_uptime: timedelta = field(default_factory=lambda: timedelta(0))
    bytes_sent: int = 0
    bytes_received: int = 0
    error_count: int = 0
    
    @property
    def success_rate(self) -> float:
        """성공률 계산"""
        if self.total_commands == 0:
            return 100.0
        return (self.successful_responses / self.total_commands) * 100.0
    
    @property 
    def connection_quality(self) -> str:
        """연결 품질 평가"""
        if self.success_rate >= 95 and self.average_response_time < 0.5:
            return "EXCELLENT"
        elif self.success_rate >= 80 and self.average_response_time < 1.0:
            return "GOOD"
        elif self.success_rate >= 50 and self.average_response_time < 2.0:
            return "FAIR"
        else:
            return "POOR"

class EnhancedConnectionMonitor:
    """향상된 STM32 연결 모니터"""
    
    def __init__(self, on_status_change: Optional[Callable] = None):
        self.on_status_change = on_status_change
        
        # 연결 상태
        self.is_connected = False
        self.connection_start_time: Optional[datetime] = None
        self.last_heartbeat = datetime.now()
        
        # 메트릭스
        self.metrics = ConnectionMetrics()
        self.response_times = []  # 최근 응답 시간 기록
        
        # 모니터링 스레드
        self._monitor_thread: Optional[threading.Thread] = None
        self._stop_monitoring = threading.Event()
        
        # 시리얼 연결
        self.serial_connection: Optional[serial.Serial] = None
        self.port: Optional[str] = None
        self.baud: int = 9600
        
        # 명령 큐와 응답 큐
        self.command_queue = queue.Queue()
        self.response_queue = queue.Queue()
        
        # 하트비트 설정
        self.heartbeat_interval = 10.0  # 10초마다 하트비트
        self.heartbeat_timeout = 5.0    # 5초 응답 없으면 연결 문제
        
    def connect(self, port: str, baud: int = 9600) -> bool:
        """STM32에 연결"""
        try:
            if self.is_connected:
                self.disconnect()
            
            self.port = port
            self.baud = baud
            
            # 시리얼 연결
            self.serial_connection = serial.Serial(
                port=port,
                baudrate=baud,
                timeout=2.0,
                write_timeout=1.0,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE
            )
            
            # 연결 성공
            self.is_connected = True
            self.connection_start_time = datetime.now()
            self.last_heartbeat = datetime.now()
            
            # 모니터링 시작
            self._start_monitoring()
            
            if self.on_status_change:
                self.on_status_change("connected", self.get_connection_info())
            
            return True
            
        except Exception as e:
            self.is_connected = False
            if self.on_status_change:
                self.on_status_change("error", {"error": str(e)})
            return False
    
    def disconnect(self):
        """연결 해제"""
        self.is_connected = False
        self._stop_monitoring.set()
        
        if self._monitor_thread and self._monitor_thread.is_alive():
            self._monitor_thread.join(timeout=2.0)
        
        if self.serial_connection:
            try:
                self.serial_connection.close()
            except:
                pass
            self.serial_connection = None
        
        if self.on_status_change:
            self.on_status_change("disconnected", self.get_connection_info())
    
    def send_command(self, command: str, expect_response: bool = True, timeout: float = 3.0) -> Optional[str]:
        """명령 전송 및 응답 대기"""
        if not self.is_connected or not self.serial_connection:
            return None
        
        try:
            start_time = time.time()
            
            # 명령 전송
            command_data = f"{command}\n".encode('utf-8')
            self.serial_connection.write(command_data)
            self.serial_connection.flush()
            
            self.metrics.total_commands += 1
            self.metrics.bytes_sent += len(command_data)
            
            if not expect_response:
                return "OK"  # 응답을 기대하지 않는 명령
            
            # 응답 대기
            response = ""
            while time.time() - start_time < timeout:
                if self.serial_connection.in_waiting > 0:
                    chunk = self.serial_connection.read(self.serial_connection.in_waiting)
                    response += chunk.decode('utf-8', errors='ignore')
                    
                    if '\n' in response or '\r' in response:
                        break
                
                time.sleep(0.01)  # 10ms 대기
            
            response_time = time.time() - start_time
            
            # 응답 처리
            response = response.strip()
            if response:
                self.metrics.successful_responses += 1
                self.metrics.bytes_received += len(response)
                self.last_heartbeat = datetime.now()
                
                # 응답 시간 기록
                self.response_times.append(response_time)
                if len(self.response_times) > 100:  # 최근 100개만 유지
                    self.response_times.pop(0)
                
                self.metrics.average_response_time = sum(self.response_times) / len(self.response_times)
                
                return response
            else:
                self.metrics.failed_responses += 1
                return None
                
        except Exception as e:
            self.metrics.failed_responses += 1
            self.metrics.error_count += 1
            return None
    
    def _start_monitoring(self):
        """모니터링 스레드 시작"""
        if self._monitor_thread and self._monitor_thread.is_alive():
            return
        
        self._stop_monitoring.clear()
        self._monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self._monitor_thread.start()
    
    def _monitoring_loop(self):
        """모니터링 메인 루프"""
        last_heartbeat_check = time.time()
        
        while not self._stop_monitoring.is_set() and self.is_connected:
            try:
                current_time = time.time()
                
                # 하트비트 체크 (10초마다)
                if current_time - last_heartbeat_check >= self.heartbeat_interval:
                    self._send_heartbeat()
                    last_heartbeat_check = current_time
                
                # 연결 상태 체크
                time_since_last_response = (datetime.now() - self.last_heartbeat).total_seconds()
                
                if time_since_last_response > self.heartbeat_timeout * 2:  # 10초 이상 응답 없음
                    if self.is_connected:  # 상태 변경이 필요한 경우에만
                        if self.on_status_change:
                            self.on_status_change("timeout", {
                                "time_since_last_response": time_since_last_response,
                                "metrics": self.get_metrics()
                            })
                
                # 연결 업타임 업데이트
                if self.connection_start_time:
                    self.metrics.connection_uptime = datetime.now() - self.connection_start_time
                
                time.sleep(1.0)  # 1초마다 체크
                
            except Exception as e:
                if self.on_status_change:
                    self.on_status_change("monitor_error", {"error": str(e)})
                break
    
    def _send_heartbeat(self):
        """하트비트 전송"""
        heartbeat_commands = ['?', 'P']  # PING 명령들
        
        for cmd in heartbeat_commands:
            response = self.send_command(cmd, timeout=2.0)
            if response:
                break  # 하나라도 응답하면 OK
    
    def get_connection_info(self) -> Dict[str, Any]:
        """연결 정보 반환"""
        return {
            'is_connected': self.is_connected,
            'port': self.port,
            'baud': self.baud,
            'connection_start_time': self.connection_start_time.isoformat() if self.connection_start_time else None,
            'uptime_seconds': self.metrics.connection_uptime.total_seconds(),
            'last_heartbeat': self.last_heartbeat.isoformat(),
            'metrics': self.get_metrics()
        }
    
    def get_metrics(self) -> Dict[str, Any]:
        """연결 메트릭스 반환"""
        return {
            'total_commands': self.metrics.total_commands,
            'successful_responses': self.metrics.successful_responses,
            'failed_responses': self.metrics.failed_responses,
            'success_rate': round(self.metrics.success_rate, 2),
            'average_response_time': round(self.metrics.average_response_time, 3),
            'connection_quality': self.metrics.connection_quality,
            'bytes_sent': self.metrics.bytes_sent,
            'bytes_received': self.metrics.bytes_received,
            'error_count': self.metrics.error_count,
            'uptime': str(self.metrics.connection_uptime).split('.')[0]  # 소수점 제거
        }
    
    def reset_metrics(self):
        """메트릭스 초기화"""
        self.metrics = ConnectionMetrics()
        self.response_times = []
    
    def get_diagnosis(self) -> Dict[str, Any]:
        """연결 상태 진단"""
        diagnosis = {
            'overall_status': 'unknown',
            'issues': [],
            'recommendations': [],
            'details': {}
        }
        
        if not self.is_connected:
            diagnosis['overall_status'] = 'disconnected'
            diagnosis['issues'].append('STM32에 연결되어 있지 않음')
            diagnosis['recommendations'].append('COM 포트 확인 후 연결 시도')
            return diagnosis
        
        metrics = self.get_metrics()
        
        # 성공률 체크
        if metrics['success_rate'] < 50:
            diagnosis['issues'].append(f"낮은 명령 성공률: {metrics['success_rate']}%")
            diagnosis['recommendations'].append('STM32 펌웨어 상태 확인 필요')
        
        # 응답 시간 체크
        if metrics['average_response_time'] > 2.0:
            diagnosis['issues'].append(f"느린 응답 시간: {metrics['average_response_time']:.3f}초")
            diagnosis['recommendations'].append('시리얼 통신 속도나 케이블 상태 점검')
        
        # 하트비트 체크
        time_since_heartbeat = (datetime.now() - self.last_heartbeat).total_seconds()
        if time_since_heartbeat > 30:
            diagnosis['issues'].append(f"하트비트 없음: {time_since_heartbeat:.0f}초 전")
            diagnosis['recommendations'].append('STM32가 응답하지 않음 - 전원 및 펌웨어 상태 확인')
        
        # 전체 상태 결정
        if not diagnosis['issues']:
            diagnosis['overall_status'] = 'healthy'
        elif len(diagnosis['issues']) <= 1:
            diagnosis['overall_status'] = 'warning'
        else:
            diagnosis['overall_status'] = 'critical'
        
        diagnosis['details'] = {
            'connection_quality': metrics['connection_quality'],
            'uptime': metrics['uptime'],
            'time_since_last_heartbeat': f"{time_since_heartbeat:.0f}초 전"
        }
        
        return diagnosis

# 테스트 함수
def test_connection_monitor():
    """연결 모니터 테스트"""
    
    def on_status_change(status: str, data: Dict[str, Any]):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] 상태 변경: {status}")
        if 'error' in data:
            print(f"  오류: {data['error']}")
        elif 'metrics' in data:
            metrics = data['metrics']
            print(f"  성공률: {metrics['success_rate']}%")
            print(f"  응답시간: {metrics['average_response_time']}초")
            print(f"  연결품질: {metrics['connection_quality']}")
    
    monitor = EnhancedConnectionMonitor(on_status_change)
    
    print("=== STM32F103RCT6 연결 모니터 테스트 ===")
    print("COM7 포트로 연결 시도...")
    
    if monitor.connect("COM7", 9600):
        print("연결 성공! 명령 테스트 중...")
        
        # 테스트 명령들
        test_commands = ['?', 'P', 'S', 'V', 'H']
        
        for cmd in test_commands:
            print(f"\n명령: {cmd}")
            response = monitor.send_command(cmd)
            print(f"응답: {response or '응답 없음'}")
            time.sleep(1)
        
        # 메트릭스 출력
        print("\n=== 연결 메트릭스 ===")
        metrics = monitor.get_metrics()
        for key, value in metrics.items():
            print(f"{key}: {value}")
        
        # 진단 결과
        print("\n=== 진단 결과 ===")
        diagnosis = monitor.get_diagnosis()
        print(f"전체 상태: {diagnosis['overall_status']}")
        if diagnosis['issues']:
            print("문제점:")
            for issue in diagnosis['issues']:
                print(f"  - {issue}")
        if diagnosis['recommendations']:
            print("권장사항:")
            for rec in diagnosis['recommendations']:
                print(f"  - {rec}")
        
        print("\n10초 후 연결 해제...")
        time.sleep(10)
        monitor.disconnect()
    else:
        print("연결 실패!")

if __name__ == "__main__":
    test_connection_monitor()