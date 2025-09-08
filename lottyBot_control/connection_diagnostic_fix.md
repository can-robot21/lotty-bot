# 연결 및 제어 진단 불일치 해결 방안

## 🔍 현재 문제점 분석

### 1. 명령어 프로토콜 불일치
- **문제**: PC 프로그램이 단문자 명령(?, P, S, V, I, C, M)을 전송하지만 STM32 펌웨어는 전체 문자열 명령만 인식
- **증상**: 모든 명령에 대해 "Unknown command" 응답
- **영향**: 핵심 기능(Ping, Status, Motor Test)이 모두 실패

### 2. 미지원 명령 사용
- **문제**: 펌웨어에 없는 명령들(VERSION, HELLO, MODE_PC, MODE_BT, MODE_PS2) 사용
- **증상**: 타임아웃 및 "No response" 오류
- **영향**: 불필요한 오류 로그 및 사용자 혼란

### 3. 모터 테스트 로직 오류
- **문제**: 개별 모터 테스트 시도하지만 펌웨어는 전체 모터 테스트만 지원
- **증상**: 모든 모터 테스트 실패
- **영향**: 하드웨어 상태 오진

## 🔧 수정 계획

### Phase 1: 명령어 매핑 수정
- [ ] `command_validator.py` - 단문자 명령을 전체 문자열로 매핑
- [ ] `stm32_manager.py` - 명령 전송 로직 수정
- [ ] `main_app.py` - 명령 호출 부분 수정

### Phase 2: 미지원 기능 제거
- [ ] `ui_layout.py` - 미지원 기능 UI 제거
- [ ] `main_app.py` - 미지원 기능 이벤트 핸들러 제거
- [ ] `circuit_diagnostics.py` - 미지원 기능 진단 제거

### Phase 3: 모터 테스트 로직 개선
- [ ] `stm32_manager.py` - 모터 테스트 로직 단순화
- [ ] `main_app.py` - 모터 테스트 결과 처리 개선

### Phase 4: 진단 로직 정리
- [ ] `advanced_diagnostics.py` - 불필요한 진단 제거
- [ ] `circuit_diagnostics.py` - PS2/Bluetooth 진단 간소화

## 📋 상세 수정 내용

### 1. 명령어 매핑 수정
```python
# 기존 (잘못된 매핑)
'P': 'PING'  # 단문자로 전송되어 Unknown command 발생

# 수정 후 (전체 문자열 전송)
'PING': 'PING'  # 직접 전체 문자열 전송
```

### 2. 지원 명령어 목록
- ✅ `PING` → `PONG` 응답
- ✅ `STATUS` → 상태 정보 출력
- ✅ `MOTOR_TEST` → 모터 테스트
- ✅ `FORWARD`, `BACKWARD`, `LEFT`, `RIGHT`, `STOP` → 이동 명령
- ✅ `HELP` → 도움말

### 3. 미지원 명령어 제거
- ❌ `VERSION` (V)
- ❌ `HELLO` (I)
- ❌ `MODE_PC` (C)
- ❌ `MODE_BT`
- ❌ `MODE_PS2`
- ❌ `?` (기본 테스트)

### 4. 모터 테스트 로직 개선
```python
# 기존 (개별 모터 테스트 시도)
for motor in ['FL', 'FR', 'RL', 'RR']:
    send_command('M')  # Unknown command 발생

# 수정 후 (전체 모터 테스트)
send_command('MOTOR_TEST')  # 정상 응답
```

## 🎯 기대 효과

### 수정 후 개선 사항:
1. **정상 통신**: PING, STATUS, MOTOR_TEST 명령이 정상 응답
2. **깔끔한 로그**: Unknown command 오류 및 불필요한 경고 제거
3. **정확한 진단**: 실제 하드웨어 상태를 정확히 파악
4. **안정적 제어**: CH340 유선 제어가 안정적으로 동작

### 유지할 기능:
- ✅ 기본 이동 제어 (F, B, L, R, S)
- ✅ 속도 제어 (V 명령)
- ✅ 하드웨어 진단 (STM32, CH340, 모터)
- ✅ 실시간 로그 표시
- ✅ 로그 저장 기능

## 📝 참고사항

- 현재 펌웨어는 9600bps로 설정됨
- 지원 명령어: PING, STATUS, MOTOR_TEST, FORWARD, BACKWARD, LEFT, RIGHT, STOP, HELP
- 미지원 명령어: VERSION, HELLO, MODE_PC, MODE_BT, MODE_PS2
- 향후 펌웨어 업데이트 시 PC 프로그램도 동시 업데이트 필요
