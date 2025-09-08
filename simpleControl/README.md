# Arduino WiFi 4W 주행키트 제어기 (SimpleControl)

Arduino WiFi 보드를 통해 STM32 기반 4W 주행키트를 제어하는 Android 애플리케이션입니다.

## 🚀 주요 기능

### WiFi 네트워크 검색
- 주변 WiFi 네트워크 자동 검색
- 네트워크 보안 정보 표시 (WPA, WEP, Open)
- 드롭다운 목록으로 네트워크 선택
- 실시간 WiFi 상태 모니터링

### Arduino WiFi 연결
- Arduino WiFi 보드의 IP 주소와 포트를 입력하여 WiFi 연결
- 연결 상태 실시간 모니터링
- 자동 하트비트로 연결 상태 확인

### 4W 주행키트 제어
- **기본 이동**: 전진(▲), 후진(▼), 좌이동(◀), 우이동(▶)
- **회전 제어**: 좌회전(◀), 우회전(▶), 정지(■)
- **속도 제어**: 0-100% 속도 조절 (SeekBar)

### 통신 모니터링
- 실시간 통신 로그 표시
- 명령 전송/응답 수신 상태 확인
- 연결 상태 시각적 표시

## 📱 UI 구성

### 1. WiFi 네트워크 검색 섹션
- WiFi 검색 버튼
- 사용 가능한 WiFi 네트워크 목록 (드롭다운)
- 네트워크 보안 정보 표시

### 2. Arduino WiFi 연결 섹션
- IP 주소 입력 필드
- 포트 번호 입력 필드 (기본값: 80)
- 연결/연결 해제 버튼
- 연결 상태 표시

### 3. 속도 제어 섹션
- 0-100% 속도 조절 슬라이더
- 현재 속도 표시

### 4. 4W 주행키트 제어 섹션
- 직관적인 방향 제어 버튼들
- 전진/후진, 좌우 이동, 회전 제어
- 정지 버튼으로 즉시 정지

### 5. 통신 로그 섹션
- 실시간 통신 상태 표시
- 로그 클리어 기능
- 검은 배경에 흰색 텍스트로 가독성 향상

## 🔧 설정 방법

### 1. 권한 설정
앱이 WiFi 네트워크를 검색하려면 다음 권한이 필요합니다:
- `ACCESS_FINE_LOCATION`: 정확한 위치 정보 (WiFi 검색용)
- `ACCESS_COARSE_LOCATION`: 대략적인 위치 정보
- `ACCESS_WIFI_STATE`: WiFi 상태 확인
- `CHANGE_WIFI_STATE`: WiFi 설정 변경
- `INTERNET`: 인터넷 연결

### 2. Arduino WiFi 보드 설정

#### 지원되는 보드
- **ESP32 기반**: ESP32 DevKit, ESP32-WROOM-32 등
- **ESP8266 기반**: NodeMCU, Wemos D1 Mini 등
- **Arduino WiFi 보드**: Arduino Uno WiFi Rev2, Arduino Nano 33 IoT 등

#### 하드웨어 연결
```
Arduino WiFi 보드 <-> STM32
- Arduino 핀 2 (RX) <-> STM32 TX
- Arduino 핀 3 (TX) <-> STM32 RX
- GND <-> GND
- 3.3V/5V <-> VCC (전압 레벨 확인 필요)
```

#### 펌웨어 업로드
1. Arduino IDE에서 `arduino_wifi_4w_controller.ino` 파일을 열기
2. 보드 타입과 포트 선택
3. WiFi SSID와 비밀번호 설정
4. 펌웨어 업로드

### 3. STM32 설정
STM32는 Arduino WiFi 보드로부터 UART 명령을 받아 4W 주행키트를 제어합니다.

```cpp
// STM32 예시 코드 (STM32CubeIDE)
#include "main.h"
#include "usart.h"

// UART 수신 버퍼
char rxBuffer[32];
uint8_t rxIndex = 0;

// 4W 모터 제어 함수들
void moveForward() {
    // 전진 로직 구현
}

void moveBackward() {
    // 후진 로직 구현
}

void moveLeft() {
    // 좌이동 로직 구현
}

void moveRight() {
    // 우이동 로직 구현
}

void stopMotors() {
    // 정지 로직 구현
}

void turnLeft() {
    // 좌회전 로직 구현
}

void turnRight() {
    // 우회전 로직 구현
}

void setSpeed(uint8_t speed) {
    // 속도 설정 로직 구현
}

// UART 수신 인터럽트 처리
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART1) {
        char receivedChar = rxBuffer[rxIndex];
        
        if (receivedChar == '\n' || receivedChar == '\r') {
            rxBuffer[rxIndex] = '\0';
            processCommand(rxBuffer);
            rxIndex = 0;
        } else if (rxIndex < 31) {
            rxBuffer[rxIndex++] = receivedChar;
        }
        
        // 다음 문자 수신 대기
        HAL_UART_Receive_IT(&huart1, (uint8_t*)&rxBuffer[rxIndex], 1);
    }
}

void processCommand(char* command) {
    if (strcmp(command, "F") == 0) {
        moveForward();
        sendResponse("OK FORWARD");
    }
    else if (strcmp(command, "B") == 0) {
        moveBackward();
        sendResponse("OK BACKWARD");
    }
    else if (strcmp(command, "L") == 0) {
        moveLeft();
        sendResponse("OK LEFT");
    }
    else if (strcmp(command, "R") == 0) {
        moveRight();
        sendResponse("OK RIGHT");
    }
    else if (strcmp(command, "S") == 0) {
        stopMotors();
        sendResponse("OK STOP");
    }
    else if (strcmp(command, "SL") == 0) {
        turnLeft();
        sendResponse("OK TURN_LEFT");
    }
    else if (strcmp(command, "SR") == 0) {
        turnRight();
        sendResponse("OK TURN_RIGHT");
    }
    else if (strncmp(command, "SPEED:", 6) == 0) {
        uint8_t speed = atoi(command + 6);
        setSpeed(speed);
        sendResponse("OK SPEED_SET");
    }
    else if (strcmp(command, "INIT") == 0) {
        sendResponse("OK INIT_COMPLETE");
    }
    else {
        sendResponse("ERROR UNKNOWN_COMMAND");
    }
}

void sendResponse(const char* response) {
    HAL_UART_Transmit(&huart1, (uint8_t*)response, strlen(response), 1000);
    HAL_UART_Transmit(&huart1, (uint8_t*)"\r\n", 2, 1000);
}
```

