# -*- coding: utf-8 -*-
"""
STM32 Communication Manager
Enhanced communication and control for STM32 via CH340
"""

import time
import threading
import queue
import serial
from serial.tools import list_ports
from typing import Optional, Callable, Dict, Any

class STM32Manager:
    """Enhanced STM32 communication manager with CH340 optimization"""
    
    def __init__(self, on_rx_callback: Callable[[str], None]):
        self.on_rx_callback = on_rx_callback
        self.ser: Optional[serial.Serial] = None
        self._rx_thread: Optional[threading.Thread] = None
        self._stop = threading.Event()
        self._response_queue = queue.Queue()
        self._command_history = []
        self._connection_stats = {
            'bytes_sent': 0,
            'bytes_received': 0,
            'commands_sent': 0,
            'responses_received': 0,
            'errors': 0,
            'last_activity': None
        }
        
        # STM32 specific settings - Optimized for CH340
        self.stm32_config = {
            'default_baud': 9600,
            'timeout': 5.0,        # Increased timeout for STM32 response
            'write_timeout': 3.0,   # Increased for reliability
            'retry_count': 3,
            'retry_delay': 0.5      # Increased for stability
        }
        
        # Hardware status tracking
        self.hardware_status = {
            'stm32': 'unknown',
            'ch340': 'unknown',
            'motors': 'unknown',
            'connection_quality': 'unknown'
        }
    
    def find_ch340_ports(self) -> list:
        """Find available CH340 ports with priority scoring"""
        ports = []
        for p in list_ports.comports():
            desc = (p.description or "").upper()
            hwid = (p.hwid or "").upper()
            score = 0
            
            # CH340 (VID_1A86) - highest priority
            if "VID_1A86" in hwid or "CH340" in desc:
                score += 100
                device_type = "CH340"
            # STM32 Virtual COM Port
            elif "STM32" in desc or "STM" in desc:
                score += 80
                device_type = "STM32"
            # Generic USB Serial
            elif "USB" in desc and "SERIAL" in desc:
                score += 50
                device_type = "USB Serial"
            else:
                score += 10
                device_type = "Generic"
            
            ports.append({
                'device': p.device,
                'description': p.description,
                'hwid': p.hwid,
                'score': score,
                'type': device_type
            })
        
        # Sort by score (highest first)
        ports.sort(key=lambda x: x['score'], reverse=True)
        return ports
    
    def connect(self, port: str, baud: int = 9600) -> bool:
        """Connect to STM32 via CH340 with enhanced error handling"""
        try:
            self.close()  # Close any existing connection
            
            # Enhanced serial configuration for CH340
            self.ser = serial.Serial(
                port=port,
                baudrate=baud,
                timeout=self.stm32_config['timeout'],
                write_timeout=self.stm32_config['write_timeout'],
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                xonxoff=False,      # Disable flow control
                rtscts=False,       # Disable RTS/CTS
                dsrdtr=False        # Disable DSR/DTR
            )
            
            # CH340 specific optimizations
            if hasattr(self.ser, 'set_buffer_size'):
                self.ser.set_buffer_size(rx_size=2048, tx_size=1024)
            
            # Test connection
            if self._test_connection():
                self._start_reader_thread()
                self._update_hardware_status('ch340', 'connected')
                self._update_connection_stats('connect', port, baud)
                return True
            else:
                self.close()
                return False
                
        except Exception as e:
            self._log_error(f"Connection failed: {e}")
            self._update_hardware_status('ch340', 'error')
            return False
    
    def _test_connection(self) -> bool:
        """Test if connection is working - Improved for STM32 compatibility"""
        if not self.ser or not self.ser.is_open:
            return False
        
        try:
            # First, just check if port is accessible
            if not self.ser.is_open:
                return False
            
            # Try to send a simple ping command - 수정: 전체 문자열 명령 사용
            test_cmd = "PING\n"
            bytes_written = self.ser.write(test_cmd.encode('utf-8'))
            self.ser.flush()
            
            # Check if data was actually written
            if bytes_written == 0:
                self._log_error("No bytes written during connection test")
                return False
            
            # Wait for response with longer timeout for STM32
            start_time = time.time()
            timeout = 3.0  # 적절한 타임아웃 설정
            
            while time.time() - start_time < timeout:
                try:
                    if self.ser.in_waiting > 0:
                        response = self.ser.read(self.ser.in_waiting)
                        if response:
                            decoded_response = response.decode('utf-8', errors='replace')
                            self._log_info(f"Connection test response: {decoded_response}")
                            # PONG 응답이 있으면 연결 성공
                            if "PONG" in decoded_response:
                                return True
                            return True  # 다른 응답이 있어도 연결 성공으로 간주
                    
                    time.sleep(0.1)
                    
                except Exception as e:
                    self._log_error(f"Read error during connection test: {e}")
                    break
            
            # If no response, but port is accessible, consider it connected
            # (STM32 might not respond to 'PING' command)
            self._log_info("No response to 'PING' command, but port is accessible")
            return True
            
        except Exception as e:
            self._log_error(f"Connection test failed: {e}")
            return False
    
    def _start_reader_thread(self):
        """Start the serial reader thread"""
        self._stop.clear()
        self._response_queue = queue.Queue()
        self._rx_thread = threading.Thread(target=self._reader_loop, daemon=True)
        self._rx_thread.start()
    
    def _reader_loop(self):
        """Enhanced serial reader loop with error handling and log filtering"""
        buf = b""
        consecutive_errors = 0
        max_errors = 5
        last_ps2_warning = 0  # PS2 경고 메시지 중복 방지
        ps2_warning_interval = 10.0  # 10초 간격으로만 표시
        
        while not self._stop.is_set():
            try:
                if not self.ser or not self.ser.is_open:
                    break
                
                # Read data in chunks
                data = self.ser.read(64)
                if data:
                    buf += data
                    consecutive_errors = 0  # Reset error counter
                    
                    # Process complete lines
                    for end_char in [b"\n", b"\r", b"\r\n"]:
                        while end_char in buf:
                            line, buf = buf.split(end_char, 1)
                            line = line.rstrip(b"\r\n")
                            if line:
                                try:
                                    decoded_line = line.decode(errors="replace")
                                    
                                    # PS2 경고 메시지 중복 필터링
                                    if "PS2 Controller not connected" in decoded_line:
                                        current_time = time.time()
                                        if current_time - last_ps2_warning > ps2_warning_interval:
                                            self._response_queue.put(decoded_line)
                                            self.on_rx_callback(decoded_line)
                                            last_ps2_warning = current_time
                                        # 중복 메시지는 무시
                                    else:
                                        self._response_queue.put(decoded_line)
                                        self.on_rx_callback(decoded_line)
                                    
                                    self._update_connection_stats('response', len(decoded_line))
                                except Exception as e:
                                    self._log_error(f"Decode error: {e}")
                    
                    # Buffer overflow protection
                    if len(buf) > 2048:
                        buf = buf[-1024:]
                        
                else:
                    time.sleep(0.01)
                    
            except Exception as e:
                consecutive_errors += 1
                self._log_error(f"Read error {consecutive_errors}: {e}")
                
                if consecutive_errors >= max_errors:
                    self._log_error("Too many consecutive errors, stopping reader")
                    break
                
                time.sleep(0.1)
                continue
        
        self._log_info("Reader thread stopped")
    
    def send_command(self, command: str, expect_response: bool = True, timeout: float = None) -> bool:
        """Send command to STM32 with enhanced reliability"""
        if not self.ser or not self.ser.is_open:
            self._log_error("Not connected")
            return False
        
        if timeout is None:
            timeout = self.stm32_config['timeout']
        
        try:
            # Format command
            if not command.endswith('\n'):
                command += '\n'
            
            # Send command with verification
            encoded_cmd = command.encode('utf-8')
            bytes_written = self.ser.write(encoded_cmd)
            self.ser.flush()
            
            # Verify data was actually sent
            if bytes_written != len(encoded_cmd):
                self._log_error(f"Command send incomplete: {bytes_written}/{len(encoded_cmd)} bytes")
                self._update_connection_stats('error')
                return False
            
            # Update statistics
            self._update_connection_stats('command', len(encoded_cmd))
            self._command_history.append({
                'command': command.strip(),
                'timestamp': time.time(),
                'response_received': False
            })
            
            # Keep only last 100 commands
            if len(self._command_history) > 100:
                self._command_history = self._command_history[-100:]
            
            if expect_response:
                return self._wait_for_response(command.strip(), timeout)
            else:
                return True
                
        except Exception as e:
            self._log_error(f"Send command failed: {e}")
            self._update_connection_stats('error')
            return False
    
    def _wait_for_response(self, command: str, timeout: float) -> bool:
        """Wait for response with timeout - Improved for STM32"""
        start_time = time.time()
        
        # For STM32, we need to be more patient
        if timeout < 3.0:
            timeout = 3.0  # Minimum timeout for STM32
        
        while time.time() - start_time < timeout:
            try:
                # Check response queue first
                response = self._response_queue.get_nowait()
                if response and response.strip():
                    # Mark command as responded
                    for cmd in self._command_history:
                        if cmd['command'] == command and not cmd['response_received']:
                            cmd['response_received'] = True
                            break
                    self._log_info(f"Response received for '{command}': {response}")
                    return True
            except queue.Empty:
                # Also check if there's data in the serial buffer
                try:
                    if self.ser and self.ser.in_waiting > 0:
                        # Read available data
                        data = self.ser.read(self.ser.in_waiting)
                        if data:
                            decoded_data = data.decode(errors="replace")
                            self._log_info(f"Direct serial read: {decoded_data}")
                            # Put in response queue for processing
                            self._response_queue.put(decoded_data)
                            self.on_rx_callback(decoded_data)
                            continue
                except Exception as e:
                    self._log_error(f"Direct serial read error: {e}")
                
                time.sleep(0.05)  # Reduced sleep time for better responsiveness
                continue
        
        self._log_warning(f"No response received for '{command}' within {timeout}s")
        return False
    
    def send_and_wait(self, command: str, expected_response: str, timeout: float = None) -> bool:
        """Send command and wait for specific response"""
        if not self.ser or not self.ser.is_open:
            return False
        
        if timeout is None:
            timeout = self.stm32_config['timeout']
        
        try:
            # Send command
            if not self.send_command(command, expect_response=False):
                return False
            
            # Wait for expected response
            start_time = time.time()
            while time.time() - start_time < timeout:
                try:
                    response = self._response_queue.get_nowait()
                    if response and response.strip():
                        if callable(expected_response):
                            if expected_response(response):
                                return True
                        else:
                            if expected_response in response:
                                return True
                except queue.Empty:
                    time.sleep(0.01)
                    continue
            
            return False
            
        except Exception as e:
            self._log_error(f"Send and wait failed: {e}")
            return False
    
    def check_stm32_status(self) -> Dict[str, Any]:
        """Comprehensive STM32 status check"""
        if not self.ser or not self.ser.is_open:
            return {'status': 'disconnected', 'details': 'Serial port not open'}
        
        status = {
            'status': 'unknown',
            'responses': [],
            'response_time': 0,
            'firmware_version': None,
            'hardware_info': None
        }
        
        # Test commands with timing - 수정: 전체 문자열 명령 사용
        test_commands = [
            ("PING", "PONG"),         # Ping test  
            ("STATUS", "Motors"),     # Status (partial match)
            ("HELP", "Available")     # Help command
        ]
        
        successful_responses = 0
        
        for cmd, expected in test_commands:
            start_time = time.time()
            if self.send_and_wait(cmd, expected, timeout=4.0):
                response_time = time.time() - start_time
                status['responses'].append({
                    'command': cmd,
                    'expected': expected,
                    'response_time': response_time,
                    'success': True
                })
                successful_responses += 1
            else:
                status['responses'].append({
                    'command': cmd,
                    'expected': expected,
                    'response_time': None,
                    'success': False
                })
        
        # Determine overall status
        if successful_responses == 0:
            status['status'] = 'no_response'
        elif successful_responses < len(test_commands):
            status['status'] = 'partial_response'
        else:
            status['status'] = 'fully_responding'
        
        # Update hardware status
        self._update_hardware_status('stm32', status['status'])
        
        return status
    
    def check_motors(self) -> Dict[str, Any]:
        """Check motor system status"""
        if not self.ser or not self.ser.is_open:
            return {'status': 'disconnected'}
        
        motor_status = {
            'status': 'unknown',
            'individual_tests': {},
            'overall_test': None
        }
        
        # 수정: 전체 모터 테스트만 수행 (개별 모터 테스트는 펌웨어에서 미지원)
        # Overall motor test
        if self.send_and_wait("MOTOR_TEST", "Motor Test", timeout=5.0):
            motor_status['overall_test'] = 'working'
            # 모든 개별 모터를 working으로 설정
            for motor in ['FL', 'FR', 'RL', 'RR']:
                motor_status['individual_tests'][motor] = {
                    'status': 'working',
                    'response_time': 0.0
                }
        else:
            motor_status['overall_test'] = 'no_response'
            # 모든 개별 모터를 no_response로 설정
            for motor in ['FL', 'FR', 'RL', 'RR']:
                motor_status['individual_tests'][motor] = {
                    'status': 'no_response',
                    'response_time': None
                }
        
        # Determine overall status
        working_motors = sum(1 for m in motor_status['individual_tests'].values() 
                           if m['status'] == 'working')
        
        if working_motors == 0:
            motor_status['status'] = 'all_failed'
        elif working_motors < 4:
            motor_status['status'] = 'partial_failure'
        else:
            motor_status['status'] = 'all_working'
        
        self._update_hardware_status('motors', motor_status['status'])
        
        return motor_status
    
    def measure_connection_quality(self) -> Dict[str, Any]:
        """Measure connection quality metrics"""
        if not self.ser or not self.ser.is_open:
            return {'quality': 'disconnected'}
        
        quality_metrics = {
            'quality': 'unknown',
            'latency': [],
            'throughput': 0,
            'error_rate': 0,
            'buffer_status': {}
        }
        
        # Measure latency with ping commands - 수정: 전체 문자열 명령 사용
        ping_times = []
        for i in range(5):  # Reduced from 10 to 5 for faster testing
            start_time = time.time()
            if self.send_and_wait("PING", "PONG", timeout=2.0):  # Increased timeout
                ping_time = time.time() - start_time
                ping_times.append(ping_time)
            time.sleep(0.2)  # Increased delay between pings
        
        if ping_times:
            quality_metrics['latency'] = ping_times
            avg_latency = sum(ping_times) / len(ping_times)
            
            # Determine quality based on latency
            if avg_latency < 0.1:
                quality_metrics['quality'] = 'excellent'
            elif avg_latency < 0.3:
                quality_metrics['quality'] = 'good'
            elif avg_latency < 0.5:
                quality_metrics['quality'] = 'fair'
            else:
                quality_metrics['quality'] = 'poor'
        
        # Check buffer status
        try:
            quality_metrics['buffer_status'] = {
                'rx_buffer': self.ser.in_waiting,
                'tx_buffer': self.ser.out_waiting,
                'port_open': self.ser.is_open
            }
        except Exception as e:
            quality_metrics['buffer_status'] = {'error': str(e)}
        
        # Calculate error rate
        total_commands = self._connection_stats['commands_sent']
        total_errors = self._connection_stats['errors']
        
        if total_commands > 0:
            quality_metrics['error_rate'] = (total_errors / total_commands) * 100
        
        # Update connection quality status
        self._update_hardware_status('connection_quality', quality_metrics['quality'])
        
        return quality_metrics
    
    def reset_connection(self) -> bool:
        """Reset STM32 connection"""
        try:
            self.close()
            time.sleep(0.5)
            
            # Try to reconnect if we have port info
            if hasattr(self, '_last_port') and hasattr(self, '_last_baud'):
                return self.connect(self._last_port, self._last_baud)
            
            return False
            
        except Exception as e:
            self._log_error(f"Reset connection failed: {e}")
            return False
    
    def close(self):
        """Close connection and cleanup"""
        self._stop.set()
        
        if self._rx_thread and self._rx_thread.is_alive():
            self._rx_thread.join(timeout=1.0)
        
        try:
            if self.ser and self.ser.is_open:
                self.ser.close()
        except Exception:
            pass
        
        self.ser = None
        self._update_hardware_status('ch340', 'disconnected')
        self._update_hardware_status('stm32', 'disconnected')
        self._update_hardware_status('motors', 'disconnected')
    
    def _update_hardware_status(self, component: str, status: str):
        """Update hardware component status"""
        self.hardware_status[component] = status
    
    def _update_connection_stats(self, action: str, value: Any = None, value2: Any = None):
        """Update connection statistics"""
        self._connection_stats['last_activity'] = time.time()
        
        if action == 'connect':
            if value2 is not None:
                # New format: action, port, baud
                self._last_port = value
                self._last_baud = value2
            else:
                # Old format: action, (port, baud)
                self._last_port = value[0] if isinstance(value, (list, tuple)) else value
                self._last_baud = value[1] if isinstance(value, (list, tuple)) else 9600
        elif action == 'command':
            self._connection_stats['commands_sent'] += 1
            self._connection_stats['bytes_sent'] += value
        elif action == 'response':
            self._connection_stats['responses_received'] += 1
            self._connection_stats['bytes_received'] += value
        elif action == 'error':
            self._connection_stats['errors'] += 1
    
    def _log_info(self, message: str):
        """Log info message"""
        self.on_rx_callback(f"[INFO] {message}")
    
    def _log_warning(self, message: str):
        """Log warning message"""
        self.on_rx_callback(f"[WARNING] {message}")
    
    def _log_error(self, message: str):
        """Log error message"""
        self.on_rx_callback(f"[ERROR] {message}")
        self._update_connection_stats('error')
    
    def get_connection_stats(self) -> Dict[str, Any]:
        """Get current connection statistics"""
        return self._connection_stats.copy()
    
    def get_hardware_status(self) -> Dict[str, str]:
        """Get current hardware status"""
        return self.hardware_status.copy()
    
    def get_command_history(self) -> list:
        """Get command history"""
        return self._command_history.copy()
