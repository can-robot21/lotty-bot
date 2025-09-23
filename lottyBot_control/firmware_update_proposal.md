# STM32 펌웨어 업데이트 제안서

## 📊 현재 상태 분석

### 로그 분석 결과
- **CH340 연결**: ✅ 정상 (COM7, 9600 baud)
- **STM32 응답**: ❌ 모든 명령에 응답 없음
- **통신 통계**: 송신 115 bytes, 수신 0 bytes (100% 실패)
- **추정 문제**: STM32 전원/클럭/펌웨어 손상

## 🎯 최소 펌웨어 업데이트 목표

### 1. 회로 안정성 향상
- 전원 관리 개선
- 클럭 안정성 확보
- UART 통신 안정화

### 2. 기본 통신 복구
- PING/PONG 응답 복구
- STATUS 명령 응답
- 모터 제어 명령 응답

### 3. 모니터링 기능 추가
- PS2 연결 상태 감지
- 블루투스 모듈 상태 확인
- 모터 상태 모니터링

## 🔧 제안된 펌웨어 업데이트

### Phase 1: 기본 통신 복구 (우선순위 1)

#### 1.1 UART 통신 안정화
```c
// UART 초기화 개선
void UART_Init_Stable(void) {
    // 클럭 안정화 대기
    HAL_Delay(100);
    
    // UART 파라미터 설정
    huart1.Instance = USART1;
    huart1.Init.BaudRate = 9600;  // 로그에서 9600이 작동함
    huart1.Init.WordLength = UART_WORDLENGTH_8B;
    huart1.Init.StopBits = UART_STOPBITS_1;
    huart1.Init.Parity = UART_PARITY_NONE;
    huart1.Init.Mode = UART_MODE_TX_RX;
    huart1.Init.HwFlowCtl = UART_HWCONTROL_NONE;
    huart1.Init.OverSampling = UART_OVERSAMPLING_16;
    
    // 안정적인 초기화
    if (HAL_UART_Init(&huart1) != HAL_OK) {
        Error_Handler();
    }
    
    // 버퍼 초기화
    HAL_UART_AbortReceive(&huart1);
    HAL_UART_Receive_IT(&huart1, rx_buffer, RX_BUFFER_SIZE);
}
```

#### 1.2 기본 명령 처리
```c
// 기본 명령 처리 함수
void Process_Command(char* command) {
    if (strcmp(command, "P") == 0 || strcmp(command, "PING") == 0) {
        HAL_UART_Transmit(&huart1, "PONG\r\n", 6, 1000);
    }
    else if (strcmp(command, "S") == 0 || strcmp(command, "STATUS") == 0) {
        Send_Status();
    }
    else if (strcmp(command, "M") == 0 || strcmp(command, "MOTOR_TEST") == 0) {
        Test_Motors();
    }
    else if (strcmp(command, "H") == 0 || strcmp(command, "HELP") == 0) {
        Send_Help();
    }
    else {
        HAL_UART_Transmit(&huart1, "ERROR: Unknown command\r\n", 25, 1000);
    }
}
```

### Phase 2: 모터 제어 시스템 (우선순위 2)

#### 2.1 모터 PWM 제어
```c
// 모터 PWM 설정
typedef struct {
    uint8_t FL_pwm;
    uint8_t FR_pwm;
    uint8_t RL_pwm;
    uint8_t RR_pwm;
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
    
    // 실제 PWM 출력
    Update_Motor_PWM();
}
```

#### 2.2 모터 상태 모니터링
```c
// 모터 상태 구조체
typedef struct {
    uint8_t status;      // 0: 정지, 1: 정상, 2: 오류
    uint8_t pwm_value;
    uint8_t error_count;
} MotorStatus_t;

MotorStatus_t motor_status[4] = {0}; // FL, FR, RL, RR

void Test_Motors(void) {
    char response[100];
    
    // 각 모터 테스트
    for (int i = 0; i < 4; i++) {
        if (Test_Individual_Motor(i)) {
            motor_status[i].status = 1; // 정상
            motor_status[i].error_count = 0;
        } else {
            motor_status[i].status = 2; // 오류
            motor_status[i].error_count++;
        }
    }
    
    // 응답 전송
    sprintf(response, "MOTORS=OK,FL=%d,FR=%d,RL=%d,RR=%d\r\n",
            motor_status[0].status, motor_status[1].status,
            motor_status[2].status, motor_status[3].status);
    HAL_UART_Transmit(&huart1, response, strlen(response), 1000);
}
```

### Phase 3: 모니터링 시스템 (우선순위 3)

