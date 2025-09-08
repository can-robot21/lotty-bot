#!/usr/bin/env python3
"""
Twinkle Bot Database Models
"""
from datetime import datetime
from typing import Optional, Dict, List
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func

Base = declarative_base()

class User(Base):
    """사용자 모델"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), default='user')  # admin, user
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    last_login = Column(DateTime)
    
    # 관계
    api_keys = relationship("UserAPIKey", back_populates="user", cascade="all, delete-orphan")
    learning_sessions = relationship("LearningSession", back_populates="user", cascade="all, delete-orphan")

class UserAPIKey(Base):
    """사용자별 API 키 모델"""
    __tablename__ = 'user_api_keys'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    ai_provider = Column(String(50), nullable=False)  # openai, gemini, claude
    api_key = Column(Text, nullable=False)  # 암호화된 API 키
    organization_id = Column(String(255))  # OpenAI Organization ID
    project_id = Column(String(255))       # OpenAI Project ID
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # 관계
    user = relationship("User", back_populates="api_keys")

class SystemAPIKey(Base):
    """시스템 기본 API 키 모델 (관리자용)"""
    __tablename__ = 'system_api_keys'
    
    id = Column(Integer, primary_key=True)
    ai_provider = Column(String(50), nullable=False, unique=True)
    api_key = Column(Text, nullable=False)
    organization_id = Column(String(255))
    project_id = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

class LearningSession(Base):
    """학습 세션 모델"""
    __tablename__ = 'learning_sessions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    session_name = Column(String(255), nullable=False)
    ai_provider = Column(String(50), nullable=False)
    model_used = Column(String(100))
    total_tokens = Column(Integer, default=0)
    start_time = Column(DateTime, default=func.now())
    end_time = Column(DateTime)
    status = Column(String(50), default='active')  # active, completed, paused
    
    # 관계
    user = relationship("User", back_populates="learning_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")

class ChatMessage(Base):
    """채팅 메시지 모델"""
    __tablename__ = 'chat_messages'
    
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey('learning_sessions.id'), nullable=False)
    role = Column(String(20), nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    tokens_used = Column(Integer, default=0)
    timestamp = Column(DateTime, default=func.now())
    
    # 관계
    session = relationship("LearningSession", back_populates="messages")

class RobotStatus(Base):
    """로봇 상태 모델"""
    __tablename__ = 'robot_status'
    
    id = Column(Integer, primary_key=True)
    robot_id = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    status = Column(String(50), default='offline')  # online, offline, warning, maintenance
    battery = Column(Integer, default=0)
    temperature = Column(Float, default=0.0)
    humidity = Column(Float, default=0.0)
    wifi_signal = Column(Integer, default=0)
    bluetooth_status = Column(String(50), default='disconnected')
    stm32_status = Column(String(50), default='unknown')
    api_status = Column(String(50), default='disconnected')
    location = Column(String(255))
    software_version = Column(String(100), default='v1.0.0')
    hardware_version = Column(String(100), default='v1.0.0')
    last_access = Column(DateTime, default=func.now())
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

class MapData(Base):
    """지도 데이터 모델"""
    __tablename__ = 'maps'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    width = Column(Integer, nullable=False)  # 격자 너비
    height = Column(Integer, nullable=False) # 격자 높이
    grid_size = Column(Float, nullable=False) # 격자 크기 (cm)
    grid_data = Column(JSON)  # 격자 셀 데이터
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

class CameraSession(Base):
    """카메라 세션 모델"""
    __tablename__ = 'camera_sessions'
    
    id = Column(Integer, primary_key=True)
    session_name = Column(String(255), nullable=False)
    start_time = Column(DateTime, default=func.now())
    end_time = Column(DateTime)
    camera_direction = Column(String(50), nullable=False)  # front, back
    analysis_status = Column(String(50), default='active')  # active, completed, error
    created_at = Column(DateTime, default=func.now())

class ImageAnalysis(Base):
    """이미지 분석 결과 모델"""
    __tablename__ = 'image_analysis'
    
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey('camera_sessions.id'), nullable=False)
    timestamp = Column(DateTime, default=func.now())
    image_data = Column(Text)  # Base64 인코딩된 이미지 또는 파일 경로
    analysis_result = Column(JSON, nullable=False)
    confidence_score = Column(Float, default=0.0)
    detected_objects = Column(JSON)
    created_at = Column(DateTime, default=func.now())

# 데이터베이스 초기화 함수
def init_db(database_url: str):
    """데이터베이스 초기화"""
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    return engine

def get_session(database_url: str):
    """데이터베이스 세션 생성"""
    engine = create_engine(database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()

# 기본 관리자 계정 생성 함수
def create_default_admin(session):
    """기본 관리자 계정 생성"""
    from werkzeug.security import generate_password_hash
    
    # 관리자 계정이 이미 존재하는지 확인
    admin = session.query(User).filter(User.email == 'admin@twinklebot.com').first()
    if not admin:
        admin = User(
            email='admin@twinklebot.com',
            username='admin',
            password_hash=generate_password_hash('admin123'),
            role='admin'
        )
        session.add(admin)
        session.commit()
        print("기본 관리자 계정이 생성되었습니다.")
    else:
        print("기본 관리자 계정이 이미 존재합니다.")

