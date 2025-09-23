# -*- coding: utf-8 -*-
"""
Motor Control System - 개선된 모터 제어 및 상태 모니터링
로그 분석 기반 모터 제어 시스템
"""

import time
import threading
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum

class MotorStatus(Enum):
    """모터 상태 열거형"""
    UNKNOWN = "unknown"
    STOPPED = "stopped"
    RUNNING = "running"
    ERROR = "error"
    CALIBRATING = "calibrating"

class MotorDirection(Enum):
    """모터 방향 열거형"""
    FORWARD = "forward"
    BACKWARD = "backward"
    LEFT = "left"
    RIGHT = "right"
    STOP = "stop"

@dataclass
class MotorState:
    """모터 상태 데이터 클래스"""
    motor_id: str
    status: MotorStatus
    pwm_value: int
    direction: MotorDirection
    last_update: float
    error_count: int
    response_time: float

class MotorControlSystem:
    """개선된 모터 제어 시스템"""
    
    def __init__(self, stm32_manager, on_log_callback: Callable[[str, str], None]):
        self.stm32_manager = stm32_manager
        self.on_log = on_log_callback
        
        # 모터 상태 추적
        self.motors = {
            'FL': MotorState('FL', MotorStatus.UNKNOWN, 0, MotorDirection.STOP, 0, 0, 0),
            'FR': MotorState('FR', MotorStatus.UNKNOWN, 0, MotorDirection.STOP, 0, 0, 0),
            'RL': MotorState('RL', MotorStatus.UNKNOWN, 0, MotorDirection.STOP, 0, 0, 0),
            'RR': MotorState('RR', MotorStatus.UNKNOWN, 0, MotorDirection.STOP, 0, 0, 0)
        }
        
        # 제어 설정
        self.control_config = {
            'max_pwm': 255,
            'min_pwm': 0,
            'default_speed': 150,
            'response_timeout': 3.0,
            'command_interval': 0.2  # 명령 간 최소 간격
        }
        
        # 통계
        self.stats = {
            'total_commands': 0,
            'successful_commands': 0,
            'failed_commands': 0,
            'last_command_time': 0
        }
        
        # 모니터링
        self.monitoring_active = False
        self._monitoring_thread: Optional[threading.Thread] = None
    
    def start_monitoring(self):
        """모터 모니터링 시작"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self._monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self._monitoring_thread.start()
        
        self.on_log("🔍 Motor monitoring started", "info")
    
    def stop_monitoring(self):
        """모터 모니터링 중지"""
        self.monitoring_active = False
        if self._monitoring_thread and self._monitoring_thread.is_alive():
            self._monitoring_thread.join(timeout=2.0)
        
        self.on_log("⏹️ Motor monitoring stopped", "info")
    
    def _monitoring_loop(self):
        """모터 모니터링 루프"""
        while self.monitoring_active:
            try:
                # 각 모터 상태 확인
                for motor_id in self.motors.keys():
                    self._check_motor_status(motor_id)
                
                # 통계 업데이트
                self._update_statistics()
                
                # 2초 간격으로 모니터링
                time.sleep(2)
                
            except Exception as e:
                self.on_log(f"Motor monitoring error: {e}", "error")
                time.sleep(1)
    
    def _check_motor_status(self, motor_id: str):
        """개별 모터 상태 확인"""
        try:
            start_time = time.time()
            
            # 모터 테스트 명령 전송
            command = f"{motor_id}_TEST"
            success = self.stm32_manager.send_command(command)
            
            response_time = time.time() - start_time
            
            # 상태 업데이트
            motor = self.motors[motor_id]
            motor.last_update = time.time()
            motor.response_time = response_time
            
            if success:
                motor.status = MotorStatus.RUNNING
                motor.error_count = 0
            else:
                motor.status = MotorStatus.ERROR
                motor.error_count += 1
            
        except Exception as e:
            motor = self.motors[motor_id]
            motor.status = MotorStatus.ERROR
            motor.error_count += 1
            self.on_log(f"Motor {motor_id} check error: {e}", "error")
    
    def _update_statistics(self):
        """통계 업데이트"""
        total_errors = sum(motor.error_count for motor in self.motors.values())
        total_motors = len(self.motors)
        
        if total_errors == 0:
            overall_status = "healthy"
        elif total_errors < total_motors * 0.5:
            overall_status = "warning"
        else:
            overall_status = "critical"
        
        self.stats['overall_status'] = overall_status
        self.stats['total_errors'] = total_errors
    
    def move_forward(self, speed: int = None) -> bool:
        """전진"""
        if speed is None:
            speed = self.control_config['default_speed']
        
        return self._send_movement_command("F", speed, MotorDirection.FORWARD)
    
    def move_backward(self, speed: int = None) -> bool:
        """후진"""
        if speed is None:
            speed = self.control_config['default_speed']
        
        return self._send_movement_command("B", speed, MotorDirection.BACKWARD)
    
    def turn_left(self, speed: int = None) -> bool:
        """좌회전"""
        if speed is None:
            speed = self.control_config['default_speed']
        
        return self._send_movement_command("L", speed, MotorDirection.LEFT)
    
    def turn_right(self, speed: int = None) -> bool:
        """우회전"""
        if speed is None:
            speed = self.control_config['default_speed']
        
        return self._send_movement_command("R", speed, MotorDirection.RIGHT)
    
    def stop(self) -> bool:
        """정지"""
        return self._send_movement_command("S", 0, MotorDirection.STOP)
    
    def _send_movement_command(self, command: str, speed: int, direction: MotorDirection) -> bool:
        """이동 명령 전송"""
        try:
            # 명령 간격 제어
            current_time = time.time()
            if self.stats['last_command_time'] > 0:
                elapsed = current_time - self.stats['last_command_time']
                min_interval = self.control_config['command_interval']
                if elapsed < min_interval:
                    time.sleep(min_interval - elapsed)
            
            # 명령 전송
            success = self.stm32_manager.send_command(command)
            
            # 통계 업데이트
            self.stats['total_commands'] += 1
            self.stats['last_command_time'] = time.time()
            
            if success:
                self.stats['successful_commands'] += 1
                
                # 모든 모터 상태 업데이트
                for motor in self.motors.values():
                    motor.direction = direction
                    motor.pwm_value = speed if direction != MotorDirection.STOP else 0
                    motor.status = MotorStatus.RUNNING if speed > 0 else MotorStatus.STOPPED
                    motor.last_update = time.time()
                
                self.on_log(f"✅ {command} command sent (speed: {speed})", "success")
            else:
                self.stats['failed_commands'] += 1
                self.on_log(f"❌ {command} command failed", "error")
            
            return success
            
        except Exception as e:
            self.stats['failed_commands'] += 1
            self.on_log(f"❌ Movement command error: {e}", "error")
            return False
    
    def set_individual_motor_pwm(self, motor_id: str, pwm_value: int) -> bool:
        """개별 모터 PWM 설정"""
        try:
            if motor_id not in self.motors:
                self.on_log(f"❌ Unknown motor ID: {motor_id}", "error")
                return False
            
            # PWM 값 검증
            if not (self.control_config['min_pwm'] <= pwm_value <= self.control_config['max_pwm']):
                self.on_log(f"❌ Invalid PWM value: {pwm_value}", "error")
                return False
            
            # 명령 전송
            command = f"MOTOR_{motor_id}_{pwm_value}"
            success = self.stm32_manager.send_command(command)
            
            if success:
                motor = self.motors[motor_id]
                motor.pwm_value = pwm_value
                motor.status = MotorStatus.RUNNING if pwm_value > 0 else MotorStatus.STOPPED
                motor.last_update = time.time()
                
                self.on_log(f"✅ Motor {motor_id} PWM set to {pwm_value}", "success")
            else:
                self.on_log(f"❌ Failed to set motor {motor_id} PWM to {pwm_value}", "error")
            
            return success
            
        except Exception as e:
            self.on_log(f"❌ Individual motor PWM error: {e}", "error")
            return False
    
    def test_all_motors(self) -> Dict[str, bool]:
        """모든 모터 테스트"""
        results = {}
        
        self.on_log("🔧 Testing all motors...", "info")
        
        for motor_id in self.motors.keys():
            try:
                start_time = time.time()
                success = self.stm32_manager.send_command(f"{motor_id}_TEST")
                response_time = time.time() - start_time
                
                results[motor_id] = success
                
                motor = self.motors[motor_id]
                motor.last_update = time.time()
                motor.response_time = response_time
                
                if success:
                    motor.status = MotorStatus.RUNNING
                    motor.error_count = 0
                    self.on_log(f"✅ Motor {motor_id} test passed ({response_time:.3f}s)", "success")
                else:
                    motor.status = MotorStatus.ERROR
                    motor.error_count += 1
                    self.on_log(f"❌ Motor {motor_id} test failed", "error")
                
                # 테스트 간 간격
                time.sleep(0.5)
                
            except Exception as e:
                results[motor_id] = False
                self.on_log(f"❌ Motor {motor_id} test error: {e}", "error")
        
        return results
    
    def get_motor_status(self, motor_id: str = None) -> Dict[str, Any]:
        """모터 상태 조회"""
        try:
            if motor_id:
                if motor_id not in self.motors:
                    return {'error': f'Unknown motor ID: {motor_id}'}
                
                motor = self.motors[motor_id]
                return {
                    'motor_id': motor.motor_id,
                    'status': motor.status.value,
                    'pwm_value': motor.pwm_value,
                    'direction': motor.direction.value,
                    'last_update': motor.last_update,
                    'error_count': motor.error_count,
                    'response_time': motor.response_time
                }
            else:
                # 모든 모터 상태
                all_status = {}
                for mid, motor in self.motors.items():
                    all_status[mid] = {
                        'status': motor.status.value,
                        'pwm_value': motor.pwm_value,
                        'direction': motor.direction.value,
                        'last_update': motor.last_update,
                        'error_count': motor.error_count,
                        'response_time': motor.response_time
                    }
                
                return {
                    'motors': all_status,
                    'overall_status': self.stats.get('overall_status', 'unknown'),
                    'total_errors': self.stats.get('total_errors', 0),
                    'statistics': self.stats
                }
                
        except Exception as e:
            return {'error': str(e)}
    
    def calibrate_motors(self) -> bool:
        """모터 캘리브레이션"""
        try:
            self.on_log("🔧 Starting motor calibration...", "info")
            
            # 모든 모터 정지
            self.stop()
            time.sleep(1)
            
            # 각 모터 개별 테스트
            test_results = self.test_all_motors()
            
            # 캘리브레이션 결과 평가
            success_count = sum(1 for success in test_results.values() if success)
            total_motors = len(test_results)
            
            if success_count == total_motors:
                self.on_log("✅ Motor calibration completed successfully", "success")
                return True
            elif success_count > 0:
                self.on_log(f"⚠️ Motor calibration partially successful ({success_count}/{total_motors})", "warning")
                return False
            else:
                self.on_log("❌ Motor calibration failed", "error")
                return False
                
        except Exception as e:
            self.on_log(f"❌ Motor calibration error: {e}", "error")
            return False
    
    def emergency_stop(self) -> bool:
        """긴급 정지"""
        try:
            self.on_log("🚨 EMERGENCY STOP activated", "error")
            
            # 즉시 정지 명령 전송
            success = self.stm32_manager.send_command("EMERGENCY_STOP")
            
            # 모든 모터 상태를 정지로 설정
            for motor in self.motors.values():
                motor.status = MotorStatus.STOPPED
                motor.pwm_value = 0
                motor.direction = MotorDirection.STOP
                motor.last_update = time.time()
            
            if success:
                self.on_log("✅ Emergency stop successful", "success")
            else:
                self.on_log("❌ Emergency stop failed", "error")
            
            return success
            
        except Exception as e:
            self.on_log(f"❌ Emergency stop error: {e}", "error")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """통계 정보 반환"""
        try:
            total_commands = self.stats['total_commands']
            successful_commands = self.stats['successful_commands']
            failed_commands = self.stats['failed_commands']
            
            success_rate = (successful_commands / total_commands * 100) if total_commands > 0 else 0
            
            return {
                'total_commands': total_commands,
                'successful_commands': successful_commands,
                'failed_commands': failed_commands,
                'success_rate': success_rate,
                'overall_status': self.stats.get('overall_status', 'unknown'),
                'total_errors': self.stats.get('total_errors', 0),
                'monitoring_active': self.monitoring_active,
                'last_command_time': self.stats['last_command_time']
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def reset_statistics(self):
        """통계 초기화"""
        self.stats = {
            'total_commands': 0,
            'successful_commands': 0,
            'failed_commands': 0,
            'last_command_time': 0,
            'overall_status': 'unknown',
            'total_errors': 0
        }
        
        # 모터 상태 초기화
        for motor in self.motors.values():
            motor.error_count = 0
            motor.last_update = 0
        
        self.on_log("🔄 Motor statistics reset", "info")
