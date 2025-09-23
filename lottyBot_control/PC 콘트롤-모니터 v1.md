# PC 콘트롤-모니터 v1.0
**작성일: 2025년 9월 7일**  
**프로젝트: Lotty 4W Robot Controller**

---

## 📋 프로젝트 개요

### 🎯 목적
STM32 기반 4W 로봇을 PC에서 직렬 통신을 통해 제어하고 모니터링하는 통합 솔루션

### 🔧 주요 기능
- **실시간 로봇 제어**: 전진, 후진, 좌회전, 우회전, 정지
- **하드웨어 진단**: STM32, CH340, 모터 상태 점검
- **통신 모니터링**: 실시간 로그 및 통신 품질 측정
- **Bluetooth 지원**: 무선 제어 옵션 (Serial Port 기반)

---

## 🏗️ 시스템 아키텍처

### 하드웨어 구성
```
PC (Windows) ←→ CH340 USB-Serial ←→ STM32F103 ←→ 4W 모터
                    ↓
              Bluetooth 모듈 (HC-05/06)
```

### 소프트웨어 구조
```
main_app.py (메인 애플리케이션)
├── ui_layout.py (사용자 인터페이스)
├── stm32_manager.py (STM32 통신 관리)
├── command_validator.py (명령어 검증)
├── circuit_diagnostics.py (회로 진단)
├── bluetooth_manager.py (Bluetooth 관리)
└── advanced_diagnostics.py (고급 진단)
```

---

## 🔌 연결 방식별 가이드

### 1. 유선 연결 (CH340 USB-Serial)

#### 📋 준비사항
- STM32 보드 (STM32F103 기반)
- CH340 USB-Serial 변환기
- USB 케이블
- 4W 모터 드라이버 보드

#### 🔗 연결 방법
1. **STM32 보드 전원 연결**
   - 5V 전원 공급 (USB 또는 외부 전원)
   - 전원 LED 확인

2. **CH340 연결**
   - CH340의 VCC → STM32의 5V
   - CH340의 GND → STM32의 GND
   - CH340의 TX → STM32의 RX (PA10)
   - CH340의 RX → STM32의 TX (PA9)

3. **모터 연결**
   - 4개 모터를 각각 FL, FR, RL, RR로 연결
   - 모터 드라이버 보드 연결 확인

#### ⚙️ 소프트웨어 설정
```python
# 기본 통신 설정
BAUD_RATE = 9600
PORT = "COM7"  # Windows에서 자동 감지
TIMEOUT = 3.0
```

### 2. 무선 연결 (Bluetooth)

#### 📋 준비사항
- HC-05 또는 HC-06 Bluetooth 모듈
- STM32 보드의 UART3 포트

#### 🔗 연결 방법
1. **Bluetooth 모듈 연결**
   - HC-05 VCC → STM32 3.3V
   - HC-05 GND → STM32 GND
   - HC-05 TX → STM32 PB11 (UART3 RX)
   - HC-05 RX → STM32 PB10 (UART3 TX)

2. **페어링 설정**
   - HC-05 AT 모드로 진입
   - 페어링 PIN 설정 (기본: 1234)
   - PC에서 Bluetooth 장치 검색 및 연결

#### ⚙️ 소프트웨어 설정
```python
# Bluetooth 설정
BLUETOOTH_PORT = "COM8"  # 페어링 후 할당된 포트
BAUD_RATE = 9600
```

---

## 🎮 제어 방식별 명령어

### 1. 기본 이동 제어

| 명령어 | 기능 | 펌웨어 응답 | 설명 |
|--------|------|-------------|------|
| `FORWARD` | 전진 | `Moving Forward` | 로봇이 앞으로 이동 |
| `BACKWARD` | 후진 | `Moving Backward` | 로봇이 뒤로 이동 |
| `LEFT` | 좌회전 | `Turning Left` | 로봇이 왼쪽으로 회전 |
| `RIGHT` | 우회전 | `Turning Right` | 로봇이 오른쪽으로 회전 |
| `STOP` | 정지 | `Stopping` | 모든 모터 정지 |

### 2. 시스템 진단 명령어

| 명령어 | 기능 | 펌웨어 응답 | 설명 |
|--------|------|-------------|------|
| `PING` | 연결 테스트 | `PONG - Moebius Robot Ready` | 통신 상태 확인 |
| `STATUS` | 상태 조회 | `Encoders: ...\nMotors: ...\nPS2 Controller: ...` | 전체 시스템 상태 |
| `MOTOR_TEST` | 모터 테스트 | `Testing Motors...\nMotor Test Complete` | 모든 모터 동작 테스트 |
| `HELP` | 도움말 | `Available Commands:\nPING - Test connection\n...` | 지원 명령어 목록 |

