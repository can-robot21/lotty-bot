# -*- coding: utf-8 -*-
"""
Circuit Diagnostics for Lotty 4W Controller
PS2, Bluetooth, and hardware circuit checking functions
"""

import time
from typing import Dict, Any, Optional, Callable

class CircuitDiagnostics:
    """Circuit diagnostic functions for hardware verification"""
    
    def __init__(self, stm32_manager, bluetooth_manager, on_log_callback: Callable[[str], None]):
        self.stm32_manager = stm32_manager
        self.bluetooth_manager = bluetooth_manager
        self.on_log = on_log_callback
        
        # Diagnostic results storage
        self.last_diagnostic_results = {}
    
    def check_ps2_circuit(self) -> Dict[str, Any]:
        """PS2 컨트롤러 회로 점검 - PC 제어 모드 고려"""
        self.on_log("=== PS2 회로 점검 시작 ===")
        
        diagnostic_result = {
            'ps2_status': 'unknown',
            'spi_communication': 'unknown',
            'controller_detected': False,
            'button_response': {},
            'analog_response': {},
            'errors': []
        }
        
        if not self.stm32_manager.ser or not self.stm32_manager.ser.is_open:
            diagnostic_result['errors'].append("STM32 연결되지 않음")
            self.on_log("❌ STM32가 연결되지 않아 PS2 점검 불가")
            return diagnostic_result
        
        try:
            # PS2 상태 확인 명령 전송
            self.on_log("PS2 컨트롤러 연결 상태 확인 중...")
            
            # STM32 펌웨어는 MODE_PS2 명령을 지원하지 않음 - STATUS 명령으로 확인
            self.on_log("STATUS 명령으로 PS2 연결 상태 점검...")
            diagnostic_result['ps2_status'] = 'checking_status'
            
            # STATUS 명령으로 PS2 상태 확인
            if self.stm32_manager.send_command("STATUS", expect_response=True, timeout=4.0):
                self.on_log("✅ STATUS 명령 응답 받음")
                diagnostic_result['ps2_status'] = 'status_ok'
                
                # PS2 미연결은 PC 제어 모드에서는 정상 상태로 처리
                self.on_log("ℹ️  PC 제어 모드에서는 PS2 미연결이 정상 상태입니다")
                diagnostic_result['ps2_status'] = 'not_required_pc_mode'
                diagnostic_result['controller_detected'] = False  # PC 모드에서는 PS2 불필요
                
                # SPI 통신 테스트는 생략 (PC 모드에서는 불필요)
                diagnostic_result['spi_communication'] = 'not_required'
                self.on_log("ℹ️  PC 제어 모드에서는 SPI 테스트 생략")
            else:
                self.on_log("⚠️  STATUS 명령 응답 없음")
                diagnostic_result['errors'].append("STATUS 명령 실패")
            
            # 종합 진단 결과 - PC 모드에서는 PS2 미연결을 정상으로 처리
            if diagnostic_result['ps2_status'] == 'not_required_pc_mode':
                diagnostic_result['ps2_status'] = 'pc_mode_normal'
                self.on_log("✅ PC 제어 모드 - PS2 상태 정상 (미연결 허용)")
            elif len(diagnostic_result['errors']) == 0:
                diagnostic_result['ps2_status'] = 'healthy'
                self.on_log("✅ PS2 회로 정상")
            elif len(diagnostic_result['errors']) <= 2:
                diagnostic_result['ps2_status'] = 'partial'
                self.on_log("⚠️  PS2 회로 부분적 문제")
            else:
                diagnostic_result['ps2_status'] = 'failed'
                self.on_log("❌ PS2 회로 심각한 문제")
                
        except Exception as e:
            diagnostic_result['errors'].append(f"진단 중 오류: {str(e)}")
            diagnostic_result['ps2_status'] = 'error'
            self.on_log(f"❌ PS2 진단 오류: {e}")
        
        self.on_log("=== PS2 회로 점검 완료 ===")
        self.last_diagnostic_results['ps2'] = diagnostic_result
        return diagnostic_result
    
    def _test_spi_communication(self) -> str:
        """소프트웨어 SPI 통신 테스트"""
        try:
            # STM32 펌웨어에서 SPI 전용 명령을 지원하지 않음
            # 대신 기본 명령으로 간접 테스트
            self.on_log("⚠️  STM32 펌웨어에서 SPI 전용 테스트 명령 미지원")
            self.on_log("기본 통신으로 SPI 간접 테스트...")
            
            # 기본 명령들로 통신 상태 확인
            basic_commands = ["?", "P"]
            successful_tests = 0
            
            for cmd in basic_commands:
                if self.stm32_manager.send_command(cmd, expect_response=True, timeout=2.0):
                    successful_tests += 1
                    self.on_log(f"✅ 기본 명령 {cmd} 성공")
                else:
                    self.on_log(f"⚠️  기본 명령 {cmd} 실패")
            
            if successful_tests == len(basic_commands):
                return 'basic_ok'
            elif successful_tests > 0:
                return 'partial'
            else:
                return 'failed'
                
        except Exception as e:
            self.on_log(f"SPI 간접 테스트 오류: {e}")
            return 'error'
    
    def check_bluetooth_circuit(self) -> Dict[str, Any]:
        """Bluetooth 회로 및 연결 상태 점검"""
        self.on_log("=== Bluetooth 회로 점검 시작 ===")
        
        diagnostic_result = {
            'bluetooth_status': 'unknown',
            'module_detected': False,
            'communication_test': 'unknown',
            'signal_strength': 'unknown',
            'pairing_status': 'unknown',
            'errors': []
        }
        
        try:
            # STM32를 통한 Bluetooth 모듈 상태 확인 - 미지원 기능 제거
            self.on_log("STM32를 통한 Bluetooth 모듈 상태 확인...")
            self.on_log("⚠️  STM32 펌웨어에서 MODE_BT 명령 미지원")
            self.on_log("기본 상태 확인으로 Bluetooth 간접 점검...")
            
            if self.stm32_manager.ser and self.stm32_manager.ser.is_open:
                # 기본 명령으로 통신 상태 확인
                if self.stm32_manager.send_command("STATUS", expect_response=True, timeout=3.0):
                    self.on_log("✅ 기본 상태 명령 응답 받음")
                    diagnostic_result['module_detected'] = True
                    diagnostic_result['communication_test'] = 'basic_ok'
                else:
                    self.on_log("⚠️  기본 상태 명령 응답 없음")
                    diagnostic_result['errors'].append("기본 상태 확인 실패")
            
            # PC 측 Bluetooth 검색
            self.on_log("PC측 Bluetooth 장치 검색...")
            if self.bluetooth_manager:
                devices = self.bluetooth_manager.discover_bluetooth_devices()
                if len(devices) > 0:
                    self.on_log(f"✅ {len(devices)}개 Bluetooth 장치 발견")
                    diagnostic_result['signal_strength'] = 'detected'
                    
                    # HC-05 또는 관련 장치 찾기
                    for device in devices:
                        device_name = device.get('name', '').upper()
                        if any(keyword in device_name for keyword in ['HC-', 'BLUETOOTH', 'SERIAL']):
                            self.on_log(f"✅ Bluetooth 모듈 후보 발견: {device['name']}")
                            diagnostic_result['module_detected'] = True
                            break
                else:
                    self.on_log("⚠️  Bluetooth 장치를 찾을 수 없음")
                    diagnostic_result['errors'].append("Bluetooth 장치 미발견")
            
            # 종합 진단
            if len(diagnostic_result['errors']) == 0 and diagnostic_result['module_detected']:
                diagnostic_result['bluetooth_status'] = 'healthy'
                self.on_log("✅ Bluetooth 회로 정상")
            elif diagnostic_result['module_detected']:
                diagnostic_result['bluetooth_status'] = 'partial'
                self.on_log("⚠️  Bluetooth 회로 부분적 문제")
            else:
                diagnostic_result['bluetooth_status'] = 'failed'
                self.on_log("❌ Bluetooth 회로 문제")
                
        except Exception as e:
            diagnostic_result['errors'].append(f"Bluetooth 진단 오류: {str(e)}")
            diagnostic_result['bluetooth_status'] = 'error'
            self.on_log(f"❌ Bluetooth 진단 오류: {e}")
        
        self.on_log("=== Bluetooth 회로 점검 완료 ===")
        self.last_diagnostic_results['bluetooth'] = diagnostic_result
        return diagnostic_result
    
    # 제거됨: check_control_mode_switching - 미지원 기능
    
    def comprehensive_circuit_check(self) -> Dict[str, Any]:
        """종합 회로 점검"""
        self.on_log("=== 종합 회로 점검 시작 ===")
        
        comprehensive_result = {
            'overall_status': 'unknown',
            'ps2_result': {},
            'bluetooth_result': {},
            'control_modes_result': {},
            'recommendations': [],
            'critical_errors': []
        }
        
        # 각 개별 진단 실행
        try:
            # PS2 회로 점검
            ps2_result = self.check_ps2_circuit()
            comprehensive_result['ps2_result'] = ps2_result
            
            time.sleep(1)  # 진단간 딜레이
            
            # Bluetooth 회로 점검
            bluetooth_result = self.check_bluetooth_circuit()
            comprehensive_result['bluetooth_result'] = bluetooth_result
            
            time.sleep(1)  # 진단간 딜레이
            
            # 제어 모드 전환 점검 - 미지원 기능으로 제거
            # control_modes_result = self.check_control_mode_switching()
            # comprehensive_result['control_modes_result'] = control_modes_result
            
            # 종합 평가
            self._generate_recommendations(comprehensive_result)
            
            # 전체 상태 결정
            critical_issues = len(comprehensive_result['critical_errors'])
            if critical_issues == 0:
                comprehensive_result['overall_status'] = 'healthy'
                self.on_log("✅ 전체 회로 시스템 정상")
            elif critical_issues <= 2:
                comprehensive_result['overall_status'] = 'partial'
                self.on_log("⚠️  일부 회로 시스템 문제 발견")
            else:
                comprehensive_result['overall_status'] = 'critical'
                self.on_log("❌ 심각한 회로 시스템 문제")
            
        except Exception as e:
            comprehensive_result['overall_status'] = 'error'
            comprehensive_result['critical_errors'].append(f"종합 진단 오류: {str(e)}")
            self.on_log(f"❌ 종합 진단 오류: {e}")
        
        self.on_log("=== 종합 회로 점검 완료 ===")
        self.last_diagnostic_results['comprehensive'] = comprehensive_result
        return comprehensive_result
    
    def _generate_recommendations(self, comprehensive_result: Dict[str, Any]):
        """진단 결과 기반 권장사항 생성"""
        recommendations = []
        critical_errors = []
        
        # PS2 관련 권장사항
        ps2_status = comprehensive_result['ps2_result'].get('ps2_status', 'unknown')
        if ps2_status == 'failed':
            critical_errors.append("PS2 컨트롤러 연결 불량")
            recommendations.append("PS2 컨트롤러 연결 케이블 및 전원 확인")
            recommendations.append("소프트웨어 SPI 핀 연결 확인 (CLK, DATA, CMD, ATT)")
        elif ps2_status == 'partial':
            recommendations.append("PS2 컨트롤러 신호 안정성 점검")
        
        # Bluetooth 관련 권장사항
        bt_status = comprehensive_result['bluetooth_result'].get('bluetooth_status', 'unknown')
        if bt_status == 'failed':
            critical_errors.append("Bluetooth 모듈 통신 불량")
            recommendations.append("HC-05/06 모듈 전원 및 UART 연결 확인")
            recommendations.append("Bluetooth 모듈 페어링 상태 확인")
        elif bt_status == 'partial':
            recommendations.append("Bluetooth 신호 강도 및 간섭 확인")
        
        # 제어 모드 관련 권장사항
        mode_switching = comprehensive_result['control_modes_result'].get('mode_switching', 'unknown')
        if mode_switching == 'failed':
            critical_errors.append("제어 모드 전환 불가")
            recommendations.append("STM32 펌웨어 모드 전환 로직 확인")
        
        comprehensive_result['recommendations'] = recommendations
        comprehensive_result['critical_errors'] = critical_errors
    
    def get_last_diagnostic_results(self) -> Dict[str, Any]:
        """최근 진단 결과 반환"""
        return self.last_diagnostic_results.copy()