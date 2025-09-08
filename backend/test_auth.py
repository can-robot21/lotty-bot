#!/usr/bin/env python3
"""
Twinkle Bot 인증 시스템 테스트 스크립트
"""
import requests
import json

# API 기본 URL
BASE_URL = "http://localhost:5000/api/v1"

def test_login():
    """로그인 테스트"""
    print("🔐 관리자 로그인 테스트...")
    
    try:
        # 기본 관리자 계정으로 로그인
        response = requests.post(f"{BASE_URL}/auth/login", json={
            "username": "admin",
            "password": "admin123"
        })
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                token = data['data']['token']
                user = data['data']['user']
                
                print("✅ 로그인 성공!")
                print(f"  👤 사용자: {user['username']}")
                print(f"  📧 이메일: {user['email']}")
                print(f"  🔑 권한: {user['role']}")
                print(f"  🎫 토큰: {token[:50]}...")
                
                return token
            else:
                print(f"❌ 로그인 실패: {data['error']}")
        else:
            print(f"❌ HTTP 오류: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 연결 오류: {e}")
        
    return None

def test_get_user_info(token):
    """사용자 정보 조회 테스트"""
    print("\n👤 사용자 정보 조회 테스트...")
    
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                user = data['data']
                print("✅ 사용자 정보 조회 성공!")
                print(f"  👤 사용자명: {user['username']}")
                print(f"  📧 이메일: {user['email']}")
                print(f"  🔑 권한: {user['role']}")
                print(f"  🕐 마지막 로그인: {user['last_login']}")
            else:
                print(f"❌ 조회 실패: {data['error']}")
        else:
            print(f"❌ HTTP 오류: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 오류: {e}")

def test_get_users_list(token):
    """사용자 목록 조회 테스트"""
    print("\n📋 사용자 목록 조회 테스트...")
    
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/auth/users", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                users = data['data']
                print(f"✅ 사용자 목록 조회 성공! (총 {data['count']}명)")
                for user in users:
                    print(f"  📝 {user['username']} - {user['role']} ({user['email']})")
            else:
                print(f"❌ 조회 실패: {data['error']}")
        else:
            print(f"❌ HTTP 오류: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 오류: {e}")

def test_wrong_password():
    """잘못된 비밀번호 테스트"""
    print("\n🚫 잘못된 비밀번호 테스트...")
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json={
            "username": "admin",
            "password": "wrong_password"
        })
        
        if response.status_code == 401:
            data = response.json()
            print("✅ 잘못된 비밀번호 올바르게 거부됨")
            print(f"  📝 오류 메시지: {data['error']}")
        else:
            print(f"❌ 예상치 못한 응답: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 오류: {e}")

def test_no_token():
    """토큰 없이 보호된 API 접근 테스트"""
    print("\n🛡️ 토큰 없이 보호된 API 접근 테스트...")
    
    try:
        response = requests.get(f"{BASE_URL}/auth/me")
        
        if response.status_code == 401:
            data = response.json()
            print("✅ 인증 없는 접근 올바르게 거부됨")
            print(f"  📝 오류 메시지: {data['error']}")
        else:
            print(f"❌ 예상치 못한 응답: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 오류: {e}")

def main():
    """메인 테스트 함수"""
    print("🚀 Twinkle Bot 인증 시스템 테스트")
    print("=" * 50)
    
    print("\n📋 기본 관리자 계정 정보:")
    print("  👤 사용자명: admin")
    print("  🔒 비밀번호: admin123")
    print("  📧 이메일: admin@twinklebot.com")
    print("  🔑 권한: administrator")
    print()
    
    # 1. 정상 로그인 테스트
    token = test_login()
    
    if token:
        # 2. 사용자 정보 조회
        test_get_user_info(token)
        
        # 3. 사용자 목록 조회
        test_get_users_list(token)
    
    # 4. 잘못된 비밀번호 테스트
    test_wrong_password()
    
    # 5. 토큰 없이 접근 테스트
    test_no_token()
    
    print("\n" + "=" * 50)
    print("🎉 인증 시스템 테스트 완료!")
    print("\n💡 사용법:")
    print("  1. 서버 실행: python app.py")
    print("  2. 로그인: POST /api/v1/auth/login")
    print("  3. 토큰을 Authorization 헤더에 포함하여 API 사용")

if __name__ == "__main__":
    main()
