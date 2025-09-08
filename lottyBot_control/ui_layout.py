# -*- coding: utf-8 -*-
"""
Lotty 4W Controller UI Layout
Separated UI components for better code organization
"""

import tkinter as tk
from tkinter import ttk

class UILayout:
    """UI Layout Manager for Lotty 4W Controller"""
    
    def __init__(self, parent):
        self.parent = parent
        self.style = self._setup_style()
        
        # UI Components
        self.port_combo = None
        self.baud_combo = None
        self.btn_connect = None
        self.btn_disconnect = None
        self.status_label = None
        self.speed_scale = None
        self.speed_value = None
        self.logbox = None
        self.stm32_status = None
        self.ch340_status = None
        self.motors_status = None
        
        # Build UI
        self._build_ui()
    
    def _setup_style(self):
        """Setup ttk style configuration"""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#0c1217")
        style.configure("TLabel", background="#0c1217", foreground="#e8eef4")
        style.configure("TButton", background="#152232", foreground="#e8eef4")
        style.configure("Danger.TButton", background="#6b1a1a", foreground="#ffffff")
        style.configure("Success.TButton", background="#1a6b1a", foreground="#ffffff")
        style.configure("Warning.TButton", background="#ffd43b", foreground="#000000")
        style.map("TButton", background=[("active", "#1a2a3d")])
        return style
    
    def _build_ui(self):
        """Build complete UI structure"""
        self._build_connection_panel()
        self._build_status_panel()
        self._build_speed_panel()
        self._build_main_content()
    
    def _build_connection_panel(self):
        """Build connection control panel"""
        conn_frame = ttk.Frame(self.parent, padding=10)
        conn_frame.pack(fill="x")
        
        # Port selection
        ttk.Label(conn_frame, text="Port").grid(row=0, column=0, sticky="w")
        self.port_combo = ttk.Combobox(conn_frame, width=35, state="readonly")
        self.port_combo.grid(row=0, column=1, padx=6)
        
        # Refresh button
        refresh_btn = ttk.Button(conn_frame, text="Refresh")
        refresh_btn.grid(row=0, column=2, padx=6)
        
        # Baud rate selection
        ttk.Label(conn_frame, text="Baud").grid(row=0, column=3, sticky="e")
        self.baud_combo = ttk.Combobox(conn_frame, 
                                       values=["9600","115200","57600","38400","230400"], 
                                       width=10, state="readonly")
        self.baud_combo.grid(row=0, column=4, padx=6)
        
        # Connection buttons
        self.btn_connect = ttk.Button(conn_frame, text="Connect", style="Success.TButton")
        self.btn_connect.grid(row=0, column=5, padx=(10,0))
        
        self.btn_disconnect = ttk.Button(conn_frame, text="Disconnect", style="Danger.TButton")
        self.btn_disconnect.grid(row=0, column=6, padx=(10,0))
        
        # Bluetooth connection section - Second row
        bt_frame = ttk.Frame(conn_frame)
        bt_frame.grid(row=1, column=0, columnspan=9, sticky="w", pady=(5,0))
        
        ttk.Label(bt_frame, text="Bluetooth:").pack(side="left")
        
        self.bluetooth_combo = ttk.Combobox(bt_frame, width=30, state="readonly")
        self.bluetooth_combo.pack(side="left", padx=(5,0))
        
        self.btn_bluetooth_scan = ttk.Button(bt_frame, text="Scan", style="Warning.TButton", width=8)
        self.btn_bluetooth_scan.pack(side="left", padx=(5,0))
        
        self.btn_bluetooth_connect = ttk.Button(bt_frame, text="BT Connect", style="Success.TButton", width=10)
        self.btn_bluetooth_connect.pack(side="left", padx=(5,0))
        
        self.btn_bluetooth_disconnect = ttk.Button(bt_frame, text="BT Disconnect", style="Danger.TButton", width=12)
        self.btn_bluetooth_disconnect.pack(side="left", padx=(5,0))
        
        # Bluetooth status indicator
        self.bluetooth_status = ttk.Label(bt_frame, text="❓ Bluetooth", foreground="#ffd43b")
        self.bluetooth_status.pack(side="left", padx=(10,0))
        
        # Store refresh button reference
        self.refresh_btn = refresh_btn
    
    def _build_status_panel(self):
        """Build status indicator panel"""
        status_frame = ttk.Frame(self.parent, padding=(10,0,10,10))
        status_frame.pack(fill="x")
        
        self.status_label = ttk.Label(status_frame, text="Status: Disconnected", foreground="#ff6b6b")
        self.status_label.pack(side="left")
        
        # Connection quality indicator
        self.connection_quality = ttk.Label(status_frame, text="", foreground="#51cf66")
        self.connection_quality.pack(side="right")
    
    def _build_speed_panel(self):
        """Build speed control panel"""
        speed_frame = ttk.Frame(self.parent, padding=(10,0,10,10))
        speed_frame.pack(fill="x")
        
        ttk.Label(speed_frame, text="Speed").pack(side="left")
        
        self.speed_value = ttk.Label(speed_frame, text="150")
        self.speed_value.pack(side="left", padx=6)
        
        self.speed_scale = ttk.Scale(speed_frame, from_=0, to=255, orient="horizontal")
        self.speed_scale.pack(side="left", fill="x", expand=True, padx=8)
        
        # Speed control buttons
        speed_control_frame = ttk.Frame(speed_frame)
        speed_control_frame.pack(side="left", padx=6)
        
        self.btn_send_speed = ttk.Button(speed_control_frame, text="Send Speed", width=10)
        self.btn_send_speed.pack(side="left", padx=2)
        
        self.btn_speed_inc = ttk.Button(speed_control_frame, text="+", width=3)
        self.btn_speed_inc.pack(side="left", padx=1)
        
        self.btn_speed_dec = ttk.Button(speed_control_frame, text="-", width=3)
        self.btn_speed_dec.pack(side="left", padx=1)
    
    def _build_main_content(self):
        """Build main content area with 2-column layout"""
        main_content = ttk.Frame(self.parent, padding=10)
        main_content.pack(fill="both", expand=True)
        
        # Left Column: Control and Monitor
        self.left_column = ttk.Frame(main_content)
        self.left_column.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self._build_control_section()
        self._build_hardware_check_section()
        self._build_motor_test_section()
        self._build_hardware_status_section()
        
        # Right Column: Log and Log Controls
        self.right_column = ttk.Frame(main_content)
        self.right_column.pack(side="right", fill="both", expand=True)
        
        self._build_log_section()
    
    def _build_control_section(self):
        """Build 4W Kit control section"""
        control_frame = ttk.Frame(self.left_column, padding=(0,0,0,10))
        control_frame.pack()
        
        ttk.Label(control_frame, text="4W Kit Control", font=("Arial", 14, "bold")).pack(pady=(0,10))
        
        # Direction control grid
        grid = ttk.Frame(control_frame)
        grid.pack()
        
        # 3x3 control grid
        self._create_control_button(grid, "", None, row=0, col=0)
        self._create_control_button(grid, "전진 (W)", "F", row=0, col=1)
        self._create_control_button(grid, "", None, row=0, col=2)
        
        self._create_control_button(grid, "수평좌 (Q)", "SL", row=1, col=0)
        self._create_control_button(grid, "정지 (Space)", "S", row=1, col=1, style="Danger.TButton")
        self._create_control_button(grid, "수평우 (E)", "SR", row=1, col=2)
        
        self._create_control_button(grid, "좌 (A)", "L", row=2, col=0)
        self._create_control_button(grid, "후진 (S)", "B", row=2, col=1)
        self._create_control_button(grid, "우 (D)", "R", row=2, col=2)
        
        # Additional motor control buttons
        extra_control_frame = ttk.Frame(control_frame)
        extra_control_frame.pack(pady=(10,0))
        
        extra_buttons = [
            ("Motor Test", "MOTOR_TEST"),
            ("Help", "HELP"), 
            ("Status", "STATUS"),
            ("Ping", "PING")
        ]
        
        # Enhanced 명령 버튼들 (새로운 행) - 미지원 기능 제거
        enhanced_buttons = [
            ("System Diag", "D"),
            ("Conn Quality", "C"), 
            ("Statistics", "Q")
        ]
        
        for i, (text, cmd) in enumerate(extra_buttons):
            btn = ttk.Button(extra_control_frame, text=text, width=12)
            btn.pack(side="left", padx=4)
            setattr(self, f"btn_{cmd.lower().replace(' ', '_')}", btn)
        
        # Enhanced 명령 버튼 행 추가
        enhanced_control_frame = ttk.Frame(control_frame)
        enhanced_control_frame.pack(pady=(5,0))
        
        for i, (text, cmd) in enumerate(enhanced_buttons):
            btn = ttk.Button(enhanced_control_frame, text=text, width=12, style="Warning.TButton")
            btn.pack(side="left", padx=4)
            setattr(self, f"btn_{cmd.lower().replace(' ', '_').replace('_', '')}", btn)
    
    def _create_control_button(self, parent, text, command, row, col, style="TButton", width=12):
        """Create a control button with consistent styling"""
        if text:
            btn = ttk.Button(parent, text=text, style=style, width=width)
            btn.grid(row=row, column=col, padx=4, pady=4)
            setattr(self, f"btn_{command.lower() if command else 'empty'}", btn)
    
    def _build_hardware_check_section(self):
        """Build hardware check section"""
        hw_check_frame = ttk.Frame(self.left_column, padding=(0,20,0,0))
        hw_check_frame.pack(fill="x")
        
        ttk.Label(hw_check_frame, text="Hardware Check", font=("Arial", 12, "bold")).pack(pady=(0,10))
        
        # Hardware check buttons in a grid layout
        hw_check_grid = ttk.Frame(hw_check_frame)
        hw_check_grid.pack()
        
        # First row
        hw_buttons_row1 = [
            ("Check STM32", "check_stm32"),
            ("Check CH340", "check_ch340"),
            ("Check Motors", "check_motors")
        ]
        
        for i, (text, cmd) in enumerate(hw_buttons_row1):
            btn = ttk.Button(hw_check_grid, text=text, width=15)
            btn.grid(row=0, column=i, padx=5, pady=2)
            setattr(self, f"btn_{cmd}", btn)
        
        # Second row
        hw_buttons_row2 = [
            ("Check All", "check_all_hardware", "Success.TButton"),
            ("상세 연결 점검", "check_connection_status", "Success.TButton"),
            ("STM32 연결 리셋", "reset_stm32_connection", "Danger.TButton")
        ]
        
        for i, (text, cmd, style) in enumerate(hw_buttons_row2):
            btn = ttk.Button(hw_check_grid, text=text, style=style, width=15)
            btn.grid(row=1, column=i, padx=5, pady=2)
            setattr(self, f"btn_{cmd}", btn)
        
        # Advanced diagnostic buttons
        hw_buttons_row3 = [
            ("UART 신호 테스트", "test_uart_signals"),
            ("연결 품질 측정", "measure_connection_quality"),
            ("펌웨어 진단", "diagnose_firmware")
        ]
        
        for i, (text, cmd) in enumerate(hw_buttons_row3):
            btn = ttk.Button(hw_check_grid, text=text, width=15)
            btn.grid(row=2, column=i, padx=5, pady=2)
            setattr(self, f"btn_{cmd}", btn)
        
        # PS2 and Bluetooth diagnostic buttons (new row) - 미지원 기능 제거
        hw_buttons_row4 = [
            ("PS2 회로 점검", "check_ps2_circuit"),
            ("Bluetooth 상태", "check_bluetooth_status")
        ]
        
        for i, (text, cmd) in enumerate(hw_buttons_row4):
            btn = ttk.Button(hw_check_grid, text=text, width=15)
            btn.grid(row=3, column=i, padx=5, pady=2)
            setattr(self, f"btn_{cmd}", btn)
    
    def _build_motor_test_section(self):
        """Build individual motor test section"""
        motor_test_frame = ttk.Frame(self.left_column, padding=(0,20,0,0))
        motor_test_frame.pack(fill="x")
        
        ttk.Label(motor_test_frame, text="Motor LED Test", font=("Arial", 12, "bold")).pack(pady=(0,10))
        
        # Motor LED test buttons in a 2x2 grid
        motor_test_grid = ttk.Frame(motor_test_frame)
        motor_test_grid.pack()
        
        # First row: FL, FR
        self.btn_motor_fl = ttk.Button(motor_test_grid, text="FL", width=8)
        self.btn_motor_fl.grid(row=0, column=0, padx=5, pady=2)
        
        self.btn_motor_fr = ttk.Button(motor_test_grid, text="FR", width=8)
        self.btn_motor_fr.grid(row=0, column=1, padx=5, pady=2)
        
        # Second row: RL, RR
        self.btn_motor_rl = ttk.Button(motor_test_grid, text="RL", width=8)
        self.btn_motor_rl.grid(row=1, column=0, padx=5, pady=2)
        
        self.btn_motor_rr = ttk.Button(motor_test_grid, text="RR", width=8)
        self.btn_motor_rr.grid(row=1, column=1, padx=5, pady=2)
        
        # Motor control mode
        motor_mode_frame = ttk.Frame(motor_test_frame)
        motor_mode_frame.pack(pady=(10,0))
        
        ttk.Label(motor_mode_frame, text="Motor Mode:").pack(side="left")
        self.motor_mode_var = tk.StringVar(value="NORMAL")
        motor_mode_combo = ttk.Combobox(motor_mode_frame, textvariable=self.motor_mode_var,
                                       values=["NORMAL", "TEST", "CALIBRATION"], width=12, state="readonly")
        motor_mode_combo.pack(side="left", padx=5)
        self.motor_mode_combo = motor_mode_combo
    
    def _build_hardware_status_section(self):
        """Build hardware status display section"""
        status_display_frame = ttk.Frame(self.left_column, padding=(0,20,0,0))
        status_display_frame.pack(fill="x")
        
        ttk.Label(status_display_frame, text="Hardware Status", font=("Arial", 12, "bold")).pack(pady=(0,10))
        
        # Status grid - 2x2 layout
        status_grid = ttk.Frame(status_display_frame)
        status_grid.pack()
        
        # STM32 Status
        stm32_frame = ttk.Frame(status_grid, relief="groove", borderwidth=2)
        stm32_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        ttk.Label(stm32_frame, text="STM32", font=("Arial", 9, "bold")).pack(pady=(3,1))
        self.stm32_status = ttk.Label(stm32_frame, text="❓", font=("Arial", 16))
        self.stm32_status.pack(pady=(0,3))
        
        # CH340 Status
        ch340_frame = ttk.Frame(status_grid, relief="groove", borderwidth=2)
        ch340_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
        ttk.Label(ch340_frame, text="CH340", font=("Arial", 9, "bold")).pack(pady=(3,1))
        self.ch340_status = ttk.Label(ch340_frame, text="❓", font=("Arial", 20))
        self.ch340_status.pack(pady=(0,3))
        
        # 4W Motors Status
        motors_frame = ttk.Frame(status_grid, relief="groove", borderwidth=2)
        motors_frame.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        ttk.Label(motors_frame, text="4W Motors", font=("Arial", 9, "bold")).pack(pady=(3,1))
        self.motors_status = ttk.Label(motors_frame, text="❓", font=("Arial", 16))
        self.motors_status.pack(pady=(0,3))
        
        # Connection Quality Status
        quality_frame = ttk.Frame(status_grid, relief="groove", borderwidth=2)
        quality_frame.grid(row=1, column=1, padx=5, pady=5, sticky="nsew")
        ttk.Label(quality_frame, text="Connection", font=("Arial", 9, "bold")).pack(pady=(3,1))
        self.connection_status = ttk.Label(quality_frame, text="❓", font=("Arial", 16))
        self.connection_status.pack(pady=(0,3))
        
        # Enhanced Status Information Panel
        enhanced_status_frame = ttk.LabelFrame(self.left_column, text="Enhanced Status", padding=10)
        enhanced_status_frame.pack(fill="x", pady=(15,0))
        
        # Enhanced status grid (2x3)
        enhanced_grid = ttk.Frame(enhanced_status_frame)
        enhanced_grid.pack(fill="x")
        
        for i in range(3):
            enhanced_grid.columnconfigure(i, weight=1)
        for i in range(2):
            enhanced_grid.rowconfigure(i, weight=1)
            
        # System Health
        system_frame = ttk.Frame(enhanced_grid, relief="groove", borderwidth=2)
        system_frame.grid(row=0, column=0, padx=3, pady=3, sticky="nsew")
        ttk.Label(system_frame, text="System Health", font=("Arial", 8, "bold")).pack(pady=(2,1))
        self.system_health_label = ttk.Label(system_frame, text="❓ Unknown", font=("Arial", 12))
        self.system_health_label.pack(pady=(0,2))
        
        # Firmware Uptime 
        uptime_frame = ttk.Frame(enhanced_grid, relief="groove", borderwidth=2)
        uptime_frame.grid(row=0, column=1, padx=3, pady=3, sticky="nsew")
        ttk.Label(uptime_frame, text="Uptime", font=("Arial", 8, "bold")).pack(pady=(2,1))
        self.uptime_label = ttk.Label(uptime_frame, text="00:00:00", font=("Arial", 12))
        self.uptime_label.pack(pady=(0,2))
        
        # Command Count
        cmd_count_frame = ttk.Frame(enhanced_grid, relief="groove", borderwidth=2)
        cmd_count_frame.grid(row=0, column=2, padx=3, pady=3, sticky="nsew")
        ttk.Label(cmd_count_frame, text="Commands", font=("Arial", 8, "bold")).pack(pady=(2,1))
        self.command_count_label = ttk.Label(cmd_count_frame, text="0", font=("Arial", 12))
        self.command_count_label.pack(pady=(0,2))
        
        # Success Rate
        success_frame = ttk.Frame(enhanced_grid, relief="groove", borderwidth=2)
        success_frame.grid(row=1, column=0, padx=3, pady=3, sticky="nsew")
        ttk.Label(success_frame, text="Success Rate", font=("Arial", 8, "bold")).pack(pady=(2,1))
        self.success_rate_label = ttk.Label(success_frame, text="100.0%", font=("Arial", 12))
        self.success_rate_label.pack(pady=(0,2))
        
        # Error Count
        error_count_frame = ttk.Frame(enhanced_grid, relief="groove", borderwidth=2)
        error_count_frame.grid(row=1, column=1, padx=3, pady=3, sticky="nsew")
        ttk.Label(error_count_frame, text="Errors", font=("Arial", 8, "bold")).pack(pady=(2,1))
        self.error_count_label = ttk.Label(error_count_frame, text="0", font=("Arial", 12))
        self.error_count_label.pack(pady=(0,2))
        
        # Active Motors
        active_motors_frame = ttk.Frame(enhanced_grid, relief="groove", borderwidth=2)
        active_motors_frame.grid(row=1, column=2, padx=3, pady=3, sticky="nsew")
        ttk.Label(active_motors_frame, text="Active Motors", font=("Arial", 8, "bold")).pack(pady=(2,1))
        self.active_motors_label = ttk.Label(active_motors_frame, text="0/4", font=("Arial", 12))
        self.active_motors_label.pack(pady=(0,2))
        
        # Enhanced 기능 버튼들
        enhanced_buttons_frame = ttk.Frame(enhanced_status_frame)
        enhanced_buttons_frame.pack(fill="x", pady=(10,0))
        
        # 통계 보기 버튼
        self.btn_show_statistics = ttk.Button(enhanced_buttons_frame, text="📊 Show Statistics", 
                                            style="Success.TButton", width=20)
        self.btn_show_statistics.pack(side="left", padx=(0,5))
        
        # 로그 저장 버튼
        self.btn_save_enhanced_log = ttk.Button(enhanced_buttons_frame, text="💾 Save Enhanced Log", 
                                              style="Info.TButton", width=20)
        self.btn_save_enhanced_log.pack(side="left", padx=5)
    
    def _build_log_section(self):
        """Build log section"""
        # Log header
        log_header = ttk.Frame(self.right_column)
        log_header.pack(fill="x", pady=(0,5))
        ttk.Label(log_header, text="Communication Log", font=("Arial", 14, "bold")).pack(side="left")
        
        # Log control buttons
        log_controls = ttk.Frame(log_header)
        log_controls.pack(side="right")
        
        log_control_buttons = [
            ("Test Commands", "test_raw_commands", 12),
            ("Clear", "clear_log", 8),
            ("Debug", "toggle_debug", 8)
        ]
        
        for text, cmd, width in log_control_buttons:
            btn = ttk.Button(log_controls, text=text, width=width)
            btn.pack(side="right", padx=(0,5))
            setattr(self, f"btn_{cmd}", btn)
        
        # Log area
        self.logbox = tk.Text(self.right_column, height=30, bg="#0b1117", fg="#e8eef4", insertbackground="#e8eef4")
        self.logbox.pack(fill="both", expand=True)
        self.logbox.tag_configure("ts", foreground="#a3c9ff")
        self.logbox.tag_configure("error", foreground="#ff6b6b")
        self.logbox.tag_configure("success", foreground="#51cf66")
        self.logbox.tag_configure("warning", foreground="#ffd43b")
        self.logbox.tag_configure("debug", foreground="#ffa500")
        
        # Log control buttons at bottom
        log_bottom_controls = ttk.Frame(self.right_column, padding=(0,10,0,0))
        log_bottom_controls.pack(fill="x")
        
        log_bottom_buttons = [
            ("Save Log", "save_log", 10),
            ("Export Log", "export_log", 10),
            ("Clear All", "clear_all_logs", 10)
        ]
        
        for text, cmd, width in log_bottom_buttons:
            btn = ttk.Button(log_bottom_controls, text=text, width=width)
            btn.pack(side="left", padx=(0,5))
            setattr(self, f"btn_{cmd}", btn)
    
    def get_all_buttons(self):
        """Get all button references for event binding"""
        buttons = {}
        for attr_name in dir(self):
            if attr_name.startswith('btn_'):
                buttons[attr_name] = getattr(self, attr_name)
        return buttons
    
    def update_status(self, component, status, text=None):
        """Update status display for hardware components"""
        status_widgets = {
            'stm32': self.stm32_status,
            'ch340': self.ch340_status,
            'motors': self.motors_status,
            'connection': self.connection_status
        }
        
        if component in status_widgets:
            widget = status_widgets[component]
            if text:
                widget.configure(text=text)
            else:
                widget.configure(text=status)
    
    def update_connection_quality(self, quality_text, color):
        """Update connection quality indicator"""
        if hasattr(self, 'connection_quality'):
            self.connection_quality.configure(text=quality_text, foreground=color)
