# -*- coding: utf-8 -*-
"""
Simple STM32 Manager - 최소한의 리소스로 안정적인 STM32 제어
회로 안정성을 위한 단순화된 STM32 통신 관리자
"""

import serial
import serial.tools.list_ports
import time
import threading
from typing import Optional, Callable, Dict, Any, List

class SimpleSTM32Manager:
    """
    단순화된 STM32 관리자
    - 최소한의 리소스 사용
    - 안정적인 연결 관리
    - 회로 부담 최소화
    """
    
    def __init__(self, on_rx_callback: Callable[[str], None]):
        self.on_rx_callback = on_rx_callback
        self.ser: Optional[serial.Serial] = None
        self.connected = False
        self._stop_event = threading.Event()
        self._rx_thread: Optional[threading.Thread] = None
        
        # 간단한 통계
        self.stats = {
            'commands_sent': 0,
            'responses_received': 0,
            'errors': 0
        }
    
    def find_ch340_ports(self) -> List[Dict[str, Any]]:
        """CH340 포트 검색 (단순화)"""
        ports = []
        
        for port in serial.tools.list_ports.comports():
            # CH340 우선 검색
            if 'CH340' in port.description.upper() or 'VID_1A86' in port.hwid.upper():
                ports.append({
                    'device': port.device,
                    'description': port.description,
                    'type': 'CH340',
                    'score': 100
                })
            # 기타 USB Serial 포트
            elif 'USB' in port.description.upper() and 'SERIAL' in port.description.upper():
                ports.append({
                    'device': port.device,
                    'description': port.description,
                    'type': 'USB_Serial',
                    'score': 50
                })
        
        # 점수 순으로 정렬
        ports.sort(key=lambda x: x['score'], reverse=True)
        return ports
    
    def connect(self, port: str, baud: int = 115200) -> bool:
        """STM32 연결 (단순화)"""
        try:
            # 기존 연결 종료
            if self.connected:
                self.disconnect()
            
            # 시리얼 연결
            self.ser = serial.Serial(
                port=port,
                baudrate=baud,
                timeout=2.0,
                write_timeout=2.0
            )
            
            # 연결 확인
            time.sleep(0.5)  # 연결 안정화 대기
            
            if self.ser.is_open:
                self.connected = True
                self._start_reader_thread()
                self.on_rx_callback(f"✅ Connected to {port} @ {baud}")
                return True
            else:
                self.on_rx_callback(f"❌ Failed to connect to {port}")
                return False
                
        except Exception as e:
            self.on_rx_callback(f"❌ Connection error: {e}")
            return False
    
    def disconnect(self):
        """연결 종료"""
        try:
            self.connected = False
            self._stop_event.set()
            
            # 리더 스레드 종료
            if self._rx_thread and self._rx_thread.is_alive():
                self._rx_thread.join(timeout=1.0)
            
            # 시리얼 포트 종료
            if self.ser and self.ser.is_open:
                self.ser.close()
            
            self.ser = None
            self.on_rx_callback("🔌 Disconnected")
            
        except Exception as e:
            self.on_rx_callback(f"❌ Disconnect error: {e}")
    
    def _start_reader_thread(self):
        """데이터 수신 스레드 시작 (단순화)"""
        self._stop_event.clear()
        self._rx_thread = threading.Thread(target=self._reader_loop, daemon=True)
        self._rx_thread.start()
    
    def _reader_loop(self):
        """데이터 수신 루프 (단순화)"""
        while not self._stop_event.is_set() and self.connected:
            try:
                if self.ser and self.ser.is_open:
                    # 데이터 읽기 (간단한 방식)
                    if self.ser.in_waiting > 0:
                        line = self.ser.readline().decode('utf-8', errors='replace').strip()
                        if line:
                            self.stats['responses_received'] += 1
                            self.on_rx_callback(f"RX< {line}")
                    else:
                        time.sleep(0.01)  # CPU 사용량 최소화
                else:
                    break
                    
            except Exception as e:
                self.stats['errors'] += 1
                self.on_rx_callback(f"❌ Read error: {e}")
                time.sleep(0.1)
    
    def send_command(self, command: str) -> bool:
        """명령 전송 (단순화)"""
        try:
            if not self.connected or not self.ser or not self.ser.is_open:
                self.on_rx_callback("❌ Not connected")
                return False
            
            # 명령 전송
            self.ser.write(f"{command}\n".encode('utf-8'))
            self.ser.flush()
            
            self.stats['commands_sent'] += 1
            self.on_rx_callback(f"TX> {command}")
            
            # 명령 간 최소 간격 (회로 부담 방지)
            time.sleep(0.1)
            return True
            
        except Exception as e:
            self.stats['errors'] += 1
            self.on_rx_callback(f"❌ Send error: {e}")
            return False
    
    def check_stm32_status(self) -> Dict[str, Any]:
        """STM32 상태 확인 (단순화)"""
        try:
            # 간단한 PING 테스트
            start_time = time.time()
            success = self.send_command("P")
            response_time = time.time() - start_time
            
            return {
                'status': 'responding' if success else 'no_response',
                'response_time': response_time,
                'connected': self.connected,
                'timestamp': time.time()
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'connected': False,
                'timestamp': time.time()
            }
    
    def check_motors(self) -> Dict[str, Any]:
        """모터 상태 확인 (단순화)"""
        try:
            # 간단한 모터 테스트
            success = self.send_command("M")
            
            return {
                'status': 'working' if success else 'failed',
                'test_success': success,
                'timestamp': time.time()
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'timestamp': time.time()
            }
    
    def get_connection_stats(self) -> Dict[str, Any]:
        """연결 통계 반환"""
        return {
            'connected': self.connected,
            'commands_sent': self.stats['commands_sent'],
            'responses_received': self.stats['responses_received'],
            'errors': self.stats['errors'],
            'port': self.ser.port if self.ser else None
        }
    
    def reset_connection(self) -> bool:
        """연결 리셋 (단순화)"""
        try:
            self.disconnect()
            time.sleep(1.0)
            return True
        except Exception as e:
            self.on_rx_callback(f"❌ Reset error: {e}")
            return False
    
    def close(self):
        """리소스 정리"""
        self.disconnect()
