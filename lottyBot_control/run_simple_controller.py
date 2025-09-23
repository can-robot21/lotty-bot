#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Lotty 4W Controller Runner
단순화된 Lotty 4W Controller 실행 파일
"""

import sys
import os

# 현재 디렉토리를 Python 경로에 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from simple_main_app import SimpleLottyControllerApp
    
    if __name__ == "__main__":
        print("=" * 50)
        print("Simple Lotty 4W Controller")
        print("회로 안정성을 위한 단순화된 버전")
        print("=" * 50)
        
        app = SimpleLottyControllerApp()
        app.mainloop()
        
except ImportError as e:
    print(f"Import error: {e}")
    print("필요한 모듈을 확인하세요.")
    input("Press Enter to exit...")
    
except Exception as e:
    print(f"Application error: {e}")
    input("Press Enter to exit...")
