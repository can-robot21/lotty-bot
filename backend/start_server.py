#!/usr/bin/env python3
"""
Twinkle Bot Backend 서버 시작 스크립트
"""
import os
import sys
import logging
from pathlib import Path

def check_dependencies():
    """필요한 의존성 확인"""
    try:
        import flask
        import flask_cors
        import flask_socketio
        import pydantic
        import psutil
        import schedule
        import serial
        print("✅ 모든 의존성이 설치되어 있습니다.")
        return True
    except ImportError as e:
        print(f"❌ 의존성 누락: {e}")
        print("다음 명령어로 설치하세요:")
        print("pip install -r requirements.txt")
        return False

def setup_environment():
    """환경 설정"""
    env_file = Path('.env')
    if not env_file.exists():
        print("⚠️  .env 파일이 없습니다. env.example을 복사합니다.")
        try:
            import shutil
            shutil.copy('env.example', '.env')
            print("✅ .env 파일이 생성되었습니다.")
        except Exception as e:
            print(f"❌ .env 파일 생성 실패: {e}")

def print_banner():
    """시작 배너 출력"""
    banner = """
    ╔══════════════════════════════════════╗
    ║         🤖 Twinkle Bot Backend       ║
    ║    4W Robot Monitoring & Control     ║
    ╚══════════════════════════════════════╝
    """
    print(banner)

def print_info():
    """서버 정보 출력"""
    print("📡 서버 정보:")
    print("  - API 엔드포인트: http://localhost:5000/api/v1")
    print("  - 웹 대시보드: http://localhost:5000/templates/dashboard.html")
    print("  - WebSocket: ws://localhost:5000")
    print("  - 문서: README.md 참조")
    print()
    print("🔐 기본 관리자 계정:")
    print("  - 사용자명: admin")
    print("  - 비밀번호: admin123")
    print("  - 이메일: admin@twinklebot.com")
    print("  - 권한: administrator")
    print("  ⚠️  실제 운영시 반드시 비밀번호 변경!")
    print()
    print("🔧 주요 API:")
    print("  POST /api/v1/auth/login           - 관리자 로그인")
    print("  GET  /api/v1/robots              - 로봇 목록")
    print("  POST /api/v1/robots/{id}/commands - 로봇 명령")
    print("  POST /api/v1/robots/{id}/status   - 상태 업데이트")
    print("  GET  /api/v1/dashboard/stats      - 대시보드 통계")
    print()
    print("🧪 인증 테스트:")
    print("  - python test_auth.py")
    print()
    print("⚛️  React.js 연동:")
    print("  - react-integration-example.md 참조")
    print("  - CORS 설정: localhost:3000, localhost:8080")
    print()

def main():
    """메인 함수"""
    print_banner()
    
    # 의존성 확인
    if not check_dependencies():
        sys.exit(1)
    
    # 환경 설정
    setup_environment()
    
    # 정보 출력
    print_info()
    
    # 서버 시작
    print("🚀 서버를 시작합니다...")
    print("종료하려면 Ctrl+C를 누르세요.")
    print("-" * 50)
    
    try:
        from app import app, socketio, init_dummy_robots, schedule_tasks
        import threading
        
        # 더미 데이터 초기화
        init_dummy_robots()
        
        # 백그라운드 스케줄러 시작
        scheduler_thread = threading.Thread(target=schedule_tasks, daemon=True)
        scheduler_thread.start()
        
        # 서버 실행
        socketio.run(app, host='0.0.0.0', port=5000, debug=True)
        
    except KeyboardInterrupt:
        print("\n👋 서버를 종료합니다.")
    except Exception as e:
        print(f"❌ 서버 시작 실패: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