### 3. 속도 제어

| 기능 | 설명 | 범위 |
|------|------|------|
| 속도 조절 | 슬라이더로 0-255 속도 설정 | 0 (정지) ~ 255 (최대) |
| 속도 전송 | `V` 명령으로 속도 값 전송 | 실시간 적용 |

---

## 🖥️ 사용자 인터페이스 가이드

### 1. 메인 화면 구성

#### 📍 연결 패널
- **포트 선택**: COM 포트 드롭다운 (자동 감지)
- **Baud Rate**: 9600 (기본값)
- **연결 버튼**: Connect/Disconnect
- **Bluetooth 섹션**: 스캔, 연결, 상태 표시

#### 🎮 제어 패널
```
    [전진]     [W]
[좌] [정지] [우]  [A][S][D]
    [후진]     [S]
```

#### 🔧 진단 패널
- **하드웨어 점검**: STM32, CH340, 모터 상태
- **고급 진단**: UART 신호, 연결 품질 측정
- **PS2/Bluetooth**: 회로 점검 및 상태 확인

#### 📊 모니터링 패널
- **실시간 로그**: 통신 메시지 실시간 표시
- **상태 표시**: 하드웨어 상태 아이콘
- **통계 정보**: 연결 품질, 명령 성공률

### 2. 사용 방법

#### 🚀 시작하기
1. **애플리케이션 실행**
   ```bash
   cd lottyBot_control
   python run_lotty_controller.py
   ```

2. **하드웨어 연결**
   - STM32 보드 전원 켜기
   - USB 케이블로 PC 연결
   - 포트 자동 감지 확인

3. **연결 설정**
   - 포트 선택 (COM7 등)
   - Baud Rate 확인 (9600)
   - Connect 버튼 클릭

#### 🎮 로봇 제어
1. **기본 이동**
   - 방향 버튼 클릭 또는 키보드 사용
   - W(전진), S(후진), A(좌), D(우), Space(정지)

2. **속도 조절**
   - 속도 슬라이더 조정
   - Send Speed 버튼으로 적용

3. **모터 테스트**
   - Motor Test 버튼 클릭
   - 모든 모터 순차 동작 확인

#### 🔍 진단 및 모니터링
1. **하드웨어 점검**
   - Check STM32: STM32 통신 상태
   - Check CH340: USB-Serial 변환기 상태
   - Check Motors: 모터 동작 테스트

2. **고급 진단**
   - UART 신호 테스트
   - 연결 품질 측정
   - 펌웨어 진단

---

## 🛠️ 개발자 가이드

### 1. 코드 구조

#### 📁 주요 파일
```
lottyBot_control/
├── main_app.py              # 메인 애플리케이션
├── ui_layout.py             # UI 레이아웃 정의
├── stm32_manager.py         # STM32 통신 관리
├── command_validator.py     # 명령어 검증 및 매핑
├── circuit_diagnostics.py   # 회로 진단
├── bluetooth_manager.py     # Bluetooth 관리
├── advanced_diagnostics.py  # 고급 진단 도구
├── connection_monitor.py    # 연결 모니터링
├── enhanced_log_parser.py   # 로그 파싱
└── run_lotty_controller.py  # 실행 스크립트
```

#### 🔧 핵심 클래스

**LottyControllerApp (main_app.py)**
```python
class LottyControllerApp:
    def __init__(self):
        self.stm32_manager = STM32Manager(self.on_rx_line)
        self.bluetooth_manager = BluetoothManager(self.on_rx_line)
        self.circuit_diagnostics = CircuitDiagnostics(...)
        self.ui = UILayout(self.root)
```

**STM32Manager (stm32_manager.py)**
```python
class STM32Manager:
    def connect(self, port: str, baud: int = 9600) -> bool
    def send_command(self, command: str, expect_response: bool = True) -> bool
    def check_stm32_status(self) -> Dict[str, Any]
    def check_motors(self) -> Dict[str, Any]
```

**CommandValidator (command_validator.py)**
```python
class STM32CommandValidator:
    def validate_command(self, command: str) -> Tuple[bool, str, Optional[str]]
    def get_supported_commands(self) -> Dict[str, List[str]]
```

### 2. 명령어 처리 흐름

```mermaid
graph TD
    A[사용자 입력] --> B[UI 이벤트]
    B --> C[CommandValidator]
    C --> D{명령어 유효성}
    D -->|유효| E[STM32Manager]
    D -->|무효| F[오류 메시지]
    E --> G[Serial 통신]
    G --> H[STM32 펌웨어]
    H --> I[응답 수신]
    I --> J[로그 표시]
    J --> K[UI 업데이트]
```

