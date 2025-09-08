/*
 * Arduino WiFi 4W 주행키트 제어기
 * 
 * 이 코드는 Arduino WiFi 보드(ESP32, ESP8266, Arduino Uno WiFi Rev2 등)에서
 * 4W 주행키트를 제어하고 Android 앱과 WiFi 통신을 담당합니다.
 * 
 * 하드웨어 연결:
 * - WiFi 모듈: 내장 또는 외장
 * - STM32: UART 통신 (핀 2, 3 또는 SoftwareSerial)
 * - 4W 모터: STM32를 통해 제어
 * 
 * 통신 프로토콜:
 * - Android 앱 -> Arduino: HTTP GET 요청
 * - Arduino -> STM32: UART 명령
 * - STM32 -> Arduino: UART 응답
 * - Arduino -> Android 앱: HTTP 응답
 */

#include <WiFi.h>
#include <WebServer.h>
#include <SoftwareSerial.h>

// WiFi 설정
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// 서버 설정
const int port = 80;
WebServer server(port);

// STM32 통신 설정
const int STM32_RX_PIN = 2;  // Arduino -> STM32
const int STM32_TX_PIN = 3;  // STM32 -> Arduino
SoftwareSerial stm32Serial(STM32_RX_PIN, STM32_TX_PIN);

// 4W 주행키트 제어 명령
const char* CMD_FORWARD = "F";
const char* CMD_BACKWARD = "B";
const char* CMD_LEFT = "L";
const char* CMD_RIGHT = "R";
const char* CMD_STOP = "S";
const char* CMD_TURN_LEFT = "SL";
const char* CMD_TURN_RIGHT = "SR";

// 현재 상태
int currentSpeed = 50;
bool isConnected = false;
String lastCommand = "";

void setup() {
  // 시리얼 통신 초기화
  Serial.begin(115200);
  stm32Serial.begin(9600);
  
  Serial.println("Arduino WiFi 4W 주행키트 제어기 시작");
  
  // WiFi 연결
  connectToWiFi();
  
  // 웹 서버 라우트 설정
  setupWebServer();
  
  // 서버 시작
  server.begin();
  Serial.println("HTTP 서버 시작됨");
  
  // STM32 초기화
  initializeSTM32();
}

void loop() {
  // 웹 서버 클라이언트 처리
  server.handleClient();
  
  // STM32로부터 응답 수신
  if (stm32Serial.available()) {
    String response = stm32Serial.readStringUntil('\n');
    response.trim();
    Serial.println("STM32 응답: " + response);
    
    // Android 앱에 응답 전송 (필요시)
    if (isConnected) {
      // 응답을 클라이언트에 전송
    }
  }
  
  // WiFi 연결 상태 확인
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi 연결 끊어짐. 재연결 시도...");
    connectToWiFi();
  }
  
  delay(100);
}

void connectToWiFi() {
  Serial.print("WiFi 연결 중... SSID: ");
  Serial.println(ssid);
  
  WiFi.begin(ssid, password);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(1000);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println();
    Serial.println("WiFi 연결 성공!");
    Serial.print("IP 주소: ");
    Serial.println(WiFi.localIP());
    Serial.print("포트: ");
    Serial.println(port);
    isConnected = true;
  } else {
    Serial.println();
    Serial.println("WiFi 연결 실패!");
    isConnected = false;
  }
}

