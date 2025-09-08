# -*- coding: utf-8 -*-
"""
Lotty 4W Controller Main Application
Main application logic integrating UI and STM32 communication
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import time
import threading
import csv
from typing import Dict, Any

from ui_layout import UILayout
from stm32_manager import STM32Manager
from bluetooth_manager import BluetoothManager
from circuit_diagnostics import CircuitDiagnostics
from command_validator import STM32CommandValidator
from advanced_diagnostics import AdvancedSTM32Diagnostics
from enhanced_log_parser import EnhancedLogParser, LogEntry

class LottyControllerApp(tk.Tk):
    """Main application class for Lotty 4W Controller"""
    
    def __init__(self):
        super().__init__()
        self.title("Lotty 4W Controller - Enhanced")
        self.geometry("1400x900")
        self.configure(bg="#0c1217")
        
        # Application state
        self.connected = False
        self.debug_mode = False
        self.port_var = tk.StringVar()
        self.baud_var = tk.StringVar(value="9600")
        self.speed_var = tk.IntVar(value=150)
        
        # Initialize components
        self.ui = UILayout(self)
        self.stm32_manager = STM32Manager(self.on_rx_line)
        self.bluetooth_manager = BluetoothManager(self.on_rx_line)
        self.command_validator = STM32CommandValidator()
        self.enhanced_log_parser = EnhancedLogParser(self.on_parsed_log_entry)
        self.circuit_diagnostics = CircuitDiagnostics(
            self.stm32_manager, self.bluetooth_manager, self.on_rx_line
        )
        
        # Enhanced logging state
        self.parsed_log_entries = []
        self.firmware_statistics = {
            'uptime': 0,
            'total_commands': 0,
            'error_count': 0,
            'success_rate': 100.0,
            'connection_quality': 'unknown'
        }
        
        # Setup UI
        self._setup_ui()
        self._bind_events()
        
        # Initialize
        self._refresh_ports()
        self.log("Ready. Select port and press Connect.", "info")
    
    def _setup_ui(self):
        """Setup UI components and initial state"""
        # Set initial values
        self.ui.baud_combo.set("9600")
        self.ui.speed_scale.set(150)
        
        # Update speed display
        self.ui.speed_value.configure(text="150")
        
        # Disconnect button initially disabled
        self.ui.btn_disconnect.configure(state="disabled")
        
        # Bluetooth buttons initially disabled
        self.ui.btn_bluetooth_connect.configure(state="disabled")
        self.ui.btn_bluetooth_disconnect.configure(state="disabled")
    
    def _bind_events(self):
        """Bind all UI events to handlers"""
        # Connection events
        self.ui.refresh_btn.configure(command=self._refresh_ports)
        self.ui.btn_connect.configure(command=self._connect)
        self.ui.btn_disconnect.configure(command=self._disconnect)
        
        # Bluetooth events
        self.ui.btn_bluetooth_scan.configure(command=self._bluetooth_scan)
        self.ui.btn_bluetooth_connect.configure(command=self._bluetooth_connect)
        self.ui.btn_bluetooth_disconnect.configure(command=self._bluetooth_disconnect)
        
        # Speed control events
        self.ui.speed_scale.configure(command=self._on_speed_change)
        self.ui.btn_send_speed.configure(command=self._send_speed)
        self.ui.btn_speed_inc.configure(command=self._increase_speed)
        self.ui.btn_speed_dec.configure(command=self._decrease_speed)
        
        # Enhanced 기능 버튼 이벤트
        if hasattr(self.ui, 'btn_show_statistics'):
            self.ui.btn_show_statistics.configure(command=self.show_firmware_statistics_dialog)
        if hasattr(self.ui, 'btn_save_enhanced_log'):
            self.ui.btn_save_enhanced_log.configure(command=self._save_enhanced_log)
        
        # Control button events
        self._bind_control_buttons()
        self._bind_hardware_check_buttons()
        self._bind_motor_test_buttons()
        self._bind_log_control_buttons()
    
    def _bind_control_buttons(self):
        """Bind 4W Kit control buttons"""
        control_buttons = {
            'btn_f': lambda: self._send_command("FORWARD"),
            'btn_sl': lambda: self._send_command("LEFT"),
            'btn_s': lambda: self._send_command("STOP"),
            'btn_sr': lambda: self._send_command("RIGHT"),
            'btn_l': lambda: self._send_command("LEFT"),
            'btn_b': lambda: self._send_command("BACKWARD"),
            'btn_r': lambda: self._send_command("RIGHT"),
            'btn_m': lambda: self._send_command("MOTOR_TEST"),
            'btn_h': lambda: self._send_command("HELP"),
            'btn_status': lambda: self._send_command("STATUS"),
            'btn_p': lambda: self._send_command("PING")
        }
        
        for btn_name, command in control_buttons.items():
            if hasattr(self.ui, btn_name):
                btn = getattr(self.ui, btn_name)
                btn.configure(command=command)
    
    def _bind_hardware_check_buttons(self):
        """Bind hardware check buttons"""
        hw_check_buttons = {
            'btn_check_stm32': self._check_stm32,
            'btn_check_ch340': self._check_ch340,
            'btn_check_motors': self._check_motors,
            'btn_check_all_hardware': self._check_all_hardware,
            'btn_check_connection_status': self._check_connection_status,
            'btn_reset_stm32_connection': self._reset_stm32_connection,
            'btn_test_uart_signals': self._test_uart_signals,
            'btn_measure_connection_quality': self._measure_connection_quality,
            'btn_diagnose_firmware': self._diagnose_firmware,
            'btn_check_ps2_circuit': self._check_ps2_circuit,
            'btn_check_bluetooth_status': self._check_bluetooth_status
        }
        
        for btn_name, command in hw_check_buttons.items():
            if hasattr(self.ui, btn_name):
                btn = getattr(self.ui, btn_name)
                btn.configure(command=command)
    
    def _bind_motor_test_buttons(self):
        """Bind motor test buttons"""
        motor_test_buttons = {
            'btn_motor_fl': lambda: self._test_individual_motor("FL"),
            'btn_motor_fr': lambda: self._test_individual_motor("FR"),
            'btn_motor_rl': lambda: self._test_individual_motor("RL"),
            'btn_motor_rr': lambda: self._test_individual_motor("RR")
        }
        
        for btn_name, command in motor_test_buttons.items():
            if hasattr(self.ui, btn_name):
                btn = getattr(self.ui, btn_name)
                btn.configure(command=command)
    
    def _bind_log_control_buttons(self):
        """Bind log control buttons"""
        log_control_buttons = {
            'btn_test_raw_commands': self._test_raw_commands,
            'btn_clear_log': self._clear_log,
            'btn_toggle_debug': self._toggle_debug_mode,
            'btn_save_log': self._save_log,
            'btn_export_log': self._export_log,
            'btn_clear_all_logs': self._clear_all_logs
        }
        
        for btn_name, command in log_control_buttons.items():
            if hasattr(self.ui, btn_name):
                btn = getattr(self.ui, btn_name)
                btn.configure(command=command)
    
    def _refresh_ports(self):
        """Refresh available ports using STM32 manager"""
        ports = self.stm32_manager.find_ch340_ports()
        
        if ports:
            # Format port list for combo box
            port_items = [f"{p['device']} — {p['description']} ({p['type']})" for p in ports]
            self.ui.port_combo['values'] = port_items
            
            # Select first port
            self.ui.port_combo.current(0)
            self.port_var.set(port_items[0])
            
            self.log(f"Found {len(ports)} port(s)", "info")
            
            # Log port details
            for port in ports[:3]:  # Show first 3 ports
                self.log(f"  {port['device']}: {port['description']} (Score: {port['score']})", "info")
        else:
            self.ui.port_combo['values'] = []
            self.port_var.set("")
            self.log("No ports found", "warning")
    
    def _parse_selected_port(self):
        """Parse selected port from combo box"""
        val = self.port_var.get()
        if not val:
            return None
        return val.split(" — ")[0].strip()
    
    def _connect(self):
        """Connect to selected port"""
        port = self._parse_selected_port()
        if not port:
            messagebox.showwarning("Connection Error", "포트를 선택하세요.")
            return
        
        try:
            baud = int(self.baud_var.get())
        except Exception:
            baud = 9600
        
        self.log(f"Connecting to {port} @ {baud} baud...", "info")
        
        # Update UI state
        self.ui.btn_connect.configure(state="disabled")
        self.ui.status_label.configure(text="Status: Connecting...", foreground="#ffd43b")
        
        # Attempt connection
        if self.stm32_manager.connect(port, baud):
            self.connected = True
            self.ui.status_label.configure(text=f"Status: Connected to {port} @ {baud}", foreground="#51cf66")
            self.ui.btn_connect.configure(state="disabled")
            self.ui.btn_disconnect.configure(state="normal")
            
            # Update hardware status
            self.ui.update_status('ch340', '✅')
            self.log(f"Connected to {port} @ {baud}", "success")
            
            # Auto-check STM32 status
            self.after(1000, self._check_stm32)
        else:
            self.connected = False
            self.ui.status_label.configure(text="Status: Connection Failed", foreground="#ff6b6b")
            self.ui.btn_connect.configure(state="normal")
            self.log(f"Connection failed to {port}", "error")
    
    def _disconnect(self):
        """Disconnect from current connection"""
        self.stm32_manager.close()
        self.connected = False
        
        # Update UI state
        self.ui.status_label.configure(text="Status: Disconnected", foreground="#ff6b6b")
        self.ui.btn_connect.configure(state="normal")
        self.ui.btn_disconnect.configure(state="disabled")
        
        # Reset hardware status
        self.ui.update_status('stm32', '❓')
        self.ui.update_status('ch340', '❓')
        self.ui.update_status('motors', '❓')
        self.ui.update_status('connection', '❓')
        
        self.log("Disconnected", "warning")
    
    def _on_speed_change(self, value):
        """Handle speed scale change"""
        speed = int(float(value))
        self.ui.speed_value.configure(text=str(speed))
        self.speed_var.set(speed)
    
    def _send_speed(self):
        """Send speed command to STM32"""
        speed = self.speed_var.get()
        if self._send_command(f"V{speed}"):
            self.log(f"Speed set to {speed}", "success")
        else:
            self.log(f"Failed to set speed to {speed}", "error")
    
    def _increase_speed(self):
        """Increase speed by 10"""
        current_speed = self.speed_var.get()
        new_speed = min(255, current_speed + 10)
        self.speed_var.set(new_speed)
        self.ui.speed_scale.set(new_speed)
        self.ui.speed_value.configure(text=str(new_speed))
    
    def _decrease_speed(self):
        """Decrease speed by 10"""
        current_speed = self.speed_var.get()
        new_speed = max(0, current_speed - 10)
        self.speed_var.set(new_speed)
        self.ui.speed_scale.set(new_speed)
        self.ui.speed_value.configure(text=str(new_speed))
    
    def _send_command(self, command: str) -> bool:
        """Send command to STM32 with validation"""
        if not self.connected:
            self.log(f"Cannot send {command}: Not connected", "warning")
            return False
        
        # 명령어 검증 및 매핑
        is_valid, mapped_command, expected_response = self.command_validator.validate_command(command)
        
        if not is_valid:
            self.log(f"⚠️  Invalid command: {command}", "warning") 
            self.log(f"   {expected_response}", "warning")
            
            # 대안 명령 제안
            suggestion = self.command_validator.suggest_command_fix(command)
            self.log(f"   {suggestion}", "info")
            return False
        
        # 원본 명령과 매핑된 명령이 다른 경우 로그
        if command != mapped_command:
            self.log(f"Command mapped: {command} -> {mapped_command}", "info")
        
        # 매핑된 명령 전송
        if self.stm32_manager.send_command(mapped_command):
            self.log(f"TX> {mapped_command} (mapped from {command})", "success")
            return True
        else:
            self.log(f"TX> {mapped_command} (FAIL)", "error")
            return False
    
    def _check_stm32(self):
        """Check STM32 status"""
        if not self.connected:
            messagebox.showwarning("Hardware Check", "먼저 연결하세요.")
            return
        
        self.log("Checking STM32...", "info")
        self.ui.update_status('stm32', '⏳')
        
        # Run check in separate thread
        def check_thread():
            try:
                status = self.stm32_manager.check_stm32_status()
                
                # Update UI in main thread
                self.after(0, self._update_stm32_status, status)
                
            except Exception as e:
                self.after(0, lambda: self.log(f"STM32 check error: {e}", "error"))
                self.after(0, lambda: self.ui.update_status('stm32', '❌'))
        
        threading.Thread(target=check_thread, daemon=True).start()
    
    def _update_stm32_status(self, status: Dict[str, Any]):
        """Update STM32 status display"""
        if status['status'] == 'fully_responding':
            self.ui.update_status('stm32', '✅')
            self.log("STM32: Fully responding", "success")
        elif status['status'] == 'partial_response':
            self.ui.update_status('stm32', '⚠️')
            self.log("STM32: Partial response", "warning")
        else:
            self.ui.update_status('stm32', '❌')
            self.log("STM32: No response", "error")
        
        # Log detailed status
        for response in status['responses']:
            if response['success']:
                self.log(f"  {response['command']}: OK ({response['response_time']:.3f}s)", "success")
            else:
                self.log(f"  {response['command']}: No response", "error")
    
    def _check_ch340(self):
        """Check CH340 connection"""
        if not self.connected:
            messagebox.showwarning("Hardware Check", "먼저 연결하세요.")
            return
        
        self.log("Checking CH340...", "info")
        self.ui.update_status('ch340', '⏳')
        
        if self.stm32_manager.ser and self.stm32_manager.ser.is_open:
            self.ui.update_status('ch340', '✅')
            self.log("CH340: Connected", "success")
        else:
            self.ui.update_status('ch340', '❌')
            self.log("CH340: Not connected", "error")
    
    def _check_motors(self):
        """Check motor status"""
        if not self.connected:
            messagebox.showwarning("Hardware Check", "먼저 연결하세요.")
            return
        
        self.log("Checking Motors...", "info")
        self.ui.update_status('motors', '⏳')
        
        # Run check in separate thread
        def check_thread():
            try:
                status = self.stm32_manager.check_motors()
                
                # Update UI in main thread
                self.after(0, self._update_motor_status, status)
                
            except Exception as e:
                self.after(0, lambda: self.log(f"Motor check error: {e}", "error"))
                self.after(0, lambda: self.ui.update_status('motors', '❌'))
        
        threading.Thread(target=check_thread, daemon=True).start()
    
    def _update_motor_status(self, status: Dict[str, Any]):
        """Update motor status display"""
        if status['status'] == 'all_working':
            self.ui.update_status('motors', '✅')
            self.log("Motors: All working", "success")
        elif status['status'] == 'partial_failure':
            self.ui.update_status('motors', '⚠️')
            self.log("Motors: Partial failure", "warning")
        else:
            self.ui.update_status('motors', '❌')
            self.log("Motors: All failed", "error")
        
        # Log individual motor status
        for motor, motor_status in status['individual_tests'].items():
            if motor_status['status'] == 'working':
                self.log(f"  {motor}: OK ({motor_status['response_time']:.3f}s)", "success")
            else:
                self.log(f"  {motor}: No response", "error")
    
    def _check_all_hardware(self):
        """Check all hardware sequentially"""
        if not self.connected:
            messagebox.showwarning("Hardware Check", "먼저 연결하세요.")
            return
        
        self.log("=== Checking All Hardware ===", "info")
        self.after(100, self._check_stm32)
        self.after(1000, self._check_ch340)
        self.after(2000, self._check_motors)
        self.after(3000, self._measure_connection_quality)
    
    def _check_connection_status(self):
        """Check detailed connection status"""
        if not self.connected:
            messagebox.showwarning("Connection Check", "먼저 연결하세요.")
            return
        
        self.log("=== 상세 연결 상태 점검 시작 ===", "info")
        
        # Get connection statistics
        stats = self.stm32_manager.get_connection_stats()
        self.log(f"연결 통계:", "info")
        self.log(f"  송신: {stats['bytes_sent']} bytes, {stats['commands_sent']} commands", "info")
        self.log(f"  수신: {stats['bytes_received']} bytes, {stats['responses_received']} responses", "info")
        self.log(f"  오류: {stats['errors']} errors", "info")
        
        # Get hardware status
        hw_status = self.stm32_manager.get_hardware_status()
        self.log(f"하드웨어 상태:", "info")
        for component, status in hw_status.items():
            self.log(f"  {component}: {status}", "info")
        
        # Measure connection quality
        quality = self.stm32_manager.measure_connection_quality()
        if 'quality' in quality:
            self.log(f"연결 품질: {quality['quality']}", "info")
            if 'latency' in quality and quality['latency']:
                avg_latency = sum(quality['latency']) / len(quality['latency'])
                self.log(f"  평균 지연시간: {avg_latency:.3f}s", "info")
        
        self.log("=== 상세 연결 상태 점검 완료 ===", "info")
    
    def _reset_stm32_connection(self):
        """Reset STM32 connection"""
        if not self.connected:
            messagebox.showwarning("Reset Connection", "먼저 연결하세요.")
            return
        
        self.log("STM32 연결 리셋 시도...", "info")
        
        if self.stm32_manager.reset_connection():
            self.log("STM32 연결 리셋 성공", "success")
            # Reset hardware status
            self.ui.update_status('stm32', '❓')
            self.ui.update_status('motors', '❓')
        else:
            self.log("STM32 연결 리셋 실패", "error")
    
    def _test_uart_signals(self):
        """Test UART signal levels"""
        if not self.connected:
            messagebox.showwarning("UART Test", "먼저 연결하세요.")
            return
        
        self.log("UART 신호 테스트 시작...", "info")
        
        # Test commands
        test_commands = ["TEST_SIGNAL_1", "TEST_SIGNAL_2", "TEST_SIGNAL_3"]
        
        for cmd in test_commands:
            if self._send_command(cmd):
                self.log(f"  {cmd}: 전송됨", "success")
            else:
                self.log(f"  {cmd}: 전송 실패", "error")
            time.sleep(0.5)
        
        self.log("UART 신호 테스트 완료", "info")
    
    def _measure_connection_quality(self):
        """Measure connection quality"""
        if not self.connected:
            messagebox.showwarning("Quality Check", "먼저 연결하세요.")
            return
        
        self.log("연결 품질 측정 중...", "info")
        
        # Run measurement in separate thread
        def measure_thread():
            try:
                quality = self.stm32_manager.measure_connection_quality()
                
                # Update UI in main thread
                self.after(0, self._update_connection_quality, quality)
                
            except Exception as e:
                self.after(0, lambda: self.log(f"Quality measurement error: {e}", "error"))
        
        threading.Thread(target=measure_thread, daemon=True).start()
    
    def _update_connection_quality(self, quality: Dict[str, Any]):
        """Update connection quality display"""
        if 'quality' in quality:
            quality_text = quality['quality'].upper()
            if quality['quality'] == 'excellent':
                color = "#51cf66"
                self.ui.update_status('connection', '✅')
            elif quality['quality'] == 'good':
                color = "#51cf66"
                self.ui.update_status('connection', '✅')
            elif quality['quality'] == 'fair':
                color = "#ffd43b"
                self.ui.update_status('connection', '⚠️')
            else:
                color = "#ff6b6b"
                self.ui.update_status('connection', '❌')
            
            self.ui.update_connection_quality(quality_text, color)
            self.log(f"연결 품질: {quality_text}", "info")
    
    def _diagnose_firmware(self):
        """Advanced STM32 firmware and hardware diagnosis"""
        if not self.connected:
            messagebox.showwarning("Firmware Diagnosis", "먼저 연결하세요.")
            return
        
        self.log("=== STM32 펌웨어 고급 진단 시작 ===", "info")
        
        def advanced_diagnose_thread():
            try:
                if self.stm32_manager.ser and self.stm32_manager.ser.is_open:
                    # 고급 진단 도구 초기화
                    advanced_diag = AdvancedSTM32Diagnostics(
                        self.stm32_manager.ser, 
                        self.log
                    )
                    
                    # UART 파라미터 진단
                    uart_result = advanced_diag.diagnose_uart_parameters()
                    
                    # STM32 부트 상태 진단
                    boot_result = advanced_diag.diagnose_stm32_boot_state()
                    
                    # 하드웨어 핸드셰이크 진단
                    handshake_result = advanced_diag.diagnose_hardware_handshake()
                    
                    # 결과 요약
                    self.after(0, self._summarize_advanced_diagnosis, {
                        'uart': uart_result,
                        'boot': boot_result, 
                        'handshake': handshake_result
                    })
                else:
                    self.after(0, lambda: self.log("시리얼 포트가 열려있지 않음", "error"))
                    
            except Exception as e:
                self.after(0, lambda: self.log(f"고급 진단 오류: {e}", "error"))
        
        # 별도 스레드에서 진단 실행
        threading.Thread(target=advanced_diagnose_thread, daemon=True).start()
        
        self.log("=== STM32 펌웨어 고급 진단 완료 ===", "info")
    
    def _summarize_advanced_diagnosis(self, results: Dict[str, Any]):
        """고급 진단 결과 요약"""
        self.log("=== 고급 진단 결과 요약 ===", "info")
        
        # UART 파라미터 결과
        uart = results.get('uart', {})
        if uart.get('tested_bauds'):
            working_bauds = [str(baud) for baud, success in uart['tested_bauds'].items() if success]
            if working_bauds:
                self.log(f"✅ 작동 가능한 Baud Rate: {', '.join(working_bauds)}", "success")
            else:
                self.log("❌ 모든 Baud Rate 테스트 실패", "error")
        
        # 부트 상태 결과  
        boot = results.get('boot', {})
        if boot.get('possible_states'):
            self.log("🔍 STM32 상태 추정:", "warning")
            for state in boot['possible_states'][:3]:  # 상위 3개만 표시
                self.log(f"   • {state}", "warning")
        
        # 권장사항 제시
        self._provide_troubleshooting_recommendations(results)
        
        self.log("=== 고급 진단 결과 요약 완료 ===", "info")
    
    def _provide_troubleshooting_recommendations(self, results: Dict[str, Any]):
        """진단 결과 기반 문제해결 권장사항"""
        self.log("🔧 권장사항:", "info")
        
        uart = results.get('uart', {})
        boot = results.get('boot', {})
        
        # Baud rate 문제
        if uart.get('tested_bauds'):
            working_bauds = [baud for baud, success in uart['tested_bauds'].items() if success]
            if not working_bauds:
                self.log("   1. STM32 펌웨어 Baud rate 설정 확인 필요", "info")
                self.log("   2. 크리스털 오실레이터 동작 확인", "info")
        
        # 부트 상태 문제
        possible_states = boot.get('possible_states', [])
        if "STM32 전원 문제" in possible_states:
            self.log("   3. STM32 보드 전원 공급 상태 확인", "info")
        if "STM32 펌웨어 손상" in possible_states:
            self.log("   4. STM32 펌웨어 재업로드 필요", "info")
        if "하드웨어 연결 문제" in possible_states:
            self.log("   5. TX/RX 핀 연결 및 CH340 드라이버 확인", "info")
        
        self.log("   6. STM32 Reset 버튼 눌러보기", "info")
        self.log("   7. 시리얼 모니터로 직접 테스트 (Arduino IDE, PuTTY 등)", "info")
    
    def _test_individual_motor(self, motor_id: str):
        """Test individual motor - now fully supported in firmware v1.1-Enhanced"""
        if not self.connected:
            messagebox.showwarning("Motor Test", "먼저 연결하세요.")
            return
        
        motor_names = {
            "FL": "Front Left",
            "FR": "Front Right", 
            "RL": "Rear Left",
            "RR": "Rear Right"
        }
        
        motor_name = motor_names.get(motor_id, motor_id)
        self.log(f"Testing {motor_name} motor...", "info")
        
        # STM32 펌웨어 v1.1-Enhanced는 개별 모터 테스트를 완전 지원
        test_commands = {
            "FL": "FL_MOTOR_TEST",
            "FR": "FR_MOTOR_TEST", 
            "RL": "RL_MOTOR_TEST",
            "RR": "RR_MOTOR_TEST"
        }
        
        command = test_commands.get(motor_id, f"{motor_id}_MOTOR_TEST")
        
        if self._send_command(command):
            self.log(f"✅ 개별 {motor_name} 모터 테스트 명령 전송됨", "success")
        else:
            self.log(f"❌ {motor_name} 모터 테스트 명령 전송 실패", "error")
    
    def _test_raw_commands(self):
        """Test raw commands for debugging with protocol analysis"""
        if not self.connected:
            messagebox.showwarning("Command Test", "먼저 연결하세요.")
            return
        
        self.log("=== UART Protocol Debug Test ===", "info")
        
        # 지원되는 명령들 (STM32 펌웨어 기반)
        supported_commands = [
            "?", "P", "S", "M", "H", "I", "V", "F", "B", "L", "R", "X"
        ]
        
        # 미지원 명령들 (테스트용)
        unsupported_commands = [
            "STATUS", "VERSION", "HELLO", "MODE_PC", "FL_MOTOR_TEST"
        ]
        
        self.log("1. 지원되는 명령 테스트:", "info")
        for cmd in supported_commands:
            self.log(f"  테스트: {cmd}", "debug")
            is_valid, mapped_cmd, expected = self.command_validator.validate_command(cmd)
            self.log(f"    검증결과: {is_valid}, 매핑: {mapped_cmd}, 기대응답: {expected}", "debug")
            
            # 실제 전송 테스트
            success = self._send_command(cmd)
            self.log(f"    전송결과: {'성공' if success else '실패'}", "debug")
            
            # 잠시 대기
            time.sleep(0.3)
        
        self.log("2. 미지원 명령 검증 테스트:", "info") 
        for cmd in unsupported_commands:
            self.log(f"  테스트: {cmd}", "debug")
            is_valid, mapped_cmd, expected = self.command_validator.validate_command(cmd)
            self.log(f"    검증결과: {is_valid}, 응답: {expected}", "debug")
            
            if is_valid:
                self.log(f"    매핑된 명령으로 전송: {mapped_cmd}", "debug")
                success = self._send_command(cmd)
                self.log(f"    전송결과: {'성공' if success else '실패'}", "debug")
            
            time.sleep(0.3)
        
        self.log("3. 프로토콜 요약:", "info")
        supported_list = self.command_validator.get_supported_commands()
        self.log(f"  지원 단일문자 명령: {', '.join(supported_list['single_char'])}", "info")
        self.log(f"  지원 문자열 명령: {', '.join(supported_list['string_commands'][:5])}...", "info") 
        self.log(f"  미지원 명령: {len(supported_list['unsupported'])}개", "info")
        
        self.log("=== UART Protocol Debug 완료 ===", "info")
    
    def _clear_log(self):
        """Clear log display"""
        self.ui.logbox.delete(1.0, "end")
        self.log("Log cleared", "info")
    
    def _clear_all_logs(self):
        """Clear all logs and reset counters"""
        self.ui.logbox.delete(1.0, "end")
        self.log("All logs cleared", "info")
    
    def _toggle_debug_mode(self):
        """Toggle debug mode"""
        self.debug_mode = not self.debug_mode
        status = "ON" if self.debug_mode else "OFF"
        self.log(f"Debug Mode: {status}", "warning")
    
    def _save_log(self):
        """Save current log to file"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("Log files", "*.log"), ("All files", "*.*")],
                title="Save Log File"
            )
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.ui.logbox.get(1.0, "end"))
                self.log(f"Log saved to: {filename}", "success")
        except Exception as e:
            self.log(f"Failed to save log: {e}", "error")
    
    def _export_log(self):
        """Export log in different formats"""
        try:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            
            # Export as text
            txt_filename = f"lotty_bot_log_{timestamp}.txt"
            with open(txt_filename, 'w', encoding='utf-8') as f:
                f.write(self.ui.logbox.get(1.0, "end"))
            
            # Export as CSV
            csv_filename = f"lotty_bot_log_{timestamp}.csv"
            with open(csv_filename, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["Timestamp", "Level", "Message"])
                
                log_content = self.ui.logbox.get(1.0, "end")
                lines = log_content.split('\n')
                for line in lines:
                    if line.strip():
                        if line.startswith('[') and ']' in line:
                            parts = line.split(']', 1)
                            if len(parts) == 2:
                                timestamp_part = parts[0][1:]
                                message_part = parts[1].strip()
                                
                                level = "INFO"
                                if "ERROR" in message_part or "❌" in message_part:
                                    level = "ERROR"
                                elif "SUCCESS" in message_part or "✅" in message_part:
                                    level = "SUCCESS"
                                elif "WARNING" in message_part or "⚠" in message_part:
                                    level = "WARNING"
                                
                                writer.writerow([timestamp_part, level, message_part])
            
            self.log(f"Log exported to: {txt_filename} and {csv_filename}", "success")
            
        except Exception as e:
            self.log(f"Failed to export log: {e}", "error")
    
    def on_rx_line(self, line: str):
        """Handle received line from STM32"""
        if line.strip():
            # Enhanced 로그 파싱 시도
            parsed_entry = self.enhanced_log_parser.parse_log_line(line)
            
            # 파싱되지 않은 경우 기존 방식으로 처리
            if parsed_entry is None:
                # Determine log level based on content
                line_upper = line.upper()
                if "ERROR" in line_upper or "FAIL" in line_upper:
                    level = "error"
                elif "SUCCESS" in line_upper or "OK" in line_upper:
                    level = "success"
                elif "WARNING" in line_upper or "⚠" in line_upper:
                    level = "warning"
                elif line.startswith("[DEBUG]"):
                    level = "debug"
                else:
                    level = "info"
                
                self.log(f"RX< {line}", level)
            else:
                # Enhanced 로그 엔트리가 파싱된 경우, 해당 레벨로 로그 출력
                self.log(f"RX< {line}", parsed_entry.level)
    
    def log(self, message: str, level: str = "info"):
        """Log message with timestamp and level"""
        try:
            ts = time.strftime("%H:%M:%S")
            
            # Determine tag based on level
            if level == "error":
                tag = "error"
            elif level == "success":
                tag = "success"
            elif level == "warning":
                tag = "warning"
            elif level == "debug":
                tag = "debug"
            else:
                tag = "ts"
            
            if hasattr(self.ui, 'logbox') and self.ui.logbox:
                self.ui.logbox.insert("end", f"[{ts}] ", ("ts",))
                self.ui.logbox.insert("end", message + "\n", (tag,))
                self.ui.logbox.see("end")
            else:
                print(f"[{ts}] {message}")
                
        except Exception as e:
            print(f"Logging error: {e}")
            print(f"Original message: {message}")
    
    # New diagnostic functions
    def _check_ps2_circuit(self):
        """Check PS2 controller circuit"""
        self.log("PS2 회로 점검 중...", "info")
        result = self.circuit_diagnostics.check_ps2_circuit()
        self._update_status_from_diagnostic('ps2', result)
    
    def _check_bluetooth_status(self):
        """Check Bluetooth module status"""
        self.log("Bluetooth 상태 점검 중...", "info")
        result = self.circuit_diagnostics.check_bluetooth_circuit()
        self._update_status_from_diagnostic('bluetooth', result)
    
    # 제거됨: _switch_control_mode - 미지원 기능
    
    def _update_status_from_diagnostic(self, component_type: str, result: Dict[str, Any]):
        """Update UI status based on diagnostic results"""
        try:
            status = result.get(f'{component_type}_status', 'unknown')
            
            # Map diagnostic status to UI status
            status_mapping = {
                'healthy': ('✅', '#51cf66'),
                'excellent': ('✅', '#51cf66'),
                'partial': ('⚠️', '#ffd43b'),
                'working': ('✅', '#51cf66'),
                'failed': ('❌', '#ff6b6b'),
                'error': ('❌', '#ff6b6b'),
                'unknown': ('❓', '#868e96')
            }
            
            icon, color = status_mapping.get(status, ('❓', '#868e96'))
            
            # Update appropriate status widget based on component type
            if component_type == 'ps2' and hasattr(self.ui, 'connection_status'):
                # For PS2, we use connection status widget as proxy
                self.ui.connection_status.configure(text=f"{icon} PS2", foreground=color)
            elif component_type == 'bluetooth' and hasattr(self.ui, 'bluetooth_status'):
                self.ui.bluetooth_status.configure(text=f"{icon} Bluetooth", foreground=color)
            
            # Log summary
            error_count = len(result.get('errors', []))
            if error_count == 0:
                self.log(f"{component_type.upper()} 점검 완료: 정상", "success")
            else:
                self.log(f"{component_type.upper()} 점검 완료: {error_count}개 문제 발견", "warning")
            
        except Exception as e:
            self.log(f"상태 업데이트 오류: {e}", "error")
    
    # Bluetooth functions
    def _bluetooth_scan(self):
        """Scan for Bluetooth devices"""
        self.log("Bluetooth 장치 검색 중...", "info")
        try:
            devices = self.bluetooth_manager.discover_bluetooth_devices()
            if devices:
                # Update UI combo box with discovered devices
                device_items = [f"{d['name']} ({d['address']})" for d in devices]
                self.ui.bluetooth_combo['values'] = device_items
                if device_items:
                    self.ui.bluetooth_combo.current(0)
                self.log(f"{len(devices)}개 Bluetooth 장치 발견", "success")
            else:
                self.log("Bluetooth 장치를 찾을 수 없음", "warning")
        except Exception as e:
            self.log(f"Bluetooth 검색 오류: {e}", "error")
    
    def _bluetooth_connect(self):
        """Connect to selected Bluetooth device"""
        try:
            selected = self.ui.bluetooth_combo.get()
            if not selected:
                self.log("연결할 Bluetooth 장치를 선택하세요", "warning")
                return
            
            # Parse device info from selection
            # Format: "Device Name (address)"
            parts = selected.rsplit(' (', 1)
            if len(parts) == 2:
                device_name = parts[0]
                device_address = parts[1].rstrip(')')
                
                device_info = {
                    'name': device_name,
                    'address': device_address,
                    'type': 'serial_port'  # Assume serial port for now
                }
                
                self.log(f"{device_name} 연결 시도 중...", "info")
                if self.bluetooth_manager.connect_bluetooth(device_info):
                    self.log(f"{device_name} 연결 성공", "success")
                    self._update_bluetooth_status(True)
                else:
                    self.log(f"{device_name} 연결 실패", "error")
            else:
                self.log("잘못된 장치 선택 형식", "error")
                
        except Exception as e:
            self.log(f"Bluetooth 연결 오류: {e}", "error")
    
    def _bluetooth_disconnect(self):
        """Disconnect Bluetooth"""
        try:
            self.bluetooth_manager.disconnect_bluetooth()
            self.log("Bluetooth 연결 해제됨", "info")
            self._update_bluetooth_status(False)
        except Exception as e:
            self.log(f"Bluetooth 연결 해제 오류: {e}", "error")
    
    def _update_bluetooth_status(self, connected: bool):
        """Update Bluetooth status indicator"""
        if hasattr(self.ui, 'bluetooth_status'):
            if connected:
                self.ui.bluetooth_status.configure(text="✅ Connected", foreground="#51cf66")
            else:
                self.ui.bluetooth_status.configure(text="❌ Disconnected", foreground="#ff6b6b")
    
    def on_parsed_log_entry(self, entry):
        """콜백: Enhanced log parser에서 파싱된 로그 엔트리 처리"""
        try:
            # 파싱된 로그 엔트리 저장
            self.parsed_log_entries.append(entry)
            
            # 최대 1000개 엔트리 유지
            if len(self.parsed_log_entries) > 1000:
                self.parsed_log_entries = self.parsed_log_entries[-1000:]
            
            # 통계 정보 업데이트
            self._update_firmware_statistics(entry)
            
            # UI 업데이트
            self._update_enhanced_status_display()
            
            # 특별한 로그 타입에 대한 추가 처리
            if entry.tag == 'ERROR':
                self.log(f"STM32 오류: {entry.message}", "error")
            elif entry.tag == 'BOOT':
                self.log(f"STM32 부팅: {entry.message}", "info")
            elif entry.tag == 'STATUS' and entry.raw_data:
                self._update_motor_status_from_data(entry.raw_data)
            
        except Exception as e:
            self.log(f"로그 엔트리 처리 오류: {e}", "error")
    
    def _update_firmware_statistics(self, entry):
        """펌웨어 통계 정보 업데이트"""
        try:
            if entry.tag == 'STATS' and entry.raw_data:
                # 통계 정보 직접 업데이트
                if 'total_commands' in entry.raw_data:
                    self.firmware_statistics['total_commands'] = entry.raw_data['total_commands']
                if 'success_rate' in entry.raw_data:
                    self.firmware_statistics['success_rate'] = entry.raw_data['success_rate']
            
            elif entry.tag == 'CONN' and entry.raw_data:
                # 연결 품질 정보 업데이트
                if 'quality' in entry.raw_data:
                    self.firmware_statistics['connection_quality'] = entry.raw_data['quality']
                if 'uptime' in entry.raw_data:
                    uptime_data = entry.raw_data['uptime']
                    total_seconds = (uptime_data['hours'] * 3600 + 
                                   uptime_data['minutes'] * 60 + 
                                   uptime_data['seconds'])
                    self.firmware_statistics['uptime'] = total_seconds
                if 'errors' in entry.raw_data:
                    self.firmware_statistics['error_count'] = entry.raw_data['errors']
            
            elif entry.tag == 'STATUS' and entry.raw_data:
                # 상태 정보에서 오류 카운트 업데이트
                if 'errors' in entry.raw_data:
                    self.firmware_statistics['error_count'] = entry.raw_data['errors']
                    
        except Exception as e:
            self.log(f"통계 업데이트 오류: {e}", "error")
    
    def _update_motor_status_from_data(self, raw_data):
        """raw_data에서 모터 상태 정보 추출 및 UI 업데이트"""
        try:
            if 'pwms' in raw_data and len(raw_data['pwms']) >= 4:
                pwm_values = raw_data['pwms']
                
                # 통계 정보 업데이트
                self.firmware_statistics['motor_status'] = {
                    'fl': pwm_values[0],
                    'fr': pwm_values[1], 
                    'rl': pwm_values[2],
                    'rr': pwm_values[3]
                }
                
                # UI 업데이트 (모터 상태 표시)
                active_motors = sum(1 for pwm in pwm_values if pwm > 0)
                motor_info = f"활성 모터: {active_motors}/4 (FL:{pwm_values[0]}, FR:{pwm_values[1]}, RL:{pwm_values[2]}, RR:{pwm_values[3]})"
                
                # 로그에 모터 상태 기록
                self.log(motor_info, "info")
                
        except Exception as e:
            self.log(f"모터 상태 업데이트 오류: {e}", "error")
    
    def _update_enhanced_status_display(self):
        """Enhanced 상태 정보를 UI에 표시"""
        try:
            # 시스템 건강도 평가
            summary = self.enhanced_log_parser.parse_status_summary(self.parsed_log_entries[-50:])
            
            # 연결 품질 상태 업데이트
            if 'connection_quality' in summary and hasattr(self.ui, 'connection_status'):
                quality = summary['connection_quality']
                if quality == 'EXCELLENT':
                    self.ui.connection_status.configure(text="✅ 우수", foreground="#51cf66")
                elif quality == 'GOOD':
                    self.ui.connection_status.configure(text="✅ 양호", foreground="#51cf66") 
                elif quality == 'FAIR':
                    self.ui.connection_status.configure(text="⚠️ 보통", foreground="#ffd43b")
                elif quality == 'POOR':
                    self.ui.connection_status.configure(text="⚠️ 불량", foreground="#ff6b6b")
                    
            # 시스템 건강도 표시
            health = summary.get('system_health', 'unknown')
            if health == 'healthy':
                health_text = "✅ 정상"
                health_color = "#51cf66"
            elif health == 'fair':
                health_text = "⚠️ 주의"
                health_color = "#ffd43b"
            elif health == 'poor':
                health_text = "❌ 불량"
                health_color = "#ff6b6b"
            else:
                health_text = "❓ 알 수 없음"
                health_color = "#868e96"
                
            # 상태바 또는 로그에 건강도 표시 (UI 위젯이 있는 경우)
            if hasattr(self.ui, 'system_health_label'):
                self.ui.system_health_label.configure(text=health_text, foreground=health_color)
            
            # Enhanced 통계 정보 UI 업데이트
            self._update_enhanced_ui_widgets()
            
        except Exception as e:
            self.log(f"Enhanced 상태 표시 오류: {e}", "error")
    
    def get_firmware_statistics_summary(self):
        """펌웨어 통계 요약 정보 반환"""
        try:
            uptime_hours = self.firmware_statistics['uptime'] // 3600
            uptime_minutes = (self.firmware_statistics['uptime'] % 3600) // 60
            uptime_seconds = self.firmware_statistics['uptime'] % 60
            
            return {
                'uptime_formatted': f"{uptime_hours:02d}:{uptime_minutes:02d}:{uptime_seconds:02d}",
                'total_commands': self.firmware_statistics['total_commands'],
                'error_count': self.firmware_statistics['error_count'],
                'success_rate': f"{self.firmware_statistics['success_rate']:.1f}%",
                'connection_quality': self.firmware_statistics['connection_quality'],
                'active_motors': sum(1 for speed in self.firmware_statistics['motor_status'].values() if speed > 0),
                'total_parsed_entries': len(self.parsed_log_entries)
            }
        except Exception as e:
            self.log(f"통계 요약 생성 오류: {e}", "error")
            return {}
    
    def _update_enhanced_ui_widgets(self):
        """Enhanced UI 위젯들 업데이트"""
        try:
            stats = self.get_firmware_statistics_summary()
            
            # Uptime 업데이트
            if hasattr(self.ui, 'uptime_label'):
                uptime_text = stats.get('uptime_formatted', '00:00:00')
                self.ui.uptime_label.configure(text=uptime_text)
            
            # Command Count 업데이트  
            if hasattr(self.ui, 'command_count_label'):
                cmd_count = stats.get('total_commands', 0)
                self.ui.command_count_label.configure(text=str(cmd_count))
            
            # Success Rate 업데이트
            if hasattr(self.ui, 'success_rate_label'):
                success_rate = stats.get('success_rate', '100.0%')
                color = "#51cf66" if float(success_rate.replace('%', '')) >= 90 else "#ffd43b"
                self.ui.success_rate_label.configure(text=success_rate, foreground=color)
            
            # Error Count 업데이트
            if hasattr(self.ui, 'error_count_label'):
                error_count = stats.get('error_count', 0)
                color = "#51cf66" if error_count == 0 else "#ff6b6b"
                self.ui.error_count_label.configure(text=str(error_count), foreground=color)
            
            # Active Motors 업데이트
            if hasattr(self.ui, 'active_motors_label'):
                active_motors = stats.get('active_motors', 0)
                total_motors = 4
                motors_text = f"{active_motors}/{total_motors}"
                color = "#51cf66" if active_motors > 0 else "#868e96"
                self.ui.active_motors_label.configure(text=motors_text, foreground=color)
                
        except Exception as e:
            self.log(f"Enhanced UI 위젯 업데이트 오류: {e}", "error")
    
    def show_firmware_statistics_dialog(self):
        """펌웨어 통계 상세 정보 다이얼로그 표시"""
        try:
            import tkinter.messagebox as msgbox
            
            stats = self.get_firmware_statistics_summary()
            parser_stats = self.enhanced_log_parser.get_statistics()
            
            stats_text = f"""=== STM32 v1.1-Enhanced 펌웨어 통계 ===

• 펌웨어 업타임: {stats.get('uptime_formatted', 'N/A')}
• 총 명령 수행: {stats.get('total_commands', 0)}개  
• 성공률: {stats.get('success_rate', 'N/A')}
• 오류 발생: {stats.get('error_count', 0)}회
• 연결 품질: {stats.get('connection_quality', 'unknown')}
• 활성 모터: {stats.get('active_motors', 0)}/4

=== 로그 파싱 통계 ===

• 총 파싱된 엔트리: {stats.get('total_parsed_entries', 0)}개
• 부팅 메시지: {parser_stats.get('boot_messages', 0)}개
• 상태 메시지: {parser_stats.get('status_messages', 0)}개
• 진단 메시지: {parser_stats.get('diagnostic_messages', 0)}개
• 연결 메시지: {parser_stats.get('connection_messages', 0)}개
• 오류 메시지: {parser_stats.get('error_messages', 0)}개

=== 모터 상태 (최신) ===

• FL (Front Left): {self.firmware_statistics['motor_status'].get('fl', 0)}
• FR (Front Right): {self.firmware_statistics['motor_status'].get('fr', 0)}
• RL (Rear Left): {self.firmware_statistics['motor_status'].get('rl', 0)}
• RR (Rear Right): {self.firmware_statistics['motor_status'].get('rr', 0)}"""

            msgbox.showinfo("펌웨어 통계 정보", stats_text)
            
        except Exception as e:
            self.log(f"통계 다이얼로그 표시 오류: {e}", "error")
    
    def _save_enhanced_log(self):
        """Enhanced 로그 데이터를 파일로 저장"""
        try:
            from tkinter.filedialog import asksaveasfilename
            from datetime import datetime
            import json
            
            # 파일 경로 선택
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_filename = f"enhanced_log_{timestamp}.json"
            
            file_path = asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                initialvalue=default_filename
            )
            
            if not file_path:
                return
            
            # Enhanced 로그 데이터 준비
            log_data = {
                'metadata': {
                    'export_time': datetime.now().isoformat(),
                    'firmware_version': 'v1.1-Enhanced',
                    'total_entries': len(self.parsed_log_entries),
                    'application_version': 'Lotty 4W Controller - Enhanced'
                },
                'statistics': self.get_firmware_statistics_summary(),
                'parser_statistics': self.enhanced_log_parser.get_statistics(),
                'parsed_entries': [],
                'raw_firmware_statistics': self.firmware_statistics
            }
            
            # 파싱된 로그 엔트리들을 JSON 직렬화 가능한 형태로 변환
            for entry in self.parsed_log_entries:
                entry_dict = {
                    'timestamp': entry.timestamp,
                    'tag': entry.tag,
                    'message': entry.message,
                    'level': entry.level,
                    'raw_data': entry.raw_data
                }
                log_data['parsed_entries'].append(entry_dict)
            
            # 파일에 저장
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(log_data, f, ensure_ascii=False, indent=2)
            
            self.log(f"Enhanced 로그 저장 완료: {file_path}", "success")
            self.log(f"총 {len(self.parsed_log_entries)}개 엔트리 저장됨", "info")
            
        except Exception as e:
            self.log(f"Enhanced 로그 저장 오류: {e}", "error")
    
    def destroy(self):
        """Clean up on exit"""
        try:
            if self.stm32_manager:
                self.stm32_manager.close()
        except Exception:
            pass
        super().destroy()

if __name__ == "__main__":
    try:
        app = LottyControllerApp()
        app.mainloop()
    except Exception as e:
        print(f"Error starting application: {e}")
        input("Press Enter to exit...")
