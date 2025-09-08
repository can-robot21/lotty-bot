#!/usr/bin/env python3
"""
Twinkle Bot AI Service Manager
"""
import os
import json
import logging
import requests
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
from models import UserAPIKey, SystemAPIKey, get_session
from config import get_config

logger = logging.getLogger(__name__)
config = get_config()

class AIServiceManager:
    """AI 서비스 관리자"""
    
    def __init__(self):
        self.encryption_key = self._get_or_create_encryption_key()
        self.cipher_suite = Fernet(self.encryption_key)
        self.rate_limit_cache = {}
        
    def _get_or_create_encryption_key(self) -> bytes:
        """암호화 키 생성 또는 로드"""
        key_file = 'encryption.key'
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
            return key
    
    def encrypt_api_key(self, api_key: str) -> str:
        """API 키 암호화"""
        return self.cipher_suite.encrypt(api_key.encode()).decode()
    
    def decrypt_api_key(self, encrypted_key: str) -> str:
        """API 키 복호화"""
        return self.cipher_suite.decrypt(encrypted_key.encode()).decode()
    
    def get_user_api_key(self, user_id: int, ai_provider: str) -> Optional[Dict]:
        """사용자별 API 키 조회"""
        try:
            session = get_session(config.DATABASE_URL)
            user_key = session.query(UserAPIKey).filter(
                UserAPIKey.user_id == user_id,
                UserAPIKey.ai_provider == ai_provider,
                UserAPIKey.is_active == True
            ).first()
            
            if user_key:
                return {
                    'api_key': self.decrypt_api_key(user_key.api_key),
                    'organization_id': user_key.organization_id,
                    'project_id': user_key.project_id
                }
        except Exception as e:
            logger.error(f"사용자 API 키 조회 오류: {e}")
        finally:
            session.close()
        return None
    
    def get_system_api_key(self, ai_provider: str) -> Optional[Dict]:
        """시스템 기본 API 키 조회"""
        try:
            session = get_session(config.DATABASE_URL)
            system_key = session.query(SystemAPIKey).filter(
                SystemAPIKey.ai_provider == ai_provider,
                SystemAPIKey.is_active == True
            ).first()
            
            if system_key:
                return {
                    'api_key': self.decrypt_api_key(system_key.api_key),
                    'organization_id': system_key.organization_id,
                    'project_id': system_key.project_id
                }
        except Exception as e:
            logger.error(f"시스템 API 키 조회 오류: {e}")
        finally:
            session.close()
        return None
    
    def save_user_api_key(self, user_id: int, ai_provider: str, api_key: str, 
                          organization_id: str = None, project_id: str = None) -> bool:
        """사용자별 API 키 저장"""
        try:
            session = get_session(config.DATABASE_URL)
            
            # 기존 키가 있으면 비활성화
            existing_key = session.query(UserAPIKey).filter(
                UserAPIKey.user_id == user_id,
                UserAPIKey.ai_provider == ai_provider
            ).first()
            
            if existing_key:
                existing_key.is_active = False
                existing_key.updated_at = datetime.now()
            
            # 새 키 저장
            new_key = UserAPIKey(
                user_id=user_id,
                ai_provider=ai_provider,
                api_key=self.encrypt_api_key(api_key),
                organization_id=organization_id,
                project_id=project_id
            )
            
            session.add(new_key)
            session.commit()
            return True
            
        except Exception as e:
            logger.error(f"사용자 API 키 저장 오류: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def save_system_api_key(self, ai_provider: str, api_key: str, 
                           organization_id: str = None, project_id: str = None) -> bool:
        """시스템 기본 API 키 저장"""
        try:
            session = get_session(config.DATABASE_URL)
            
            # 기존 키가 있으면 업데이트
            existing_key = session.query(SystemAPIKey).filter(
                SystemAPIKey.ai_provider == ai_provider
            ).first()
            
            if existing_key:
                existing_key.api_key = self.encrypt_api_key(api_key)
                existing_key.organization_id = organization_id
                existing_key.project_id = project_id
                existing_key.updated_at = datetime.now()
            else:
                new_key = SystemAPIKey(
                    ai_provider=ai_provider,
                    api_key=self.encrypt_api_key(api_key),
                    organization_id=organization_id,
                    project_id=project_id
                )
                session.add(new_key)
            
            session.commit()
            return True
            
        except Exception as e:
            logger.error(f"시스템 API 키 저장 오류: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def validate_api_key(self, api_key: str, ai_provider: str) -> Tuple[bool, str]:
        """API 키 유효성 검증"""
        if not api_key or api_key.strip() == '':
            return False, "API 키를 입력해주세요."
        
        if ai_provider == 'openai':
            if not api_key.startswith('sk-'):
                return False, "OpenAI API 키는 'sk-'로 시작해야 합니다."
            if len(api_key) < 20:
                return False, "OpenAI API 키가 너무 짧습니다."
        elif ai_provider == 'gemini':
            if not api_key.startswith('AIza'):
                return False, "Google Gemini API 키는 'AIza'로 시작해야 합니다."
        
        return True, "유효한 API 키입니다."
    
    def check_rate_limit(self, user_id: int, ai_provider: str) -> Tuple[bool, int]:
        """레이트 리밋 확인"""
        cache_key = f"{user_id}_{ai_provider}"
        now = datetime.now()
        
        if cache_key in self.rate_limit_cache:
            last_request, request_count = self.rate_limit_cache[cache_key]
            
            # 1분 경과 시 카운터 리셋
            if now - last_request > timedelta(minutes=1):
                self.rate_limit_cache[cache_key] = (now, 1)
                return True, 0
            
            # 분당 최대 요청 수 확인
            if request_count >= config.AI_MAX_REQUESTS_PER_MINUTE:
                remaining_time = 60 - (now - last_request).seconds
                return False, remaining_time
            
            # 요청 카운터 증가
            self.rate_limit_cache[cache_key] = (last_request, request_count + 1)
            return True, 0
        
        # 첫 요청
        self.rate_limit_cache[cache_key] = (now, 1)
        return True, 0
    
    def get_available_models(self, ai_provider: str) -> List[str]:
        """사용 가능한 모델 목록 반환"""
        if ai_provider == 'openai':
            return [
                'gpt-4o-mini',
                'gpt-4o',
                'gpt-4-turbo',
                'gpt-3.5-turbo'
            ]
        elif ai_provider == 'gemini':
            return [
                'gemini-2.0-flash',
                'gemini-2.0-flash-exp',
                'gemini-1.5-flash',
                'gemini-1.5-pro'
            ]
        return []
    
    def get_api_key_for_request(self, user_id: int, ai_provider: str) -> Optional[Dict]:
        """요청에 사용할 API 키 조회 (사용자 키 우선, 없으면 시스템 키)"""
        # 사용자별 키 먼저 확인
        user_key = self.get_user_api_key(user_id, ai_provider)
        if user_key:
            return user_key
        
        # 시스템 기본 키 확인
        system_key = self.get_system_api_key(ai_provider)
        if system_key:
            return system_key
        
        return None

# 전역 인스턴스
ai_service_manager = AIServiceManager()