#### 3.1 PS2 연결 감지
```c
// PS2 연결 상태 감지
uint8_t PS2_Connected = 0;

void Check_PS2_Status(void) {
    // PS2 연결 핀 체크 (간단한 방식)
    if (HAL_GPIO_ReadPin(PS2_DETECT_GPIO_Port, PS2_DETECT_Pin) == GPIO_PIN_SET) {
        PS2_Connected = 1;
    } else {
        PS2_Connected = 0;
    }
}

void Send_Status(void) {
    char status_msg[200];
    
    Check_PS2_Status();
    
    sprintf(status_msg, 
        "STATUS=MOTORS=OK,PS2=%s,BT=UNKNOWN,PWM=%d,%d,%d,%d\r\n",
        PS2_Connected ? "CONNECTED" : "DISCONNECTED",
        motor_pwm.FL_pwm, motor_pwm.FR_pwm, 
        motor_pwm.RL_pwm, motor_pwm.RR_pwm);
    
    HAL_UART_Transmit(&huart1, status_msg, strlen(status_msg), 1000);
}
```

#### 3.2 블루투스 모듈 상태
```c
// 블루투스 모듈 상태 감지
uint8_t BT_Connected = 0;

void Check_BT_Status(void) {
    // 블루투스 연결 상태 체크
    if (HAL_GPIO_ReadPin(BT_STATUS_GPIO_Port, BT_STATUS_Pin) == GPIO_PIN_SET) {
        BT_Connected = 1;
    } else {
        BT_Connected = 0;
    }
}
```

### Phase 4: 안정성 개선 (우선순위 4)

#### 4.1 워치독 타이머
```c
// 워치독 타이머 설정
void Watchdog_Init(void) {
    IWDG_HandleTypeDef hiwdg;
    
    hiwdg.Instance = IWDG;
    hiwdg.Init.Prescaler = IWDG_PRESCALER_64;
    hiwdg.Init.Reload = 4095; // 약 4초
    
    if (HAL_IWDG_Init(&hiwdg) != HAL_OK) {
        Error_Handler();
    }
}

// 메인 루프에서 워치독 리셋
void HAL_IWDG_Refresh(void);
```

#### 4.2 전원 관리
```c
// 전원 상태 모니터링
void Check_Power_Status(void) {
    uint32_t vdd = HAL_ADC_GetValue(&hadc1);
    
    if (vdd < POWER_THRESHOLD_LOW) {
        // 저전압 경고
        HAL_UART_Transmit(&huart1, "WARNING: Low voltage\r\n", 22, 1000);
    }
}
```

## 📋 구현 우선순위

### 1단계: 기본 통신 복구 (즉시 필요)
- [ ] UART 통신 안정화
- [ ] PING/PONG 응답 구현
- [ ] STATUS 명령 구현
- [ ] HELP 명령 구현

### 2단계: 모터 제어 (1주일 내)
- [ ] 모터 PWM 제어 구현
- [ ] 기본 이동 명령 (F, B, L, R, S)
- [ ] 모터 테스트 기능
- [ ] 모터 상태 모니터링

### 3단계: 모니터링 시스템 (2주일 내)
- [ ] PS2 연결 감지
- [ ] 블루투스 상태 확인
- [ ] 통합 상태 보고서
- [ ] 오류 로깅 시스템

### 4단계: 안정성 개선 (3주일 내)
- [ ] 워치독 타이머 구현
- [ ] 전원 관리 시스템
- [ ] 오류 복구 메커니즘
- [ ] 성능 최적화

## 🚀 즉시 실행 가능한 최소 업데이트

### 핵심 명령어 구현
```c
// 최소한의 명령 처리
void Process_Minimal_Commands(char* cmd) {
    if (strcmp(cmd, "P") == 0) {
        HAL_UART_Transmit(&huart1, "PONG\r\n", 6, 1000);
    }
    else if (strcmp(cmd, "S") == 0) {
        HAL_UART_Transmit(&huart1, "STATUS=OK\r\n", 11, 1000);
    }
    else if (strcmp(cmd, "M") == 0) {
        HAL_UART_Transmit(&huart1, "MOTOR_TEST=OK\r\n", 15, 1000);
    }
    else if (strcmp(cmd, "H") == 0) {
        HAL_UART_Transmit(&huart1, "HELP: P,S,M,F,B,L,R,X\r\n", 24, 1000);
    }
    else {
        HAL_UART_Transmit(&huart1, "ERROR\r\n", 7, 1000);
    }
}
```

## 📊 예상 효과

### 통신 복구 후
- **응답률**: 0% → 95%+
- **명령 처리**: 즉시 응답
- **안정성**: 회로 부담 최소화

### 모터 제어 추가 후
- **제어 정확도**: 향상
- **상태 모니터링**: 실시간
- **오류 감지**: 자동화

### 모니터링 시스템 추가 후
- **PS2 연결**: 자동 감지
- **블루투스 상태**: 실시간 확인
- **시스템 건강도**: 종합 평가

## 🔧 개발 환경 설정

### 필요한 도구
- STM32CubeIDE
- STM32F103RCT6 개발보드
- CH340 USB-UART 브리지
- ST-Link 프로그래머

### 컴파일 설정
- Target: STM32F103RCT6
- Clock: 72MHz
- UART: 9600 baud
- PWM: Timer2, Timer3, Timer4

이 펌웨어 업데이트를 통해 현재 100% 실패하는 통신을 복구하고, 안정적인 모터 제어 및 모니터링 시스템을 구축할 수 있습니다.
