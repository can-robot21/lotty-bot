#!/usr/bin/env python3
"""
Twinkle Bot API 테스트 스크립트
"""
import requests
import json
import time
from datetime import datetime

# API 기본 URL
BASE_URL = "http://localhost:5000/api/v1"

def test_api_connection():
    """API 연결 테스트"""
    print("🔗 API 연결 테스트...")
    try:
        response = requests.get(f"{BASE_URL.replace('/api/v1', '')}")
        print(f"✅ 서버 연결 성공: {response.status_code}")
        print(f"📄 응답: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ 서버 연결 실패: {e}")
        return False

def test_get_robots():
    """로봇 목록 조회 테스트"""
    print("\n🤖 로봇 목록 조회 테스트...")
    try:
        response = requests.get(f"{BASE_URL}/robots")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 로봇 목록 조회 성공")
            print(f"📊 로봇 수: {data.get('count', 0)}")
            for robot in data.get('data', []):
                print(f"  - {robot['name']} ({robot['robot_id']}): {robot['status']}")
            return True
        else:
            print(f"❌ 로봇 목록 조회 실패: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 로봇 목록 조회 오류: {e}")
        return False

def test_get_robot(robot_id="001"):
    """특정 로봇 정보 조회 테스트"""
    print(f"\n🔍 로봇 {robot_id} 정보 조회 테스트...")
    try:
        response = requests.get(f"{BASE_URL}/robots/{robot_id}")
        if response.status_code == 200:
            data = response.json()
            robot = data.get('data', {})
            print(f"✅ 로봇 정보 조회 성공")
            print(f"  📱 이름: {robot.get('name')}")
            print(f"  🔋 배터리: {robot.get('battery')}%")
            print(f"  🌡️ 온도: {robot.get('temperature')}°C")
            print(f"  📍 위치: {robot.get('location')}")
            return True
        else:
            print(f"❌ 로봇 정보 조회 실패: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 로봇 정보 조회 오류: {e}")
        return False

def test_update_robot_status(robot_id="001"):
    """로봇 상태 업데이트 테스트"""
    print(f"\n🔄 로봇 {robot_id} 상태 업데이트 테스트...")
    try:
        update_data = {
            "battery": 85,
            "temperature": 25.2,
            "humidity": 48,
            "status": "online"
        }
        
        response = requests.post(
            f"{BASE_URL}/robots/{robot_id}/status",
            json=update_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 로봇 상태 업데이트 성공")
            print(f"📝 메시지: {data.get('message')}")
            return True
        else:
            print(f"❌ 로봇 상태 업데이트 실패: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 로봇 상태 업데이트 오류: {e}")
        return False

def test_send_robot_command(robot_id="001"):
    """로봇 명령 전송 테스트"""
    print(f"\n🎮 로봇 {robot_id} 명령 전송 테스트...")
    try:
        command_data = {
            "command": "move_forward",
            "parameters": {
                "distance": 100,
                "speed": 0.5
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/robots/{robot_id}/commands",
            json=command_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 로봇 명령 전송 성공")
            print(f"📝 메시지: {data.get('message')}")
            print(f"🆔 명령 ID: {data.get('command_id')}")
            return True
        else:
            print(f"❌ 로봇 명령 전송 실패: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 로봇 명령 전송 오류: {e}")
        return False

def test_get_camera_stream(robot_id="001"):
    """카메라 스트림 URL 조회 테스트"""
    print(f"\n📹 로봇 {robot_id} 카메라 스트림 테스트...")
    try:
        response = requests.get(f"{BASE_URL}/robots/{robot_id}/camera/stream_url")
        if response.status_code == 200:
            data = response.json()
            stream_info = data.get('data', {})
            print(f"✅ 카메라 스트림 조회 성공")
            print(f"🔗 스트림 URL: {stream_info.get('stream_url')}")
            print(f"📺 스트림 타입: {stream_info.get('stream_type')}")
            return True
        else:
            print(f"❌ 카메라 스트림 조회 실패: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 카메라 스트림 조회 오류: {e}")
        return False

def test_object_detection(robot_id="001"):
    """사물 인식 결과 업데이트 테스트"""
    print(f"\n👁️ 로봇 {robot_id} 사물 인식 테스트...")
    try:
        detection_data = {
            "detections": [
                {
                    "object": "person",
                    "confidence": 0.95,
                    "bbox": [100, 100, 200, 300]
                },
                {
                    "object": "chair",
                    "confidence": 0.87,
                    "bbox": [300, 200, 400, 350]
                }
            ]
        }
        
        response = requests.post(
            f"{BASE_URL}/robots/{robot_id}/object-detections",
            json=detection_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 사물 인식 결과 업데이트 성공")
            print(f"📝 메시지: {data.get('message')}")
            print(f"🔍 감지된 객체: {len(detection_data['detections'])}개")
            return True
        else:
            print(f"❌ 사물 인식 결과 업데이트 실패: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 사물 인식 결과 업데이트 오류: {e}")
        return False

def test_system_status():
    """시스템 상태 조회 테스트"""
    print(f"\n💻 시스템 상태 조회 테스트...")
    try:
        response = requests.get(f"{BASE_URL}/system/status")
        if response.status_code == 200:
            data = response.json()
            system_info = data.get('data', {})
            print(f"✅ 시스템 상태 조회 성공")
            print(f"🖥️ CPU 사용률: {system_info.get('cpu_percent')}%")
            print(f"💾 메모리 사용률: {system_info.get('memory_percent')}%")
            print(f"💿 디스크 사용률: {system_info.get('disk_percent')}%")
            return True
        else:
            print(f"❌ 시스템 상태 조회 실패: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 시스템 상태 조회 오류: {e}")
        return False

def run_all_tests():
    """모든 테스트 실행"""
    print("🚀 Twinkle Bot API 테스트 시작")
    print("=" * 50)
    
    tests = [
        test_api_connection,
        test_get_robots,
        test_get_robot,
        test_update_robot_status,
        test_send_robot_command,
        test_get_camera_stream,
        test_object_detection,
        test_system_status
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ 테스트 실행 중 오류: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 테스트 결과: {passed}/{total} 통과")
    
    if passed == total:
        print("🎉 모든 테스트가 성공적으로 통과했습니다!")
    else:
        print("⚠️ 일부 테스트가 실패했습니다.")

if __name__ == "__main__":
    run_all_tests() 