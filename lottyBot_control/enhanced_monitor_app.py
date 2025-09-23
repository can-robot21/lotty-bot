# -*- coding: utf-8 -*-
"""
Enhanced Lotty 4W Controller with Status Monitoring
로그 분석 기반 개선된 모니터링 및 제어 시스템
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import time
import threading
import csv
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

from simple_stm32_manager import SimpleSTM32Manager

class EnhancedMonitorApp(tk.Tk):
    """개선된 모니터링 및 제어 애플리케이션"""
    
    def __init__(self):
        super().__init__()
        self.title("Lotty 4W Controller - Enhanced Monitor")
        self.geometry("1200x800")
        self.configure(bg="#0c1217")
        
        # 애플리케이션 상태
        self.connected = False
        self.port_var = tk.StringVar()
        self.baud_var = tk.StringVar(value="115200")  # 펌웨어 v2.0에서 115200 baud로 변경
        self.speed_var = tk.IntVar(value=150)
        
        # 모니터링 상태
        self.monitoring_active = False
        self.status_data = {
            'stm32': {'status': 'unknown', 'last_check': 0, 'response_time': 0},
            'motors': {'status': 'unknown', 'last_check': 0, 'pwm_values': [0, 0, 0, 0]},
            'ps2': {'status': 'unknown', 'last_check': 0, 'connected': False},
            'bluetooth': {'status': 'unknown', 'last_check': 0, 'devices': []},
            'connection': {'quality': 'unknown', 'last_check': 0, 'stats': {}}
        }
        
        # STM32 관리자
        self.stm32_manager = SimpleSTM32Manager(self.on_rx_line)
        
        # UI 구성
        self._setup_ui()
        self._bind_events()
        
        # 초기화
        self._refresh_ports()
        self.log("Enhanced Monitor Ready", "info")
        self.log("로그 분석 기반 개선된 모니터링 시스템", "info")
    
    def _setup_ui(self):
        """UI 구성"""
        # 메인 프레임
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 연결 패널
        self._build_connection_panel(main_frame)
        
        # 상태 모니터링 패널
        self._build_status_monitor_panel(main_frame)
        
        # 제어 패널
        self._build_control_panel(main_frame)
        
        # 로그 패널
        self._build_log_panel(main_frame)
    
    def _build_connection_panel(self, parent):
        """연결 제어 패널"""
        conn_frame = ttk.LabelFrame(parent, text="Connection Control", padding=10)
        conn_frame.pack(fill="x", pady=(0, 10))
        
        # 포트 선택
        ttk.Label(conn_frame, text="Port:").grid(row=0, column=0, sticky="w")
        self.port_combo = ttk.Combobox(conn_frame, textvariable=self.port_var, width=30, state="readonly")
        self.port_combo.grid(row=0, column=1, padx=5)
        
        # 새로고침 버튼
        self.refresh_btn = ttk.Button(conn_frame, text="Refresh", command=self._refresh_ports)
        self.refresh_btn.grid(row=0, column=2, padx=5)
        
        # 보드레이트 (펌웨어 v2.0에서 115200 baud로 변경)
        ttk.Label(conn_frame, text="Baud:").grid(row=0, column=3, sticky="w", padx=(10, 0))
        self.baud_combo = ttk.Combobox(conn_frame, textvariable=self.baud_var, 
                                      values=["115200", "9600", "57600", "38400"], 
                                      width=10, state="readonly")
        self.baud_combo.grid(row=0, column=4, padx=5)
        
        # 연결 버튼들
        self.btn_connect = ttk.Button(conn_frame, text="Connect", command=self._connect)
        self.btn_connect.grid(row=0, column=5, padx=5)
        
        self.btn_disconnect = ttk.Button(conn_frame, text="Disconnect", command=self._disconnect, state="disabled")
        self.btn_disconnect.grid(row=0, column=6, padx=5)
        
        # 상태 표시
        self.status_label = ttk.Label(conn_frame, text="Status: Disconnected", foreground="#ff6b6b")
        self.status_label.grid(row=1, column=0, columnspan=7, pady=(10, 0))
    
    def _build_status_monitor_panel(self, parent):
        """상태 모니터링 패널"""
        monitor_frame = ttk.LabelFrame(parent, text="System Status Monitor", padding=10)
        monitor_frame.pack(fill="x", pady=(0, 10))
        
        # 모니터링 제어
        control_frame = ttk.Frame(monitor_frame)
        control_frame.pack(fill="x", pady=(0, 10))
        
        self.btn_start_monitoring = ttk.Button(control_frame, text="Start Monitoring", 
                                             command=self._start_monitoring)
        self.btn_start_monitoring.pack(side="left", padx=(0, 5))
        
        self.btn_stop_monitoring = ttk.Button(control_frame, text="Stop Monitoring", 
                                            command=self._stop_monitoring, state="disabled")
        self.btn_stop_monitoring.pack(side="left", padx=(0, 5))
        
        self.btn_export_status = ttk.Button(control_frame, text="Export Status", 
                                          command=self._export_status)
        self.btn_export_status.pack(side="left", padx=(0, 5))
        
        # 상태 표시 그리드
        status_grid = ttk.Frame(monitor_frame)
        status_grid.pack(fill="x")
        
        # STM32 상태
        self._create_status_widget(status_grid, "STM32", 0, 0, "stm32")
        
        # 모터 상태
        self._create_status_widget(status_grid, "Motors", 0, 1, "motors")
        
        # PS2 상태
        self._create_status_widget(status_grid, "PS2", 0, 2, "ps2")
        
        # 블루투스 상태
        self._create_status_widget(status_grid, "Bluetooth", 0, 3, "bluetooth")
        
        # 연결 품질
        self._create_status_widget(status_grid, "Connection", 0, 4, "connection")
        
        # 상세 정보 표시
        self.status_detail_text = tk.Text(monitor_frame, height=8, bg="#0b1117", fg="#e8eef4", 
                                        font=("Consolas", 9))
        self.status_detail_text.pack(fill="x", pady=(10, 0))
    
    def _create_status_widget(self, parent, title, row, col, status_key):
        """상태 위젯 생성"""
        frame = ttk.Frame(parent, relief="groove", borderwidth=2)
        frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        
        ttk.Label(frame, text=title, font=("Arial", 9, "bold")).pack(pady=(3, 1))
        
        status_label = ttk.Label(frame, text="❓", font=("Arial", 16))
        status_label.pack(pady=(0, 3))
        
        detail_label = ttk.Label(frame, text="Unknown", font=("Arial", 8))
        detail_label.pack(pady=(0, 3))
        
        # 위젯 참조 저장
        setattr(self, f"{status_key}_status_label", status_label)
        setattr(self, f"{status_key}_detail_label", detail_label)
    
    def _build_control_panel(self, parent):
        """제어 패널"""
        control_frame = ttk.LabelFrame(parent, text="4W Kit Control", padding=10)
        control_frame.pack(fill="x", pady=(0, 10))
        
        # 속도 제어
        speed_frame = ttk.Frame(control_frame)
        speed_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(speed_frame, text="Speed:").pack(side="left")
        self.speed_value = ttk.Label(speed_frame, text="150")
        self.speed_value.pack(side="left", padx=5)
        
        self.speed_scale = ttk.Scale(speed_frame, from_=0, to=255, orient="horizontal", 
                                    command=self._on_speed_change)
        self.speed_scale.pack(side="left", fill="x", expand=True, padx=10)
        self.speed_scale.set(150)
        
        self.btn_send_speed = ttk.Button(speed_frame, text="Send Speed", command=self._send_speed)
        self.btn_send_speed.pack(side="left", padx=5)
        
        # 방향 제어 그리드
        grid = ttk.Frame(control_frame)
        grid.pack()
        
        # 3x3 제어 그리드
        self._create_control_button(grid, "", None, row=0, col=0)
        self._create_control_button(grid, "전진", "F", row=0, col=1)
        self._create_control_button(grid, "", None, row=0, col=2)
        
        self._create_control_button(grid, "좌회전", "L", row=1, col=0)
        self._create_control_button(grid, "정지", "S", row=1, col=1)
        self._create_control_button(grid, "우회전", "R", row=1, col=2)
        
        self._create_control_button(grid, "", None, row=2, col=0)
        self._create_control_button(grid, "후진", "B", row=2, col=1)
        self._create_control_button(grid, "", None, row=2, col=2)
        
        # 추가 제어 버튼들
        extra_frame = ttk.Frame(control_frame)
        extra_frame.pack(pady=(10, 0))
        
        extra_buttons = [
            ("Motor Test", "M"),
            ("Status", "STATUS"),
            ("Ping", "P"),
            ("Help", "H"),
            ("Reboot", "REBOOT")
        ]
        
        for text, cmd in extra_buttons:
            btn = ttk.Button(extra_frame, text=text, command=lambda c=cmd: self._send_command(c))
            btn.pack(side="left", padx=5)
    
    def _build_log_panel(self, parent):
        """로그 패널"""
        log_frame = ttk.LabelFrame(parent, text="Communication Log", padding=10)
        log_frame.pack(fill="both", expand=True)
        
        # 로그 제어 버튼들
        log_controls = ttk.Frame(log_frame)
        log_controls.pack(fill="x", pady=(0, 5))
        
        self.btn_clear_log = ttk.Button(log_controls, text="Clear", command=self._clear_log)
        self.btn_clear_log.pack(side="left", padx=(0, 5))
        
        self.btn_save_log = ttk.Button(log_controls, text="Save", command=self._save_log)
        self.btn_save_log.pack(side="left", padx=(0, 5))
        
        self.btn_export_log = ttk.Button(log_controls, text="Export CSV", command=self._export_log)
        self.btn_export_log.pack(side="left", padx=(0, 5))
        
        # 로그 텍스트 영역
        self.logbox = tk.Text(log_frame, height=15, bg="#0b1117", fg="#e8eef4", 
                             insertbackground="#e8eef4", font=("Consolas", 9))
        self.logbox.pack(fill="both", expand=True)
        
        # 로그 태그 설정
        self.logbox.tag_configure("ts", foreground="#a3c9ff")
        self.logbox.tag_configure("error", foreground="#ff6b6b")
        self.logbox.tag_configure("success", foreground="#51cf66")
        self.logbox.tag_configure("warning", foreground="#ffd43b")
        self.logbox.tag_configure("info", foreground="#e8eef4")
    
    def _create_control_button(self, parent, text, command, row, col, width=10):
        """제어 버튼 생성"""
        if text:
            btn = ttk.Button(parent, text=text, width=width, 
                           command=lambda: self._send_command(command))
            btn.grid(row=row, column=col, padx=2, pady=2)
    
    def _bind_events(self):
        """이벤트 바인딩"""
        pass
    
    def _refresh_ports(self):
        """포트 새로고침"""
        ports = self.stm32_manager.find_ch340_ports()
        
        if ports:
            port_items = [f"{p['device']} — {p['description']}" for p in ports]
            self.port_combo['values'] = port_items
            
            if port_items:
                self.port_combo.current(0)
                self.port_var.set(port_items[0])
            
            self.log(f"Found {len(ports)} port(s)", "info")
        else:
            self.port_combo['values'] = []
            self.port_var.set("")
            self.log("No ports found", "warning")
    
    def _connect(self):
        """연결"""
        port = self.port_var.get()
        if not port:
            messagebox.showwarning("Connection Error", "포트를 선택하세요.")
            return
        
        # 포트 파싱
        port = port.split(" — ")[0].strip()
        
        try:
            baud = int(self.baud_var.get())
        except Exception:
            baud = 115200  # 펌웨어 v2.0에서 115200 baud로 변경
        
        self.log(f"Connecting to {port} @ {baud} baud...", "info")
        
        # UI 상태 업데이트
        self.btn_connect.configure(state="disabled")
        self.status_label.configure(text="Status: Connecting...", foreground="#ffd43b")
        
        # 연결 시도
        if self.stm32_manager.connect(port, baud):
            self.connected = True
            self.status_label.configure(text=f"Status: Connected to {port} @ {baud}", foreground="#51cf66")
            self.btn_connect.configure(state="disabled")
            self.btn_disconnect.configure(state="normal")
            
            self.log(f"Connected to {port} @ {baud}", "success")
            
            # 자동 상태 확인
            self.after(1000, self._check_all_status)
        else:
            self.connected = False
            self.status_label.configure(text="Status: Connection Failed", foreground="#ff6b6b")
            self.btn_connect.configure(state="normal")
            self.log(f"Connection failed to {port}", "error")
    
    def _disconnect(self):
        """연결 해제"""
        self._stop_monitoring()
        self.stm32_manager.disconnect()
        self.connected = False
        
        # UI 상태 업데이트
        self.status_label.configure(text="Status: Disconnected", foreground="#ff6b6b")
        self.btn_connect.configure(state="normal")
        self.btn_disconnect.configure(state="disabled")
        
        # 상태 리셋
        self._reset_all_status()
        
        self.log("Disconnected", "warning")
    
    def _start_monitoring(self):
        """모니터링 시작"""
        if not self.connected:
            messagebox.showwarning("Monitoring", "먼저 연결하세요.")
            return
        
        self.monitoring_active = True
        self.btn_start_monitoring.configure(state="disabled")
        self.btn_stop_monitoring.configure(state="normal")
        
        self.log("🔍 System monitoring started", "success")
        
        # 모니터링 스레드 시작
        self._monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self._monitoring_thread.start()
    
    def _stop_monitoring(self):
        """모니터링 중지"""
        self.monitoring_active = False
        self.btn_start_monitoring.configure(state="normal")
        self.btn_stop_monitoring.configure(state="disabled")
        
        self.log("⏹️ System monitoring stopped", "info")
    
    def _monitoring_loop(self):
        """모니터링 루프"""
        while self.monitoring_active and self.connected:
            try:
                # 각 컴포넌트 상태 확인
                self._check_stm32_status()
                self._check_motor_status()
                self._check_ps2_status()
                self._check_bluetooth_status()
                self._check_connection_quality()
                
                # UI 업데이트
                self.after(0, self._update_status_display)
                
                # 5초 간격으로 모니터링
                time.sleep(5)
                
            except Exception as e:
                self.log(f"Monitoring error: {e}", "error")
                time.sleep(1)
    
    def _check_stm32_status(self):
        """STM32 상태 확인"""
        try:
            start_time = time.time()
            success = self.stm32_manager.send_command("P")
            response_time = time.time() - start_time
            
            self.status_data['stm32'] = {
                'status': 'responding' if success else 'no_response',
                'last_check': time.time(),
                'response_time': response_time
            }
            
        except Exception as e:
            self.status_data['stm32'] = {
                'status': 'error',
                'last_check': time.time(),
                'error': str(e)
            }
    
    def _check_motor_status(self):
        """모터 상태 확인"""
        try:
            success = self.stm32_manager.send_command("M")
            
            self.status_data['motors'] = {
                'status': 'working' if success else 'failed',
                'last_check': time.time(),
                'test_success': success
            }
            
        except Exception as e:
            self.status_data['motors'] = {
                'status': 'error',
                'last_check': time.time(),
                'error': str(e)
            }
    
    def _check_ps2_status(self):
        """PS2 상태 확인 (간접적)"""
        try:
            # PS2는 펌웨어에서 직접 지원하지 않으므로 간접 확인
            # 기본 명령 응답으로 STM32 상태 확인
            success = self.stm32_manager.send_command("S")
            
            self.status_data['ps2'] = {
                'status': 'indirect_check',
                'last_check': time.time(),
                'connected': success,  # 간접적 연결 상태
                'note': '펌웨어 미지원 - 간접 확인'
            }
            
        except Exception as e:
            self.status_data['ps2'] = {
                'status': 'error',
                'last_check': time.time(),
                'error': str(e)
            }
    
    def _check_bluetooth_status(self):
        """블루투스 상태 확인"""
        try:
            # 블루투스 포트 검색
            ports = self.stm32_manager.find_ch340_ports()
            bt_ports = [p for p in ports if 'bluetooth' in p['description'].lower()]
            
            self.status_data['bluetooth'] = {
                'status': 'available' if bt_ports else 'not_found',
                'last_check': time.time(),
                'devices': bt_ports,
                'count': len(bt_ports)
            }
            
        except Exception as e:
            self.status_data['bluetooth'] = {
                'status': 'error',
                'last_check': time.time(),
                'error': str(e)
            }
    
    def _check_connection_quality(self):
        """연결 품질 확인"""
        try:
            stats = self.stm32_manager.get_connection_stats()
            
            # 연결 품질 평가
            if stats['errors'] == 0 and stats['responses_received'] > 0:
                quality = 'excellent'
            elif stats['errors'] < stats['commands_sent'] * 0.1:
                quality = 'good'
            elif stats['errors'] < stats['commands_sent'] * 0.3:
                quality = 'fair'
            else:
                quality = 'poor'
            
            self.status_data['connection'] = {
                'quality': quality,
                'last_check': time.time(),
                'stats': stats
            }
            
        except Exception as e:
            self.status_data['connection'] = {
                'quality': 'error',
                'last_check': time.time(),
                'error': str(e)
            }
    
    def _update_status_display(self):
        """상태 표시 업데이트"""
        try:
            # 각 컴포넌트 상태 업데이트
            for component, data in self.status_data.items():
                status = data.get('status', 'unknown')
                last_check = data.get('last_check', 0)
                
                # 상태 아이콘 결정
                if status in ['responding', 'working', 'available', 'excellent', 'good']:
                    icon = "✅"
                    color = "#51cf66"
                elif status in ['no_response', 'failed', 'not_found', 'fair']:
                    icon = "⚠️"
                    color = "#ffd43b"
                elif status == 'error':
                    icon = "❌"
                    color = "#ff6b6b"
                else:
                    icon = "❓"
                    color = "#868e96"
                
                # UI 업데이트
                status_label = getattr(self, f"{component}_status_label", None)
                detail_label = getattr(self, f"{component}_detail_label", None)
                
                if status_label:
                    status_label.configure(text=icon, foreground=color)
                
                if detail_label:
                    # 상세 정보 텍스트 생성
                    detail_text = self._generate_detail_text(component, data)
                    detail_label.configure(text=detail_text)
            
            # 상세 정보 텍스트 업데이트
            self._update_status_detail_text()
            
        except Exception as e:
            self.log(f"Status display update error: {e}", "error")
    
    def _generate_detail_text(self, component, data):
        """상세 정보 텍스트 생성"""
        try:
            if component == 'stm32':
                if 'response_time' in data:
                    return f"{data['response_time']:.3f}s"
                return data.get('status', 'unknown')
            
            elif component == 'motors':
                return f"Test: {data.get('test_success', False)}"
            
            elif component == 'ps2':
                return data.get('note', data.get('status', 'unknown'))
            
            elif component == 'bluetooth':
                count = data.get('count', 0)
                return f"{count} devices"
            
            elif component == 'connection':
                return data.get('quality', 'unknown')
            
            return data.get('status', 'unknown')
            
        except Exception:
            return 'unknown'
    
    def _update_status_detail_text(self):
        """상세 상태 정보 텍스트 업데이트"""
        try:
            detail_text = "=== System Status Summary ===\n"
            detail_text += f"Last Update: {datetime.now().strftime('%H:%M:%S')}\n\n"
            
            for component, data in self.status_data.items():
                detail_text += f"{component.upper()}:\n"
                detail_text += f"  Status: {data.get('status', 'unknown')}\n"
                detail_text += f"  Last Check: {datetime.fromtimestamp(data.get('last_check', 0)).strftime('%H:%M:%S')}\n"
                
                if 'error' in data:
                    detail_text += f"  Error: {data['error']}\n"
                
                detail_text += "\n"
            
            self.status_detail_text.delete(1.0, "end")
            self.status_detail_text.insert(1.0, detail_text)
            
        except Exception as e:
            self.log(f"Status detail update error: {e}", "error")
    
    def _reset_all_status(self):
        """모든 상태 리셋"""
        for component in self.status_data:
            self.status_data[component] = {
                'status': 'unknown',
                'last_check': 0
            }
        
        # UI 리셋
        for component in ['stm32', 'motors', 'ps2', 'bluetooth', 'connection']:
            status_label = getattr(self, f"{component}_status_label", None)
            detail_label = getattr(self, f"{component}_detail_label", None)
            
            if status_label:
                status_label.configure(text="❓", foreground="#868e96")
            if detail_label:
                detail_label.configure(text="Unknown")
    
    def _check_all_status(self):
        """모든 상태 확인"""
        if not self.connected:
            return
        
        def check_thread():
            try:
                self._check_stm32_status()
                self._check_motor_status()
                self._check_ps2_status()
                self._check_bluetooth_status()
                self._check_connection_quality()
                
                self.after(0, self._update_status_display)
                
            except Exception as e:
                self.after(0, lambda: self.log(f"Status check error: {e}", "error"))
        
        threading.Thread(target=check_thread, daemon=True).start()
    
    def _on_speed_change(self, value):
        """속도 변경"""
        speed = int(float(value))
        self.speed_value.configure(text=str(speed))
        self.speed_var.set(speed)
    
    def _send_speed(self):
        """속도 전송"""
        speed = self.speed_var.get()
        if self._send_command(f"V{speed}"):
            self.log(f"Speed set to {speed}", "success")
        else:
            self.log(f"Failed to set speed to {speed}", "error")
    
    def _send_command(self, command: str) -> bool:
        """명령 전송"""
        if not self.connected:
            self.log(f"Cannot send {command}: Not connected", "warning")
            return False
        
        return self.stm32_manager.send_command(command)
    
    def _export_status(self):
        """상태 내보내기"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                title="Export Status Data"
            )
            if filename:
                export_data = {
                    'timestamp': datetime.now().isoformat(),
                    'status_data': self.status_data,
                    'connection_stats': self.stm32_manager.get_connection_stats()
                }
                
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, indent=2, ensure_ascii=False)
                
                self.log(f"Status exported to: {filename}", "success")
        except Exception as e:
            self.log(f"Export error: {e}", "error")
    
    def _clear_log(self):
        """로그 지우기"""
        self.logbox.delete(1.0, "end")
        self.log("Log cleared", "info")
    
    def _save_log(self):
        """로그 저장"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="Save Log File"
            )
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.logbox.get(1.0, "end"))
                self.log(f"Log saved to: {filename}", "success")
        except Exception as e:
            self.log(f"Failed to save log: {e}", "error")
    
    def _export_log(self):
        """로그 CSV 내보내기"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Export Log as CSV"
            )
            if filename:
                with open(filename, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(["Timestamp", "Level", "Message"])
                    
                    log_content = self.logbox.get(1.0, "end")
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
                
                self.log(f"Log exported to CSV: {filename}", "success")
        except Exception as e:
            self.log(f"CSV export error: {e}", "error")
    
    def on_rx_line(self, line: str):
        """수신된 라인 처리"""
        if line.strip():
            # 로그 레벨 결정
            line_upper = line.upper()
            if "ERROR" in line_upper or "FAIL" in line_upper or "❌" in line:
                level = "error"
            elif "SUCCESS" in line_upper or "OK" in line_upper or "✅" in line:
                level = "success"
            elif "WARNING" in line_upper or "⚠" in line_upper:
                level = "warning"
            else:
                level = "info"
            
            self.log(line, level)
    
    def log(self, message: str, level: str = "info"):
        """로그 메시지"""
        try:
            ts = time.strftime("%H:%M:%S")
            
            if hasattr(self, 'logbox') and self.logbox:
                self.logbox.insert("end", f"[{ts}] ", ("ts",))
                self.logbox.insert("end", message + "\n", (level,))
                self.logbox.see("end")
            else:
                print(f"[{ts}] {message}")
                
        except Exception as e:
            print(f"Logging error: {e}")
            print(f"Original message: {message}")
    
    def destroy(self):
        """종료 시 정리"""
        try:
            self._stop_monitoring()
            if self.stm32_manager:
                self.stm32_manager.close()
        except Exception:
            pass
        super().destroy()

if __name__ == "__main__":
    try:
        app = EnhancedMonitorApp()
        app.mainloop()
    except Exception as e:
        print(f"Error starting application: {e}")
        input("Press Enter to exit...")
