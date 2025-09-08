# -*- coding: utf-8 -*-
"""
STM32F103RCT6 Connection Analyzer
분석: ST-Link vs CH340 연결 방식, 현재 연결 상태, 피드백 점검
"""

import serial
import serial.tools.list_ports
import time
import threading
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

@dataclass
class ConnectionStatus:
    """연결 상태 정보"""
    connection_type: str  # 'CH340', 'ST-Link', 'Virtual_COM'
    port: str
    status: str  # 'connected', 'disconnected', 'error'
    response_time: float
    hardware_id: str
    description: str
    quality: str  # 'excellent', 'good', 'poor', 'failed'

class STM32ConnectionAnalyzer:
    """STM32F103RCT6 연결 방식 분석 및 상태 점검"""
    
    def __init__(self):
        self.connection_methods = {
            'CH340': {
                'description': 'USB-UART 브리지 (운영용)',
                'vendor_ids': ['1A86'],  # CH340 Vendor ID
                'preferred': True,
                'max_baud': 115200,
                'stability': 'high'
            },
            'ST-Link': {
                'description': 'STMicroelectronics ST-Link (디버깅용)', 
                'vendor_ids': ['0483'],  # STM Vendor ID
                'preferred': False,  # 디버깅 전용
                'max_baud': 115200,
                'stability': 'high'
            },
            'Virtual_COM': {
                'description': 'STM32 Virtual COM Port',
                'vendor_ids': ['0483'],
                'preferred': False,
                'max_baud': 115200,
                'stability': 'medium'
            }
        }
    
    def analyze_available_ports(self) -> List[Dict[str, Any]]:
        """사용 가능한 포트 분석"""
        ports_analysis = []
        
        for port in serial.tools.list_ports.comports():
            analysis = {
                'port': port.device,
                'description': port.description,
                'hwid': port.hwid,
                'connection_type': self._identify_connection_type(port),
                'suitability_score': 0,
                'recommended': False
            }
            
            # CH340 감지 (최우선)
            if 'CH340' in port.description.upper() or 'VID_1A86' in port.hwid.upper():
                analysis['connection_type'] = 'CH340'
                analysis['suitability_score'] = 100
                analysis['recommended'] = True
                analysis['notes'] = '운영용 - STM32와 직접 UART 통신'
                
            # ST-Link 감지
            elif 'ST-LINK' in port.description.upper() or 'VID_0483' in port.hwid.upper():
                if 'ST-LINK' in port.description.upper():
                    analysis['connection_type'] = 'ST-Link'
                    analysis['suitability_score'] = 60  # 디버깅용이므로 낮은 점수
                    analysis['notes'] = '디버깅용 - 일반 운영에는 비추천'
                else:
                    analysis['connection_type'] = 'Virtual_COM'
                    analysis['suitability_score'] = 70
                    analysis['notes'] = 'STM32 Virtual COM - 펌웨어 종속적'
                    
            # Bluetooth 포트 (관련 없음)
            elif 'BLUETOOTH' in port.description.upper():
                analysis['connection_type'] = 'Bluetooth'
                analysis['suitability_score'] = 0
                analysis['notes'] = 'STM32와 무관 - 블루투스 모듈용'
                
            # 기타 USB Serial
            elif 'USB' in port.description.upper() and 'SERIAL' in port.description.upper():
                analysis['connection_type'] = 'Generic_USB'
                analysis['suitability_score'] = 30
                analysis['notes'] = '범용 USB Serial - 테스트 필요'
            else:
                analysis['connection_type'] = 'Unknown'
                analysis['suitability_score'] = 10
                analysis['notes'] = '알 수 없는 포트 타입'
            
            ports_analysis.append(analysis)
        
        # 적합성 점수 순으로 정렬
        ports_analysis.sort(key=lambda x: x['suitability_score'], reverse=True)
        return ports_analysis
    
    def _identify_connection_type(self, port) -> str:
        """포트 타입 식별"""
        desc = port.description.upper()
        hwid = port.hwid.upper()
        
        if 'CH340' in desc or 'VID_1A86' in hwid:
            return 'CH340'
        elif 'ST-LINK' in desc:
            return 'ST-Link'
        elif 'STM32' in desc or ('VID_0483' in hwid and 'ST-LINK' not in desc):
            return 'Virtual_COM'
        elif 'BLUETOOTH' in desc:
            return 'Bluetooth'
        else:
            return 'Unknown'
    
    def test_connection_quality(self, port: str, baud: int = 9600, timeout: float = 2.0) -> ConnectionStatus:
        """연결 품질 테스트"""
        start_time = time.time()
        
        try:
            # 시리얼 연결 시도
            with serial.Serial(port, baud, timeout=timeout) as ser:
                connection_time = time.time() - start_time
                
                # 포트 정보 가져오기
                port_info = None
                for p in serial.tools.list_ports.comports():
                    if p.device == port:
                        port_info = p
                        break
                
                connection_type = self._identify_connection_type(port_info) if port_info else 'Unknown'
                
                # STM32 응답 테스트
                test_commands = ['?', 'P', 'S']  # PING, PONG, STATUS
                response_times = []
                successful_responses = 0
                
                for cmd in test_commands:
                    cmd_start = time.time()
                    ser.write(f"{cmd}\n".encode('utf-8'))
                    ser.flush()
                    
                    # 응답 대기 (짧은 타임아웃)
                    response = ser.readline().decode('utf-8', errors='ignore').strip()
                    cmd_time = time.time() - cmd_start
                    
                    response_times.append(cmd_time)
                    
                    if response and len(response) > 0:
                        successful_responses += 1
                
                # 품질 평가
                avg_response_time = sum(response_times) / len(response_times) if response_times else timeout
                success_rate = successful_responses / len(test_commands)
                
                if success_rate >= 0.8 and avg_response_time < 1.0:
                    quality = 'excellent'
                    status = 'connected'
                elif success_rate >= 0.5 and avg_response_time < 2.0:
                    quality = 'good' 
                    status = 'connected'
                elif success_rate > 0:
                    quality = 'poor'
                    status = 'connected'
                else:
                    quality = 'failed'
                    status = 'disconnected'
                
                return ConnectionStatus(
                    connection_type=connection_type,
                    port=port,
                    status=status,
                    response_time=avg_response_time,
                    hardware_id=port_info.hwid if port_info else '',
                    description=port_info.description if port_info else '',
                    quality=quality
                )
                
        except serial.SerialException as e:
            return ConnectionStatus(
                connection_type='Unknown',
                port=port,
                status='error',
                response_time=timeout,
                hardware_id='',
                description=f'연결 오류: {e}',
                quality='failed'
            )
        except Exception as e:
            return ConnectionStatus(
                connection_type='Unknown', 
                port=port,
                status='error',
                response_time=timeout,
                hardware_id='',
                description=f'알 수 없는 오류: {e}',
                quality='failed'
            )
    
    def get_connection_recommendations(self) -> Dict[str, Any]:
        """연결 방식 권장사항"""
        return {
            'primary_method': {
                'type': 'CH340',
                'description': 'USB-UART 브리지를 통한 직접 시리얼 통신',
                'advantages': [
                    'STM32 펌웨어와 직접 UART 통신',
                    '높은 안정성과 신뢰성',
                    '운영 환경에 최적화',
                    '별도 드라이버 설치로 즉시 사용 가능'
                ],
                'requirements': [
                    'CH340 USB-UART 칩 탑재 보드',
                    'CH340 드라이버 설치 필요',
                    'USB 케이블 연결'
                ]
            },
            'alternative_method': {
                'type': 'ST-Link',
                'description': 'STMicroelectronics 공식 디버거/프로그래머',
                'advantages': [
                    'STM 공식 도구',
                    '디버깅 및 펌웨어 업로드 지원', 
                    'STM32CubeIDE 통합'
                ],
                'disadvantages': [
                    '주로 개발/디버깅 용도',
                    '일반 운영용으로는 복잡함',
                    '별도 ST-Link 하드웨어 필요'
                ]
            },
            'not_recommended': {
                'type': 'Virtual_COM',
                'description': 'STM32 펌웨어 기반 가상 COM 포트',
                'issues': [
                    '펌웨어에 USB CDC 구현 필요',
                    '펌웨어 오류 시 통신 불가',
                    '현재 펌웨어는 UART 기반으로 구현됨'
                ]
            }
        }
    
    def generate_comprehensive_report(self) -> Dict[str, Any]:
        """종합 연결 분석 리포트"""
        ports = self.analyze_available_ports()
        recommendations = self.get_connection_recommendations()
        
        # 최적 포트 테스트
        best_port = None
        connection_tests = []
        
        for port in ports[:3]:  # 상위 3개 포트만 테스트
            if port['suitability_score'] > 10:  # 의미있는 포트만
                test_result = self.test_connection_quality(port['port'])
                connection_tests.append({
                    'port_info': port,
                    'connection_test': test_result
                })
                
                if test_result.quality in ['excellent', 'good'] and not best_port:
                    best_port = port['port']
        
        return {
            'current_time': time.strftime('%Y-%m-%d %H:%M:%S'),
            'available_ports': ports,
            'connection_tests': connection_tests,
            'recommendations': recommendations,
            'best_port': best_port,
            'summary': {
                'total_ports': len(ports),
                'ch340_detected': any(p['connection_type'] == 'CH340' for p in ports),
                'stlink_detected': any(p['connection_type'] == 'ST-Link' for p in ports),
                'recommended_port': best_port,
                'connection_method': 'CH340' if any(p['connection_type'] == 'CH340' for p in ports) else 'None'
            }
        }

