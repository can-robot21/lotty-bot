package com.example.lotty_bot_android

import android.Manifest
import android.bluetooth.BluetoothAdapter
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothSocket
import android.content.Intent
import android.content.pm.PackageManager
import android.hardware.usb.UsbManager
import android.os.Bundle
import android.view.View
import android.widget.Button
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.SeekBar
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import com.hoho.android.usbserial.driver.UsbSerialPort
import com.hoho.android.usbserial.driver.UsbSerialProber
import kotlinx.coroutines.*
import java.io.IOException
import java.io.InputStream
import java.io.OutputStream
import java.util.*

class MainActivity : AppCompatActivity() {
    
    companion object {
        private const val REQUEST_BLUETOOTH_PERMISSIONS = 2
        
        // STM32 명령어 상수
        private const val CMD_FORWARD = "F"
        private const val CMD_BACKWARD = "B"
        private const val CMD_LEFT = "L"
        private const val CMD_RIGHT = "R"
        private const val CMD_STOP = "S"
        private const val CMD_EMERGENCY_STOP = "E"
        private const val CMD_STATUS_REQUEST = "?"
        private const val CMD_RESET = "X"
        private const val CMD_SPEED_PREFIX = "V"
        
        // 블루투스 UUID (STM32 HC-05/HC-06용)
        private val STM32_UUID = UUID.fromString("00001101-0000-1000-8000-00805F9B34FB")
        
        // USB 통신 설정
        private const val USB_BAUDRATE = 115200
    }
    
    // Activity Result Launcher
    private val enableBluetoothLauncher = registerForActivityResult(
        androidx.activity.result.contract.ActivityResultContracts.StartActivityForResult()
    ) { result ->
        if (result.resultCode == RESULT_OK) {
            logMessage(getString(R.string.bluetooth_activated))
        } else {
            logMessage(getString(R.string.bluetooth_activation_cancelled))
            logMessage(getString(R.string.bluetooth_required))
        }
    }
    
    // UI 컴포넌트
    private var connectUsbButton: Button? = null
    private var connectBtButton: Button? = null
    private var disconnectButton: Button? = null
    private var forwardButton: Button? = null
    private var backwardButton: Button? = null
    private var leftButton: Button? = null
    private var rightButton: Button? = null
    private var stopButton: Button? = null
    private var emergencyStopButton: Button? = null
    private var resetButton: Button? = null
    private var speedSeekBar: SeekBar? = null
    private var speedText: TextView? = null
    private var logText: TextView? = null
    
    // 연결 상태 모니터링 UI 컴포넌트
    private var stm32StatusIcon: ImageView? = null
    private var stm32StatusText: TextView? = null
    private var ch340StatusIcon: ImageView? = null
    private var ch340StatusText: TextView? = null
    private var bluetoothStatusIcon: ImageView? = null
    private var bluetoothStatusText: TextView? = null
    private var motorStatusIcon: ImageView? = null
    private var motorStatusText: TextView? = null
    
    // 블루투스 관련 변수
    private var bluetoothAdapter: BluetoothAdapter? = null
    private var bluetoothSocket: BluetoothSocket? = null
    private var btInputStream: InputStream? = null
    private var btOutputStream: OutputStream? = null
    
    // USB 관련 변수
    private lateinit var usbManager: UsbManager
    private var usbSerialPort: UsbSerialPort? = null
    
    // 연결 상태
    private var isBtConnected = false
    private var isUsbConnected = false
    private var isStm32Connected = false
    private var isCh340Connected = false
    private var isMotorConnected = false
    private var currentSpeed = 128 // 기본 속도 (0-255)
    
    // 코루틴 스코프
    private val coroutineScope = CoroutineScope(Dispatchers.Main + SupervisorJob())
    
    override fun onCreate(savedInstanceState: Bundle?) {
        try {
            super.onCreate(savedInstanceState)
            setContentView(R.layout.activity_main)
            
            // UI 초기화를 먼저 수행
            try {
                initializeViews()
                setupUI()
            } catch (e: Exception) {
                android.util.Log.e("MainActivity", "UI 초기화 실패", e)
                showErrorDialog("UI 초기화 실패", "앱을 다시 시작해주세요.")
                return
            }
            
            // UI가 준비된 후에 로그 메시지 시작
            logMessage("MainActivity 시작")
            
            // 나머지 초기화 단계
            try {
                initializeBluetooth()
                initializeUsb()
                checkPermissions()
                updateAllConnectionStatuses()
                
                // 메모리 최적화
                optimizeMemoryUsage()
                
                logMessage("MainActivity 초기화 완료")
            } catch (e: Exception) {
                logMessage("초기화 단계 실패: ${e.message}")
                // 개별 실패는 로그로만 기록하고 앱은 계속 실행
            }
            
        } catch (e: Exception) {
            android.util.Log.e("MainActivity", "onCreate 실패", e)
            // 앱 중단 방지를 위한 기본 UI 표시
            showErrorDialog("앱 초기화 실패", "앱을 다시 시작해주세요.")
        }
    }
    
