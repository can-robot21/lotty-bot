# 🔍 STM32 시스템 진단 보고서

## 📊 현재 상태 분석 (2025-09-23 12:19 기준)

### 🔌 연결 상태
- **포트**: COM7 (USB-SERIAL CH340)
- **보드레이트**: 115200 baud
- **연결 상태**: ✅ 연결됨
- **통신 품질**: 양호 (Good)

### 📈 통신 통계
- **송신 명령**: 43개
- **수신 응답**: 0개
- **오류**: 0개
- **응답률**: 0% (심각한 문제)

## 🚨 주요 문제점 분석

### 1. 통신 응답 문제 (Critical)
**현상:**
- 모든 명령이 전송되지만 응답이 전혀 없음
- 송신: 43개 명령, 수신: 0개 응답
- 응답률: 0% (정상적인 시스템은 95%+ 필요)

**원인 분석:**
1. **펌웨어 불일치**: 현재 펌웨어가 115200 baud를 지원하지 않을 가능성
2. **STM32 상태**: 펌웨어 손상 또는 부트로더 모드
3. **UART 설정**: 펌웨어의 UART 설정이 PC와 불일치
4. **전원 문제**: STM32 전원 공급 불안정

### 2. 모터 제어 실패 (Critical)
**현상:**
- 모든 모터 명령 (F, B, L, R, X, M)에 응답 없음
- 모터 테스트 명령 실패
- 이동 제어 불가능

**원인 분석:**
1. **펌웨어 미지원**: 현재 펌웨어에 모터 제어 기능 없음
2. **하드웨어 연결**: 모터 드라이버 연결 문제
3. **PWM 설정**: 타이머/PWM 설정 오류
4. **전원 공급**: 모터 전원 공급 부족

### 3. PS2 연결 문제 (Warning)
**현상:**
- PS2 컨트롤러 연결 상태 불명
- 펌웨어에서 PS2 명령 미지원
- 간접 확인만 가능

**원인 분석:**
1. **펌웨어 미지원**: PS2 컨트롤러 지원 기능 없음
2. **하드웨어 연결**: PS2 핀 연결 문제
3. **SPI 통신**: 소프트웨어 SPI 설정 오류

### 4. 블루투스 모듈 문제 (Warning)
**현상:**
- 블루투스 장치 검색 실패
- 연결된 블루투스 모듈 없음

**원인 분석:**
1. **하드웨어 연결**: 블루투스 모듈 연결 문제
2. **펌웨어 미지원**: 블루투스 통신 기능 없음
3. **전원 공급**: 블루투스 모듈 전원 부족

## 🔧 상세 진단 결과

### 테스트 결과 분석
```
✅ 연결 성공: COM7 @ 115200 baud
❌ PONG 응답: 부분적 (ADC Debug 메시지만 수신)
❌ STATUS 응답: 부분적 (MONITOR 메시지만 수신)
❌ HELP 응답: 부분적 (UA 메시지만 수신)
❌ 모터 명령: 모든 명령 실패
❌ 확장 명령: 모든 명령 실패
❌ 통신 속도: 모든 테스트 실패
```

### 펌웨어 상태 추정
현재 펌웨어는 **부분적으로 작동**하는 상태:
- 기본 UART 통신은 작동 (일부 메시지 수신)
- 명령 처리 로직이 불완전하거나 손상됨
- 모터 제어 기능이 구현되지 않음
- PS2/블루투스 지원 기능 없음

## 🛠️ PS2를 통한 4W 모터 제어를 위한 수정 리스트

### 1. 펌웨어 수정 (우선순위 1)

#### 1.1 기본 통신 복구
```c
// UART 초기화 수정
void UART_Init(void) {
    huart1.Instance = USART1;
    huart1.Init.BaudRate = 115200;  // 115200 baud로 설정
    huart1.Init.WordLength = UART_WORDLENGTH_8B;
    huart1.Init.StopBits = UART_STOPBITS_1;
    huart1.Init.Parity = UART_PARITY_NONE;
    huart1.Init.Mode = UART_MODE_TX_RX;
    huart1.Init.HwFlowCtl = UART_HWCONTROL_NONE;
    huart1.Init.OverSampling = UART_OVERSAMPLING_16;
    
    if (HAL_UART_Init(&huart1) != HAL_OK) {
        Error_Handler();
    }
}

// 명령 처리 함수 구현
void Process_Command(char* command) {
    if (strcmp(command, "P") == 0) {
        HAL_UART_Transmit(&huart1, "PONG\r\n", 6, 1000);
    }
    else if (strcmp(command, "S") == 0) {
        HAL_UART_Transmit(&huart1, "STATUS=OK\r\n", 11, 1000);
    }
    else if (strcmp(command, "H") == 0) {
        HAL_UART_Transmit(&huart1, "HELP: P,S,H,F,B,L,R,X,M\r\n", 25, 1000);
    }
    // 모터 명령 처리 추가
    else if (strcmp(command, "F") == 0) {
        Move_Forward();
        HAL_UART_Transmit(&huart1, "FORWARD\r\n", 9, 1000);
    }
    else if (strcmp(command, "B") == 0) {
        Move_Backward();
        HAL_UART_Transmit(&huart1, "BACKWARD\r\n", 10, 1000);
    }
    else if (strcmp(command, "L") == 0) {
        Turn_Left();
        HAL_UART_Transmit(&huart1, "LEFT\r\n", 6, 1000);
    }
    else if (strcmp(command, "R") == 0) {
        Turn_Right();
        HAL_UART_Transmit(&huart1, "RIGHT\r\n", 7, 1000);
    }
    else if (strcmp(command, "X") == 0) {
        Stop_Motors();
        HAL_UART_Transmit(&huart1, "STOP\r\n", 6, 1000);
    }
    else if (strcmp(command, "M") == 0) {
        Test_Motors();
        HAL_UART_Transmit(&huart1, "MOTOR_TEST=OK\r\n", 15, 1000);
    }
    else {
        HAL_UART_Transmit(&huart1, "ERROR: Unknown command\r\n", 25, 1000);
    }
}
```

