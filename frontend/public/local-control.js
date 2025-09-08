// 로컬 기기 연결 및 4W 메카넘 제어 기능
class LocalDeviceController {
    constructor() {
        this.connectedDevice = null;
        this.connectionType = 'bluetooth';
        this.selectedDevice = null;
        this.isExecuting = false;
        this.currentSpeed = 1; // 0: 느리게, 1: 보통, 2: 빠르게
        this.bluetoothDevice = null; // 실제 블루투스 연결 객체
        
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadDummyDevices();
        this.checkBluetoothSupport();
    }

    checkBluetoothSupport() {
        const statusElement = document.getElementById('bluetoothStatus');
        if (!statusElement) return;

        if (!navigator.bluetooth) {
            console.log('블루투스 API가 지원되지 않습니다.');
            this.showBluetoothError();
            statusElement.innerHTML = `
                <div class="flex items-center space-x-2">
                    <span class="text-red-600">⚠️</span>
                    <span class="text-sm font-medium text-red-800">블루투스 API 미지원</span>
                </div>
                <p class="text-xs text-red-600 mt-1">Chrome, Edge, Opera 등 최신 브라우저를 사용해주세요.</p>
            `;
            statusElement.className = 'mb-4 p-3 bg-red-50 border border-red-200 rounded-md';
        } else {
            statusElement.innerHTML = `
                <div class="flex items-center space-x-2">
                    <span class="text-green-600">✅</span>
                    <span class="text-sm font-medium text-green-800">블루투스 API 지원됨</span>
                </div>
                <p class="text-xs text-green-600 mt-1">블루투스 기기 검색 및 연결이 가능합니다.</p>
            `;
            statusElement.className = 'mb-4 p-3 bg-green-50 border border-green-200 rounded-md';
        }
    }

    showBluetoothError() {
        const container = document.getElementById('availableDevices');
        if (container) {
            container.innerHTML = `
                <div class="p-4 text-center text-red-500 text-sm">
                    ⚠️ 이 브라우저는 블루투스 API를 지원하지 않습니다.<br>
                    Chrome, Edge, Opera 등 최신 브라우저를 사용해주세요.
                </div>
            `;
        }
    }

