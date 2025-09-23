#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STM32 펌웨어 v2.0 테스트 스크립트
115200 baud 및 REBOOT 명령 테스트
"""

import serial
import serial.tools.list_ports
import time
import sys
from typing import List, Dict, Any

class FirmwareV2Tester:
    """펌웨어 v2.0 테스트 클래스"""
    
    def __init__(self):
        self.ser = None
        self.connected = False
        self.test_results = {}
    
    def find_ports(self) -> List[Dict[str, Any]]:
        """포트 검색"""
        ports = []
        for port in serial.tools.list_ports.comports():
            if 'CH340' in port.description.upper() or 'VID_1A86' in port.hwid.upper():
                ports.append({
                    'device': port.device,
                    'description': port.description,
                    'type': 'CH340',
                    'score': 100
                })
            elif 'USB' in port.description.upper() and 'SERIAL' in port.description.upper():
                ports.append({
                    'device': port.device,
                    'description': port.description,
                    'type': 'USB_Serial',
                    'score': 50
                })
        
        ports.sort(key=lambda x: x['score'], reverse=True)
        return ports
    
    def connect(self, port: str, baud: int = 115200) -> bool:
        """STM32 연결"""
        try:
            print(f"🔌 Connecting to {port} @ {baud} baud...")
            
            self.ser = serial.Serial(
                port=port,
                baudrate=baud,
                timeout=3.0,
                write_timeout=3.0
            )
            
            time.sleep(1.0)  # 연결 안정화
            
            if self.ser.is_open:
                self.connected = True
                print(f"✅ Connected successfully!")
                return True
            else:
                print(f"❌ Connection failed!")
                return False
                
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def disconnect(self):
        """연결 해제"""
        if self.ser and self.ser.is_open:
            self.ser.close()
        self.connected = False
        print("🔌 Disconnected")
    
    def send_command(self, command: str, expect_response: bool = True) -> bool:
        """명령 전송 및 응답 확인"""
        try:
            if not self.connected:
                print("❌ Not connected")
                return False
            
            print(f"TX> {command}")
            self.ser.write(f"{command}\n".encode('utf-8'))
            self.ser.flush()
            
            if expect_response:
                # 응답 대기
                start_time = time.time()
                response_received = False
                
                while time.time() - start_time < 3.0:
                    if self.ser.in_waiting > 0:
                        response = self.ser.readline().decode('utf-8', errors='replace').strip()
                        if response:
                            print(f"RX< {response}")
                            response_received = True
                            break
                    time.sleep(0.01)
                
                if not response_received:
                    print("⚠️ No response received")
                    return False
            
            time.sleep(0.1)  # 명령 간 간격
            return True
            
        except Exception as e:
            print(f"❌ Command error: {e}")
            return False
    
    def test_basic_commands(self) -> Dict[str, bool]:
        """기본 명령 테스트"""
        print("\n=== 기본 명령 테스트 ===")
        
        basic_commands = [
            ("P", "PING 테스트"),
            ("S", "STATUS 테스트"),
            ("H", "HELP 테스트"),
            ("M", "MOTOR TEST 테스트")
        ]
        
        results = {}
        
        for cmd, description in basic_commands:
            print(f"\n📋 {description}")
            success = self.send_command(cmd)
            results[cmd] = success
            
            if success:
                print(f"✅ {cmd} 명령 성공")
            else:
                print(f"❌ {cmd} 명령 실패")
        
        return results
    
    def test_movement_commands(self) -> Dict[str, bool]:
        """이동 명령 테스트"""
        print("\n=== 이동 명령 테스트 ===")
        
        movement_commands = [
            ("F", "전진"),
            ("B", "후진"),
            ("L", "좌회전"),
            ("R", "우회전"),
            ("X", "정지")
        ]
        
        results = {}
        
        for cmd, description in movement_commands:
            print(f"\n📋 {description} 테스트")
            success = self.send_command(cmd)
            results[cmd] = success
            
            if success:
                print(f"✅ {cmd} 명령 성공")
            else:
                print(f"❌ {cmd} 명령 실패")
            
            time.sleep(0.5)  # 모터 동작 간격
        
        return results
    
    def test_extended_commands(self) -> Dict[str, bool]:
        """확장 명령 테스트"""
        print("\n=== 확장 명령 테스트 ===")
        
        extended_commands = [
            ("PING", "PING (전체 단어)"),
            ("STATUS", "STATUS (전체 단어)"),
            ("HELP", "HELP (전체 단어)"),
            ("FORWARD", "FORWARD (전체 단어)"),
            ("BACKWARD", "BACKWARD (전체 단어)"),
            ("LEFT", "LEFT (전체 단어)"),
            ("RIGHT", "RIGHT (전체 단어)"),
            ("STOP", "STOP (전체 단어)"),
            ("MOTOR_TEST", "MOTOR_TEST (전체 단어)")
        ]
        
        results = {}
        
        for cmd, description in extended_commands:
            print(f"\n📋 {description}")
            success = self.send_command(cmd)
            results[cmd] = success
            
            if success:
                print(f"✅ {cmd} 명령 성공")
            else:
                print(f"❌ {cmd} 명령 실패")
        
        return results
    
    def test_reboot_command(self) -> bool:
        """REBOOT 명령 테스트"""
        print("\n=== REBOOT 명령 테스트 ===")
        print("⚠️ 주의: 시스템이 재시작됩니다!")
        
        # 사용자 확인
        response = input("REBOOT 명령을 실행하시겠습니까? (y/N): ")
        if response.lower() != 'y':
            print("❌ REBOOT 테스트 취소됨")
            return False
        
        print("📋 REBOOT 명령 실행...")
        success = self.send_command("REBOOT", expect_response=False)
        
        if success:
            print("✅ REBOOT 명령 전송 성공")
            print("⏳ 시스템 재시작 대기 중...")
            time.sleep(5)  # 재시작 대기
            
            # 재연결 시도
            print("🔄 재연결 시도...")
            if self.connect(self.ser.port if self.ser else "COM7"):
                print("✅ 재연결 성공!")
                return True
            else:
                print("❌ 재연결 실패")
                return False
        else:
            print("❌ REBOOT 명령 실패")
            return False
    
    def test_communication_speed(self) -> Dict[str, Any]:
        """통신 속도 테스트"""
        print("\n=== 통신 속도 테스트 ===")
        
        ping_times = []
        num_tests = 10
        
        for i in range(num_tests):
            start_time = time.time()
            success = self.send_command("P")
            end_time = time.time()
            
            if success:
                ping_time = end_time - start_time
                ping_times.append(ping_time)
                print(f"Ping {i+1}: {ping_time:.3f}s")
            else:
                print(f"Ping {i+1}: Failed")
            
            time.sleep(0.1)
        
        if ping_times:
            avg_time = sum(ping_times) / len(ping_times)
            min_time = min(ping_times)
            max_time = max(ping_times)
            
            print(f"\n📊 통신 속도 결과:")
            print(f"  평균 응답 시간: {avg_time:.3f}s")
            print(f"  최소 응답 시간: {min_time:.3f}s")
            print(f"  최대 응답 시간: {max_time:.3f}s")
            print(f"  성공률: {len(ping_times)}/{num_tests} ({len(ping_times)/num_tests*100:.1f}%)")
            
            return {
                'avg_time': avg_time,
                'min_time': min_time,
                'max_time': max_time,
                'success_rate': len(ping_times) / num_tests,
                'ping_times': ping_times
            }
        else:
            print("❌ 모든 통신 테스트 실패")
            return {'error': 'All tests failed'}
    
    def run_full_test(self, port: str = None) -> Dict[str, Any]:
        """전체 테스트 실행"""
        print("🚀 STM32 펌웨어 v2.0 테스트 시작")
        print("=" * 50)
        
        # 포트 검색
        ports = self.find_ports()
        if not ports:
            print("❌ 사용 가능한 포트가 없습니다.")
            return {'error': 'No ports available'}
        
        print(f"📋 발견된 포트: {len(ports)}개")
        for i, port_info in enumerate(ports):
            print(f"  {i+1}. {port_info['device']} - {port_info['description']}")
        
        # 포트 선택
        if port is None:
            if len(ports) == 1:
                selected_port = ports[0]['device']
                print(f"📌 자동 선택: {selected_port}")
            else:
                try:
                    choice = int(input(f"포트를 선택하세요 (1-{len(ports)}): ")) - 1
                    if 0 <= choice < len(ports):
                        selected_port = ports[choice]['device']
                    else:
                        print("❌ 잘못된 선택")
                        return {'error': 'Invalid port selection'}
                except ValueError:
                    print("❌ 잘못된 입력")
                    return {'error': 'Invalid input'}
        else:
            selected_port = port
        
        # 연결
        if not self.connect(selected_port, 115200):
            return {'error': 'Connection failed'}
        
        # 테스트 실행
        test_results = {}
        
        try:
            # 기본 명령 테스트
            test_results['basic_commands'] = self.test_basic_commands()
            
            # 이동 명령 테스트
            test_results['movement_commands'] = self.test_movement_commands()
            
            # 확장 명령 테스트
            test_results['extended_commands'] = self.test_extended_commands()
            
            # 통신 속도 테스트
            test_results['communication_speed'] = self.test_communication_speed()
            
            # REBOOT 테스트 (선택적)
            reboot_test = input("\nREBOOT 테스트를 실행하시겠습니까? (y/N): ")
            if reboot_test.lower() == 'y':
                test_results['reboot_test'] = self.test_reboot_command()
            
            # 결과 요약
            self._print_test_summary(test_results)
            
            return test_results
            
        except KeyboardInterrupt:
            print("\n⚠️ 테스트가 중단되었습니다.")
            return {'error': 'Test interrupted'}
        
        finally:
            self.disconnect()
    
    def _print_test_summary(self, results: Dict[str, Any]):
        """테스트 결과 요약"""
        print("\n" + "=" * 50)
        print("📊 테스트 결과 요약")
        print("=" * 50)
        
        # 기본 명령 결과
        if 'basic_commands' in results:
            basic_success = sum(1 for success in results['basic_commands'].values() if success)
            basic_total = len(results['basic_commands'])
            print(f"기본 명령: {basic_success}/{basic_total} 성공 ({basic_success/basic_total*100:.1f}%)")
        
        # 이동 명령 결과
        if 'movement_commands' in results:
            movement_success = sum(1 for success in results['movement_commands'].values() if success)
            movement_total = len(results['movement_commands'])
            print(f"이동 명령: {movement_success}/{movement_total} 성공 ({movement_success/movement_total*100:.1f}%)")
        
        # 확장 명령 결과
        if 'extended_commands' in results:
            extended_success = sum(1 for success in results['extended_commands'].values() if success)
            extended_total = len(results['extended_commands'])
            print(f"확장 명령: {extended_success}/{extended_total} 성공 ({extended_success/extended_total*100:.1f}%)")
        
        # 통신 속도 결과
        if 'communication_speed' in results and 'error' not in results['communication_speed']:
            speed_data = results['communication_speed']
            print(f"통신 속도: 평균 {speed_data['avg_time']:.3f}s, 성공률 {speed_data['success_rate']*100:.1f}%")
        
        # REBOOT 테스트 결과
        if 'reboot_test' in results:
            reboot_result = "성공" if results['reboot_test'] else "실패"
            print(f"REBOOT 테스트: {reboot_result}")
        
        print("=" * 50)

def main():
    """메인 함수"""
    tester = FirmwareV2Tester()
    
    # 명령행 인수 처리
    port = None
    if len(sys.argv) > 1:
        port = sys.argv[1]
    
    # 테스트 실행
    results = tester.run_full_test(port)
    
    # 결과에 따른 종료 코드
    if 'error' in results:
        print(f"\n❌ 테스트 실패: {results['error']}")
        sys.exit(1)
    else:
        print("\n✅ 테스트 완료!")
        sys.exit(0)

if __name__ == "__main__":
    main()
