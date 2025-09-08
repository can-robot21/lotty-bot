# Lotty Bot Android - 빌드 에러 해결 및 사용법

## 🚨 빌드 에러 해결 완료

### 문제 원인
- **Gradle 7.6.1**과 **Java 21**의 호환성 문제
- `Unsupported class file major version 65` 에러 발생

### 해결 방법 (적용 완료)
1. **Gradle 버전**: 7.6.1 → 8.7 업그레이드
2. **Java 버전**: 21 → 17 다운그레이드 (Android Studio 설정)
3. **AGP 버전**: 8.5.2로 통일
4. **USB Serial 라이브러리**: usb-serial-for-android 추가

## 🔧 Android Studio 설정

### 1. Gradle JDK 설정
```
File → Settings → Build, Execution, Deployment → Gradle
→ Gradle JDK: JDK 17 선택
```

### 2. 프로젝트 JDK 확인
```
File → Project Structure → SDK Location
→ JDK Location: JDK 17 경로 확인
```

### 3. Gradle 버전 확인
```bash
./gradlew -v
# Gradle 8.7 출력 확인
```

## 📱 앱 기능

### 연결 방식
- **USB (CH340)**: 자동 감지, 115200bps (STM32가 9600이면 코드 수정)
- **블루투스 (HC-05/06)**: 페어링 후 연결

### 제어 명령
- **이동**: F(전진), B(후진), L(좌회전), R(우회전)
- **정지**: S(정지), E(비상정지)
- **설정**: V###(속도 0-255), X(리셋)

### UI 구성
- 상단: 로그인, 연결 상태
- 중간: 속도 제어 슬라이더
- 하단: 방향 제어 버튼, 로그창

## 🚀 빌드 및 실행

### 1. 프로젝트 동기화
```
File → Sync Project with Gradle Files
```

### 2. 빌드
```
Build → Make Project
```

### 3. 실행
- USB 디버깅 활성화된 안드로이드 기기 연결
- Run 버튼 클릭

## ⚠️ 주의사항

### 권한
- 블루투스: BLUETOOTH_CONNECT, BLUETOOTH_SCAN
- 위치: ACCESS_FINE_LOCATION (블루투스 스캔용)
- USB: USB_PERMISSION

### 하드웨어
- CH340 USB-Serial 칩 지원
- HC-05/06 블루투스 모듈 지원
- STM32F103RCT6 호환

## 🔍 문제 해결

### 빌드 에러
```
Unsupported class file major version 65
→ JDK 17로 설정 확인
→ Gradle 8.7 사용 확인
```

### USB 연결 실패
```
USB Serial 장치를 찾을 수 없습니다
→ CH340 드라이버 설치 확인
→ USB Host 기능 지원 확인
```

### 블루투스 연결 실패
```
페어링된 디바이스가 없습니다
→ 설정에서 HC-05/06 페어링 먼저 진행
```

## 📋 STM32 통신 프로토콜

### 명령 형식
```
F\n    # 전진
B\n    # 후진
L\n    # 좌회전
R\n    # 우회전
S\n    # 정지
E\n    # 비상정지
X\n    # 리셋
V128\n # 속도 128
```

### 응답 형식
```
OK     # 명령 성공
ERROR  # 명령 실패
MOTOR: 상태정보  # 모터 상태
```

## 🎯 다음 단계

1. **테스트**: USB/블루투스 연결 테스트
2. **튜닝**: 속도 값 조정
3. **확장**: 추가 제어 기능 구현
4. **UI 개선**: 사용자 경험 향상
