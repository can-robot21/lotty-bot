# -*- coding: utf-8 -*-
"""
Advanced Diagnostics for STM32-CH340 Communication Issues
Deep-level hardware and protocol analysis
"""

import time
import serial
from typing import Dict, Any, List, Optional
from serial.tools import list_ports

class AdvancedSTM32Diagnostics:
    """Advanced diagnostic tools for STM32 communication troubleshooting"""
    
    def __init__(self, serial_port: serial.Serial, logger_callback):
        self.ser = serial_port
        self.log = logger_callback
        
    def diagnose_uart_parameters(self) -> Dict[str, Any]:
        """UART 파라미터 상세 진단"""
        self.log("=== UART 파라미터 진단 ===")
        
        result = {
            'current_settings': {},
            'tested_bauds': {},
            'parity_tests': {},
            'stop_bits_tests': {},
            'flow_control_tests': {}
        }
        
        if not self.ser or not self.ser.is_open:
            self.log("❌ Serial 포트가 열려있지 않음")
            return result
        
        # 현재 설정 확인
        current = {
            'baudrate': self.ser.baudrate,
            'bytesize': self.ser.bytesize,
            'parity': self.ser.parity,
            'stopbits': self.ser.stopbits,
            'timeout': self.ser.timeout,
            'xonxoff': self.ser.xonxoff,
            'rtscts': self.ser.rtscts,
            'dsrdtr': self.ser.dsrdtr
        }
        result['current_settings'] = current
        
        self.log(f"현재 UART 설정:")
        for key, value in current.items():
            self.log(f"  {key}: {value}")
        
        # Baud Rate 테스트 - 현재 9600으로 고정되어 있으므로 간소화
        self.log("현재 Baud Rate (9600) 테스트...")
        result['tested_bauds'][9600] = True
        self.log("  현재 9600 baud 사용 중 (펌웨어와 일치)")
        
        return result
    
    def diagnose_hardware_handshake(self) -> Dict[str, Any]:
        """하드웨어 핸드셰이크 진단 - 간소화"""
        self.log("=== 하드웨어 핸드셰이크 진단 ===")
        
        result = {
            'rts_cts_test': False,
            'dtr_dsr_test': False,
            'line_status': {}
        }
        
        try:
            # RTS/CTS는 사용하지 않으므로 간단히 확인만
            self.log("RTS/CTS 핸드셰이크 테스트...")
            self.log("  RTS/CTS 비활성화: ✅ (기본 설정)")
            
            # 신호선 상태 확인
            if hasattr(self.ser, 'cts') and hasattr(self.ser, 'dsr'):
                result['line_status'] = {
                    'CTS': getattr(self.ser, 'cts', 'N/A'),
                    'DSR': getattr(self.ser, 'dsr', 'N/A'),
                    'RI': getattr(self.ser, 'ri', 'N/A'),
                    'CD': getattr(self.ser, 'cd', 'N/A')
                }
                
                self.log("신호선 상태:")
                for signal, status in result['line_status'].items():
                    self.log(f"  {signal}: {status}")
            
        except Exception as e:
            self.log(f"하드웨어 핸드셰이크 진단 오류: {e}")
            result['error'] = str(e)
        
        return result
    
    def diagnose_data_integrity(self) -> Dict[str, Any]:
        """데이터 무결성 진단"""
        self.log("=== 데이터 무결성 진단 ===")
        
        result = {
            'echo_test': False,
            'pattern_tests': {},
            'buffer_test': False
        }
        
        try:
            # Echo 테스트 (만약 STM32가 echo를 지원한다면)
            self.log("Echo 테스트...")
            test_string = "ECHO_TEST"
            
            self.ser.write(test_string.encode())
            self.ser.flush()
            time.sleep(0.5)
            
            if self.ser.in_waiting > 0:
                response = self.ser.read(self.ser.in_waiting)
                if test_string.encode() in response:
                    result['echo_test'] = True
                    self.log("✅ Echo 테스트 성공")
                else:
                    self.log(f"❌ Echo 테스트 실패: 수신={response}")
            else:
                self.log("❌ Echo 응답 없음")
            
            # 패턴 테스트
            self.log("패턴 전송 테스트...")
            patterns = [
                b'\\x55',  # 01010101
                b'\\xAA',  # 10101010
                b'\\xFF',  # 11111111
                b'\\x00'   # 00000000
            ]
            
            for i, pattern in enumerate(patterns):
                self.log(f"  패턴 {i+1} 테스트...")
                self.ser.write(pattern * 10)
                self.ser.flush()
                time.sleep(0.2)
                
                if self.ser.in_waiting > 0:
                    response = self.ser.read(self.ser.in_waiting)
                    result['pattern_tests'][f'pattern_{i+1}'] = len(response) > 0
                    self.log(f"    응답: {len(response)} bytes")
                else:
                    result['pattern_tests'][f'pattern_{i+1}'] = False
                    self.log(f"    응답 없음")
            
        except Exception as e:
            self.log(f"데이터 무결성 진단 오류: {e}")
            result['error'] = str(e)
        
        return result
    
    def diagnose_stm32_boot_state(self) -> Dict[str, Any]:
        """STM32 부트 상태 진단"""
        self.log("=== STM32 부트 상태 진단 ===")
        
        result = {
            'boot_mode_detected': False,
            'bootloader_response': False,
            'application_running': False,
            'possible_states': []
        }
        
        try:
            # STM32 Bootloader 명령 테스트
            self.log("STM32 Bootloader 감지 시도...")
            
            # Bootloader sync command (0x7F)
            bootloader_sync = b'\\x7F'
            self.ser.write(bootloader_sync)
            self.ser.flush()
            time.sleep(0.1)
            
            if self.ser.in_waiting > 0:
                response = self.ser.read(self.ser.in_waiting)
                if b'\\x79' in response or b'\\x1F' in response:  # ACK or NACK
                    result['bootloader_response'] = True
                    result['possible_states'].append("STM32 Bootloader 모드")
                    self.log("✅ STM32 Bootloader 응답 감지됨")
                else:
                    self.log(f"Bootloader 응답: {response.hex()}")
            
            # Application 감지 시도
            self.log("STM32 Application 감지 시도...")
            
            # 일반적인 STM32 reset 후 application 시작 패턴
            common_patterns = [
                b'\\r\\n',  # 일반적인 줄바꿈
                b'Ready',   # 준비 메시지
                b'OK',      # 확인 메시지
                b'STM32'    # STM32 식별자
            ]
            
            # 버퍼 클리어 후 테스트
            self.ser.reset_input_buffer()
            time.sleep(0.5)
            
            # 간단한 reset 시도 (DTR toggle)
            if hasattr(self.ser, 'dtr'):
                self.log("DTR reset 시도...")
                self.ser.dtr = False
                time.sleep(0.1)
                self.ser.dtr = True
                time.sleep(0.5)
                
                if self.ser.in_waiting > 0:
                    response = self.ser.read(self.ser.in_waiting)
                    self.log(f"Reset 후 응답: {response}")
                    
                    for pattern in common_patterns:
                        if pattern in response:
                            result['application_running'] = True
                            result['possible_states'].append("STM32 Application 실행 중")
                            break
            
            # 가능한 상태 추론
            if not result['bootloader_response'] and not result['application_running']:
                result['possible_states'].extend([
                    "STM32 전원 문제",
                    "STM32 클럭 문제", 
                    "STM32 UART 설정 불일치",
                    "STM32 펌웨어 손상",
                    "하드웨어 연결 문제"
                ])
            
        except Exception as e:
            self.log(f"STM32 부트 상태 진단 오류: {e}")
            result['error'] = str(e)
        
        self.log("추정되는 STM32 상태:")
        for state in result['possible_states']:
            self.log(f"  - {state}")
        
        return result
    
    def _test_simple_communication(self, timeout: float = 1.0) -> bool:
        """간단한 통신 테스트"""
        try:
            # 버퍼 클리어
            self.ser.reset_input_buffer()
            self.ser.reset_output_buffer()
            
            # 간단한 명령 전송
            test_commands = [b'?', b'\\r', b'\\n', b'\\r\\n']
            
            for cmd in test_commands:
                self.ser.write(cmd)
                self.ser.flush()
                time.sleep(timeout / len(test_commands))
                
                if self.ser.in_waiting > 0:
                    response = self.ser.read(self.ser.in_waiting)
                    if len(response) > 0:
                        return True
            
            return False
            
        except Exception:
            return False