    bindEvents() {
        // 연결 타입 변경
        document.querySelectorAll('input[name="connectionType"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                this.connectionType = e.target.value;
                this.updateAvailableDevices();
            });
        });

        // 기기 검색
        document.getElementById('scanDevicesBtn').addEventListener('click', () => {
            if (this.connectionType === 'bluetooth') {
                this.scanBluetoothDevices();
            } else {
                this.scanUSBDevices();
            }
        });

        // 연결/해제 버튼
        document.getElementById('connectBtn').addEventListener('click', () => {
            this.connectDevice();
        });

        document.getElementById('disconnectBtn').addEventListener('click', () => {
            this.disconnectDevice();
        });

        // 방향 제어 버튼
        document.getElementById('forwardBtn').addEventListener('click', () => {
            this.sendCommand('move', { direction: 'forward' });
        });

        document.getElementById('backwardBtn').addEventListener('click', () => {
            this.sendCommand('move', { direction: 'backward' });
        });

        document.getElementById('leftBtn').addEventListener('click', () => {
            this.sendCommand('move', { direction: 'left' });
        });

        document.getElementById('rightBtn').addEventListener('click', () => {
            this.sendCommand('move', { direction: 'right' });
        });

        document.getElementById('stopBtn').addEventListener('click', () => {
            this.stopMovement();
        });

        // 속도 제어
        document.querySelectorAll('.speed-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.setSpeed(parseInt(e.target.dataset.speed));
            });
        });

        // 액션 선택
        document.querySelectorAll('input[name="action"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                this.showActionParams(e.target.value);
            });
        });

        // 액션 실행
        document.getElementById('executeActionBtn').addEventListener('click', () => {
            this.executeAction();
        });
    }

    async scanBluetoothDevices() {
        if (!navigator.bluetooth) {
            this.showBluetoothError();
            return;
        }

        const btn = document.getElementById('scanDevicesBtn');
        const scanStatus = document.getElementById('scanStatus');
        btn.textContent = '🔍 블루투스 스캔 중...';
        btn.disabled = true;
        scanStatus.style.display = 'block';
        scanStatus.textContent = '블루투스 기기 검색 중...';

        try {
            // 블루투스 기기 요청 (Twinkle Bot 서비스 UUID 사용)
            const device = await navigator.bluetooth.requestDevice({
                acceptAllDevices: true, // 모든 블루투스 기기 허용
                optionalServices: ['battery_service', 'device_information'] // 선택적 서비스
            });

            // 검색된 기기를 더미 기기 목록에 추가
            const newDevice = {
                id: `bt-${Date.now()}`,
                name: device.name || 'Unknown Device',
                type: 'bluetooth',
                address: device.id,
                device: device // 실제 블루투스 기기 객체 저장
            };

            // 더미 기기 목록에 추가
            this.dummyBluetoothDevices.push(newDevice);
            this.updateAvailableDevices();
            
            btn.textContent = '🔍 기기 검색';
            btn.disabled = false;
            scanStatus.textContent = `블루투스 기기 발견: ${device.name}`;
            
            this.addLog(`블루투스 기기 발견: ${device.name}`);
            
        } catch (error) {
            console.error('블루투스 스캔 오류:', error);
            btn.textContent = '🔍 기기 검색';
            btn.disabled = false;
            
            if (error.name === 'NotFoundError') {
                scanStatus.textContent = '사용자가 기기 선택을 취소했습니다.';
                this.addLog('사용자가 기기 선택을 취소했습니다.');
            } else {
                scanStatus.textContent = `블루투스 스캔 오류: ${error.message}`;
                this.addLog(`블루투스 스캔 오류: ${error.message}`);
            }
        }
    }

    scanUSBDevices() {
        const btn = document.getElementById('scanDevicesBtn');
        const scanStatus = document.getElementById('scanStatus');
        btn.textContent = '🔍 USB 스캔 중...';
        btn.disabled = true;
        scanStatus.style.display = 'block';
        scanStatus.textContent = 'USB 기기 검색 중...';

        // USB 기기 검색 시뮬레이션
        setTimeout(() => {
            btn.textContent = '🔍 기기 검색';
            btn.disabled = false;
            scanStatus.textContent = 'USB 기기 검색 완료';
            this.updateAvailableDevices();
            this.addLog('USB 기기 검색 완료');
        }, 2000);
    }

    loadDummyDevices() {
        this.dummyBluetoothDevices = [
            { id: 'bt1', name: 'Twinkle Bot BT-001', type: 'bluetooth', address: '00:11:22:33:44:55' },
            { id: 'bt2', name: 'Twinkle Bot BT-002', type: 'bluetooth', address: '00:11:22:33:44:66' },
            { id: 'bt3', name: 'Twinkle Bot BT-003', type: 'bluetooth', address: '00:11:22:33:44:77' }
        ];

        this.dummyUSBDevices = [
            { id: 'usb1', name: 'Twinkle Bot USB-001', type: 'usb', port: 'COM3' },
            { id: 'usb2', name: 'Twinkle Bot USB-002', type: 'usb', port: 'COM4' },
            { id: 'usb3', name: 'Twinkle Bot USB-003', type: 'usb', port: 'COM5' }
        ];

        this.updateAvailableDevices();
    }

    updateAvailableDevices() {
        const devices = this.connectionType === 'bluetooth' ? this.dummyBluetoothDevices : this.dummyUSBDevices;
        const container = document.getElementById('availableDevices');
        
        if (devices.length === 0) {
            container.innerHTML = '<div class="p-4 text-center text-gray-500 text-sm">사용 가능한 기기가 없습니다</div>';
            return;
        }

        container.innerHTML = devices.map(device => `
            <div class="device-item p-3 border-b cursor-pointer hover:bg-gray-50 transition" data-device-id="${device.id}">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="font-medium text-sm">${device.name}</p>
                        <p class="text-xs text-gray-500">
                            ${device.type === 'bluetooth' ? `주소: ${device.address}` : `포트: ${device.port}`}
                        </p>
                    </div>
                    <span>${device.type === 'bluetooth' ? '🔵' : '🔌'}</span>
                </div>
            </div>
        `).join('');

        // 기기 선택 이벤트
        container.querySelectorAll('.device-item').forEach(item => {
            item.addEventListener('click', () => {
                this.selectDevice(item.dataset.deviceId);
            });
        });
    }

    selectDevice(deviceId) {
        // 이전 선택 해제
        document.querySelectorAll('.device-item').forEach(item => {
            item.classList.remove('bg-blue-50', 'border-blue-200');
        });

        // 현재 선택 표시
        const selectedItem = document.querySelector(`[data-device-id="${deviceId}"]`);
        if (selectedItem) {
            selectedItem.classList.add('bg-blue-50', 'border-blue-200');
        }

        const devices = this.connectionType === 'bluetooth' ? this.dummyBluetoothDevices : this.dummyUSBDevices;
        this.selectedDevice = devices.find(d => d.id === deviceId);
        
        // 연결 버튼 활성화
        document.getElementById('connectBtn').disabled = false;
    }

    async connectDevice() {
        if (!this.selectedDevice) return;

        if (this.connectionType === 'bluetooth' && this.selectedDevice.device) {
            // 실제 블루투스 기기 연결
            try {
                this.bluetoothDevice = await this.selectedDevice.device.gatt.connect();
                this.addLog(`블루투스 기기 ${this.selectedDevice.name}에 연결되었습니다.`);
            } catch (error) {
                console.error('블루투스 연결 오류:', error);
                this.addLog(`블루투스 연결 실패: ${error.message}`);
                return;
            }
        }

        this.connectedDevice = this.selectedDevice;
        
        // UI 업데이트
        document.getElementById('connectBtn').style.display = 'none';
        document.getElementById('disconnectBtn').style.display = 'inline-block';
        document.getElementById('connectionStatus').style.display = 'block';
        document.getElementById('connectedDeviceName').textContent = `${this.selectedDevice.name}에 연결되었습니다`;
        document.getElementById('connectionTypeText').textContent = `연결 방식: ${this.connectionType === 'bluetooth' ? '블루투스' : 'USB'}`;
        
        // 제어 섹션 활성화
        this.enableControlSection();
        
        // 로그 추가
        this.addLog(`로컬 기기 ${this.selectedDevice.name}에 연결되었습니다`);
    }

    async disconnectDevice() {
        if (this.bluetoothDevice) {
            try {
                await this.bluetoothDevice.disconnect();
                this.addLog('블루투스 연결이 해제되었습니다.');
            } catch (error) {
                console.error('블루투스 연결 해제 오류:', error);
            }
            this.bluetoothDevice = null;
        }

        this.connectedDevice = null;
        this.selectedDevice = null;
        
        // UI 업데이트
        document.getElementById('connectBtn').style.display = 'inline-block';
        document.getElementById('disconnectBtn').style.display = 'none';
        document.getElementById('connectionStatus').style.display = 'none';
        document.getElementById('connectBtn').disabled = true;
        
        // 제어 섹션 비활성화
        this.disableControlSection();
        
        // 로그 추가
        this.addLog('로컬 기기 연결이 해제되었습니다');
    }

    enableControlSection() {
        // 방향 버튼 활성화
        ['forwardBtn', 'backwardBtn', 'leftBtn', 'rightBtn', 'stopBtn'].forEach(id => {
            document.getElementById(id).disabled = false;
        });

        // 액션 실행 버튼 활성화
        document.getElementById('executeActionBtn').disabled = false;
        document.getElementById('executeActionBtn').classList.remove('bg-gray-400', 'cursor-not-allowed');
        document.getElementById('executeActionBtn').classList.add('bg-green-600', 'hover:bg-green-700', 'text-white');
    }

    disableControlSection() {
        // 방향 버튼 비활성화
        ['forwardBtn', 'backwardBtn', 'leftBtn', 'rightBtn', 'stopBtn'].forEach(id => {
            document.getElementById(id).disabled = true;
        });

        // 액션 실행 버튼 비활성화
        document.getElementById('executeActionBtn').disabled = true;
        document.getElementById('executeActionBtn').classList.remove('bg-green-600', 'hover:bg-green-700', 'text-white');
        document.getElementById('executeActionBtn').classList.add('bg-gray-400', 'cursor-not-allowed');
    }

    async sendCommand(command, data = {}) {
        if (!this.connectedDevice) return;

        console.log(`기기 ${this.connectedDevice.name}에 명령 전송:`, command, data);
        
        // 실제 블루투스 기기에 명령 전송
        if (this.bluetoothDevice && this.connectionType === 'bluetooth') {
            try {
                // 여기에 실제 블루투스 명령 전송 코드 추가
                // 예: 특정 서비스의 특정 특성에 데이터 쓰기
                this.addLog(`블루투스 명령 전송: ${command}`);
            } catch (error) {
                console.error('블루투스 명령 전송 오류:', error);
                this.addLog(`명령 전송 실패: ${error.message}`);
                return;
            }
        }
        
        // 상태 업데이트
        document.getElementById('controlStatus').textContent = '명령 실행 중';
        
        // 시뮬레이션을 위한 지연
        setTimeout(() => {
            document.getElementById('controlStatus').textContent = '대기 중';
        }, 1000);

        // 로그 추가
        this.addLog(`${command} 명령 실행: ${JSON.stringify(data)}`);
    }

    stopMovement() {
        this.sendCommand('stop');
        this.isExecuting = false;
        document.getElementById('controlStatus').textContent = '정지됨';
    }

    setSpeed(speed) {
        this.currentSpeed = speed;
        
        // UI 업데이트
        document.querySelectorAll('.speed-btn').forEach(btn => {
            btn.classList.remove('bg-blue-500', 'text-white');
            btn.classList.add('bg-gray-200', 'text-gray-700');
        });
        
        const activeBtn = document.querySelector(`[data-speed="${speed}"]`);
        activeBtn.classList.remove('bg-gray-200', 'text-gray-700');
        activeBtn.classList.add('bg-blue-500', 'text-white');
        
        this.sendCommand('set_speed', { speed });
    }

    showActionParams(actionType) {
        // 모든 파라미터 섹션 숨기기
        document.getElementById('actionParams').style.display = 'none';
        document.getElementById('patrolParams').style.display = 'none';
        document.getElementById('danceParams').style.display = 'none';
        document.getElementById('customParams').style.display = 'none';

        if (actionType) {
            document.getElementById('actionParams').style.display = 'block';
            
            switch (actionType) {
                case 'patrol':
                    document.getElementById('patrolParams').style.display = 'block';
                    break;
                case 'dance':
                    document.getElementById('danceParams').style.display = 'block';
                    break;
                case 'custom':
                    document.getElementById('customParams').style.display = 'block';
                    break;
            }
        }
    }

    executeAction() {
        const selectedAction = document.querySelector('input[name="action"]:checked');
        if (!selectedAction || !this.connectedDevice) return;

        const actionType = selectedAction.value;
        let params = {};

        // 파라미터 수집
        switch (actionType) {
            case 'patrol':
                params.route = document.getElementById('patrolRoute').value;
                break;
            case 'dance':
                params.style = document.getElementById('danceStyle').value;
                break;
            case 'custom':
                params.command = document.getElementById('customCommand').value;
                break;
        }

        this.isExecuting = true;
        document.getElementById('controlStatus').textContent = '액션 실행 중';
        document.getElementById('executeActionBtn').disabled = true;
        document.getElementById('executeActionBtn').textContent = '실행 중...';

        // 액션 실행
        this.sendCommand('execute_action', { action: actionType, params });

        // 시뮬레이션을 위한 타이머
        setTimeout(() => {
            this.isExecuting = false;
            document.getElementById('controlStatus').textContent = '대기 중';
            document.getElementById('executeActionBtn').disabled = false;
            document.getElementById('executeActionBtn').textContent = '액션 실행';
        }, 5000);

        // 로그 추가
        this.addLog(`${actionType} 액션 실행: ${JSON.stringify(params)}`);
    }

    addLog(message) {
        const logWindow = document.getElementById('logWindow');
        if (logWindow) {
            const timestamp = new Date().toLocaleString();
            const logEntry = document.createElement('div');
            logEntry.className = 'log-entry';
            logEntry.textContent = `[${timestamp}] ${message}`;
            logWindow.appendChild(logEntry);
            logWindow.scrollTop = logWindow.scrollHeight;
        }
    }
}

// 페이지 로드 시 초기화
document.addEventListener('DOMContentLoaded', () => {
    window.localDeviceController = new LocalDeviceController();
});
