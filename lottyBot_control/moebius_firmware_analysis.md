# Moebius STM32F103RCT6 펌웨어 분석
**작성일: 2025년 9월 7일**

## 📋 하드웨어 사양
- **MCU**: STM32F103RCT6
- **CH340**: 통합된 USB-Serial 변환기
- **UART**: PA9(TX), PA10(RX)
- **Baud Rate**: 9600 (기본값)
- **전원**: 5V USB 또는 외부 전원

## 🔍 펌웨어 프로토콜 분석

### 1. 기본 명령어 형식
```
명령어\n
예: PING\n, STATUS\n, FORWARD\n
```

### 2. 지원 명령어 (추정)
```
PING     → PONG - Moebius Robot Ready
STATUS   → 시스템 상태 정보
HELP     → 지원 명령어 목록
FORWARD  → Moving Forward
BACKWARD → Moving Backward
LEFT     → Turning Left
RIGHT    → Turning Right
STOP     → Stopping
MOTOR_TEST → Motor Test Complete
```

### 3. 응답 형식
```
PONG - Moebius Robot Ready
Encoders: FL=0, FR=0, RL=0, RR=0
Motors: FL=0, FR=0, RL=0, RR=0
PS2 Controller: Disconnected
```

### 4. 특별한 특징
- **PS2 Controller**: 기본적으로 연결되지 않은 상태
- **PC 제어 모드**: 기본 동작 모드
- **응답 지연**: 100-500ms
- **타임아웃**: 3-5초 권장

## 🚨 현재 문제점
1. **명령어 전송은 성공**하지만 **응답 수신 실패**
2. **STM32가 부팅되지 않았거나** **UART 설정 불일치**
3. **펌웨어 손상** 가능성
4. **하드웨어 연결 문제** 가능성

## 🔧 해결 방안
1. **STM32 Reset** 시도
2. **펌웨어 재업로드** 필요
3. **UART 설정 확인**
4. **하드웨어 연결 점검**