    // 단계별 초기화 및 롤백 시스템
    private fun initializeWithRollback() {
        val initializationSteps = listOf(
            "뷰 초기화" to { initializeViews() },
            "UI 설정" to { setupUI() },
            "블루투스 초기화" to { initializeBluetooth() },
            "USB 초기화" to { initializeUsb() },
            "권한 확인" to { checkPermissions() },
            "연결 상태 업데이트" to { updateAllConnectionStatuses() }
        )
        
        val completedSteps = mutableListOf<String>()
        
        for ((stepName, stepFunction) in initializationSteps) {
            try {
                logMessage("$stepName 시작...")
                stepFunction()
                completedSteps.add(stepName)
                logMessage("$stepName 완료")
            } catch (e: Exception) {
                logMessage("$stepName 실패: ${e.message}")
                
                // 실패한 단계부터 롤백
                rollbackCompletedSteps(completedSteps)
                
                // 복구 시도
                if (!attemptStepRecovery(stepName, stepFunction)) {
                    showRecoveryDialog(stepName, e.message ?: "알 수 없는 오류")
                    return
                }
            }
        }
        
        logMessage("모든 초기화 단계 완료")
    }
    
    // 완료된 단계 롤백
    private fun rollbackCompletedSteps(completedSteps: List<String>) {
        logMessage("완료된 단계 롤백 시작: ${completedSteps.joinToString(", ")}")
        
        for (stepName in completedSteps.reversed()) {
            try {
                when (stepName) {
                    "뷰 초기화" -> cleanupViews()
                    "UI 설정" -> cleanupUI()
                    "블루투스 초기화" -> cleanupBluetooth()
                    "USB 초기화" -> cleanupUsb()
                    "권한 확인" -> cleanupPermissions()
                    "연결 상태 업데이트" -> cleanupConnectionStatuses()
                }
                logMessage("$stepName 롤백 완료")
            } catch (e: Exception) {
                logMessage("$stepName 롤백 실패: ${e.message}")
            }
        }
    }
    
    // 단계별 복구 시도
    private fun attemptStepRecovery(stepName: String, stepFunction: () -> Unit): Boolean {
        var retryCount = 0
        val maxRetries = 2
        
        while (retryCount < maxRetries) {
            try {
                retryCount++
                logMessage("$stepName 복구 시도 $retryCount/$maxRetries")
                
                // 잠시 대기 후 재시도
                Thread.sleep(1000)
                
                stepFunction()
                logMessage("$stepName 복구 성공")
                return true
                
            } catch (e: Exception) {
                logMessage("$stepName 복구 실패 (시도: $retryCount): ${e.message}")
                
                if (retryCount >= maxRetries) {
                    logMessage("$stepName 복구 최종 실패")
                    return false
                }
            }
        }
        return false
    }
    
    // 메모리 최적화
    private fun optimizeMemoryUsage() {
        try {
            // 불필요한 객체 정리
            System.gc()
            
            // 메모리 사용량 모니터링
            val runtime = Runtime.getRuntime()
            val usedMemory = runtime.totalMemory() - runtime.freeMemory()
            val maxMemory = runtime.maxMemory()
            
            logMessage("메모리 사용량: ${usedMemory / 1024 / 1024}MB / ${maxMemory / 1024 / 1024}MB")
            
            if (usedMemory > maxMemory * 0.8) {
                logMessage("메모리 부족 경고 - 불필요한 리소스 정리")
                cleanupUnusedResources()
            }
        } catch (e: Exception) {
            logMessage("메모리 최적화 실패: ${e.message}")
        }
    }
    
    // 정리 함수들
    private fun cleanupViews() {
        try {
            // UI 컴포넌트 정리
            connectUsbButton = null
            connectBtButton = null
            disconnectButton = null
            forwardButton = null
            backwardButton = null
            leftButton = null
            rightButton = null
            stopButton = null
            emergencyStopButton = null
            resetButton = null
            speedSeekBar = null
            speedText = null
            logText = null
            
            // 연결 상태 모니터링 UI 컴포넌트
            stm32StatusIcon = null
            stm32StatusText = null
            ch340StatusIcon = null
            ch340StatusText = null
            bluetoothStatusIcon = null
            bluetoothStatusText = null
            motorStatusIcon = null
            motorStatusText = null
            
            logMessage("뷰 정리 완료")
        } catch (e: Exception) {
            logMessage("뷰 정리 실패: ${e.message}")
        }
    }
    
    private fun cleanupUI() {
        try {
            // UI 이벤트 리스너 정리
            logMessage("UI 정리 완료")
        } catch (e: Exception) {
            logMessage("UI 정리 실패: ${e.message}")
        }
    }
    
    private fun cleanupBluetooth() {
        try {
            // 블루투스 연결 해제
            btInputStream?.close()
            btOutputStream?.close()
            bluetoothSocket?.close()
            bluetoothAdapter = null
            logMessage("블루투스 정리 완료")
        } catch (e: Exception) {
            logMessage("블루투스 정리 실패: ${e.message}")
        }
    }
    
