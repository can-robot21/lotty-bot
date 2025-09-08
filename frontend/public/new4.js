// 대시보드 메인 스크립트 - 사이드바 네비게이션 및 공통 기능
document.addEventListener('DOMContentLoaded', function () {
    const navLinks = document.querySelectorAll('.nav-link');
    const contentSections = document.querySelectorAll('.content-section');
    const currentSectionTitleElement = document.getElementById('currentSectionTitle');

    // 네비게이션 메뉴 활성화 및 섹션 표시/숨김 로직
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const targetId = link.getAttribute('href').substring(1);
            const targetSection = document.getElementById(targetId);

            contentSections.forEach(section => {
                section.style.display = 'none';
            });

            if (targetSection) {
                targetSection.style.display = 'block';
                if (currentSectionTitleElement) {
                    const titleText = link.querySelector('span:last-child') ? link.querySelector('span:last-child').textContent : link.textContent;
                    currentSectionTitleElement.textContent = titleText.trim() || "섹션";
                }
            }

            navLinks.forEach(nav => nav.classList.remove('bg-blue-700', 'text-white'));
            link.classList.add('bg-blue-700', 'text-white');
        });
    });

    // 페이지 로드 시 초기 섹션 설정
    function showInitialSection() {
        let initialSectionId = window.location.hash ? window.location.hash.substring(1) : null;
        let sectionToShow = null;

        if (initialSectionId) {
            sectionToShow = document.getElementById(initialSectionId);
        }

        if (!sectionToShow && navLinks.length > 0) {
            const firstNavLinkHref = navLinks[0].getAttribute('href');
            if (firstNavLinkHref && firstNavLinkHref.startsWith('#')) {
                initialSectionId = firstNavLinkHref.substring(1);
                sectionToShow = document.getElementById(initialSectionId);
            }
        }
        
        if (!sectionToShow) {
            initialSectionId = 'dashboardHome';
            sectionToShow = document.getElementById(initialSectionId);
        }

        if (sectionToShow) {
            contentSections.forEach(section => section.style.display = 'none');
            sectionToShow.style.display = 'block';

            navLinks.forEach(nav => {
                if (nav.getAttribute('href').substring(1) === sectionToShow.id) {
                    nav.classList.add('bg-blue-700', 'text-white');
                    if (currentSectionTitleElement) {
                         const titleText = nav.querySelector('span:last-child') ? nav.querySelector('span:last-child').textContent : nav.textContent;
                         currentSectionTitleElement.textContent = titleText.trim() || "섹션";
                    }
                } else {
                    nav.classList.remove('bg-blue-700', 'text-white');
                }
            });
        } else if (contentSections.length > 0) {
            contentSections[0].style.display = 'block';
             if (currentSectionTitleElement && navLinks.length > 0) {
                 const firstNavLink = Array.from(navLinks).find(link => link.getAttribute('href').substring(1) === contentSections[0].id);
                 if (firstNavLink) {
                    const titleText = firstNavLink.querySelector('span:last-child') ? firstNavLink.querySelector('span:last-child').textContent : firstNavLink.textContent;
                    currentSectionTitleElement.textContent = titleText.trim() || "섹션";
                    firstNavLink.classList.add('bg-blue-700', 'text-white');
                 } else {
                    currentSectionTitleElement.textContent = "대시보드";
                 }
             }
        }
    }

    showInitialSection();

    // ===== 홈 섹션 - 상태 점검/강제 초기화 기능 =====
    function initializeHomeSection() {
        // WiFi 상태 및 초기화
        const wifiStatusBtn = document.getElementById('wifiStatusBtn');
        const wifiResetBtn = document.getElementById('wifiResetBtn');
        
        if (wifiStatusBtn) {
            wifiStatusBtn.addEventListener('click', () => {
                // WiFi 상태 확인 로직
                console.log('WiFi 상태 확인 중...');
                alert('WiFi 상태를 확인합니다.');
            });
        }
        
        if (wifiResetBtn) {
            wifiResetBtn.addEventListener('click', () => {
                if (confirm('WiFi를 강제 초기화하시겠습니까?')) {
                    console.log('WiFi 강제 초기화 실행');
                    alert('WiFi 강제 초기화가 완료되었습니다.');
                }
            });
        }

        // Bluetooth 상태 및 초기화
        const bluetoothStatusBtn = document.getElementById('bluetoothStatusBtn');
        const bluetoothResetBtn = document.getElementById('bluetoothResetBtn');
        
        if (bluetoothStatusBtn) {
            bluetoothStatusBtn.addEventListener('click', () => {
                console.log('Bluetooth 상태 확인 중...');
                alert('Bluetooth 상태를 확인합니다.');
            });
        }
        
        if (bluetoothResetBtn) {
            bluetoothResetBtn.addEventListener('click', () => {
                if (confirm('Bluetooth를 강제 초기화하시겠습니까?')) {
                    console.log('Bluetooth 강제 초기화 실행');
                    alert('Bluetooth 강제 초기화가 완료되었습니다.');
                }
            });
        }

        // STM32 상태 및 초기화
        const stm32StatusBtn = document.getElementById('stm32StatusBtn');
        const stm32ResetBtn = document.getElementById('stm32ResetBtn');
        
        if (stm32StatusBtn) {
            stm32StatusBtn.addEventListener('click', () => {
                console.log('STM32 상태 확인 중...');
                alert('STM32 상태를 확인합니다.');
            });
        }
        
        if (stm32ResetBtn) {
            stm32ResetBtn.addEventListener('click', () => {
                if (confirm('STM32를 강제 초기화하시겠습니까?')) {
                    console.log('STM32 강제 초기화 실행');
                    alert('STM32 강제 초기화가 완료되었습니다.');
                }
            });
        }

        // API 상태 및 초기화
        const apiStatusBtn = document.getElementById('apiStatusBtn');
        const apiResetBtn = document.getElementById('apiResetBtn');
        
        if (apiStatusBtn) {
            apiStatusBtn.addEventListener('click', () => {
                console.log('API 상태 확인 중...');
                alert('API 상태를 확인합니다.');
            });
        }
        
        if (apiResetBtn) {
            apiResetBtn.addEventListener('click', () => {
                if (confirm('API를 강제 초기화하시겠습니까?')) {
                    console.log('API 강제 초기화 실행');
                    alert('API 강제 초기화가 완료되었습니다.');
                }
            });
        }
    }

    // ===== 지도 및 경로 섹션 기능 =====
    function initializeMapSection() {
        const mapCanvas = document.getElementById('mapCanvas');
        const mapPlaceholderText = document.getElementById('mapPlaceholderText');
        
        // 현재 위치 표시
        const currentLocationBtn = document.getElementById('currentLocationBtn');
        if (currentLocationBtn) {
            currentLocationBtn.addEventListener('click', () => {
                console.log('현재 위치 표시');
                alert('현재 위치를 지도에 표시합니다.');
            });
        }

        // 지도 리셋
        const mapResetBtn = document.getElementById('mapResetBtn');
        if (mapResetBtn) {
            mapResetBtn.addEventListener('click', () => {
                if (confirm('지도를 리셋하시겠습니까?')) {
                    console.log('지도 리셋');
                    alert('지도가 리셋되었습니다.');
                }
            });
        }

        // 지도 백업
        const mapBackupBtn = document.getElementById('mapBackupBtn');
        if (mapBackupBtn) {
            mapBackupBtn.addEventListener('click', () => {
                console.log('지도 백업');
                alert('지도 백업이 시작되었습니다.');
            });
        }

        // 지도 다운로드
        const mapDownloadBtn = document.getElementById('mapDownloadBtn');
        if (mapDownloadBtn) {
            mapDownloadBtn.addEventListener('click', () => {
                console.log('지도 다운로드');
                alert('지도 다운로드가 시작되었습니다.');
            });
        }

        // 맵 그리기
        const drawMapBtn = document.getElementById('drawMapBtn');
        if (drawMapBtn) {
            drawMapBtn.addEventListener('click', () => {
                console.log('맵 그리기 모드 활성화');
                alert('맵 그리기 모드가 활성화되었습니다.');
            });
        }

        // 위치 추가
        const addLocationBtn = document.getElementById('addLocationBtn');
        if (addLocationBtn) {
            addLocationBtn.addEventListener('click', () => {
                console.log('위치 추가');
                alert('새로운 위치를 추가합니다.');
            });
        }

        // 경로 초기화
        const clearPathBtn = document.getElementById('clearPathBtn');
        if (clearPathBtn) {
            clearPathBtn.addEventListener('click', () => {
                if (confirm('경로를 초기화하시겠습니까?')) {
                    console.log('경로 초기화');
                    alert('경로가 초기화되었습니다.');
                }
            });
        }

        // 지도 캔버스 초기화
        if (mapCanvas && mapPlaceholderText) {
            setTimeout(() => {
                if (mapCanvas.getContext) {
                     const ctx = mapCanvas.getContext('2d');
                     if (ctx) {
                        mapPlaceholderText.style.display = 'none';
                        ctx.fillStyle = "#e0e0e0";
                        ctx.fillRect(0, 0, mapCanvas.width, mapCanvas.height);
                        ctx.fillStyle = "black";
                        ctx.font = "16px Arial";
                        ctx.textAlign = "center";
                        ctx.fillText("실제 지도 API 연동 필요", mapCanvas.width / 2, mapCanvas.height / 2);
                     } else {
                        mapPlaceholderText.textContent = "Canvas 2D context를 가져올 수 없습니다.";
                     }
                } else {
                     mapPlaceholderText.textContent = "Canvas가 지원되지 않는 환경입니다.";
                }
            }, 2000);
        }
    }

    // ===== 후방 카메라 섹션 기능 =====
    function initializeCameraSection() {
        let isCameraOn = false;
        let currentCamera = 'rear'; // 'front' or 'rear'
        let capturedImages = [];
        let isTrackingEnabled = false;

        const cameraFeedContainer = document.getElementById('cameraFeedContainer');
        const toggleCameraBtn = document.getElementById('toggleCameraBtn');
        const frontCameraBtn = document.getElementById('frontCameraBtn');
        const rearCameraBtn = document.getElementById('rearCameraBtn');
        const captureImageBtn = document.getElementById('captureImageBtn');
        const capturedImagesContainer = document.getElementById('capturedImages');
        const trackingOverlay = document.getElementById('trackingOverlay');
        const recognitionResults = document.getElementById('recognitionResults');
        const recognitionContent = document.getElementById('recognitionContent');

        // 카메라 ON/OFF 토글
        if (toggleCameraBtn) {
            toggleCameraBtn.addEventListener('click', () => {
                isCameraOn = !isCameraOn;
                if (isCameraOn) {
                    cameraFeedContainer.innerHTML = `
                        <img src="https://via.placeholder.com/640x360.png?text=${currentCamera === 'front' ? 'Front' : 'Rear'}+Camera+Feed+(ON)" 
                             alt="Camera feed" class="w-full h-full object-contain rounded-lg">
                        <div class="absolute top-4 right-4 bg-red-500 text-white px-2 py-1 rounded text-sm">
                            ${currentCamera === 'front' ? '전방' : '후방'} 카메라
                        </div>
                    `;
                    toggleCameraBtn.textContent = '⏸️ 카메라 OFF';
                    toggleCameraBtn.classList.remove('bg-red-500', 'hover:bg-red-600');
                    toggleCameraBtn.classList.add('bg-green-500', 'hover:bg-green-600');
                    console.log(`${currentCamera} 카메라 켜짐`);
                } else {
                    cameraFeedContainer.innerHTML = '<p class="text-white text-center p-10">카메라 피드가 꺼져 있습니다.</p>';
                    toggleCameraBtn.textContent = '⏸️ 카메라 ON';
                    toggleCameraBtn.classList.remove('bg-green-500', 'hover:bg-green-600');
                    toggleCameraBtn.classList.add('bg-red-500', 'hover:bg-red-600');
                    console.log('카메라 꺼짐');
                }
            });
        }

        // 전방 카메라 선택
        if (frontCameraBtn) {
            frontCameraBtn.addEventListener('click', () => {
                currentCamera = 'front';
                frontCameraBtn.classList.add('bg-blue-700');
                rearCameraBtn.classList.remove('bg-green-700');
                console.log('전방 카메라 선택됨');
                if (isCameraOn) {
                    // 카메라 피드 업데이트
                    cameraFeedContainer.innerHTML = `
                        <img src="https://via.placeholder.com/640x360.png?text=Front+Camera+Feed" 
                             alt="Front camera feed" class="w-full h-full object-contain rounded-lg">
                        <div class="absolute top-4 right-4 bg-red-500 text-white px-2 py-1 rounded text-sm">
                            전방 카메라
                        </div>
                    `;
                }
            });
        }

        // 후방 카메라 선택
        if (rearCameraBtn) {
            rearCameraBtn.addEventListener('click', () => {
                currentCamera = 'rear';
                rearCameraBtn.classList.add('bg-green-700');
                frontCameraBtn.classList.remove('bg-blue-700');
                console.log('후방 카메라 선택됨');
                if (isCameraOn) {
                    // 카메라 피드 업데이트
                    cameraFeedContainer.innerHTML = `
                        <img src="https://via.placeholder.com/640x360.png?text=Rear+Camera+Feed" 
                             alt="Rear camera feed" class="w-full h-full object-contain rounded-lg">
                        <div class="absolute top-4 right-4 bg-red-500 text-white px-2 py-1 rounded text-sm">
                            후방 카메라
                        </div>
                    `;
                }
            });
        }

        // 이미지 촬영
        if (captureImageBtn) {
            captureImageBtn.addEventListener('click', () => {
                if (!isCameraOn) {
                    alert('카메라를 먼저 켜주세요.');
                    return;
                }

                if (capturedImages.length >= 5) {
                    alert('이미지는 최대 5개까지 저장할 수 있습니다.');
                    return;
                }

                const timestamp = new Date().toLocaleTimeString();
                const imageId = `img_${Date.now()}`;
                const newImage = {
                    id: imageId,
                    timestamp: timestamp,
                    camera: currentCamera,
                    src: `https://via.placeholder.com/150x100.png?text=Captured+${capturedImages.length + 1}`
                };

                capturedImages.push(newImage);
                updateCapturedImagesDisplay();

                console.log(`이미지 촬영: ${timestamp}`);
                alert(`이미지가 촬영되었습니다. (${capturedImages.length}/5)`);
            });
        }

        // 촬영된 이미지 표시 업데이트
        function updateCapturedImagesDisplay() {
            if (capturedImagesContainer) {
                capturedImagesContainer.innerHTML = '';
                capturedImages.forEach((image, index) => {
                    const thumbnailDiv = document.createElement('div');
                    thumbnailDiv.className = 'flex items-center space-x-2 p-2 bg-white rounded border cursor-pointer hover:bg-gray-50';
                    thumbnailDiv.innerHTML = `
                        <img src="${image.src}" alt="Captured ${index + 1}" class="w-12 h-8 object-cover rounded">
                        <div class="flex-1">
                            <div class="text-xs text-gray-600">${image.timestamp}</div>
                            <div class="text-xs text-gray-500">${image.camera === 'front' ? '전방' : '후방'}</div>
                        </div>
                        <button class="text-red-500 hover:text-red-700 text-xs" onclick="deleteImage('${image.id}')">삭제</button>
                    `;
                    thumbnailDiv.addEventListener('click', () => showRecognitionResults(image));
                    capturedImagesContainer.appendChild(thumbnailDiv);
                });
            }
        }

        // 이미지 인식 결과 표시
        function showRecognitionResults(image) {
            if (recognitionResults && recognitionContent) {
                recognitionResults.style.display = 'block';
                recognitionContent.innerHTML = `
                    <div class="mb-2">
                        <strong>촬영 시간:</strong> ${image.timestamp}<br>
                        <strong>카메라:</strong> ${image.camera === 'front' ? '전방' : '후방'}<br>
                        <strong>인식 결과:</strong>
                    </div>
                    <div class="bg-white p-3 rounded border">
                        <ul class="list-disc list-inside space-y-1">
                            <li>사람: 95% 확률</li>
                            <li>의자: 87% 확률</li>
                            <li>테이블: 76% 확률</li>
                            <li>컴퓨터: 65% 확률</li>
                        </ul>
                    </div>
                `;
            }
        }

        // 이미지 삭제 (전역 함수로 등록)
        window.deleteImage = function(imageId) {
            if (confirm('이 이미지를 삭제하시겠습니까?')) {
                capturedImages = capturedImages.filter(img => img.id !== imageId);
                updateCapturedImagesDisplay();
                console.log(`이미지 삭제: ${imageId}`);
            }
        };

        // 이미지 추적 토글
        if (trackingOverlay) {
            trackingOverlay.addEventListener('click', () => {
                isTrackingEnabled = !isTrackingEnabled;
                trackingOverlay.style.display = isTrackingEnabled ? 'block' : 'none';
                console.log(`이미지 추적 ${isTrackingEnabled ? '활성화' : '비활성화'}`);
            });
        }
    }

    // ===== 캐릭터 & 액션 섹션 기능 =====
    function initializeCharacterSection() {
        const actionSelect = document.getElementById('actionSelect');
        const executeActionBtn = document.getElementById('executeActionBtn');
        const tposeBtn = document.getElementById('tposeBtn');
        const characterAnimation = document.getElementById('characterAnimation');

        // 액션 실행
        if (executeActionBtn) {
            executeActionBtn.addEventListener('click', () => {
                const selectedAction = actionSelect ? actionSelect.value : '';
                if (!selectedAction) {
                    alert('액션을 선택해주세요.');
                    return;
                }

                console.log(`액션 실행: ${selectedAction}`);
                
                // 캐릭터 애니메이션 업데이트
                if (characterAnimation) {
                    characterAnimation.innerHTML = `
                        <div class="text-center">
                            <div class="text-6xl mb-4 animate-bounce">🤖</div>
                            <p class="text-gray-600">액션 실행 중: ${selectedAction}</p>
                        </div>
                    `;
                }

                alert(`${selectedAction} 액션이 실행되었습니다.`);
            });
        }

        // T-포즈
        if (tposeBtn) {
            tposeBtn.addEventListener('click', () => {
                console.log('T-포즈 실행');
                
                if (characterAnimation) {
                    characterAnimation.innerHTML = `
                        <div class="text-center">
                            <div class="text-6xl mb-4" style="animation: tpose 2s infinite;">🤖</div>
                            <p class="text-gray-600">T-포즈 실행 중</p>
                        </div>
                    `;
                }

                alert('T-포즈가 실행되었습니다.');
            });
        }
    }

    // ===== 시스템 관리 섹션 기능 =====
    function initializeSystemSection() {
        const robotStatusBtn = document.getElementById('robotStatusBtn');
        const resetBtn = document.getElementById('resetBtn');
        const stepConnectionBtn = document.getElementById('stepConnectionBtn');
        const forceConnectionBtn = document.getElementById('forceConnectionBtn');
        const clearLogBtn = document.getElementById('clearLogBtn');
        const logWindow = document.getElementById('logWindow');

        // 로봇 상태 확인
        if (robotStatusBtn) {
            robotStatusBtn.addEventListener('click', () => {
                console.log('로봇 상태 확인');
                addLogEntry('로봇 상태 확인 중...');
                
                setTimeout(() => {
                    addLogEntry('로봇 상태: 정상');
                    addLogEntry('배터리: 87%');
                    addLogEntry('연결 상태: 양호');
                    alert('로봇 상태가 정상입니다.\n배터리: 87%\n연결 상태: 양호');
                }, 1000);
            });
        }

        // 리셋
        if (resetBtn) {
            resetBtn.addEventListener('click', () => {
                if (confirm('시스템을 리셋하시겠습니까?')) {
                    console.log('시스템 리셋');
                    addLogEntry('시스템 리셋 시작...');
                    setTimeout(() => {
                        addLogEntry('시스템 리셋 완료');
                        alert('시스템이 리셋되었습니다.');
                    }, 2000);
                }
            });
        }

        // 단계별 연결
        if (stepConnectionBtn) {
            stepConnectionBtn.addEventListener('click', () => {
                console.log('단계별 연결 시작');
                addLogEntry('단계별 연결 시작...');
                
                setTimeout(() => {
                    addLogEntry('1단계: WiFi 연결 확인');
                }, 500);
                
                setTimeout(() => {
                    addLogEntry('2단계: Bluetooth 연결 확인');
                }, 1000);
                
                setTimeout(() => {
                    addLogEntry('3단계: STM32 통신 확인');
                }, 1500);
                
                setTimeout(() => {
                    addLogEntry('단계별 연결 완료');
                    alert('단계별 연결이 완료되었습니다.');
                }, 2000);
            });
        }

        // 강제 연결
        if (forceConnectionBtn) {
            forceConnectionBtn.addEventListener('click', () => {
                if (confirm('강제 연결을 실행하시겠습니까?')) {
                    console.log('강제 연결 실행');
                    addLogEntry('강제 연결 시작...');
                    
                    setTimeout(() => {
                        addLogEntry('강제 연결 완료');
                        alert('강제 연결이 완료되었습니다.');
                    }, 1500);
                }
            });
        }

        // 로그 초기화
        if (clearLogBtn) {
            clearLogBtn.addEventListener('click', () => {
                if (confirm('로그를 초기화하시겠습니까?')) {
                    if (logWindow) {
                        logWindow.innerHTML = '<div class="log-entry">[시스템] 로그가 초기화되었습니다.</div>';
                    }
                    console.log('로그 초기화');
                }
            });
        }

        // 로그 추가 함수
        function addLogEntry(message) {
            if (logWindow) {
                const timestamp = new Date().toLocaleTimeString();
                const logEntry = document.createElement('div');
                logEntry.className = 'log-entry';
                logEntry.textContent = `[${timestamp}] ${message}`;
                logWindow.appendChild(logEntry);
                logWindow.scrollTop = logWindow.scrollHeight;
            }
        }
    }

    // ===== 사용자 인증 및 로그아웃 =====
    function initializeAuth() {
        // 사용자 이메일 표시 (사이드바와 헤더 모두)
        const loggedInUser = localStorage.getItem('loggedInUser');
        if (loggedInUser) {
            const currentUserEmailElement = document.getElementById('currentUserEmail');
            const currentUserEmailAsideElement = document.getElementById('currentUserEmailAside');
            if (currentUserEmailElement) currentUserEmailElement.textContent = `${loggedInUser}`;
            if (currentUserEmailAsideElement) currentUserEmailAsideElement.textContent = `${loggedInUser}`;
        }

        // 로그아웃 버튼 (사이드바와 헤더 모두)
        function handleLogout() {
            if (confirm('로그아웃 하시겠습니까?')) {
                localStorage.removeItem('loggedInUser');
                localStorage.removeItem('googleAiApiKey_dev');
                window.location.href = 'index.html';
            }
        }
        
        const logoutButton = document.getElementById('logoutButton');
        const logoutButtonAside = document.getElementById('logoutButtonAside');
        if (logoutButton) logoutButton.addEventListener('click', handleLogout);
        if (logoutButtonAside) logoutButtonAside.addEventListener('click', handleLogout);
    }

    // 모든 섹션 초기화
    initializeHomeSection();
    initializeMapSection();
    initializeCameraSection();
    initializeCharacterSection();
    initializeSystemSection();
    initializeAuth();

    console.log("대시보드 스크립트 (모든 기능 포함) 로드 완료.");
});