### 3. 통신 프로토콜

#### 📡 명령어 형식
```
명령어\n
예: PING\n, STATUS\n, FORWARD\n
```

#### 📨 응답 형식
```
PONG - Moebius Robot Ready
Encoders: FL=0, FR=0, RL=0, RR=0
Motors: FL=0, FR=0, RL=0, RR=0
PS2 Controller: Disconnected
```

### 4. 오류 처리

#### ⚠️ 일반적인 오류
- **Unknown command**: 펌웨어에서 지원하지 않는 명령
- **No response**: 통신 타임아웃
- **Connection failed**: 포트 연결 실패

#### 🔧 해결 방법
1. **명령어 확인**: HELP 명령으로 지원 명령어 확인
2. **연결 확인**: 포트 및 케이블 점검
3. **펌웨어 확인**: STM32 펌웨어 버전 및 설정 확인

---

## 📊 성능 및 제한사항

### 1. 성능 지표
- **통신 속도**: 9600 bps (안정적)
- **응답 시간**: 평균 100-300ms
- **명령 처리**: 실시간 처리 가능
- **동시 연결**: 1개 STM32 보드

### 2. 제한사항
- **PS2 미연결**: PC 제어 모드에서는 정상 (경고 무시)
- **Bluetooth**: HC-05/06 모듈 필요
- **전원**: STM32 보드 전원 공급 필요
- **거리**: 유선 연결 시 케이블 길이 제한

### 3. 호환성
- **OS**: Windows 10/11
- **Python**: 3.8+
- **STM32**: STM32F103 기반
- **Bluetooth**: HC-05/06 모듈

---

## 🚀 향후 개발 계획

### 1. 단기 계획 (v1.1)
- [ ] 웹 기반 제어 인터페이스
- [ ] 모바일 앱 지원
- [ ] 자율 주행 모드
- [ ] 센서 데이터 수집

### 2. 중기 계획 (v2.0)
- [ ] AI 기반 경로 계획
- [ ] 실시간 영상 스트리밍
- [ ] 다중 로봇 제어
- [ ] 클라우드 연동

### 3. 장기 계획 (v3.0)
- [ ] 완전 자율 주행
- [ ] 머신러닝 기반 제어
- [ ] IoT 플랫폼 통합
- [ ] 상용화 준비

---

## 📞 지원 및 문의

### 1. 기술 지원
- **이슈 리포트**: GitHub Issues
- **문서**: 프로젝트 README.md
- **코드 리뷰**: Pull Request

### 2. 개발 환경 설정
```bash
# 가상환경 생성
python -m venv .venv

# 가상환경 활성화
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# 의존성 설치
pip install -r requirements.txt

# 애플리케이션 실행
python run_lotty_controller.py
```

### 3. 의존성 패키지
```
pyserial>=3.5
pybluez>=0.23
tkinter (Python 기본 포함)
```

---

## 📝 변경 이력

### v1.0 (2025-09-07)
- ✅ 초기 버전 릴리스
- ✅ STM32 통신 구현
- ✅ 기본 로봇 제어 기능
- ✅ 하드웨어 진단 도구
- ✅ Bluetooth 지원
- ✅ 실시간 모니터링
- ✅ 펌웨어 호환성 개선
- ✅ PS2 미연결 상태 처리
- ✅ 로그 출력 최적화

---

## 🎯 주니어 개발자를 위한 팁

### 1. 코드 이해하기
- **main_app.py**부터 시작하여 전체 구조 파악
- **stm32_manager.py**에서 통신 로직 이해
- **ui_layout.py**에서 UI 구성 요소 확인

### 2. 디버깅 방법
- **로그 확인**: 실시간 로그로 통신 상태 파악
- **명령어 테스트**: HELP 명령으로 지원 명령어 확인
- **하드웨어 점검**: 진단 도구로 문제 원인 파악

### 3. 확장 개발
- **새로운 명령어**: command_validator.py에 추가
- **UI 개선**: ui_layout.py에서 레이아웃 수정
- **진단 기능**: circuit_diagnostics.py에 추가

### 4. 주의사항
- **명령어 형식**: 반드시 `\n`으로 끝나야 함
- **타임아웃 설정**: STM32 응답 시간 고려
- **에러 처리**: 통신 실패 시 적절한 처리 필요

---

**📅 최종 업데이트: 2025년 9월 7일**  
**👨‍💻 개발자: AI Assistant**  
**📧 문의: 프로젝트 저장소 Issues**