    private fun cleanupUsb() {
        try {
            // USB 연결 해제
            usbSerialPort?.close()
            logMessage("USB 정리 완료")
        } catch (e: Exception) {
            logMessage("USB 정리 실패: ${e.message}")
        }
    }
    
    private fun cleanupPermissions() {
        try {
            // 권한 관련 정리
            logMessage("권한 정리 완료")
        } catch (e: Exception) {
            logMessage("권한 정리 실패: ${e.message}")
        }
    }
    
    private fun cleanupConnectionStatuses() {
        try {
            // 연결 상태 초기화
            isBtConnected = false
            isUsbConnected = false
            isStm32Connected = false
            isCh340Connected = false
            isMotorConnected = false
            logMessage("연결 상태 정리 완료")
        } catch (e: Exception) {
            logMessage("연결 상태 정리 실패: ${e.message}")
        }
    }
    
    private fun cleanupUnusedResources() {
        try {
            // 불필요한 리소스 정리
            System.gc()
            logMessage("불필요한 리소스 정리 완료")
        } catch (e: Exception) {
            logMessage("불필요한 리소스 정리 실패: ${e.message}")
        }
    }
    
    private fun showErrorDialog(title: String, message: String) {
        try {
            androidx.appcompat.app.AlertDialog.Builder(this)
                .setTitle(title)
                .setMessage(message)
                .setPositiveButton("확인") { _, _ -> finish() }
                .setCancelable(false)
                .show()
        } catch (e: Exception) {
            // 다이얼로그 표시 실패 시 앱 종료
            finish()
        }
    }
    
    // 안전한 findViewById 래퍼
    private fun <T : View> safeFindViewById(id: Int, fallback: (() -> T)? = null): T? {
        return try {
            findViewById<T>(id)?.also { view ->
                if (view.parent == null) {
                    android.util.Log.w("MainActivity", " 부모에 연결되지 않음")
                    return null
                }
            }
        } catch (e: Exception) {
            android.util.Log.e("MainActivity", "뷰 ID $id 찾기 실패: ${e.message}")
            fallback?.invoke()
        }
    }
    
    // 복구 다이얼로그 표시
    private fun showRecoveryDialog(errorType: String, errorMessage: String) {
        try {
            androidx.appcompat.app.AlertDialog.Builder(this)
                .setTitle("앱 복구 필요")
                .setMessage("$errorType 오류가 발생했습니다.\n$errorMessage\n\n앱을 복구하시겠습니까?")
                .setPositiveButton("복구") { _, _ -> 
                    attemptRecovery(errorType)
                }
                .setNegativeButton("종료") { _, _ -> 
                    finish()
                }
                .setCancelable(false)
                .show()
        } catch (e: Exception) {
            // 다이얼로그 표시 실패 시 앱 종료
            finish()
        }
    }
    
    // 복구 시도
    private fun attemptRecovery(errorType: String) {
        try {
            logMessage("$errorType 복구 시도 중...")
            when (errorType) {
                "뷰 초기화" -> initializeViews()
                "UI 설정" -> setupUI()
                "블루투스 초기화" -> initializeBluetooth()
                "USB 초기화" -> initializeUsb()
                "권한 확인" -> checkPermissions()
                "연결 상태 업데이트" -> updateAllConnectionStatuses()
                else -> {
                    logMessage("알 수 없는 오류 타입: $errorType")
                    return
                }
            }
            logMessage("$errorType 복구 성공")
        } catch (e: Exception) {
            logMessage("$errorType 복구 실패: ${e.message}")
            showErrorDialog("복구 실패", "$errorType 복구에 실패했습니다.")
        }
    }
    
