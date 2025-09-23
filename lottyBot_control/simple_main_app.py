# -*- coding: utf-8 -*-
"""
Simple Lotty 4W Controller - 단순화된 메인 애플리케이션
회로 안정성을 위한 최소한의 기능만 포함
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import time
import threading
import csv
from typing import Dict, Any

from simple_stm32_manager import SimpleSTM32Manager

class SimpleLottyControllerApp(tk.Tk):
    """단순화된 Lotty 4W Controller 메인 애플리케이션"""
    
    def __init__(self):
        super().__init__()
        self.title("Lotty 4W Controller - Simple")
        self.geometry("1000x700")  # 더 작은 창 크기
        self.configure(bg="#0c1217")
        
        # 최소 창 크기 설정
        self.minsize(800, 600)
        
        # 애플리케이션 상태
        self.connected = False
        self.port_var = tk.StringVar()
        self.baud_var = tk.StringVar(value="115200")  # 펌웨어 v2.0에서 115200 baud로 변경
        self.speed_var = tk.IntVar(value=150)
        
        # STM32 관리자 초기화
        self.stm32_manager = SimpleSTM32Manager(self.on_rx_line)
        
        # UI 구성
        self._setup_ui()
        self._bind_events()
        
        # 초기화
        self._refresh_ports()
        self.log("Ready. Select port and press Connect.", "info")
        self.log("Simple mode - 최소한의 리소스 사용", "info")
    
    def _setup_ui(self):
        """UI 구성 (단순화)"""
        # 메인 프레임
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 연결 패널
        self._build_connection_panel(main_frame)
        
        # 상태 패널
        self._build_status_panel(main_frame)
        
        # 속도 제어 패널
        self._build_speed_panel(main_frame)
        
        # 제어 패널
        self._build_control_panel(main_frame)
        
        # 로그 패널
        self._build_log_panel(main_frame)
    
    def _build_connection_panel(self, parent):
        """연결 제어 패널"""
        conn_frame = ttk.LabelFrame(parent, text="Connection", padding=10)
        conn_frame.pack(fill="x", pady=(0, 10))
        
        # 포트 선택
        ttk.Label(conn_frame, text="Port:").grid(row=0, column=0, sticky="w")
        self.port_combo = ttk.Combobox(conn_frame, textvariable=self.port_var, width=30, state="readonly")
        self.port_combo.grid(row=0, column=1, padx=5)
        
        # 새로고침 버튼
        self.refresh_btn = ttk.Button(conn_frame, text="Refresh", command=self._refresh_ports)
        self.refresh_btn.grid(row=0, column=2, padx=5)
        
        # 보드레이트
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
    
    def _build_status_panel(self, parent):
        """상태 표시 패널"""
        status_frame = ttk.LabelFrame(parent, text="Hardware Status", padding=10)
        status_frame.pack(fill="x", pady=(0, 10))
        
        # 상태 그리드
        status_grid = ttk.Frame(status_frame)
        status_grid.pack()
        
        # STM32 상태
        ttk.Label(status_grid, text="STM32:").grid(row=0, column=0, sticky="w")
        self.stm32_status = ttk.Label(status_grid, text="❓", font=("Arial", 16))
        self.stm32_status.grid(row=0, column=1, padx=10)
        
        # 모터 상태
        ttk.Label(status_grid, text="Motors:").grid(row=0, column=2, sticky="w")
        self.motors_status = ttk.Label(status_grid, text="❓", font=("Arial", 16))
        self.motors_status.grid(row=0, column=3, padx=10)
        
        # 연결 품질
        ttk.Label(status_grid, text="Connection:").grid(row=0, column=4, sticky="w")
        self.connection_status = ttk.Label(status_grid, text="❓", font=("Arial", 16))
        self.connection_status.grid(row=0, column=5, padx=10)
    
    def _build_speed_panel(self, parent):
        """속도 제어 패널"""
        speed_frame = ttk.LabelFrame(parent, text="Speed Control", padding=10)
        speed_frame.pack(fill="x", pady=(0, 10))
        
        # 속도 슬라이더
        ttk.Label(speed_frame, text="Speed:").pack(side="left")
        self.speed_value = ttk.Label(speed_frame, text="150")
        self.speed_value.pack(side="left", padx=5)
        
        self.speed_scale = ttk.Scale(speed_frame, from_=0, to=255, orient="horizontal", 
                                    command=self._on_speed_change)
        self.speed_scale.pack(side="left", fill="x", expand=True, padx=10)
        self.speed_scale.set(150)
        
        # 속도 제어 버튼들
        self.btn_send_speed = ttk.Button(speed_frame, text="Send Speed", command=self._send_speed)
        self.btn_send_speed.pack(side="left", padx=5)
        
        self.btn_speed_inc = ttk.Button(speed_frame, text="+", width=3, command=self._increase_speed)
        self.btn_speed_inc.pack(side="left", padx=2)
        
        self.btn_speed_dec = ttk.Button(speed_frame, text="-", width=3, command=self._decrease_speed)
        self.btn_speed_dec.pack(side="left", padx=2)
    
    def _build_control_panel(self, parent):
        """4W 키트 제어 패널"""
        control_frame = ttk.LabelFrame(parent, text="4W Kit Control", padding=10)
        control_frame.pack(fill="x", pady=(0, 10))
        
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
        # 연결 이벤트는 이미 위에서 바인딩됨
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
            
            # 하드웨어 상태 업데이트
            self.stm32_status.configure(text="✅")
            self.log(f"Connected to {port} @ {baud}", "success")
            
            # 자동 STM32 상태 확인
            self.after(1000, self._check_stm32)
        else:
            self.connected = False
            self.status_label.configure(text="Status: Connection Failed", foreground="#ff6b6b")
            self.btn_connect.configure(state="normal")
            self.log(f"Connection failed to {port}", "error")
    
    def _disconnect(self):
        """연결 해제"""
        self.stm32_manager.disconnect()
        self.connected = False
        
        # UI 상태 업데이트
        self.status_label.configure(text="Status: Disconnected", foreground="#ff6b6b")
        self.btn_connect.configure(state="normal")
        self.btn_disconnect.configure(state="disabled")
        
        # 하드웨어 상태 리셋
        self.stm32_status.configure(text="❓")
        self.motors_status.configure(text="❓")
        self.connection_status.configure(text="❓")
        
        self.log("Disconnected", "warning")
    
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
    
    def _increase_speed(self):
        """속도 증가"""
        current_speed = self.speed_var.get()
        new_speed = min(255, current_speed + 10)
        self.speed_var.set(new_speed)
        self.speed_scale.set(new_speed)
        self.speed_value.configure(text=str(new_speed))
    
    def _decrease_speed(self):
        """속도 감소"""
        current_speed = self.speed_var.get()
        new_speed = max(0, current_speed - 10)
        self.speed_var.set(new_speed)
        self.speed_scale.set(new_speed)
        self.speed_value.configure(text=str(new_speed))
    
    def _send_command(self, command: str) -> bool:
        """명령 전송"""
        if not self.connected:
            self.log(f"Cannot send {command}: Not connected", "warning")
            return False
        
        return self.stm32_manager.send_command(command)
    
    def _check_stm32(self):
        """STM32 상태 확인"""
        if not self.connected:
            return
        
        def check_thread():
            try:
                status = self.stm32_manager.check_stm32_status()
                
                # 메인 스레드에서 UI 업데이트
                self.after(0, self._update_stm32_status, status)
                
            except Exception as e:
                self.after(0, lambda: self.log(f"STM32 check error: {e}", "error"))
                self.after(0, lambda: self.stm32_status.configure(text="❌"))
        
        threading.Thread(target=check_thread, daemon=True).start()
    
    def _update_stm32_status(self, status: Dict[str, Any]):
        """STM32 상태 업데이트"""
        if status['status'] == 'responding':
            self.stm32_status.configure(text="✅")
            self.log("STM32: Responding", "success")
        else:
            self.stm32_status.configure(text="❌")
            self.log("STM32: No response", "error")
    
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
            if self.stm32_manager:
                self.stm32_manager.close()
        except Exception:
            pass
        super().destroy()

if __name__ == "__main__":
    try:
        app = SimpleLottyControllerApp()
        app.mainloop()
    except Exception as e:
        print(f"Error starting application: {e}")
        input("Press Enter to exit...")
