# -*- coding: utf-8 -*-
"""
Enhanced Log Parser for STM32 Firmware v1.1-Enhanced
Parses and categorizes enhanced logging tags from STM32 firmware
"""

import re
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

@dataclass
class LogEntry:
    """로그 엔트리 데이터 클래스"""
    timestamp: str
    tag: str
    message: str
    level: str
    raw_data: Optional[Dict] = None

class EnhancedLogParser:
    """STM32 v1.1-Enhanced 펌웨어 로그 파서"""
    
    def __init__(self, on_parsed_callback: Optional[callable] = None):
        self.on_parsed = on_parsed_callback
        self.statistics = {
            'total_entries': 0,
            'boot_messages': 0,
            'status_messages': 0,
            'diagnostic_messages': 0,
            'connection_messages': 0,
            'error_messages': 0
        }
        
        # 로그 태그 패턴 정의 (STM32 firmware의 태그들)
        self.log_patterns = {
            'BOOT': r'\[BOOT\]\s*(.+)',
            'STATUS': r'\[STATUS\]\s*(.+)', 
            'DIAG': r'\[DIAG\]\s*(.+)',
            'CONN': r'\[CONN\]\s*(.+)',
            'STATS': r'\[STATS\]\s*(.+)',
            'ERROR': r'\[ERROR\]\s*(.+)',
            'RX': r'\[RX\]\s*(.+)',
            'HEARTBEAT': r'\[HEARTBEAT\]\s*(.+)'
        }
        
        # 상태 메시지 파싱 패턴
        self.status_patterns = {
            'motors': r'MOTORS=(\w+)',
            'stby': r'STBY=(\d+)',
            'pwms': r'PWMS=(\d+),(\d+),(\d+),(\d+)',
            'mode': r'MODE=(\d+)',
            'uptime': r'UPTIME=(\d+)s',
            'commands': r'CMDS=(\d+)',
            'errors': r'ERRS=(\d+)',
            'rx_bytes': r'RX=(\d+)B',
            'tx_bytes': r'TX=(\d+)B'
        }
        
        # 진단 정보 파싱 패턴
        self.diag_patterns = {
            'mcu': r'MCU:\s*(.+)',
            'clock': r'Clock:\s*(.+)',
            'firmware': r'Firmware:\s*(.+)',
            'memory': r'Memory:\s*(.+)',
            'peripherals': r'Peripherals:\s*(.+)'
        }
    
    def parse_log_line(self, line: str) -> Optional[LogEntry]:
        """개별 로그 라인 파싱"""
        if not line.strip():
            return None
        
        # 시간스탬프 추출 (PC에서 추가한 것)
        timestamp_match = re.match(r'\[(\d{2}:\d{2}:\d{2})\]', line)
        timestamp = timestamp_match.group(1) if timestamp_match else datetime.now().strftime("%H:%M:%S")
        
        # 로그 태그 확인 및 파싱
        for tag, pattern in self.log_patterns.items():
            match = re.search(pattern, line)
            if match:
                message = match.group(1).strip()
                level = self._determine_log_level(tag, message)
                raw_data = self._extract_structured_data(tag, message)
                
                entry = LogEntry(
                    timestamp=timestamp,
                    tag=tag,
                    message=message,
                    level=level,
                    raw_data=raw_data
                )
                
                self._update_statistics(tag)
                
                if self.on_parsed:
                    self.on_parsed(entry)
                
                return entry
        
        # 태그가 없는 일반 메시지 처리
        if any(keyword in line.upper() for keyword in ['OK STM32', 'PONG', 'Ready', 'Moving']):
            entry = LogEntry(
                timestamp=timestamp,
                tag='RESPONSE',
                message=line.strip(),
                level='info'
            )
            self._update_statistics('RESPONSE')
            return entry
        
        return None
    
    def _determine_log_level(self, tag: str, message: str) -> str:
        """로그 레벨 결정"""
        if tag == 'ERROR':
            return 'error'
        elif tag in ['BOOT', 'DIAG']:
            return 'info'
        elif tag in ['STATUS', 'STATS', 'HEARTBEAT']:
            return 'success'
        elif tag == 'CONN':
            if 'ERROR' in message.upper() or 'POOR' in message.upper():
                return 'warning'
            return 'info'
        elif 'ERROR' in message.upper() or 'FAIL' in message.upper():
            return 'error'
        elif 'OK' in message.upper() or 'SUCCESS' in message.upper():
            return 'success'
        else:
            return 'info'
    
    def _extract_structured_data(self, tag: str, message: str) -> Optional[Dict]:
        """구조화된 데이터 추출"""
        data = {}
        
        if tag == 'STATUS':
            # 상태 메시지 파싱
            for key, pattern in self.status_patterns.items():
                match = re.search(pattern, message)
                if match:
                    if key == 'pwms':
                        data[key] = [int(match.group(i)) for i in range(1, 5)]
                    else:
                        try:
                            data[key] = int(match.group(1))
                        except ValueError:
                            data[key] = match.group(1)
        
        elif tag == 'DIAG':
            # 진단 정보 파싱
            for key, pattern in self.diag_patterns.items():
                match = re.search(pattern, message)
                if match:
                    data[key] = match.group(1)
        
        elif tag == 'CONN':
            # 연결 품질 정보 파싱
            uptime_match = re.search(r'Uptime:\s*(\d+):(\d+):(\d+)', message)
            if uptime_match:
                data['uptime'] = {
                    'hours': int(uptime_match.group(1)),
                    'minutes': int(uptime_match.group(2)),
                    'seconds': int(uptime_match.group(3))
                }
            
            commands_match = re.search(r'Commands:\s*(\d+)', message)
            if commands_match:
                data['commands'] = int(commands_match.group(1))
            
            errors_match = re.search(r'Errors:\s*(\d+)', message)
            if errors_match:
                data['errors'] = int(errors_match.group(1))
                
            quality_match = re.search(r'Quality:\s*(\w+)', message)
            if quality_match:
                data['quality'] = quality_match.group(1)
        
        elif tag == 'STATS':
            # 통계 정보 파싱
            total_match = re.search(r'Total Commands:\s*(\d+)', message)
            if total_match:
                data['total_commands'] = int(total_match.group(1))
            
            success_match = re.search(r'Success Rate:\s*([\d.]+)%', message)
            if success_match:
                data['success_rate'] = float(success_match.group(1))
        
        return data if data else None
    
    def _update_statistics(self, tag: str):
        """통계 업데이트"""
        self.statistics['total_entries'] += 1
        
        if tag == 'BOOT':
            self.statistics['boot_messages'] += 1
        elif tag == 'STATUS':
            self.statistics['status_messages'] += 1
        elif tag == 'DIAG':
            self.statistics['diagnostic_messages'] += 1
        elif tag == 'CONN':
            self.statistics['connection_messages'] += 1
        elif tag == 'ERROR':
            self.statistics['error_messages'] += 1
    
    def get_statistics(self) -> Dict[str, int]:
        """파싱 통계 반환"""
        return self.statistics.copy()
    
    def parse_status_summary(self, log_entries: list) -> Dict[str, Any]:
        """상태 로그들로부터 요약 정보 생성"""
        summary = {
            'latest_status': None,
            'motor_info': None,
            'connection_quality': None,
            'system_health': 'unknown'
        }
        
        # 가장 최신 상태 정보 찾기
        for entry in reversed(log_entries):
            if entry.tag == 'STATUS' and entry.raw_data:
                summary['latest_status'] = entry.raw_data
                
                # 모터 정보 추출
                if 'pwms' in entry.raw_data:
                    summary['motor_info'] = {
                        'fl_speed': entry.raw_data['pwms'][0],
                        'fr_speed': entry.raw_data['pwms'][1], 
                        'rl_speed': entry.raw_data['pwms'][2],
                        'rr_speed': entry.raw_data['pwms'][3],
                        'active_motors': sum(1 for speed in entry.raw_data['pwms'] if speed > 0)
                    }
                break
        
        # 연결 품질 정보 찾기
        for entry in reversed(log_entries):
            if entry.tag == 'CONN' and entry.raw_data:
                summary['connection_quality'] = entry.raw_data.get('quality', 'unknown')
                break
        
        # 시스템 건강도 평가
        error_count = sum(1 for entry in log_entries[-10:] if entry.level == 'error')
        if error_count == 0:
            summary['system_health'] = 'healthy'
        elif error_count <= 2:
            summary['system_health'] = 'fair'
        else:
            summary['system_health'] = 'poor'
        
        return summary