    private fun initializeViews() {
        var retryCount = 0
        val maxRetries = 3
        
        while (retryCount < maxRetries) {
            try {
                android.util.Log.d("MainActivity", "UI 초기화 시도 ${retryCount + 1}/$maxRetries")
                
                // 안전한 findViewById 사용
                connectUsbButton = safeFindViewById(R.id.connectUsbButton) 
                    ?: throw Exception("connectUsbButton을 찾을 수 없습니다")
                connectBtButton = safeFindViewById(R.id.connectBtButton) 
                    ?: throw Exception("connectBtButton을 찾을 수 없습니다")
                disconnectButton = safeFindViewById(R.id.disconnectButton) 
                    ?: throw Exception("disconnectButton을 찾을 수 없습니다")
                forwardButton = safeFindViewById(R.id.forwardButton) 
                    ?: throw Exception("forwardButton을 찾을 수 없습니다")
                backwardButton = safeFindViewById(R.id.backwardButton) 
                    ?: throw Exception("backwardButton을 찾을 수 없습니다")
                leftButton = safeFindViewById(R.id.leftButton) 
                    ?: throw Exception("leftButton을 찾을 수 없습니다")
                rightButton = safeFindViewById(R.id.rightButton) 
                    ?: throw Exception("rightButton을 찾을 수 없습니다")
                stopButton = safeFindViewById(R.id.stopButton) 
                    ?: throw Exception("stopButton을 찾을 수 없습니다")
                emergencyStopButton = safeFindViewById(R.id.emergencyStopButton) 
                    ?: throw Exception("emergencyStopButton을 찾을 수 없습니다")
                resetButton = safeFindViewById(R.id.resetButton) 
                    ?: throw Exception("resetButton을 찾을 수 없습니다")
                speedSeekBar = safeFindViewById(R.id.speedSeekBar) 
                    ?: throw Exception("speedSeekBar를 찾을 수 없습니다")
                speedText = safeFindViewById(R.id.speedText) 
                    ?: throw Exception("speedText를 찾을 수 없습니다")
                logText = safeFindViewById(R.id.logText) 
                    ?: throw Exception("logText를 찾을 수 없습니다")
                
                // 연결 상태 모니터링 UI 컴포넌트
                stm32StatusIcon = safeFindViewById(R.id.stm32StatusIcon) 
                    ?: throw Exception("stm32StatusIcon을 찾을 수 없습니다")
                stm32StatusText = safeFindViewById(R.id.stm32StatusText) 
                    ?: throw Exception("stm32StatusText를 찾을 수 없습니다")
                ch340StatusIcon = safeFindViewById(R.id.ch340StatusIcon) 
                    ?: throw Exception("ch340StatusIcon을 찾을 수 없습니다")
                ch340StatusText = safeFindViewById(R.id.ch340StatusText) 
                    ?: throw Exception("ch340StatusText를 찾을 수 없습니다")
                bluetoothStatusIcon = safeFindViewById(R.id.bluetoothStatusIcon) 
                    ?: throw Exception("bluetoothStatusIcon을 찾을 수 없습니다")
                bluetoothStatusText = safeFindViewById(R.id.bluetoothStatusText) 
                    ?: throw Exception("bluetoothStatusText를 찾을 수 없습니다")
                motorStatusIcon = safeFindViewById(R.id.motorStatusIcon) 
                    ?: throw Exception("motorStatusIcon을 찾을 수 없습니다")
                motorStatusText = safeFindViewById(R.id.motorStatusText) 
                    ?: throw Exception("motorStatusText를 찾을 수 없습니다")
                
                android.util.Log.d("MainActivity", "UI 컴포넌트 초기화 완료 (시도: ${retryCount + 1})")
                return
                
            } catch (e: Exception) {
                retryCount++
                android.util.Log.e("MainActivity", "UI 초기화 실패 (시도: $retryCount): ${e.message}")
                
                if (retryCount >= maxRetries) {
                    android.util.Log.e("MainActivity", "UI 초기화 최종 실패, 기본 UI로 대체")
                    setupDefaultUI()
                    return
                } else {
                    // 잠시 대기 후 재시도
                    try {
                        Thread.sleep(500)
                    } catch (e: InterruptedException) {
                        Thread.currentThread().interrupt()
                        break
                    }
                }
            }
        }
    }
    
    private fun setupDefaultUI() {
        // 기본 UI 설정으로 앱 중단 방지
        try {
            android.util.Log.d("MainActivity", "기본 UI 설정 시작...")
            
            // 기본 버튼들만 초기화
            connectUsbButton = Button(this).apply { 
                text = "USB 연결"
                setOnClickListener { 
                    android.util.Log.d("MainActivity", "기본 UI: USB 연결 버튼 클릭됨")
                    showErrorDialog("기본 UI 모드", "앱을 다시 시작하여 전체 기능을 사용하세요.")
                }
            }
            
            connectBtButton = Button(this).apply { 
                text = "블루투스 연결"
                setOnClickListener { 
                    android.util.Log.d("MainActivity", "기본 UI: 블루투스 연결 버튼 클릭됨")
                    showErrorDialog("기본 UI 모드", "앱을 다시 시작하여 전체 기능을 사용하세요.")
                }
            }
            
            disconnectButton = Button(this).apply { 
                text = "연결 해제"
                setOnClickListener { 
                    android.util.Log.d("MainActivity", "기본 UI: 연결 해제 버튼 클릭됨")
                    showErrorDialog("기본 UI 모드", "앱을 다시 시작하여 전체 기능을 사용하세요.")
                }
            }
            
            // 기본 UI를 화면에 추가
            try {
                val rootView = findViewById<android.view.ViewGroup>(android.R.id.content)
                rootView.removeAllViews()
                
                val layout = LinearLayout(this).apply {
                    orientation = LinearLayout.VERTICAL
                    gravity = android.view.Gravity.CENTER
                    setPadding(50, 50, 50, 50)
                }
                
                layout.addView(connectUsbButton)
                layout.addView(connectBtButton)
                layout.addView(disconnectButton)
                
                rootView.addView(layout)
                android.util.Log.d("MainActivity", "기본 UI 화면에 추가 완료")
                
            } catch (e: Exception) {
                android.util.Log.e("MainActivity", "기본 UI 화면 추가 실패: ${e.message}")
            }
            
            android.util.Log.d("MainActivity", "기본 UI 설정 완료")
            
        } catch (e: Exception) {
            android.util.Log.e("MainActivity", "기본 UI 설정 실패: ${e.message}")
            // 최후의 수단으로 앱 종료
            showErrorDialog("치명적 오류", "앱을 실행할 수 없습니다. 다시 시작해주세요.")
        }
    }
    