### 4. Android 앱 설정
1. 앱을 실행합니다
2. "WiFi 검색" 버튼을 눌러 주변 WiFi 네트워크를 검색합니다
3. 드롭다운에서 원하는 네트워크를 선택합니다
4. Arduino WiFi 보드의 IP 주소를 입력합니다
5. 포트 번호를 입력합니다 (기본값: 80)
6. "연결" 버튼을 눌러 연결합니다

## 📋 통신 프로토콜

### Android 앱 ↔ Arduino WiFi
- **프로토콜**: HTTP GET 요청
- **포트**: 80 (기본값)
- **명령 형식**: `GET /control?cmd=명령 HTTP/1.1`

### Arduino WiFi ↔ STM32
- **프로토콜**: UART (Serial)
- **통신 속도**: 9600 bps
- **명령 형식**: 단일 라인 텍스트 + 개행

### 명령 목록
#### 기본 이동 명령
- `FORWARD` → `F` - 전진
- `BACKWARD` → `B` - 후진
- `LEFT` → `L` - 좌이동
- `RIGHT` → `R` - 우이동
- `STOP` → `S` - 정지

#### 회전 명령
- `TURN_LEFT` → `SL` - 좌회전
- `TURN_RIGHT` → `SR` - 우회전

#### 속도 제어
- `SPEED:값` → `SPEED:값` - 속도 설정 (0-100)

#### 시스템 명령
- `STATUS` - Arduino 상태 확인
- `PING` - 연결 상태 확인
- `INIT` - STM32 초기화

## 🔍 문제 해결

### WiFi 검색이 안 되는 경우
1. 위치 권한이 허용되었는지 확인
2. WiFi가 활성화되어 있는지 확인
3. 앱을 재시작해보기
4. 권한을 다시 요청해보기

### WiFi 연결이 안 되는 경우
1. Arduino와 Android 기기가 같은 WiFi 네트워크에 연결되어 있는지 확인
2. Arduino의 IP 주소가 올바른지 확인
3. 방화벽 설정 확인
4. 포트 번호가 올바른지 확인

### Arduino ↔ STM32 통신이 안 되는 경우
1. UART 핀 연결 확인 (TX ↔ RX, RX ↔ TX)
2. 통신 속도 설정 확인 (9600 bps)
3. 전압 레벨 확인 (3.3V vs 5V)
4. GND 연결 확인

### 명령이 전송되지 않는 경우
1. 연결 상태 확인
2. 로그에서 오류 메시지 확인
3. Arduino 펌웨어에서 명령 처리 코드 확인

### 응답이 수신되지 않는 경우
1. STM32에서 응답 전송 코드 확인
2. UART 연결 상태 확인
3. 로그에서 연결 상태 확인

## 📱 시스템 요구사항

- Android 7.0 (API 24) 이상
- WiFi 연결 가능한 기기
- 위치 권한 (WiFi 검색용)
- 인터넷 권한

## 🛠️ 개발 환경

### Arduino IDE
- Arduino IDE 2.0 이상
- ESP32/ESP8266 보드 매니저 추가
- 필요한 라이브러리: WiFi, WebServer, SoftwareSerial

### STM32
- STM32CubeIDE 또는 STM32CubeMX
- HAL 라이브러리
- UART 인터럽트 설정

### Android
- Android Studio Hedgehog | 2023.1.1
- Kotlin 1.9.0
- minSdk: 24
- targetSdk: 36
- compileSdk: 36

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 🤝 기여

버그 리포트나 기능 제안은 이슈로 등록해 주세요.

## 📚 참고 자료

- [ESP32 개발자 가이드](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/)
- [ESP8266 개발자 가이드](https://docs.espressif.com/projects/esp8266-rtos-sdk/en/latest/)
- [Arduino WiFi 라이브러리](https://www.arduino.cc/reference/en/libraries/wifi/)
- [STM32 HAL UART 가이드](https://www.st.com/resource/en/user_manual/dm00105823.pdf)
- [Android WiFi 권한 가이드](https://developer.android.com/guide/topics/connectivity/wifi-scan)
