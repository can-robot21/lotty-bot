#!/usr/bin/env python3
"""
Twinkle Bot Backend - 4W Robot Monitoring and Control API
"""
import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
from pydantic import BaseModel
import psutil
import schedule
import threading
import time
import hashlib
import jwt
from functools import wraps

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Flask 앱 초기화
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'twinkle-bot-secret-key')

# CORS 설정 (React 개발 서버 지원)
CORS(app, resources={
    r"/api/*": {"origins": ["http://localhost:3000", "http://localhost:8080"]},
    r"/socket.io/*": {"origins": ["http://localhost:3000", "http://localhost:8080"]}
})

socketio = SocketIO(app, cors_allowed_origins=["http://localhost:3000", "http://localhost:8080", "*"])

# 데이터 모델
class RobotStatus(BaseModel):
    robot_id: str
    name: str
    status: str = "offline"  # online, offline, warning, maintenance
    battery: int = 0
    temperature: float = 0.0
    humidity: float = 0.0
    wifi_signal: int = 0
    bluetooth_status: str = "disconnected"
    stm32_status: str = "unknown"
    api_status: str = "disconnected"
    location: str = ""
    last_access: datetime = None
    software_version: str = "v1.0.0"
    hardware_version: str = "v1.0.0"

    def __init__(self, **data):
        if 'last_access' not in data:
            data['last_access'] = datetime.now()
        super().__init__(**data)

class RobotCommand(BaseModel):
    robot_id: str
    command: str
    parameters: Dict = {}
    timestamp: datetime = None

    def __init__(self, **data):
        if 'timestamp' not in data:
            data['timestamp'] = datetime.now()
        if 'parameters' not in data:
            data['parameters'] = {}
        super().__init__(**data)

# 전역 변수 (실제 환경에서는 데이터베이스 사용)
robots: Dict[str, RobotStatus] = {}
robot_commands: List[RobotCommand] = []

# 기본 관리자 계정 설정
DEFAULT_ADMIN = {
    "username": "admin",
    "password": "admin123",  # 실제 운영시 변경 필요
    "email": "admin@twinklebot.com",
    "role": "administrator"
}

# 사용자 관리 (실제 환경에서는 데이터베이스 사용)
users = {
    DEFAULT_ADMIN["username"]: {
        "username": DEFAULT_ADMIN["username"],
        "password_hash": hashlib.sha256(DEFAULT_ADMIN["password"].encode()).hexdigest(),
        "email": DEFAULT_ADMIN["email"],
        "role": DEFAULT_ADMIN["role"],
        "created_at": datetime.now(),
        "last_login": None
    }
}

def hash_password(password: str) -> str:
    """비밀번호 해시화"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, password_hash: str) -> bool:
    """비밀번호 검증"""
    return hashlib.sha256(password.encode()).hexdigest() == password_hash

def generate_token(username: str) -> str:
    """JWT 토큰 생성"""
    payload = {
        'username': username,
        'exp': datetime.utcnow() + timedelta(hours=24),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

def verify_token(token: str) -> Optional[str]:
    """JWT 토큰 검증"""
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload['username']
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def require_auth(f):
    """인증 데코레이터"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if token:
            token = token.replace('Bearer ', '')
            username = verify_token(token)
            if username and username in users:
                request.current_user = users[username]
                return f(*args, **kwargs)
        
        return jsonify({"success": False, "error": "Authentication required"}), 401
    return decorated_function

# 더미 로봇 데이터 초기화
def init_dummy_robots():
    """더미 로봇 데이터 초기화"""
    dummy_robots = [
        {
            "robot_id": "001",
            "name": "Twinkle Bot #001",
            "status": "online",
            "battery": 87,
            "temperature": 24.5,
            "humidity": 45,
            "wifi_signal": -45,
            "bluetooth_status": "connected",
            "stm32_status": "normal",
            "api_status": "connected",
            "location": "서울시 강남구",
            "software_version": "v2.1.0",
            "hardware_version": "v1.5.2"
        },
        {
            "robot_id": "002",
            "name": "Twinkle Bot #002",
            "status": "offline",
            "battery": 23,
            "temperature": 26.2,
            "humidity": 52,
            "wifi_signal": -65,
            "bluetooth_status": "disconnected",
            "stm32_status": "error",
            "api_status": "disconnected",
            "location": "부산시 해운대구",
            "software_version": "v2.0.8",
            "hardware_version": "v1.5.1"
        }
    ]
    
    for robot_data in dummy_robots:
        robot = RobotStatus(**robot_data)
        robots[robot.robot_id] = robot