    private fun setupUI() {
        try {
            // USB 연결 버튼
            connectUsbButton?.setOnClickListener {
                try {
                    if (!isUsbConnected) {
                        connectUsb()
                    } else {
                        logMessage(getString(R.string.already_usb_connected))
                    }
                } catch (e: Exception) {
                    logMessage("USB 연결 버튼 에러: ${e.message}")
                }
            }
            
            // 블루투스 연결 버튼
            connectBtButton?.setOnClickListener {
                try {
                    if (!isBtConnected) {
                        if (hasBluetoothPermission()) {
                            showBluetoothDeviceList()
                        } else {
                            logMessage(getString(R.string.bluetooth_permission_required))
                            checkPermissions()
                        }
                    } else {
                        logMessage(getString(R.string.already_bt_connected))
                    }
                } catch (e: Exception) {
                    logMessage("블루투스 연결 버튼 에러: ${e.message}")
                }
            }
            
            // 연결 해제 버튼
            disconnectButton?.setOnClickListener {
                try {
                    disconnect()
                } catch (e: Exception) {
                    logMessage("연결 해제 버튼 에러: ${e.message}")
                }
            }
            
            // 로봇 제어 버튼들
            forwardButton?.setOnClickListener { safeSendCommand(CMD_FORWARD) }
            backwardButton?.setOnClickListener { safeSendCommand(CMD_BACKWARD) }
            leftButton?.setOnClickListener { safeSendCommand(CMD_LEFT) }
            rightButton?.setOnClickListener { safeSendCommand(CMD_RIGHT) }
            stopButton?.setOnClickListener { safeSendCommand(CMD_STOP) }
            emergencyStopButton?.setOnClickListener { safeSendCommand(CMD_EMERGENCY_STOP) }
            resetButton?.setOnClickListener { safeSendCommand(CMD_RESET) }
            
            // 속도 제어
            speedSeekBar?.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(seekBar: SeekBar?, progress: Int, fromUser: Boolean) {
                    try {
                        currentSpeed = progress
                        speedText?.text = getString(R.string.speed_format, currentSpeed)
                        if (isConnected()) {
                            safeSendCommand("$CMD_SPEED_PREFIX$currentSpeed")
                        }
                    } catch (e: Exception) {
                        logMessage("속도 변경 에러: ${e.message}")
                    }
                }
                
                override fun onStartTrackingTouch(seekBar: SeekBar?) { /* Unused */ }
                override fun onStopTrackingTouch(seekBar: SeekBar?) { /* Unused */ }
            })
            
