#!/usr/bin/env python3
"""
STM32F103RCT6 Communication Module
블루투스를 통한 STM32와의 통신을 담당하는 모듈
"""
import serial
import serial.tools.list_ports
import threading
import time
import logging
from typing import Optional, Callable, Dict, Any
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class STM32Command(Enum):
    """STM32 명령어 정의"""
    MOVE_FORWARD = "MOVE_FWD"
    MOVE_BACKWARD = "MOVE_BWD"
    TURN_LEFT = "TURN_L"
    TURN_RIGHT = "TURN_R"
    STOP = "STOP"
    SET_SPEED = "SET_SPD"
    SET_SERVO = "SET_SRV"
    GET_STATUS = "GET_STS"
    GET_SENSOR = "GET_SNS"
    RESET = "RESET"
    EMERGENCY_STOP = "EMG_STOP"

@dataclass
class STM32Status:
    """STM32 상태 정보"""
    battery_level: int = 0
    temperature: float = 0.0
    motor_speed_left: int = 0
    motor_speed_right: int = 0
    servo_angle: int = 90
    distance_sensor: int = 0
    is_moving: bool = False
    error_code: int = 0
    timestamp: float = 0.0

class STM32Communication:
    """STM32 통신 클래스"""
    
    def __init__(self, port: str = None, baudrate: int = 115200):
        self.port = port
        self.baudrate = baudrate
        self.serial_connection: Optional[serial.Serial] = None
        self.is_connected = False
        self.status_callback: Optional[Callable[[STM32Status], None]] = None
        self.read_thread: Optional[threading.Thread] = None
        self.running = False
        
    def find_stm32_port(self) -> Optional[str]:
        """STM32 디바이스 포트 찾기"""
        try:
            ports = serial.tools.list_ports.comports()
            for port in ports:
                # STM32 관련 디바이스 식별
                if any(keyword in port.description.lower() for keyword in 
                       ['stm32', 'stm', 'serial', 'usb']):
                    logger.info(f"Found STM32 device: {port.device} - {port.description}")
                    return port.device
            logger.warning("STM32 device not found")
            return None
        except Exception as e:
            logger.error(f"Error finding STM32 port: {e}")
            return None
    
    def connect(self, port: str = None) -> bool:
        """STM32 연결"""
        try:
            if port:
                self.port = port
            elif not self.port:
                self.port = self.find_stm32_port()
                if not self.port:
                    logger.error("No STM32 port specified or found")
                    return False
            
            self.serial_connection = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=1,
                write_timeout=1
            )
            
            # 연결 확인
            time.sleep(2)
            if self.serial_connection.is_open:
                self.is_connected = True
                self.running = True
                self.start_reading()
                logger.info(f"Connected to STM32 on {self.port}")
                return True
            else:
                logger.error("Failed to open serial connection")
                return False
                
        except Exception as e:
            logger.error(f"Error connecting to STM32: {e}")
            return False
    
    def disconnect(self):
        """STM32 연결 해제"""
        try:
            self.running = False
            if self.read_thread and self.read_thread.is_alive():
                self.read_thread.join(timeout=2)
            
            if self.serial_connection and self.serial_connection.is_open:
                self.serial_connection.close()
            
            self.is_connected = False
            logger.info("Disconnected from STM32")
            
        except Exception as e:
            logger.error(f"Error disconnecting from STM32: {e}")
    
    def send_command(self, command: STM32Command, parameters: Dict[str, Any] = None) -> bool:
        """STM32에 명령 전송"""
        try:
            if not self.is_connected or not self.serial_connection:
                logger.error("Not connected to STM32")
                return False
            
            # 명령 문자열 생성
            cmd_str = command.value
            if parameters:
                param_str = ":".join([f"{k}={v}" for k, v in parameters.items()])
                cmd_str += f":{param_str}"
            
            cmd_str += "\n"
            
            # 명령 전송
            self.serial_connection.write(cmd_str.encode('utf-8'))
            self.serial_connection.flush()
            
            logger.info(f"Sent command to STM32: {cmd_str.strip()}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending command to STM32: {e}")
            return False
    
    def start_reading(self):
        """데이터 읽기 스레드 시작"""
        self.read_thread = threading.Thread(target=self._read_loop, daemon=True)
        self.read_thread.start()
    
    def _read_loop(self):
        """데이터 읽기 루프"""
        while self.running and self.is_connected:
            try:
                if self.serial_connection and self.serial_connection.in_waiting:
                    line = self.serial_connection.readline().decode('utf-8').strip()
                    if line:
                        self._process_response(line)
                time.sleep(0.01)  # 10ms 대기
            except Exception as e:
                logger.error(f"Error in read loop: {e}")
                break
        
        logger.info("Read loop stopped")
    
    def _process_response(self, response: str):
        """STM32 응답 처리"""
        try:
            logger.debug(f"Received from STM32: {response}")
            
            # 응답 파싱
            if response.startswith("STATUS:"):
                self._parse_status_response(response)
            elif response.startswith("SENSOR:"):
                self._parse_sensor_response(response)
            elif response.startswith("ACK:"):
                self._parse_ack_response(response)
            elif response.startswith("ERROR:"):
                self._parse_error_response(response)
            else:
                logger.warning(f"Unknown response format: {response}")
                
        except Exception as e:
            logger.error(f"Error processing response: {e}")
    
    def _parse_status_response(self, response: str):
        """상태 응답 파싱"""
        try:
            parts = response.split(":")
            if len(parts) >= 8:
                status = STM32Status(
                    battery_level=int(parts[1]),
                    temperature=float(parts[2]),
                    motor_speed_left=int(parts[3]),
                    motor_speed_right=int(parts[4]),
                    servo_angle=int(parts[5]),
                    distance_sensor=int(parts[6]),
                    is_moving=parts[7] == "1",
                    error_code=int(parts[8]) if len(parts) > 8 else 0,
                    timestamp=time.time()
                )
                
                if self.status_callback:
                    self.status_callback(status)
                    
        except Exception as e:
            logger.error(f"Error parsing status response: {e}")
    
    def _parse_sensor_response(self, response: str):
        """센서 응답 파싱"""
        try:
            parts = response.split(":")
            if len(parts) >= 2:
                sensor_type = parts[1]
                sensor_value = parts[2] if len(parts) > 2 else "0"
                logger.info(f"Sensor {sensor_type}: {sensor_value}")
                
        except Exception as e:
            logger.error(f"Error parsing sensor response: {e}")
    
    def _parse_ack_response(self, response: str):
        """확인 응답 파싱"""
        try:
            parts = response.split(":")
            if len(parts) >= 2:
                command = parts[1]
                logger.info(f"Command acknowledged: {command}")
                
        except Exception as e:
            logger.error(f"Error parsing ACK response: {e}")
    
    def _parse_error_response(self, response: str):
        """에러 응답 파싱"""
        try:
            parts = response.split(":")
            if len(parts) >= 2:
                error_code = parts[1]
                error_msg = parts[2] if len(parts) > 2 else "Unknown error"
                logger.error(f"STM32 Error {error_code}: {error_msg}")
                
        except Exception as e:
            logger.error(f"Error parsing error response: {e}")
    
    def set_status_callback(self, callback: Callable[[STM32Status], None]):
        """상태 콜백 설정"""
        self.status_callback = callback
    
    def request_status(self):
        """상태 요청"""
        return self.send_command(STM32Command.GET_STATUS)
    
    def move_forward(self, speed: int = 50, distance: int = None):
        """전진"""
        params = {"SPD": speed}
        if distance:
            params["DIST"] = distance
        return self.send_command(STM32Command.MOVE_FORWARD, params)
    
    def move_backward(self, speed: int = 50, distance: int = None):
        """후진"""
        params = {"SPD": speed}
        if distance:
            params["DIST"] = distance
        return self.send_command(STM32Command.MOVE_BACKWARD, params)
    
    def turn_left(self, angle: int = 90, speed: int = 30):
        """좌회전"""
        params = {"ANGLE": angle, "SPD": speed}
        return self.send_command(STM32Command.TURN_LEFT, params)
    
    def turn_right(self, angle: int = 90, speed: int = 30):
        """우회전"""
        params = {"ANGLE": angle, "SPD": speed}
        return self.send_command(STM32Command.TURN_RIGHT, params)
    
    def stop(self):
        """정지"""
        return self.send_command(STM32Command.STOP)
    
    def emergency_stop(self):
        """긴급정지"""
        return self.send_command(STM32Command.EMERGENCY_STOP)
    
    def set_servo_angle(self, angle: int):
        """서보 모터 각도 설정"""
        params = {"ANGLE": angle}
        return self.send_command(STM32Command.SET_SERVO, params)
    
    def set_motor_speed(self, left_speed: int, right_speed: int):
        """모터 속도 설정"""
        params = {"LEFT": left_speed, "RIGHT": right_speed}
        return self.send_command(STM32Command.SET_SPEED, params)

# 사용 예시
if __name__ == "__main__":
    # 로깅 설정
    logging.basicConfig(level=logging.INFO)
    
    # STM32 통신 객체 생성
    stm32 = STM32Communication()
    
    # 상태 콜백 설정
    def status_callback(status: STM32Status):
        print(f"Battery: {status.battery_level}%, Temperature: {status.temperature}°C")
    
    stm32.set_status_callback(status_callback)
    
    # 연결
    if stm32.connect():
        try:
            # 상태 요청
            stm32.request_status()
            time.sleep(1)
            
            # 전진 명령
            stm32.move_forward(speed=50)
            time.sleep(2)
            
            # 정지
            stm32.stop()
            
        finally:
            stm32.disconnect()