void setupWebServer() {
  // 메인 페이지
  server.on("/", HTTP_GET, []() {
    String html = "<html><body>";
    html += "<h1>Arduino WiFi 4W 주행키트 제어기</h1>";
    html += "<p>연결 상태: " + String(isConnected ? "연결됨" : "연결되지 않음") + "</p>";
    html += "<p>현재 속도: " + String(currentSpeed) + "%</p>";
    html += "<p>마지막 명령: " + lastCommand + "</p>";
    html += "<p>STM32 상태: " + String(stm32Serial.available() ? "통신 가능" : "통신 불가") + "</p>";
    html += "</body></html>";
    
    server.send(200, "text/html", html);
  });
  
  // 제어 명령 처리
  server.on("/control", HTTP_GET, []() {
    String cmd = server.hasArg("cmd") ? server.arg("cmd") : "";
    
    if (cmd.length() > 0) {
      Serial.println("명령 수신: " + cmd);
      lastCommand = cmd;
      
      // 명령 처리
      String result = processCommand(cmd);
      
      // 응답 전송
      server.send(200, "text/plain", result);
    } else {
      server.send(400, "text/plain", "ERROR: 명령이 없습니다");
    }
  });
  
  // 상태 확인
  server.on("/status", HTTP_GET, []() {
    String status = "OK|WiFi:" + String(isConnected ? "1" : "0");
    status += "|Speed:" + String(currentSpeed);
    status += "|LastCmd:" + lastCommand;
    status += "|STM32:" + String(stm32Serial.available() ? "1" : "0");
    
    server.send(200, "text/plain", status);
  });
  
  // 핑 응답
  server.on("/ping", HTTP_GET, []() {
    server.send(200, "text/plain", "PONG");
  });
  
  // 404 처리
  server.onNotFound([]() {
    server.send(404, "text/plain", "Not Found");
  });
}

String processCommand(String command) {
  if (command == "FORWARD") {
    sendToSTM32(CMD_FORWARD);
    return "OK|전진 명령 전송됨";
  }
  else if (command == "BACKWARD") {
    sendToSTM32(CMD_BACKWARD);
    return "OK|후진 명령 전송됨";
  }
  else if (command == "LEFT") {
    sendToSTM32(CMD_LEFT);
    return "OK|좌이동 명령 전송됨";
  }
  else if (command == "RIGHT") {
    sendToSTM32(CMD_RIGHT);
    return "OK|우이동 명령 전송됨";
  }
  else if (command == "STOP") {
    sendToSTM32(CMD_STOP);
    return "OK|정지 명령 전송됨";
  }
  else if (command == "TURN_LEFT") {
    sendToSTM32(CMD_TURN_LEFT);
    return "OK|좌회전 명령 전송됨";
  }
  else if (command == "TURN_RIGHT") {
    sendToSTM32(CMD_TURN_RIGHT);
    return "OK|우회전 명령 전송됨";
  }
  else if (command.startsWith("SPEED:")) {
    int speed = command.substring(6).toInt();
    if (speed >= 0 && speed <= 100) {
      currentSpeed = speed;
      sendToSTM32("SPEED:" + String(speed));
      return "OK|속도 설정됨: " + String(speed) + "%";
    } else {
      return "ERROR|속도 범위 오류 (0-100)";
    }
  }
  else if (command == "STATUS") {
    return "OK|Arduino WiFi 연결됨|속도:" + String(currentSpeed);
  }
  else if (command == "PING") {
    return "PONG";
  }
  else {
    return "ERROR|알 수 없는 명령: " + command;
  }
}

void sendToSTM32(String command) {
  if (stm32Serial.available()) {
    stm32Serial.println(command);
    Serial.println("STM32로 명령 전송: " + command);
    
    // 응답 대기 (선택사항)
    unsigned long startTime = millis();
    while (!stm32Serial.available() && (millis() - startTime) < 1000) {
      delay(10);
    }
    
    if (stm32Serial.available()) {
      String response = stm32Serial.readStringUntil('\n');
      response.trim();
      Serial.println("STM32 응답: " + response);
    }
  } else {
    Serial.println("경고: STM32와 통신할 수 없습니다");
  }
}

void initializeSTM32() {
  Serial.println("STM32 초기화 중...");
  
  // STM32에 초기화 명령 전송
  sendToSTM32("INIT");
  
  // STM32 응답 대기
  unsigned long startTime = millis();
  while (!stm32Serial.available() && (millis() - startTime) < 3000) {
    delay(100);
  }
  
  if (stm32Serial.available()) {
    String response = stm32Serial.readStringUntil('\n');
    response.trim();
    Serial.println("STM32 초기화 응답: " + response);
    
    if (response.startsWith("OK")) {
      Serial.println("STM32 초기화 완료");
    } else {
      Serial.println("STM32 초기화 실패");
    }
  } else {
    Serial.println("STM32 응답 없음 - 연결 확인 필요");
  }
}

// WiFi 연결 상태 확인 함수
bool isWiFiConnected() {
  return WiFi.status() == WL_CONNECTED;
}

// STM32 통신 상태 확인 함수
bool isSTM32Connected() {
  return stm32Serial.available();
}