            // 초기 상태 설정
            try {
                updateControlButtons(false)
                speedText?.text = getString(R.string.speed_format, currentSpeed)
            } catch (e: Exception) {
                logMessage("초기 상태 설정 에러: ${e.message}")
            }
            
        } catch (e: Exception) {
            logMessage("UI 설정 에러: ${e.message}")
        }
    }
    
    private fun safeSendCommand(command: String) {
        try {
            sendCommand(command)
        } catch (e: Exception) {
            logMessage("명령 전송 에러: ${e.message}")
        }
    }
    
    private fun initializeBluetooth() {
        try {
            bluetoothAdapter = if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.M) {
                getSystemService(BluetoothAdapter::class.java)
            } else {
                @Suppress("DEPRECATION")
                BluetoothAdapter.getDefaultAdapter()
            }
            
            if (bluetoothAdapter == null) {
                logMessage(getString(R.string.bluetooth_not_supported))
                return
            }
            
            try {
                if (!bluetoothAdapter!!.isEnabled) {
                    enableBluetoothLauncher.launch(Intent(BluetoothAdapter.ACTION_REQUEST_ENABLE))
                }
            } catch (e: SecurityException) {
                logMessage(getString(R.string.bluetooth_permission_error, e.message ?: ""))
            }
        } catch (e: SecurityException) {
            logMessage(getString(R.string.bluetooth_permission_error, e.message ?: ""))
        }
    }
    
    private fun initializeUsb() {
        usbManager = getSystemService(USB_SERVICE) as UsbManager
    }
    
    private fun connectUsb() {
        val availableDrivers = UsbSerialProber.getDefaultProber().findAllDrivers(usbManager)
        if (availableDrivers.isEmpty()) {
            logMessage(getString(R.string.no_usb_devices))
            return
        }
        
        val driver = availableDrivers[0]
        val connection = try {
            usbManager.openDevice(driver.device)
        } catch (e: SecurityException) {
            logMessage(getString(R.string.usb_access_denied))
            return
        }
        
        if (connection == null) {
            logMessage(getString(R.string.usb_access_denied))
            return
        }
        
        val port = driver.ports[0]
        try {
            port.open(connection)
            port.setParameters(USB_BAUDRATE, 8, UsbSerialPort.STOPBITS_1, UsbSerialPort.PARITY_NONE)
            
            usbSerialPort = port
            isUsbConnected = true
            
            // CH340 연결 상태 업데이트
            isCh340Connected = true
            updateAllConnectionStatuses()
            updateControlButtons(true)
            logMessage(getString(R.string.usb_connection_success, USB_BAUDRATE))
            
            // USB 상태 모니터링 시작
            startUsbMonitoring()
            
        } catch (e: Exception) {
            logMessage(getString(R.string.usb_connection_failed, e.message ?: ""))
            port.close()
        }
    }
    
    private fun startUsbMonitoring() {
        coroutineScope.launch(Dispatchers.IO) {
            while (isUsbConnected) {
                try {
                    // USB 응답 읽기
                    val response = readUsbResponse()
                    if (response.isNotEmpty()) {
                        withContext(Dispatchers.Main) {
                            parseUsbResponse(response)
                        }
                    }
                    delay(100) // 100ms마다 확인
                } catch (e: Exception) {
                    withContext(Dispatchers.Main) {
                        logMessage(getString(R.string.usb_monitoring_error, e.message ?: ""))
                    }
                    break
                }
            }
        }
    }
    
    private fun readUsbResponse(): String {
        return try {
            val buffer = ByteArray(1024)
            val bytes: Int = usbSerialPort?.read(buffer, 1000) ?: 0
            if (bytes > 0) {
                String(buffer, 0, bytes)
            } else ""
        } catch (e: Exception) {
            logMessage(getString(R.string.usb_response_read_error, e.message ?: ""))
            ""
        }
    }
    
    private fun parseResponse(response: String, source: String) {
        logMessage(getString(R.string.response_format, source, response))
        
        // 응답에 따른 상태 업데이트
        when {
            response.contains("OK") -> {
                // 정상 응답
                isMotorConnected = true
                updateMotorStatus()
            }
            response.contains("ERROR") -> {
                logMessage(getString(R.string.stm32_error))
                isMotorConnected = false
                updateMotorStatus()
            }
            response.contains("MOTOR") -> {
                // 모터 상태 정보
                logMessage(getString(R.string.motor_status, response))
                isMotorConnected = response.contains("OK")
                updateMotorStatus()
            }
            response.contains("STM32") -> {
                // STM32 상태 정보
                isStm32Connected = response.contains("OK")
                updateStm32Status()
            }
        }
    }
    
    private fun parseUsbResponse(response: String) {
        parseResponse(response, "USB")
    }
    
    private fun parseBtStatusResponse(response: String) {
        parseResponse(response, "블루투스")
    }
    
    private fun hasBluetoothPermission(): Boolean {
        return if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.S) {
            ContextCompat.checkSelfPermission(this, Manifest.permission.BLUETOOTH_CONNECT) == PackageManager.PERMISSION_GRANTED
        } else {
            ContextCompat.checkSelfPermission(this, Manifest.permission.BLUETOOTH) == PackageManager.PERMISSION_GRANTED
        }
    }
    
    private fun checkPermissions() {
        val permissions = mutableListOf<String>()
        
        // API 레벨 31 이상에서만 BLUETOOTH_CONNECT 권한 필요
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.S) {
            permissions.add(Manifest.permission.BLUETOOTH_CONNECT)
            permissions.add(Manifest.permission.BLUETOOTH_SCAN)
        } else {
            // API 레벨 30 이하에서는 기존 권한 사용
            permissions.add(Manifest.permission.BLUETOOTH)
            permissions.add(Manifest.permission.BLUETOOTH_ADMIN)
        }
        
        permissions.add(Manifest.permission.ACCESS_FINE_LOCATION)
        
        val permissionsToRequest = permissions.filter {
            ContextCompat.checkSelfPermission(this, it) != PackageManager.PERMISSION_GRANTED
        }.toTypedArray()
        
        if (permissionsToRequest.isNotEmpty()) {
            ActivityCompat.requestPermissions(this, permissionsToRequest, REQUEST_BLUETOOTH_PERMISSIONS)
        }
    }
    
    private fun showBluetoothDeviceList() {
        // 권한 확인
        if (!hasBluetoothPermission()) {
            logMessage(getString(R.string.bluetooth_permission_required))
            return
        }
        
        // STM32 디바이스 연결
        connectToDevice()
    }
    
    private fun connectToDevice() {
        if (!hasBluetoothPermission()) {
            logMessage(getString(R.string.bluetooth_permission_required))
            return
        }
        
        coroutineScope.launch(Dispatchers.IO) {
            try {
                val stm32Address = "98:D3:11:FC:84:AB" // 기본 STM32 HC-05 주소
                logMessage(getString(R.string.bt_connection_attempt, stm32Address))
                
                val device: BluetoothDevice? = try {
                    bluetoothAdapter?.getRemoteDevice(stm32Address)
                } catch (e: SecurityException) {
                    withContext(Dispatchers.Main) {
                        logMessage(getString(R.string.bluetooth_permission_required))
                    }
                    return@launch
                }
                if (device == null) {
                    withContext(Dispatchers.Main) {
                        logMessage(getString(R.string.device_not_found))
                    }
                    return@launch
                }
                
                bluetoothSocket = try {
                    // API 레벨에 따른 소켓 생성 방법 선택
                    if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.M) {
                        device.createRfcommSocketToServiceRecord(STM32_UUID)
                    } else {
                        @Suppress("DEPRECATION")
                        device.createRfcommSocketToServiceRecord(STM32_UUID)
                    }
                } catch (e: SecurityException) {
                    withContext(Dispatchers.Main) {
                        logMessage(getString(R.string.bluetooth_permission_required))
                    }
                    return@launch
                } catch (e: Exception) {
                    withContext(Dispatchers.Main) {
                        logMessage(getString(R.string.bluetooth_socket_creation_failed, e.message ?: ""))
                    }
                    return@launch
                }
                
                try {
                    bluetoothSocket?.connect()
                } catch (e: SecurityException) {
                    withContext(Dispatchers.Main) {
                        logMessage(getString(R.string.bluetooth_permission_required))
                    }
                    return@launch
                }
                
                btInputStream = bluetoothSocket?.inputStream
                btOutputStream = bluetoothSocket?.outputStream
                
                withContext(Dispatchers.Main) {
                    isBtConnected = true
                    isStm32Connected = true
                    updateAllConnectionStatuses()
                    updateControlButtons(true)
                    logMessage(getString(R.string.bt_connection_success))
                    
                    // 상태 모니터링 시작
                    startBtStatusMonitoring()
                }
                
            } catch (e: IOException) {
                withContext(Dispatchers.Main) {
                    logMessage(getString(R.string.bt_connection_failed, e.message ?: ""))
                }
            }
        }
    }
    
    private fun disconnect() {
        coroutineScope.launch(Dispatchers.IO) {
            try {
                // 블루투스 연결 해제
                btInputStream?.close()
                btOutputStream?.close()
                bluetoothSocket?.close()
                
                // USB 연결 해제
                usbSerialPort?.close()
                
                withContext(Dispatchers.Main) {
                    isBtConnected = false
                    isUsbConnected = false
                    isStm32Connected = false
                    isCh340Connected = false
                    isMotorConnected = false
                    updateAllConnectionStatuses()
                    updateControlButtons(false)
                    logMessage(getString(R.string.all_connections_disconnected))
                }
            } catch (e: IOException) {
                withContext(Dispatchers.Main) {
                    logMessage(getString(R.string.disconnect_error, e.message ?: ""))
                }
            }
        }
    }
    
    private fun sendCommand(command: String) {
        if (!isConnected()) {
            logMessage(getString(R.string.connect_first))
            return
        }
        
        val fullCommand = "$command\n" // STM32에서 명령 구분을 위해 개행 추가
        
        coroutineScope.launch(Dispatchers.IO) {
            try {
                if (isUsbConnected) {
                    usbSerialPort?.write(fullCommand.toByteArray(), 1000)
                } else if (isBtConnected) {
                    btOutputStream?.write(fullCommand.toByteArray())
                }
                
                withContext(Dispatchers.Main) {
                    logMessage(getString(R.string.command_sent, command))
                }
            } catch (e: Exception) {
                withContext(Dispatchers.Main) {
                    logMessage(getString(R.string.command_send_failed, e.message ?: ""))
                }
            }
        }
    }
    
    private fun startBtStatusMonitoring() {
        coroutineScope.launch(Dispatchers.IO) {
            while (isBtConnected) {
                try {
                    // 상태 요청
                    sendCommand(CMD_STATUS_REQUEST)
                    
                    // 응답 읽기
                    val response = readBtResponse()
                    if (response.isNotEmpty()) {
                        withContext(Dispatchers.Main) {
                            parseBtStatusResponse(response)
                        }
                    }
                    
                    delay(1000) // 1초마다 상태 확인
                } catch (e: Exception) {
                    withContext(Dispatchers.Main) {
                        logMessage(getString(R.string.bt_monitoring_error, e.message ?: ""))
                    }
                    break
                }
            }
        }
    }
    
    private fun readBtResponse(): String {
        return try {
            val buffer = ByteArray(1024)
            val bytes: Int = btInputStream?.read(buffer) ?: 0
            if (bytes > 0) {
                String(buffer, 0, bytes)
            } else ""
        } catch (e: IOException) {
            logMessage(getString(R.string.bt_response_read_error, e.message ?: ""))
            ""
        }
    }
    
    private fun isConnected(): Boolean = isBtConnected || isUsbConnected
    
    private fun updateAllConnectionStatuses() {
        updateStm32Status()
        updateCh340Status()
        updateBluetoothStatus()
        updateMotorStatus()
    }
    
    private fun updateConnectionStatus(
        iconView: ImageView?,
        textView: TextView?,
        isConnected: Boolean,
        isConnecting: Boolean = false
    ) {
        if (iconView == null || textView == null) {
            logMessage("연결 상태 업데이트 실패: UI 컴포넌트가 null입니다")
            return
        }
        
        val (iconRes, textRes, textColor) = when {
            isConnected -> Triple(
                R.drawable.ic_connected,
                R.string.status_connected,
                android.R.color.holo_green_dark
            )
            isConnecting -> Triple(
                R.drawable.ic_connecting,
                R.string.status_connecting,
                android.R.color.holo_orange_dark
            )
            else -> Triple(
                R.drawable.ic_disconnected,
                R.string.status_disconnected,
                android.R.color.holo_red_dark
            )
        }
        
        try {
            iconView.setImageResource(iconRes)
            textView.setText(textRes)
            textView.setTextColor(ContextCompat.getColor(this, textColor))
        } catch (e: Exception) {
            logMessage("연결 상태 업데이트 에러: ${e.message}")
        }
    }
    
    private fun updateStm32Status() {
        updateConnectionStatus(
            stm32StatusIcon,
            stm32StatusText,
            isStm32Connected,
            isBtConnected || isUsbConnected
        )
    }
    
    private fun updateCh340Status() {
        updateConnectionStatus(
            ch340StatusIcon,
            ch340StatusText,
            isCh340Connected
        )
    }
    
    private fun updateBluetoothStatus() {
        updateConnectionStatus(
            bluetoothStatusIcon,
            bluetoothStatusText,
            isBtConnected
        )
    }
    
    private fun updateMotorStatus() {
        updateConnectionStatus(
            motorStatusIcon,
            motorStatusText,
            isMotorConnected,
            isBtConnected || isUsbConnected
        )
    }
    
    private fun updateControlButtons(enabled: Boolean) {
        try {
            forwardButton?.isEnabled = enabled
            backwardButton?.isEnabled = enabled
            leftButton?.isEnabled = enabled
            rightButton?.isEnabled = enabled
            stopButton?.isEnabled = enabled
            emergencyStopButton?.isEnabled = enabled
            resetButton?.isEnabled = enabled
            speedSeekBar?.isEnabled = enabled
        } catch (e: Exception) {
            logMessage("컨트롤 버튼 업데이트 에러: ${e.message}")
        }
    }
    
    private fun logMessage(message: String) {
        try {
            val timestamp = java.text.SimpleDateFormat("HH:mm:ss", java.util.Locale.getDefault()).format(java.util.Date())
            val logEntry = "[$timestamp] $message\n"
            
            // 안드로이드 로그에도 출력
            android.util.Log.d("MainActivity", message)
            
            // UI 업데이트는 메인 스레드에서만 실행
            runOnUiThread {
                try {
                    // logText를 로컬 변수로 안전하게 캐스팅 (스마트 캐스트 문제 해결)
                    val currentLogText = logText
                    if (currentLogText != null && currentLogText.parent != null && currentLogText.layout != null) {
                        try {
                            currentLogText.append(logEntry)
                            
                            // 스크롤을 맨 아래로 (안전한 체크 추가)
                            try {
                                if (currentLogText.lineCount > 0 && currentLogText.height > 0) {
                                    val scrollAmount = currentLogText.layout.getLineTop(currentLogText.lineCount) - currentLogText.height
                                    if (scrollAmount > 0) {
                                        currentLogText.scrollTo(0, scrollAmount)
                                    }
                                }
                            } catch (e: Exception) {
                                // 스크롤 실패 시 무시
                                android.util.Log.w("MainActivity", "로그 스크롤 실패", e)
                            }
                        } catch (e: Exception) {
                            // 텍스트 추가 실패 시 무시
                            android.util.Log.w("MainActivity", "로그 텍스트 추가 실패", e)
                        }
                    } else {
                        // logText가 준비되지 않은 경우 안드로이드 로그만 출력
                        android.util.Log.i("MainActivity", "UI 로그 출력 불가: $message")
                    }
                } catch (e: Exception) {
                    // UI 업데이트 실패 시 무시
                    android.util.Log.w("MainActivity", "UI 로그 업데이트 실패", e)
                }
            }
        } catch (e: Exception) {
            // 로그 메시지 자체가 실패해도 앱 중단 방지
            android.util.Log.e("MainActivity", "로그 메시지 실패: $message", e)
        }
    }
    

    
    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        
        when (requestCode) {
            REQUEST_BLUETOOTH_PERMISSIONS -> {
                if (grantResults.isNotEmpty() && grantResults.all { it == PackageManager.PERMISSION_GRANTED }) {
                    logMessage(getString(R.string.bluetooth_permission_granted))
                } else {
                    logMessage(getString(R.string.bluetooth_permission_denied))
                }
            }
        }
    }
    
    override fun onDestroy() {
        super.onDestroy()
        disconnect()
        coroutineScope.cancel()
    }
}