if __name__ == "__main__":
    analyzer = STM32ConnectionAnalyzer()
    report = analyzer.generate_comprehensive_report()
    
    print("=== STM32F103RCT6 연결 분석 리포트 ===\n")
    
    print(f"분석 시간: {report['current_time']}")
    print(f"발견된 포트 수: {report['summary']['total_ports']}")
    print(f"CH340 감지: {'예' if report['summary']['ch340_detected'] else '아니오'}")
    print(f"ST-Link 감지: {'예' if report['summary']['stlink_detected'] else '아니오'}")
    print(f"권장 포트: {report['summary']['recommended_port'] or '없음'}")
    print()
    
    print("=== 포트 분석 결과 ===")
    for i, port in enumerate(report['available_ports'], 1):
        print(f"{i}. {port['port']} - {port['connection_type']}")
        print(f"   설명: {port['description']}")
        print(f"   점수: {port['suitability_score']}/100")
        print(f"   권장: {'예' if port['recommended'] else '아니오'}")
        print(f"   참고: {port['notes']}")
        print()
    
    print("=== 연결 테스트 결과 ===")
    for test in report['connection_tests']:
        port_info = test['port_info']
        conn_test = test['connection_test']
        print(f"포트: {conn_test.port} ({conn_test.connection_type})")
        print(f"상태: {conn_test.status}")
        print(f"품질: {conn_test.quality}")
        print(f"응답시간: {conn_test.response_time:.3f}초")
        print()
    
    print("=== 권장사항 ===")
    primary = report['recommendations']['primary_method']
    print(f"주요 연결 방식: {primary['type']}")
    print(f"설명: {primary['description']}")
    print("장점:")
    for adv in primary['advantages']:
        print(f"  - {adv}")
    print()