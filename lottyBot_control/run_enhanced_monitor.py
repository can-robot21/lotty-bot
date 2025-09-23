#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enhanced Lotty 4W Controller Runner
로그 분석 기반 개선된 모니터링 시스템 실행 파일
"""

import sys
import os

# 현재 디렉토리를 Python 경로에 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from enhanced_monitor_app import EnhancedMonitorApp
    
    if __name__ == "__main__":
        print("=" * 60)
        print("Enhanced Lotty 4W Controller - Monitor System")
        print("로그 분석 기반 개선된 모니터링 및 제어 시스템")
        print("=" * 60)
        print()
        print("주요 기능:")
        print("• 실시간 시스템 상태 모니터링")
        print("• PS2 및 블루투스 상태 감지")
        print("• 모터 제어 및 상태 모니터링")
        print("• 통합 상태 보고서 생성")
        print("• 회로 안정성 최적화")
        print()
        print("로그 분석 결과:")
        print("• CH340 연결: 정상 (9600 baud 권장)")
        print("• STM32 응답: 복구 필요")
        print("• 모터 제어: 펌웨어 업데이트 필요")
        print("• PS2/블루투스: 모니터링 기능 추가")
        print()
        
        app = EnhancedMonitorApp()
        app.mainloop()
        
except ImportError as e:
    print(f"Import error: {e}")
    print("필요한 모듈을 확인하세요.")
    print("필요한 파일:")
    print("- enhanced_monitor_app.py")
    print("- simple_stm32_manager.py")
    print("- motor_control_system.py")
    print("- system_status_summary.py")
    input("Press Enter to exit...")
    
except Exception as e:
    print(f"Application error: {e}")
    input("Press Enter to exit...")
