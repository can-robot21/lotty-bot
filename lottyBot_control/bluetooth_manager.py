# -*- coding: utf-8 -*-
"""
Bluetooth Manager for Lotty 4W Controller
Handles Bluetooth device discovery, connection, and communication
"""

import time
import threading
import serial
from serial.tools import list_ports
from typing import Optional, Callable, Dict, Any, List

# Try to import bluetooth, but handle gracefully if not available
try:
    import bluetooth
    BLUETOOTH_AVAILABLE = True
except ImportError:
    BLUETOOTH_AVAILABLE = False
    bluetooth = None

class BluetoothManager:
    """Bluetooth communication manager for STM32"""
    
    def __init__(self, on_rx_callback: Callable[[str], None]):
        self.on_rx_callback = on_rx_callback
        self.bt_serial: Optional[serial.Serial] = None
        self._rx_thread: Optional[threading.Thread] = None
        self._stop = threading.Event()
        self.connected = False
        self.discovered_devices = []
        
        # Bluetooth configuration
        self.bt_config = {
            'timeout': 3.0,
            'write_timeout': 2.0,
            'baud_rate': 9600,  # Standard for HC-05/06
            'discovery_timeout': 10.0
        }
        
        # Connection status
        self.connection_status = {
            'connected': False,
            'device_name': None,
            'device_address': None,
            'signal_strength': None,
            'last_activity': None
        }
    
    def discover_bluetooth_devices(self) -> List[Dict[str, Any]]:
        """Discover available Bluetooth devices"""
        devices = []
        
        try:
            self._log_info("Bluetooth 장치 검색 중...")
            
            # First, check for Bluetooth serial ports
            bt_ports = self._find_bluetooth_serial_ports()
            for port_info in bt_ports:
                devices.append({
                    'type': 'serial_port',
                    'name': port_info['description'],
                    'address': port_info['device'],
                    'device': port_info['device'],
                    'signal_strength': 'Unknown'
                })
            
            # Try Bluetooth device discovery (requires bluetooth library)
            if BLUETOOTH_AVAILABLE and bluetooth:
                try:
                    nearby_devices = bluetooth.discover_devices(
                        duration=int(self.bt_config['discovery_timeout']),
                        lookup_names=True
                    )
                    
                    for addr, name in nearby_devices:
                        devices.append({
                            'type': 'bluetooth_device',
                            'name': name or f"Device {addr}",
                            'address': addr,
                            'device': addr,
                            'signal_strength': 'Unknown'
                        })
                        
                except Exception as e:
                    self._log_warning(f"Bluetooth discovery failed: {e}")
            else:
                self._log_warning("Bluetooth library not available. Only serial port detection will work.")
            
            self.discovered_devices = devices
            self._log_info(f"발견된 Bluetooth 장치: {len(devices)}개")
            
            return devices
            
        except Exception as e:
            self._log_error(f"Bluetooth 장치 검색 실패: {e}")
            return []
    
    def _find_bluetooth_serial_ports(self) -> List[Dict[str, Any]]:
        """Find Bluetooth serial COM ports"""
        bt_ports = []
        
        for port in list_ports.comports():
            desc = (port.description or "").upper()
            hwid = (port.hwid or "").upper()
            
            # Check for Bluetooth serial port indicators
            if any(keyword in desc for keyword in ["BLUETOOTH", "BT"]):
                bt_ports.append({
                    'device': port.device,
                    'description': port.description,
                    'hwid': port.hwid
                })
        
        return bt_ports
    
    def connect_bluetooth(self, device_info: Dict[str, Any]) -> bool:
        """Connect to Bluetooth device"""
        try:
            self.disconnect_bluetooth()
            
            device_address = device_info.get('address') or device_info.get('device')
            device_name = device_info.get('name', 'Unknown Device')
            
            self._log_info(f"Bluetooth 연결 시도: {device_name} ({device_address})")
            
            # For serial port connections
            if device_info.get('type') == 'serial_port':
                return self._connect_bluetooth_serial(device_address, device_name)
            
            # For direct Bluetooth connections
            elif device_info.get('type') == 'bluetooth_device':
                return self._connect_bluetooth_direct(device_address, device_name)
            
            else:
                self._log_error("알 수 없는 Bluetooth 장치 유형")
                return False
                
        except Exception as e:
            self._log_error(f"Bluetooth 연결 실패: {e}")
            return False
    
    def _connect_bluetooth_serial(self, port: str, device_name: str) -> bool:
        """Connect via Bluetooth serial port"""
        try:
            self.bt_serial = serial.Serial(
                port=port,
                baudrate=self.bt_config['baud_rate'],
                timeout=self.bt_config['timeout'],
                write_timeout=self.bt_config['write_timeout'],
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                xonxoff=False,
                rtscts=False,
                dsrdtr=False
            )
            
            if self._test_bluetooth_connection():
                self._start_bluetooth_reader()
                self._update_connection_status(True, device_name, port)
                self._log_info(f"Bluetooth 연결 성공: {device_name}")
                return True
            else:
                self.bt_serial.close()
                self.bt_serial = None
                return False
                
        except Exception as e:
            self._log_error(f"Bluetooth serial 연결 실패: {e}")
            return False
    
    def _connect_bluetooth_direct(self, address: str, device_name: str) -> bool:
        """Connect directly to Bluetooth device (not implemented)"""
        self._log_warning("직접 Bluetooth 연결은 구현되지 않음. Serial port 연결을 사용하세요.")
        return False
    
    def _test_bluetooth_connection(self) -> bool:
        """Test Bluetooth connection"""
        if not self.bt_serial or not self.bt_serial.is_open:
            return False
        
        try:
            # Send test command
            test_cmd = "?\n"
            self.bt_serial.write(test_cmd.encode('utf-8'))
            self.bt_serial.flush()
            
            # Wait for response
            start_time = time.time()
            while time.time() - start_time < 2.0:
                if self.bt_serial.in_waiting > 0:
                    response = self.bt_serial.read(self.bt_serial.in_waiting)
                    if response:
                        self._log_info(f"Bluetooth 테스트 응답: {response}")
                        return True
                time.sleep(0.1)
            
            # Even without response, if port is accessible, consider connected
            return True
            
        except Exception as e:
            self._log_error(f"Bluetooth 연결 테스트 실패: {e}")
            return False
    
    def _start_bluetooth_reader(self):
        """Start Bluetooth reader thread"""
        self._stop.clear()
        self._rx_thread = threading.Thread(target=self._bluetooth_reader_loop, daemon=True)
        self._rx_thread.start()
    
    def _bluetooth_reader_loop(self):
        """Bluetooth data reader loop"""
        buf = b""
        
        while not self._stop.is_set():
            try:
                if not self.bt_serial or not self.bt_serial.is_open:
                    break
                
                data = self.bt_serial.read(64)
                if data:
                    buf += data
                    self._update_connection_status(activity=True)
                    
                    # Process complete lines
                    while b"\n" in buf or b"\r" in buf:
                        for end_char in [b"\n", b"\r\n", b"\r"]:
                            if end_char in buf:
                                line, buf = buf.split(end_char, 1)
                                line = line.rstrip(b"\r\n")
                                if line:
                                    decoded_line = line.decode(errors="replace")
                                    self.on_rx_callback(f"BT< {decoded_line}")
                                break
                    
                    # Buffer overflow protection
                    if len(buf) > 1024:
                        buf = buf[-512:]
                else:
                    time.sleep(0.01)
                    
            except Exception as e:
                self._log_error(f"Bluetooth 수신 오류: {e}")
                time.sleep(0.1)
        
        self._log_info("Bluetooth reader 스레드 종료")
    
    def send_bluetooth_command(self, command: str) -> bool:
        """Send command via Bluetooth"""
        if not self.bt_serial or not self.bt_serial.is_open:
            self._log_error("Bluetooth가 연결되지 않음")
            return False
        
        try:
            if not command.endswith('\n'):
                command += '\n'
            
            encoded_cmd = command.encode('utf-8')
            bytes_written = self.bt_serial.write(encoded_cmd)
            self.bt_serial.flush()
            
            if bytes_written == len(encoded_cmd):
                self.on_rx_callback(f"BT> {command.strip()}")
                self._update_connection_status(activity=True)
                return True
            else:
                self._log_error(f"Bluetooth 명령 전송 불완전: {bytes_written}/{len(encoded_cmd)}")
                return False
                
        except Exception as e:
            self._log_error(f"Bluetooth 명령 전송 실패: {e}")
            return False
    
    def disconnect_bluetooth(self):
        """Disconnect Bluetooth connection"""
        self._stop.set()
        
        if self._rx_thread and self._rx_thread.is_alive():
            self._rx_thread.join(timeout=1.0)
        
        try:
            if self.bt_serial and self.bt_serial.is_open:
                self.bt_serial.close()
        except Exception:
            pass
        
        self.bt_serial = None
        self._update_connection_status(False)
        self._log_info("Bluetooth 연결 해제됨")
    
    def get_bluetooth_status(self) -> Dict[str, Any]:
        """Get current Bluetooth connection status"""
        return {
            'connected': self.connected,
            'device_name': self.connection_status['device_name'],
            'device_address': self.connection_status['device_address'],
            'last_activity': self.connection_status['last_activity'],
            'discovered_devices_count': len(self.discovered_devices)
        }
    
    def check_bluetooth_connection(self) -> bool:
        """Check if Bluetooth connection is still active"""
        if not self.bt_serial or not self.bt_serial.is_open:
            return False
        
        try:
            # Send ping command
            if self.send_bluetooth_command("?"):
                return True
            else:
                return False
        except Exception:
            return False
    
    def _update_connection_status(self, connected: bool = None, device_name: str = None, 
                                device_address: str = None, activity: bool = False):
        """Update connection status"""
        if connected is not None:
            self.connected = connected
            self.connection_status['connected'] = connected
        
        if device_name:
            self.connection_status['device_name'] = device_name
        
        if device_address:
            self.connection_status['device_address'] = device_address
        
        if activity:
            self.connection_status['last_activity'] = time.time()
    
    def _log_info(self, message: str):
        """Log info message"""
        self.on_rx_callback(f"[BT-INFO] {message}")
    
    def _log_warning(self, message: str):
        """Log warning message"""
        self.on_rx_callback(f"[BT-WARNING] {message}")
    
    def _log_error(self, message: str):
        """Log error message"""
        self.on_rx_callback(f"[BT-ERROR] {message}")