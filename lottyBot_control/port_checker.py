# -*- coding: utf-8 -*-
"""
COM Port Usage Checker
포트 사용 상태 확인 및 해제 도구
"""

import serial
import serial.tools.list_ports
import time
from typing import Dict, List, Any, Optional

def check_port_availability(port: str) -> Dict[str, Any]:
    """포트 사용 가능 상태 확인"""
    result = {
        'port': port,
        'available': False,
        'error': None,
        'info': None
    }
    
    try:
        # 포트 정보 가져오기
        port_info = None
        for p in serial.tools.list_ports.comports():
            if p.device == port:
                port_info = p
                break
        
        if not port_info:
            result['error'] = f"포트 {port}를 찾을 수 없습니다"
            return result
        
        result['info'] = {
            'description': port_info.description,
            'hwid': port_info.hwid,
            'manufacturer': getattr(port_info, 'manufacturer', 'Unknown')
        }
        
        # 포트 열기 시도
        with serial.Serial(port, 9600, timeout=0.1) as ser:
            result['available'] = True
            
    except serial.SerialException as e:
        result['error'] = f"시리얼 오류: {e}"
        if "PermissionError" in str(e) or "Access is denied" in str(e):
            result['error'] += " (다른 프로그램에서 사용 중일 가능성)"
    except Exception as e:
        result['error'] = f"알 수 없는 오류: {e}"
    
    return result

def test_stm32_communication(port: str, timeout: float = 2.0) -> Dict[str, Any]:
    """STM32 통신 테스트"""
    result = {
        'port': port,
        'stm32_responding': False,
        'responses': [],
        'total_tests': 0,
        'successful_tests': 0,
        'average_response_time': 0.0,
        'error': None
    }
    
    try:
        with serial.Serial(port, 9600, timeout=timeout) as ser:
            # 포트 비우기
            ser.reset_input_buffer()
            ser.reset_output_buffer()
            time.sleep(0.1)
            
            # 테스트 명령들 (STM32 v1.1-Enhanced 기준)
            test_commands = [
                ('?', 'QUERY/PING'),
                ('P', 'PING'),
                ('V', 'VERSION'),
                ('I', 'HELLO'),
                ('S', 'STATUS')
            ]
            
            response_times = []
            
            for cmd, desc in test_commands:
                result['total_tests'] += 1
                
                try:
                    start_time = time.time()
                    
                    # 명령 전송
                    ser.write(f"{cmd}\n".encode('utf-8'))
                    ser.flush()
                    
                    # 응답 대기
                    response = ""
                    while time.time() - start_time < timeout:
                        if ser.in_waiting > 0:
                            chunk = ser.read(ser.in_waiting)
                            response += chunk.decode('utf-8', errors='ignore')
                            
                            # 응답 완료 조건 체크
                            if '\n' in response or '\r' in response or len(response) > 10:
                                break
                        
                        time.sleep(0.01)
                    
                    response_time = time.time() - start_time
                    response = response.strip()
                    
                    test_result = {
                        'command': cmd,
                        'description': desc,
                        'response': response,
                        'response_time': round(response_time, 3),
                        'success': bool(response)
                    }
                    
                    result['responses'].append(test_result)
                    
                    if response:
                        result['successful_tests'] += 1
                        response_times.append(response_time)
                    
                    time.sleep(0.2)  # 명령간 간격
                    
                except Exception as e:
                    result['responses'].append({
                        'command': cmd,
                        'description': desc,
                        'response': '',
                        'response_time': timeout,
                        'success': False,
                        'error': str(e)
                    })
            
            # 결과 분석
            if result['successful_tests'] > 0:
                result['stm32_responding'] = True
                result['average_response_time'] = sum(response_times) / len(response_times)
            
    except Exception as e:
        result['error'] = str(e)
    
    return result

def comprehensive_port_analysis() -> Dict[str, Any]:
    """종합 포트 분석"""
    analysis = {
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'available_ports': [],
        'stm32_tests': [],
        'recommendations': []
    }
    
    print("=== COM 포트 종합 분석 ===")
    print(f"분석 시간: {analysis['timestamp']}\n")
    
    # 모든 COM 포트 확인
    ports = list(serial.tools.list_ports.comports())
    
    print(f"발견된 포트: {len(ports)}개")
    
    for port in ports:
        print(f"\n--- {port.device} ---")
        print(f"설명: {port.description}")
        print(f"Hardware ID: {port.hwid}")
        
        # 포트 사용 가능 여부
        availability = check_port_availability(port.device)
        analysis['available_ports'].append(availability)
        
        if availability['available']:
            print("✅ 포트 사용 가능")
            
            # CH340 또는 STM32 관련 포트인 경우 STM32 통신 테스트
            if ('CH340' in port.description.upper() or 
                'STM32' in port.description.upper() or
                'VID_1A86' in port.hwid.upper() or
                'VID_0483' in port.hwid.upper()):
                
                print("🔍 STM32 통신 테스트 실행 중...")
                stm32_test = test_stm32_communication(port.device)
                analysis['stm32_tests'].append(stm32_test)
                
                if stm32_test['stm32_responding']:
                    print(f"✅ STM32 응답 확인! ({stm32_test['successful_tests']}/{stm32_test['total_tests']} 성공)")
                    print(f"   평균 응답 시간: {stm32_test['average_response_time']:.3f}초")
                    
                    # 응답 상세
                    for resp in stm32_test['responses']:
                        if resp['success']:
                            print(f"   {resp['command']}: {resp['response']} ({resp['response_time']:.3f}초)")
                else:
                    print("❌ STM32 응답 없음")
                    if stm32_test['error']:
                        print(f"   오류: {stm32_test['error']}")
            else:
                print("ℹ️  STM32 관련 포트가 아님 (테스트 생략)")
                
        else:
            print(f"❌ 포트 사용 불가: {availability['error']}")
    
    # 권장사항 생성
    working_stm32_ports = [test for test in analysis['stm32_tests'] if test['stm32_responding']]
    
    if working_stm32_ports:
        best_port = max(working_stm32_ports, key=lambda x: x['successful_tests'])
        analysis['recommendations'].append(f"권장 포트: {best_port['port']} (성공률: {best_port['successful_tests']}/{best_port['total_tests']})")
    else:
        analysis['recommendations'].append("STM32가 응답하는 포트를 찾지 못함")
        analysis['recommendations'].append("1. STM32 전원 상태 확인")
        analysis['recommendations'].append("2. USB 케이블 연결 상태 확인") 
        analysis['recommendations'].append("3. STM32 펌웨어 업로드 상태 확인")
        analysis['recommendations'].append("4. CH340 드라이버 재설치 시도")
    
    # 권장사항 출력
    print(f"\n=== 권장사항 ===")
    for i, rec in enumerate(analysis['recommendations'], 1):
        print(f"{i}. {rec}")
    
    return analysis

if __name__ == "__main__":
    comprehensive_port_analysis()