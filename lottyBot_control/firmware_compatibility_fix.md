# 펌웨어 호환성 개선 및 기능 추가 계획

## 🔍 현재 문제점 분석

### 1. 명령어 프로토콜 불일치
- **문제**: PC 프로그램이 단문자 명령(?, P, S, M, F, B, L, R, X)을 전송하지만 STM32 펌웨어는 전체 문자열 명령만 인식
- **증상**: 모든 명령에 대해 "Unknown command" 응답
- **영향**: 핵심 기능(Ping, Status, Motor Test)이 모두 실패

### 2. PS2 미연결 상태 처리
- **문제**: PS2 컨트롤러가 연결되지 않으면 펌웨어가 주기적으로 경고를 출력하고 모터를 강제 정지
- **증상**: "PS2 Controller not connected" 반복 출력, 모터 제어 실패
- **영향**: PC 제어 시에도 모터가 정상 동작하지 않음

### 3. 미지원 기능 사용
- **문제**: 펌웨어에 없는 명령들(VERSION, HELLO, MODE_PC, MODE_BT, MODE_PS2) 사용
- **증상**: 타임아웃 및 "No response" 오류
- **영향**: 불필요한 오류 로그 및 사용자 혼란

## 🔧 수정 계획

### Phase 1: 명령어 프로토콜 통일
- [ ] `command_validator.py` - 단문자 명령을 전체 문자열로 매핑
- [ ] `stm32_manager.py` - 명령 전송 로직 수정
- [ ] `main_app.py` - 명령 호출 부분 수정

### Phase 2: PS2 미연결 상태 처리 개선
- [ ] `circuit_diagnostics.py` - PS2 진단 로직 개선
- [ ] `main_app.py` - PS2 관련 경고 처리 개선
- [ ] `ui_layout.py` - PS2 상태 표시 개선

### Phase 3: 미지원 기능 정리
- [ ] `ui_layout.py` - 미지원 기능 UI 제거
- [ ] `main_app.py` - 미지원 기능 이벤트 핸들러 제거
- [ ] `circuit_diagnostics.py` - 미지원 기능 진단 제거

### Phase 4: 통신 진단 로직 개선
- [ ] `advanced_diagnostics.py` - 불필요한 진단 제거
- [ ] `stm32_manager.py` - 통신 품질 측정 개선
- [ ] 로그 출력 최적화

## 📋 상세 수정 내용

### 1. 명령어 매핑 수정
```python
# 기존 (잘못된 매핑)
'P': 'PING'  # 단문자로 전송되어 Unknown command 발생

# 수정 후 (전체 문자열 전송)
'PING': 'PING'  # 직접 전체 문자열 전송
```

### 2. 지원 명령어 목록
- ✅ `PING` → `PONG - Moebius Robot Ready` 응답
- ✅ `STATUS` → 상태 정보 출력 (Encoders, Motors, PS2 상태)
- ✅ `MOTOR_TEST` → 모터 테스트 수행
- ✅ `FORWARD`, `BACKWARD`, `LEFT`, `RIGHT`, `STOP` → 이동 명령
- ✅ `HELP` → 도움말 출력

### 3. 미지원 명령어 제거
- ❌ `VERSION` (V)
- ❌ `HELLO` (I)
- ❌ `MODE_PC` (C)
- ❌ `MODE_BT`
- ❌ `MODE_PS2`
- ❌ `?` (기본 테스트)

### 4. PS2 미연결 상태 처리 개선
```python
# PC 제어 모드에서는 PS2 미연결을 정상 상태로 처리
if control_mode == 'PC':
    ps2_status = 'Not Required (PC Control)'
else:
    ps2_status = 'Disconnected (Warning)'
```

## 🎯 기대 효과

### 수정 후 개선 사항:
1. **정상 통신**: PING, STATUS, MOTOR_TEST 명령이 정상 응답
2. **깔끔한 로그**: Unknown command 오류 및 불필요한 경고 제거
3. **정확한 진단**: 실제 하드웨어 상태를 정확히 파악
4. **안정적 제어**: PC 제어 시 모터가 정상 동작
5. **사용자 경험 개선**: 불필요한 경고 메시지 제거

### 유지할 기능:
- ✅ 기본 이동 제어 (FORWARD, BACKWARD, LEFT, RIGHT, STOP)
- ✅ 모터 테스트 (MOTOR_TEST)
- ✅ 하드웨어 진단 (STM32, CH340, 모터)
- ✅ 실시간 로그 표시
- ✅ 로그 저장 기능
- ✅ Bluetooth 기본 검색 (Serial Port 기반)

## 📝 참고사항

- 현재 펌웨어는 9600bps로 설정됨
- 지원 명령어: PING, STATUS, MOTOR_TEST, FORWARD, BACKWARD, LEFT, RIGHT, STOP, HELP
- 미지원 명령어: VERSION, HELLO, MODE_PC, MODE_BT, MODE_PS2
- PS2 미연결 시 펌웨어가 모터를 강제 정지하는 특성 고려
- 향후 펌웨어 업데이트 시 PC 프로그램도 동시 업데이트 필요