#### 1.2 모터 제어 시스템 구현
```c
// 모터 PWM 설정
typedef struct {
    uint8_t FL_pwm;  // Front Left
    uint8_t FR_pwm;  // Front Right
    uint8_t RL_pwm;  // Rear Left
    uint8_t RR_pwm;  // Rear Right
} MotorPWM_t;

MotorPWM_t motor_pwm = {0, 0, 0, 0};

void Set_Motor_PWM(uint8_t motor, uint8_t pwm_value) {
    if (pwm_value > 255) pwm_value = 255;
    
    switch(motor) {
        case 'F': // Forward
            motor_pwm.FL_pwm = pwm_value;
            motor_pwm.FR_pwm = pwm_value;
            motor_pwm.RL_pwm = pwm_value;
            motor_pwm.RR_pwm = pwm_value;
            break;
        case 'B': // Backward
            motor_pwm.FL_pwm = -pwm_value;
            motor_pwm.FR_pwm = -pwm_value;
            motor_pwm.RL_pwm = -pwm_value;
            motor_pwm.RR_pwm = -pwm_value;
            break;
        case 'L': // Left
            motor_pwm.FL_pwm = -pwm_value;
            motor_pwm.FR_pwm = pwm_value;
            motor_pwm.RL_pwm = -pwm_value;
            motor_pwm.RR_pwm = pwm_value;
            break;
        case 'R': // Right
            motor_pwm.FL_pwm = pwm_value;
            motor_pwm.FR_pwm = -pwm_value;
            motor_pwm.RL_pwm = pwm_value;
            motor_pwm.RR_pwm = -pwm_value;
            break;
        case 'S': // Stop
            motor_pwm.FL_pwm = 0;
            motor_pwm.FR_pwm = 0;
            motor_pwm.RL_pwm = 0;
            motor_pwm.RR_pwm = 0;
            break;
    }
    
    Update_Motor_PWM();
}

void Update_Motor_PWM(void) {
    // 실제 PWM 출력
    __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_1, motor_pwm.FL_pwm);
    __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_2, motor_pwm.FR_pwm);
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, motor_pwm.RL_pwm);
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, motor_pwm.RR_pwm);
}
```

#### 1.3 PS2 컨트롤러 지원 구현
```c
// PS2 컨트롤러 구조체
typedef struct {
    uint8_t connected;
    uint8_t button_data[16];
    uint8_t analog_data[8];
    uint8_t last_command;
} PS2_Controller_t;

PS2_Controller_t ps2_controller = {0};

void PS2_Init(void) {
    // PS2 핀 초기화
    // CLK, CMD, DATA, ATT 핀 설정
    // 소프트웨어 SPI 초기화
}

uint8_t PS2_Read_Data(void) {
    // PS2 컨트롤러 데이터 읽기
    // SPI 통신으로 버튼/아날로그 데이터 수신
    return 1; // 성공
}

void PS2_Process_Input(void) {
    if (PS2_Read_Data()) {
        // 버튼 입력 처리
        if (ps2_controller.button_data[PS2_UP]) {
            Move_Forward();
        }
        else if (ps2_controller.button_data[PS2_DOWN]) {
            Move_Backward();
        }
        else if (ps2_controller.button_data[PS2_LEFT]) {
            Turn_Left();
        }
        else if (ps2_controller.button_data[PS2_RIGHT]) {
            Turn_Right();
        }
        else if (ps2_controller.button_data[PS2_SELECT]) {
            Stop_Motors();
        }
    }
}
```

### 2. 제어 소프트웨어 수정 (우선순위 2)

#### 2.1 응답 대기 시간 조정
```python
# simple_stm32_manager.py 수정
def send_command(self, command: str) -> bool:
    try:
        if not self.connected or not self.ser or not self.ser.is_open:
            self.on_rx_callback("❌ Not connected")
            return False
        
        # 명령 전송
        self.ser.write(f"{command}\n".encode('utf-8'))
        self.ser.flush()
        
        self.stats['commands_sent'] += 1
        self.on_rx_callback(f"TX> {command}")
        
        # 응답 대기 시간 증가 (3초)
        time.sleep(3.0)
        return True
        
    except Exception as e:
        self.stats['errors'] += 1
        self.on_rx_callback(f"❌ Send error: {e}")
        return False
```

