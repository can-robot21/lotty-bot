#!/usr/bin/env python3
"""
Twinkle Bot Backend Configuration
"""
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

class Config:
    """기본 설정 클래스"""
    
    # Flask 설정
    SECRET_KEY = os.environ.get('SECRET_KEY', 'twinkle-bot-secret-key')
    FLASK_ENV = os.environ.get('FLASK_ENV', 'development')
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    # 서버 설정
    HOST = os.environ.get('HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 5000))
    
    # 데이터베이스 설정
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///twinkle_bot.db')
    MONGODB_URI = os.environ.get('MONGODB_URI', 'mongodb://localhost:27017/twinkle_bot')
    REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    
    # 로봇 설정
    ROBOT_HEARTBEAT_INTERVAL = int(os.environ.get('ROBOT_HEARTBEAT_INTERVAL', 30))
    ROBOT_TIMEOUT = int(os.environ.get('ROBOT_TIMEOUT', 300))
    MAX_ROBOTS = int(os.environ.get('MAX_ROBOTS', 100))
    
    # 카메라 설정
    CAMERA_STREAM_PORT = int(os.environ.get('CAMERA_STREAM_PORT', 8554))
    CAMERA_RECORDING_PATH = os.environ.get('CAMERA_RECORDING_PATH', '/recordings')
    
    # API 설정
    API_VERSION = os.environ.get('API_VERSION', 'v1')
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:3000,http://localhost:8080').split(',')
    
    # 로깅 설정
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'logs/twinkle_bot.log')
    
    # 보안 설정
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-jwt-secret-key')
    API_KEY_HEADER = os.environ.get('API_KEY_HEADER', 'X-API-Key')
    
    # AI API 설정
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
    OPENAI_ORGANIZATION = os.environ.get('OPENAI_ORGANIZATION', '')
    OPENAI_MODEL = os.environ.get('OPENAI_MODEL', 'gpt-4o-mini')
    
    GOOGLE_AI_API_KEY = os.environ.get('GOOGLE_AI_API_KEY', '')
    GOOGLE_AI_MODEL = os.environ.get('GOOGLE_AI_MODEL', 'gemini-pro')
    
    DEFAULT_AI_PROVIDER = os.environ.get('DEFAULT_AI_PROVIDER', 'openai')
    
    # AI 레이트 리밋 설정
    AI_MAX_REQUESTS_PER_MINUTE = int(os.environ.get('AI_MAX_REQUESTS_PER_MINUTE', 60))
    AI_MAX_TOKENS_PER_REQUEST = int(os.environ.get('AI_MAX_TOKENS_PER_REQUEST', 4000))

class DevelopmentConfig(Config):
    """개발 환경 설정"""
    DEBUG = True
    DATABASE_URL = 'sqlite:///twinkle_bot_dev.db'

class ProductionConfig(Config):
    """운영 환경 설정"""
    DEBUG = False
    DATABASE_URL = os.environ.get('DATABASE_URL', 'postgresql://user:pass@localhost/twinkle_bot')

class TestingConfig(Config):
    """테스트 환경 설정"""
    TESTING = True
    DATABASE_URL = 'sqlite:///twinkle_bot_test.db'

# 설정 매핑
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config():
    """환경에 따른 설정 반환"""
    env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])