# API 라우트

@app.route('/')
def index():
    """API 루트 엔드포인트"""
    return jsonify({
        "message": "Twinkle Bot Backend API",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.now().isoformat()
    })

# 인증 관련 API

@app.route('/api/v1/auth/login', methods=['POST'])
def login():
    """관리자 로그인"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({
                "success": False, 
                "error": "Username and password are required"
            }), 400
        
        if username in users and verify_password(password, users[username]['password_hash']):
            # 로그인 성공
            token = generate_token(username)
            users[username]['last_login'] = datetime.now()
            
            return jsonify({
                "success": True,
                "message": "Login successful",
                "data": {
                    "token": token,
                    "user": {
                        "username": username,
                        "email": users[username]['email'],
                        "role": users[username]['role']
                    }
                }
            })
        else:
            return jsonify({
                "success": False,
                "error": "Invalid username or password"
            }), 401
            
    except Exception as e:
        logger.error(f"Error during login: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/auth/me', methods=['GET'])
@require_auth
def get_current_user():
    """현재 사용자 정보"""
    try:
        user = request.current_user
        return jsonify({
            "success": True,
            "data": {
                "username": user['username'],
                "email": user['email'],
                "role": user['role'],
                "last_login": user['last_login'].isoformat() if user['last_login'] else None
            }
        })
    except Exception as e:
        logger.error(f"Error getting user info: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/auth/change-password', methods=['POST'])
@require_auth
def change_password():
    """비밀번호 변경"""
    try:
        data = request.get_json()
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        if not current_password or not new_password:
            return jsonify({
                "success": False, 
                "error": "Current password and new password are required"
            }), 400
        
        user = request.current_user
        username = user['username']
        
        if not verify_password(current_password, user['password_hash']):
            return jsonify({
                "success": False,
                "error": "Current password is incorrect"
            }), 400
        
        # 새 비밀번호로 업데이트
        users[username]['password_hash'] = hash_password(new_password)
        
        return jsonify({
            "success": True,
            "message": "Password changed successfully"
        })
        
    except Exception as e:
        logger.error(f"Error changing password: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/auth/users', methods=['GET'])
@require_auth
def get_users():
    """사용자 목록 조회 (관리자만)"""
    try:
        user = request.current_user
        if user['role'] != 'administrator':
            return jsonify({
                "success": False,
                "error": "Administrator access required"
            }), 403
        
        user_list = []
        for username, user_data in users.items():
            user_list.append({
                "username": username,
                "email": user_data['email'],
                "role": user_data['role'],
                "created_at": user_data['created_at'].isoformat(),
                "last_login": user_data['last_login'].isoformat() if user_data['last_login'] else None
            })
        
        return jsonify({
            "success": True,
            "data": user_list,
            "count": len(user_list)
        })
        
    except Exception as e:
        logger.error(f"Error getting users: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/robots', methods=['GET'])
def get_robots():
    """로봇 목록 조회"""
    try:
        robot_list = []
        for robot in robots.values():
            robot_dict = robot.dict()
            robot_dict['last_access'] = robot.last_access.isoformat()
            robot_list.append(robot_dict)
        
        return jsonify({
            "success": True,
            "data": robot_list,
            "count": len(robot_list)
        })
    except Exception as e:
        logger.error(f"Error getting robots: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/robots/<robot_id>', methods=['GET'])
def get_robot(robot_id: str):
    """특정 로봇 정보 조회"""
    try:
        if robot_id not in robots:
            return jsonify({"success": False, "error": "Robot not found"}), 404
        
        robot = robots[robot_id]
        robot_dict = robot.dict()
        robot_dict['last_access'] = robot.last_access.isoformat()
        
        return jsonify({
            "success": True,
            "data": robot_dict
        })
    except Exception as e:
        logger.error(f"Error getting robot {robot_id}: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/robots/<robot_id>/status', methods=['POST'])
def update_robot_status(robot_id: str):
    """로봇 상태 업데이트"""
    try:
        data = request.get_json()
        
        if robot_id not in robots:
            return jsonify({"success": False, "error": "Robot not found"}), 404
        
        robot = robots[robot_id]
        
        # 상태 업데이트
        for key, value in data.items():
            if hasattr(robot, key):
                setattr(robot, key, value)
        
        robot.last_access = datetime.now()
        
        # WebSocket으로 실시간 업데이트 전송
        socketio.emit('robot_status_update', {
            'robot_id': robot_id,
            'status': robot.dict()
        })
        
        return jsonify({
            "success": True,
            "message": "Robot status updated successfully"
        })
    except Exception as e:
        logger.error(f"Error updating robot {robot_id} status: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/robots/<robot_id>/commands', methods=['POST'])
def send_robot_command(robot_id: str):
    """로봇 명령 전송"""
    try:
        data = request.get_json()
        
        if robot_id not in robots:
            return jsonify({"success": False, "error": "Robot not found"}), 404
        
        command = RobotCommand(
            robot_id=robot_id,
            command=data.get('command'),
            parameters=data.get('parameters', {}),
            timestamp=datetime.now()
        )
        
        robot_commands.append(command)
        
        # WebSocket으로 명령 전송
        socketio.emit('robot_command', {
            'robot_id': robot_id,
            'command': command.dict()
        })
        
        return jsonify({
            "success": True,
            "message": "Command sent successfully",
            "command_id": len(robot_commands)
        })
    except Exception as e:
        logger.error(f"Error sending command to robot {robot_id}: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/robots/<robot_id>/camera/stream_url', methods=['GET'])
def get_camera_stream_url(robot_id: str):
    """카메라 스트림 URL 조회"""
    try:
        if robot_id not in robots:
            return jsonify({"success": False, "error": "Robot not found"}), 404
        
        # 실제 환경에서는 로봇의 카메라 스트림 URL을 반환
        stream_url = f"rtsp://robot-{robot_id}.local:8554/stream"
        
        return jsonify({
            "success": True,
            "data": {
                "robot_id": robot_id,
                "stream_url": stream_url,
                "stream_type": "rtsp"
            }
        })
    except Exception as e:
        logger.error(f"Error getting camera stream for robot {robot_id}: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/robots/<robot_id>/object-detections', methods=['POST'])
def update_object_detections(robot_id: str):
    """사물 인식 결과 업데이트"""
    try:
        data = request.get_json()
        
        if robot_id not in robots:
            return jsonify({"success": False, "error": "Robot not found"}), 404
        
        # 사물 인식 결과 처리
        detections = data.get('detections', [])
        
        # WebSocket으로 실시간 업데이트 전송
        socketio.emit('object_detection_update', {
            'robot_id': robot_id,
            'detections': detections,
            'timestamp': datetime.now().isoformat()
        })
        
        return jsonify({
            "success": True,
            "message": "Object detections updated successfully"
        })
    except Exception as e:
        logger.error(f"Error updating object detections for robot {robot_id}: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# WebSocket 이벤트 핸들러

@socketio.on('connect')
def handle_connect():
    """클라이언트 연결 처리"""
    logger.info(f"Client connected: {request.sid}")
    emit('connected', {'message': 'Connected to Twinkle Bot Backend'})

@socketio.on('disconnect')
def handle_disconnect():
    """클라이언트 연결 해제 처리"""
    logger.info(f"Client disconnected: {request.sid}")

@socketio.on('join_robot_room')
def handle_join_robot_room(data):
    """로봇 모니터링 룸 참가"""
    robot_id = data.get('robot_id')
    if robot_id:
        join_room(f"robot_{robot_id}")
        logger.info(f"Client {request.sid} joined robot room: {robot_id}")

@socketio.on('leave_robot_room')
def handle_leave_robot_room(data):
    """로봇 모니터링 룸 나가기"""
    robot_id = data.get('robot_id')
    if robot_id:
        leave_room(f"robot_{robot_id}")
        logger.info(f"Client {request.sid} left robot room: {robot_id}")

# 시스템 모니터링
def get_system_info():
    """시스템 정보 조회"""
    return {
        "cpu_percent": psutil.cpu_percent(),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage('/').percent,
        "timestamp": datetime.now().isoformat()
    }

@app.route('/api/v1/system/status', methods=['GET'])
def get_system_status():
    """시스템 상태 조회"""
    try:
        system_info = get_system_info()
        return jsonify({
            "success": True,
            "data": system_info
        })
    except Exception as e:
        logger.error(f"Error getting system status: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# 주기적 작업
def update_robot_statuses():
    """로봇 상태 주기적 업데이트"""
    for robot_id, robot in robots.items():
        # 더미 데이터 업데이트 (실제 환경에서는 로봇에서 데이터 수신)
        if robot.status == "online":
            # 배터리 소모 시뮬레이션
            if robot.battery > 0:
                robot.battery = max(0, robot.battery - 1)
            
            # 온도 변화 시뮬레이션
            import random
            robot.temperature += random.uniform(-0.5, 0.5)
            robot.temperature = max(15, min(35, robot.temperature))
            
            robot.last_access = datetime.now()

def schedule_tasks():
    """주기적 작업 스케줄링"""
    schedule.every(30).seconds.do(update_robot_statuses)
    
    while True:
        schedule.run_pending()
        time.sleep(1)

# 블루투스 통신 관련 API 추가
@app.route('/api/v1/robots/<robot_id>/bluetooth/connect', methods=['POST'])
def connect_bluetooth(robot_id: str):
    """블루투스 연결 요청"""
    try:
        data = request.get_json()
        device_address = data.get('device_address')
        device_name = data.get('device_name', 'STM32F103RCT6')
        
        if not device_address:
            return jsonify({"success": False, "error": "Device address is required"}), 400
        
        # 실제 환경에서는 블루투스 연결 로직 구현
        logger.info(f"Bluetooth connection requested for robot {robot_id} to device {device_name} ({device_address})")
        
        # 로봇 상태 업데이트
        if robot_id in robots:
            robots[robot_id].bluetooth_status = "connecting"
            robots[robot_id].last_access = datetime.now()
        
        return jsonify({
            "success": True,
            "message": f"Bluetooth connection initiated to {device_name}",
            "data": {
                "robot_id": robot_id,
                "device_address": device_address,
                "device_name": device_name,
                "status": "connecting"
            }
        })
    except Exception as e:
        logger.error(f"Error connecting bluetooth for robot {robot_id}: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/robots/<robot_id>/bluetooth/disconnect', methods=['POST'])
def disconnect_bluetooth(robot_id: str):
    """블루투스 연결 해제"""
    try:
        logger.info(f"Bluetooth disconnection requested for robot {robot_id}")
        
        # 로봇 상태 업데이트
        if robot_id in robots:
            robots[robot_id].bluetooth_status = "disconnected"
            robots[robot_id].last_access = datetime.now()
        
        return jsonify({
            "success": True,
            "message": "Bluetooth disconnected successfully",
            "data": {
                "robot_id": robot_id,
                "status": "disconnected"
            }
        })
    except Exception as e:
        logger.error(f"Error disconnecting bluetooth for robot {robot_id}: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/robots/<robot_id>/bluetooth/send', methods=['POST'])
def send_bluetooth_command(robot_id: str):
    """블루투스를 통한 명령 전송"""
    try:
        data = request.get_json()
        command = data.get('command')
        parameters = data.get('parameters', {})
        
        if not command:
            return jsonify({"success": False, "error": "Command is required"}), 400
        
        # 실제 환경에서는 블루투스 명령 전송 로직 구현
        logger.info(f"Bluetooth command sent to robot {robot_id}: {command} with params {parameters}")
        
        # 명령 기록
        robot_command = RobotCommand(
            robot_id=robot_id,
            command=command,
            parameters=parameters
        )
        robot_commands.append(robot_command)
        
        return jsonify({
            "success": True,
            "message": "Command sent successfully",
            "data": {
                "robot_id": robot_id,
                "command": command,
                "parameters": parameters,
                "timestamp": datetime.now().isoformat()
            }
        })
    except Exception as e:
        logger.error(f"Error sending bluetooth command to robot {robot_id}: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/robots/<robot_id>/logs', methods=['POST'])
def add_robot_log(robot_id: str):
    """로봇 로그 추가"""
    try:
        data = request.get_json()
        log_level = data.get('level', 'INFO')
        message = data.get('message')
        timestamp = data.get('timestamp', datetime.now().isoformat())
        
        if not message:
            return jsonify({"success": False, "error": "Log message is required"}), 400
        
        logger.info(f"Robot {robot_id} log [{log_level}]: {message}")
        
        return jsonify({
            "success": True,
            "message": "Log added successfully",
            "data": {
                "robot_id": robot_id,
                "level": log_level,
                "message": message,
                "timestamp": timestamp
            }
        })
    except Exception as e:
        logger.error(f"Error adding log for robot {robot_id}: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# React.js 지원을 위한 추가 API 엔드포인트

@app.route('/api/v1/robots/register', methods=['POST'])
def register_robot():
    """새 로봇 등록"""
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        name = data.get('name', f'Twinkle Bot #{robot_id}')
        
        if not robot_id:
            return jsonify({"success": False, "error": "Robot ID is required"}), 400
        
        if robot_id in robots:
            return jsonify({"success": False, "error": "Robot already exists"}), 409
        
        new_robot = RobotStatus(
            robot_id=robot_id,
            name=name,
            status="offline",
            location=data.get('location', ''),
            software_version=data.get('software_version', 'v1.0.0'),
            hardware_version=data.get('hardware_version', 'v1.0.0')
        )
        
        robots[robot_id] = new_robot
        
        # WebSocket으로 새 로봇 등록 알림
        socketio.emit('robot_registered', {
            'robot_id': robot_id,
            'robot': new_robot.dict()
        })
        
        return jsonify({
            "success": True,
            "message": "Robot registered successfully",
            "data": new_robot.dict()
        })
    except Exception as e:
        logger.error(f"Error registering robot: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/robots/<robot_id>', methods=['DELETE'])
def delete_robot(robot_id: str):
    """로봇 삭제"""
    try:
        if robot_id not in robots:
            return jsonify({"success": False, "error": "Robot not found"}), 404
        
        del robots[robot_id]
        
        # WebSocket으로 로봇 삭제 알림
        socketio.emit('robot_deleted', {'robot_id': robot_id})
        
        return jsonify({
            "success": True,
            "message": "Robot deleted successfully"
        })
    except Exception as e:
        logger.error(f"Error deleting robot {robot_id}: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/robots/<robot_id>/commands/history', methods=['GET'])
def get_robot_command_history(robot_id: str):
    """로봇 명령 이력 조회"""
    try:
        if robot_id not in robots:
            return jsonify({"success": False, "error": "Robot not found"}), 404
        
        # 해당 로봇의 명령 이력 필터링
        robot_command_history = [
            {
                "command": cmd.command,
                "parameters": cmd.parameters,
                "timestamp": cmd.timestamp.isoformat()
            }
            for cmd in robot_commands 
            if cmd.robot_id == robot_id
        ]
        
        return jsonify({
            "success": True,
            "data": robot_command_history[-20:],  # 최근 20개만
            "count": len(robot_command_history)
        })
    except Exception as e:
        logger.error(f"Error getting command history for robot {robot_id}: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/v1/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    """대시보드 통계 정보"""
    try:
        total_robots = len(robots)
        online_robots = len([r for r in robots.values() if r.status == "online"])
        offline_robots = len([r for r in robots.values() if r.status == "offline"])
        warning_robots = len([r for r in robots.values() if r.status == "warning"])
        
        avg_battery = sum([r.battery for r in robots.values()]) / total_robots if total_robots > 0 else 0
        avg_temperature = sum([r.temperature for r in robots.values()]) / total_robots if total_robots > 0 else 0
        
        return jsonify({
            "success": True,
            "data": {
                "total_robots": total_robots,
                "online_robots": online_robots,
                "offline_robots": offline_robots,
                "warning_robots": warning_robots,
                "avg_battery": round(avg_battery, 1),
                "avg_temperature": round(avg_temperature, 1),
                "total_commands": len(robot_commands),
                "timestamp": datetime.now().isoformat()
            }
        })
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# 애플리케이션 시작
if __name__ == '__main__':
    # 더미 로봇 데이터 초기화
    init_dummy_robots()
    
    # 백그라운드 스케줄러 시작
    scheduler_thread = threading.Thread(target=schedule_tasks, daemon=True)
    scheduler_thread.start()
    
    logger.info("Starting Twinkle Bot Backend...")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True) 