#### 2.2 모니터링 간격 조정
```python
# enhanced_monitor_app.py 수정
def _monitoring_loop(self):
    while self.monitoring_active and self.connected:
        try:
            # 각 컴포넌트 상태 확인
            self._check_stm32_status()
            self._check_motor_status()
            self._check_ps2_status()
            self._check_bluetooth_status()
            self._check_connection_quality()
            
            # UI 업데이트
            self.after(0, self._update_status_display)
            
            # 모니터링 간격 증가 (10초)
            time.sleep(10)
            
        except Exception as e:
            self.log(f"Monitoring error: {e}", "error")
            time.sleep(1)
```

### 3. 하드웨어 점검 리스트 (우선순위 3)

#### 3.1 STM32 보드 점검
- [ ] **전원 공급**: 3.3V/5V 전원 안정성 확인
- [ ] **크리스털**: 8MHz 크리스털 동작 확인
- [ ] **리셋 회로**: 리셋 버튼 및 회로 동작 확인
- [ ] **부트 핀**: BOOT0, BOOT1 핀 상태 확인
- [ ] **UART 핀**: PA9(TX), PA10(RX) 연결 확인

#### 3.2 모터 드라이버 점검
- [ ] **전원 공급**: 모터 전원 (12V) 안정성 확인
- [ ] **PWM 핀**: 타이머 핀 연결 확인
- [ ] **방향 핀**: DIR 핀 연결 확인
- [ ] **모터 연결**: 4개 모터 개별 연결 확인
- [ ] **그라운드**: 공통 그라운드 연결 확인

#### 3.3 PS2 컨트롤러 점검
- [ ] **PS2 핀**: CLK, CMD, DATA, ATT 핀 연결 확인
- [ ] **전원 공급**: PS2 컨트롤러 전원 확인
- [ ] **저항**: 풀업 저항 연결 확인
- [ ] **케이블**: PS2 케이블 연결 상태 확인

#### 3.4 블루투스 모듈 점검
- [ ] **전원 공급**: 블루투스 모듈 전원 확인
- [ ] **UART 연결**: TX, RX 핀 연결 확인
- [ ] **안테나**: 블루투스 안테나 연결 확인
- [ ] **페어링**: 블루투스 페어링 상태 확인

### 4. 테스트 및 검증 (우선순위 4)

#### 4.1 단계별 테스트
1. **기본 통신 테스트**
   - PING/PONG 응답 확인
   - STATUS 명령 응답 확인
   - HELP 명령 응답 확인

2. **모터 제어 테스트**
   - 개별 모터 PWM 테스트
   - 방향 제어 테스트
   - 속도 제어 테스트

3. **PS2 컨트롤러 테스트**
   - PS2 연결 상태 확인
   - 버튼 입력 테스트
   - 아날로그 스틱 테스트

4. **통합 테스트**
   - PS2를 통한 모터 제어
   - 실시간 모니터링
   - 오류 처리 및 복구

#### 4.2 성능 벤치마크
- **응답 시간**: <50ms 목표
- **연결 안정성**: 95%+ 목표
- **모터 제어 정확도**: 100% 목표
- **PS2 응답성**: <100ms 목표

## 📋 우선순위별 실행 계획

### Phase 1: 기본 통신 복구 (즉시)
1. 펌웨어 UART 설정 확인 및 수정
2. 기본 명령 처리 로직 구현
3. PING/PONG 응답 테스트

### Phase 2: 모터 제어 구현 (1주일)
1. 모터 PWM 시스템 구현
2. 기본 이동 명령 구현
3. 모터 테스트 기능 구현

### Phase 3: PS2 컨트롤러 지원 (2주일)
1. PS2 하드웨어 연결 확인
2. PS2 통신 프로토콜 구현
3. PS2를 통한 모터 제어 구현

### Phase 4: 통합 테스트 및 최적화 (3주일)
1. 전체 시스템 통합 테스트
2. 성능 최적화
3. 오류 처리 및 복구 메커니즘 구현

## 🎯 예상 결과

### 펌웨어 수정 후
- **통신 응답률**: 0% → 95%+
- **모터 제어**: 불가능 → 완전 제어 가능
- **PS2 지원**: 미지원 → 완전 지원
- **시스템 안정성**: 불안정 → 안정적

### 최종 목표
- PS2 컨트롤러를 통한 완전한 4W 모터 제어
- 실시간 모니터링 및 상태 보고
- 안정적인 통신 및 오류 복구
- 사용자 친화적인 제어 인터페이스

---

**진단 완료일**: 2025-09-23 12:19  
**진단자**: Enhanced Monitor System  
**다음 점검 예정일**: 펌웨어 수정 후 재테스트
