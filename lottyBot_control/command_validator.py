# -*- coding: utf-8 -*-
"""
Command Validator for STM32 Communication
Validates and maps PC application commands to STM32 firmware commands
"""

from typing import Dict, List, Optional, Tuple

class STM32CommandValidator:
    """Validates and maps commands for STM32 firmware compatibility"""
    
    def __init__(self):
        # STM32 펌웨어에서 실제 지원하는 명령들 (main.c v1.1-Enhanced 기반)
        # 수정: 단문자 명령 대신 전체 문자열 명령 사용
        self.supported_commands = {
            'PING': {'description': 'PING', 'expected_response': 'PONG'},
            'STATUS': {'description': 'STATUS', 'expected_response': 'MOTORS'},
            'MOTOR_TEST': {'description': 'MOTOR_TEST', 'expected_response': 'Motor Test'},
            'FORWARD': {'description': 'FORWARD', 'expected_response': 'Moving Forward'},
            'BACKWARD': {'description': 'BACKWARD', 'expected_response': 'Moving Backward'},
            'LEFT': {'description': 'LEFT TURN', 'expected_response': 'Turning Left'},
            'RIGHT': {'description': 'RIGHT TURN', 'expected_response': 'Turning Right'},
            'STOP': {'description': 'STOP', 'expected_response': 'Stopping'},
            'HELP': {'description': 'HELP', 'expected_response': 'Available Commands'},
            # 미지원 명령들 (현재 펌웨어에서 지원하지 않음)
            # 'HELLO': {'description': 'HELLO', 'expected_response': 'Hello from W4Robot'},
            # 'VERSION': {'description': 'VERSION', 'expected_response': 'W4Robot v1.1-Enhanced'},
            # 'DIAG': {'description': 'SYSTEM DIAGNOSTICS', 'expected_response': '[DIAG]'},
            # 'CONN': {'description': 'CONNECTION QUALITY', 'expected_response': '[CONN]'},
            # 'STATS': {'description': 'COMMAND STATISTICS', 'expected_response': '[STATS]'}
        }
        
        # 단문자 명령을 전체 문자열로 매핑 - 수정: 펌웨어 호환성 개선
        self.single_char_mapping = {
            'P': 'PING',
            'S': 'STATUS',
            'M': 'MOTOR_TEST',
            'F': 'FORWARD',
            'B': 'BACKWARD',
            'L': 'LEFT',
            'R': 'RIGHT',
            'X': 'STOP',
            'H': 'HELP'
        }
        
        # 미지원 명령들 (현재 펌웨어에서 지원하지 않음)
        self.unsupported_commands = {
            # 모드 전환 명령들
            'MODE_PC', 'MODE_BT', 'MODE_PS2',
            # Bluetooth 관련
            'BT_STATUS', 'BT_VERSION', 'BT_NAME',
            # PS2 관련
            'PS2_TEST', 'PS2_BUTTONS', 'PS2_ANALOG',
            # 시스템 명령들 (현재 미지원)
            'VERSION', 'HELLO', 'DIAG', 'CONN', 'STATS',
            # 개별 모터 테스트 (현재 미지원)
            'FL_MOTOR_TEST', 'FR_MOTOR_TEST', 'RL_MOTOR_TEST', 'RR_MOTOR_TEST'
        }
        
        # 명령 매핑 (PC 앱 명령 -> STM32 펌웨어 명령)
        self.command_mapping = {
            # 방향 제어 명령들
            'SL': 'LEFT',  # Slide Left -> Left Turn
            'SR': 'RIGHT',  # Slide Right -> Right Turn
        }
    
    def validate_command(self, command: str) -> Tuple[bool, str, Optional[str]]:
        """
        명령어 유효성 검사 및 매핑
        
        Returns:
            (is_valid, mapped_command, expected_response)
        """
        command = command.strip().upper()
        
        # 1. 단일 문자 명령을 전체 문자열로 매핑
        if len(command) == 1 and command in self.single_char_mapping:
            mapped_cmd = self.single_char_mapping[command]
            if mapped_cmd in self.supported_commands:
                cmd_info = self.supported_commands[mapped_cmd]
                return True, mapped_cmd, cmd_info['expected_response']
        
        # 2. 직접 지원되는 문자열 명령 체크
        if command in self.supported_commands:
            cmd_info = self.supported_commands[command]
            return True, command, cmd_info['expected_response']
        
        # 3. 매핑 가능한 명령 체크
        if command in self.command_mapping:
            mapped_cmd = self.command_mapping[command]
            if mapped_cmd in self.supported_commands:
                cmd_info = self.supported_commands[mapped_cmd]
                return True, mapped_cmd, cmd_info['expected_response']
        
        # 4. 미지원 명령 체크
        if command in self.unsupported_commands:
            return False, command, f"명령 '{command}'는 현재 STM32 펌웨어에서 지원되지 않음"
        
        # 5. 알 수 없는 명령
        return False, command, f"알 수 없는 명령: '{command}'"
    
    def get_alternative_command(self, unsupported_command: str) -> Optional[str]:
        """미지원 명령에 대한 대안 명령 제안"""
        command = unsupported_command.strip().upper()
        
        alternatives = {
            'MODE_PC': '? (기본 통신 확인)',
            'MODE_BT': 'P (연결 테스트)', 
            'MODE_PS2': 'S (상태 확인)',
            'FL_MOTOR_TEST': 'M (전체 모터 테스트)',
            'FR_MOTOR_TEST': 'M (전체 모터 테스트)',
            'RL_MOTOR_TEST': 'M (전체 모터 테스트)',
            'RR_MOTOR_TEST': 'M (전체 모터 테스트)',
            'SPI_TEST': '? (기본 통신 테스트)',
            'PS2_TEST': 'S (상태 확인)',
            'BT_STATUS': 'S (전체 상태 확인)'
        }
        
        return alternatives.get(command)
    
    def get_supported_commands(self) -> Dict[str, List[str]]:
        """지원되는 모든 명령들 반환"""
        return {
            'single_char': list(self.single_char_mapping.keys()),
            'string_commands': list(self.supported_commands.keys()),
            'unsupported': list(self.unsupported_commands)
        }
    
    def suggest_command_fix(self, failed_command: str) -> str:
        """실패한 명령에 대한 수정 제안"""
        command = failed_command.strip().upper()
        
        # 유사한 명령 찾기
        suggestions = []
        
        if 'MOTOR' in command:
            suggestions.append('M (모터 테스트)')
        elif 'STATUS' in command or 'STATE' in command:
            suggestions.append('S (상태 확인)')
        elif 'VERSION' in command or 'VER' in command:
            suggestions.append('V (버전 정보)')
        elif 'HELLO' in command or 'HI' in command:
            suggestions.append('I (인사)')
        elif 'HELP' in command:
            suggestions.append('H (도움말)')
        elif 'PING' in command:
            suggestions.append('P (핑 테스트)')
        elif 'TEST' in command:
            suggestions.append('? (기본 테스트)')
        elif 'FORWARD' in command or 'F' == command:
            suggestions.append('F (전진)')
        elif 'BACKWARD' in command or 'BACK' in command:
            suggestions.append('B (후진)')
        elif 'LEFT' in command:
            suggestions.append('L (좌회전)')
        elif 'RIGHT' in command:
            suggestions.append('R (우회전)')
        elif 'STOP' in command:
            suggestions.append('X (정지)')
        
        if suggestions:
            return f"대신 다음 명령을 시도해보세요: {', '.join(suggestions)}"
        else:
            return "지원되는 기본 명령: ?, P, S, M, F, B, L, R, X, H, I, V"