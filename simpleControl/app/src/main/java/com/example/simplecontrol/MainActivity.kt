package com.example.simplecontrol

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.net.wifi.WifiManager
import android.net.wifi.WifiNetworkSuggestion
import android.os.Build
import android.os.Bundle
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import java.io.*
import java.net.Socket
import java.util.concurrent.Executors
import java.util.concurrent.ScheduledExecutorService
import java.util.concurrent.TimeUnit

class MainActivity : AppCompatActivity() {

    private lateinit var ipAddressInput: EditText
    private lateinit var portInput: EditText
    private lateinit var connectButton: Button
    private lateinit var disconnectButton: Button
    private lateinit var statusText: TextView
    private lateinit var logText: TextView
    private lateinit var clearLogButton: Button
    private lateinit var scanWifiButton: Button
    private lateinit var wifiListSpinner: Spinner
    
    // 4W 주행키트 제어 버튼들
    private lateinit var forwardButton: Button
    private lateinit var backwardButton: Button
    private lateinit var leftButton: Button
    private lateinit var rightButton: Button
    private lateinit var stopButton: Button
    private lateinit var leftTurnButton: Button
    private lateinit var rightTurnButton: Button
    
    // 속도 제어
    private lateinit var speedSeekBar: SeekBar
    private lateinit var speedText: TextView
    
    // 연결 상태
    private var isConnected = false
    private var socket: Socket? = null
    private var outputStream: OutputStream? = null
    private var inputStream: InputStream? = null
    private val executor = Executors.newSingleThreadExecutor()
    private var heartbeatExecutor: ScheduledExecutorService? = null
    
    // Arduino WiFi 연결 정보
    private var currentIpAddress = ""
    private var currentPort = 80  // Arduino WiFi 기본 포트
    
    // WiFi 관련
    private lateinit var wifiManager: WifiManager
    private val WIFI_PERMISSION_REQUEST = 100

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        
        initializeViews()
        setupEventListeners()
        updateConnectionStatus()
        
        // WiFi 권한 확인 및 요청
        checkWifiPermissions()
    }
    
    private fun initializeViews() {
        // 연결 관련 뷰
        ipAddressInput = findViewById(R.id.ip_address_input)
        portInput = findViewById(R.id.port_input)
        connectButton = findViewById(R.id.connect_button)
        disconnectButton = findViewById(R.id.disconnect_button)
        statusText = findViewById(R.id.status_text)
        logText = findViewById(R.id.log_text)
        clearLogButton = findViewById(R.id.clear_log_button)
        scanWifiButton = findViewById(R.id.scan_wifi_button)
        wifiListSpinner = findViewById(R.id.wifi_list_spinner)
        
        // 4W 주행키트 제어 버튼들
        forwardButton = findViewById(R.id.forward_button)
        backwardButton = findViewById(R.id.backward_button)
        leftButton = findViewById(R.id.left_button)
        rightButton = findViewById(R.id.right_button)
        stopButton = findViewById(R.id.stop_button)
        leftTurnButton = findViewById(R.id.left_turn_button)
        rightTurnButton = findViewById(R.id.right_turn_button)
        
        // 속도 제어
        speedSeekBar = findViewById(R.id.speed_seekbar)
        speedText = findViewById(R.id.speed_text)
        
        // Arduino WiFi 기본값 설정
        portInput.setText("80")
        speedSeekBar.progress = 50
        updateSpeedText()
        
        // IP 주소 힌트 업데이트
        ipAddressInput.hint = "Arduino WiFi IP 주소"
        
        // WiFi 매니저 초기화
        wifiManager = getSystemService(Context.WIFI_SERVICE) as WifiManager
    }
    
    private fun setupEventListeners() {
        // WiFi 검색 버튼
        scanWifiButton.setOnClickListener {
            scanWifiNetworks()
        }
        
        // 연결 버튼
        connectButton.setOnClickListener {
            val ipAddress = ipAddressInput.text.toString()
            val port = portInput.text.toString().toIntOrNull() ?: 80
            
            if (ipAddress.isNotBlank()) {
                connectToArduinoWiFi(ipAddress, port)
            } else {
                showToast("IP 주소를 입력해주세요")
            }
        }
        
        // 연결 해제 버튼
        disconnectButton.setOnClickListener {
            disconnectFromArduinoWiFi()
        }
        
        // 로그 클리어 버튼
        clearLogButton.setOnClickListener {
            logText.text = ""
        }
        
        // 4W 주행키트 제어 버튼들 - Arduino WiFi 프로토콜 사용
        forwardButton.setOnClickListener { sendArduinoCommand("FORWARD") }
        backwardButton.setOnClickListener { sendArduinoCommand("BACKWARD") }
        leftButton.setOnClickListener { sendArduinoCommand("LEFT") }
        rightButton.setOnClickListener { sendArduinoCommand("RIGHT") }
        stopButton.setOnClickListener { sendArduinoCommand("STOP") }
        leftTurnButton.setOnClickListener { sendArduinoCommand("TURN_LEFT") }
        rightTurnButton.setOnClickListener { sendArduinoCommand("TURN_RIGHT") }
        
        // 속도 제어
        speedSeekBar.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(seekBar: SeekBar?, progress: Int, fromUser: Boolean) {
                updateSpeedText()
                if (isConnected) {
                    sendArduinoCommand("SPEED:$progress")
                }
            }
            
            override fun onStartTrackingTouch(seekBar: SeekBar?) {}
            override fun onStopTrackingTouch(seekBar: SeekBar?) {}
        })
    }
    
    private fun checkWifiPermissions() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) 
                != PackageManager.PERMISSION_GRANTED) {
                ActivityCompat.requestPermissions(
                    this,
                    arrayOf(Manifest.permission.ACCESS_FINE_LOCATION),
                    WIFI_PERMISSION_REQUEST
                )
            }
        }
    }
    
    private fun scanWifiNetworks() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) 
            != PackageManager.PERMISSION_GRANTED) {
            showToast("WiFi 검색을 위해 위치 권한이 필요합니다")
            checkWifiPermissions()
            return
        }
        
        log("WiFi 네트워크 검색 시작...")
        scanWifiButton.isEnabled = false
        scanWifiButton.text = "검색 중..."
        
        executor.execute {
            try {
                val wifiList = wifiManager.scanResults
                val uniqueNetworks = mutableMapOf<String, String>()
                
                for (result in wifiList) {
                    val ssid = result.SSID
                    if (ssid.isNotEmpty() && !uniqueNetworks.containsKey(ssid)) {
                        val security = when {
                            result.capabilities.contains("WPA") -> "WPA"
                            result.capabilities.contains("WEP") -> "WEP"
                            else -> "Open"
                        }
                        uniqueNetworks[ssid] = security
                    }
                }
                
                runOnUiThread {
                    updateWifiSpinner(uniqueNetworks)
                    scanWifiButton.isEnabled = true
                    scanWifiButton.text = "WiFi 검색"
                    log("WiFi 검색 완료: ${uniqueNetworks.size}개 네트워크 발견")
                }
                
            } catch (e: Exception) {
                e.printStackTrace()
                runOnUiThread {
                    showToast("WiFi 검색 실패: ${e.message}")
                    scanWifiButton.isEnabled = true
                    scanWifiButton.text = "WiFi 검색"
                    log("WiFi 검색 실패: ${e.message}")
                }
            }
        }
    }
    
    private fun updateWifiSpinner(networks: Map<String, String>) {
        val networkList = networks.map { "${it.key} (${it.value})" }
        val adapter = ArrayAdapter(this, android.R.layout.simple_spinner_item, networkList)
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item)
        wifiListSpinner.adapter = adapter
        
        wifiListSpinner.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onItemSelected(parent: AdapterView<*>?, view: android.view.View?, position: Int, id: Long) {
                val selectedNetwork = networks.keys.elementAt(position)
                log("선택된 WiFi: $selectedNetwork")
            }
            
            override fun onNothingSelected(parent: AdapterView<*>?) {}
        }
    }
    
    private fun connectToArduinoWiFi(ipAddress: String, port: Int) {
        if (isConnected) {
            showToast("이미 연결되어 있습니다")
            return
        }
        
        log("Arduino WiFi에 연결 시도 중... ($ipAddress:$port)")
        
        executor.execute {
            try {
                socket = Socket(ipAddress, port)
                outputStream = socket!!.getOutputStream()
                inputStream = socket!!.getInputStream()
                
                currentIpAddress = ipAddress
                currentPort = port
                isConnected = true
                
                // 연결 성공 후 Arduino 상태 확인
                sendArduinoCommand("STATUS")
                
                // 하트비트 시작
                startHeartbeat()
                
                runOnUiThread {
                    updateConnectionStatus()
                    showToast("Arduino WiFi에 연결되었습니다")
                    log("연결 성공: $ipAddress:$port")
                }
                
                // 응답 수신 스레드 시작
                startResponseListener()
                
            } catch (e: Exception) {
                e.printStackTrace()
                runOnUiThread {
                    showToast("연결 실패: ${e.message}")
                    log("연결 실패: ${e.message}")
                }
            }
        }
    }
    
    private fun disconnectFromArduinoWiFi() {
        if (!isConnected) {
            showToast("연결되어 있지 않습니다")
            return
        }
        
        stopHeartbeat()
        
        executor.execute {
            try {
                outputStream?.close()
                inputStream?.close()
                socket?.close()
            } catch (e: Exception) {
                e.printStackTrace()
            } finally {
                isConnected = false
                socket = null
                outputStream = null
                inputStream = null
                
                runOnUiThread {
                    updateConnectionStatus()
                    showToast("연결이 해제되었습니다")
                    log("연결 해제됨")
                }
            }
        }
    }
    
    private fun sendArduinoCommand(command: String) {
        if (!isConnected) {
            showToast("Arduino WiFi에 연결되어 있지 않습니다")
            return
        }
        
        executor.execute {
            try {
                // Arduino WiFi 통신 프로토콜: HTTP GET 요청 형태
                val httpRequest = "GET /control?cmd=$command HTTP/1.1\r\n" +
                                "Host: $currentIpAddress\r\n" +
                                "Connection: close\r\n" +
                                "\r\n"
                
                outputStream?.write(httpRequest.toByteArray())
                outputStream?.flush()
                
                runOnUiThread {
                    log("명령 전송: $command")
                }
                
            } catch (e: Exception) {
                e.printStackTrace()
                runOnUiThread {
                    showToast("명령 전송 실패: ${e.message}")
                    log("명령 전송 실패: ${e.message}")
                    disconnectFromArduinoWiFi()
                }
            }
        }
    }
    
    private fun startResponseListener() {
        executor.execute {
            val buffer = ByteArray(1024)
            while (isConnected && socket?.isConnected == true) {
                try {
                    val bytesRead = inputStream?.read(buffer)
                    if (bytesRead != null && bytesRead > 0) {
                        val response = String(buffer, 0, bytesRead).trim()
                        if (response.isNotEmpty()) {
                            runOnUiThread {
                                log("응답 수신: $response")
                                handleArduinoResponse(response)
                            }
                        }
                    }
                } catch (e: Exception) {
                    if (isConnected) {
                        e.printStackTrace()
                        runOnUiThread {
                            log("응답 수신 오류: ${e.message}")
                            disconnectFromArduinoWiFi()
                        }
                    }
                    break
                }
            }
        }
    }
    
    private fun handleArduinoResponse(response: String) {
        when {
            response.contains("OK") -> {
                statusText.text = "상태: 명령 실행 완료"
                statusText.setTextColor(ContextCompat.getColor(this, android.R.color.holo_green_dark))
            }
            response.contains("ERROR") -> {
                statusText.text = "상태: 명령 실행 오류"
                statusText.setTextColor(ContextCompat.getColor(this, android.R.color.holo_red_dark))
            }
            response.contains("STATUS") -> {
                statusText.text = "상태: Arduino WiFi 연결됨"
                statusText.setTextColor(ContextCompat.getColor(this, android.R.color.holo_blue_dark))
            }
            response.contains("PONG") -> {
                statusText.text = "상태: 연결됨 (응답 정상)"
                statusText.setTextColor(ContextCompat.getColor(this, android.R.color.holo_green_dark))
            }
            response.contains("HTTP/1.1 200") -> {
                statusText.text = "상태: HTTP 응답 정상"
                statusText.setTextColor(ContextCompat.getColor(this, android.R.color.holo_green_dark))
            }
        }
    }
    
    private fun startHeartbeat() {
        heartbeatExecutor = Executors.newScheduledThreadPool(1)
        heartbeatExecutor?.scheduleAtFixedRate({
            if (isConnected) {
                sendArduinoCommand("PING")
            }
        }, 10, 10, TimeUnit.SECONDS)  // Arduino WiFi는 10초마다
    }
    
    private fun stopHeartbeat() {
        heartbeatExecutor?.shutdown()
        heartbeatExecutor = null
    }
    
    private fun updateConnectionStatus() {
        if (isConnected) {
            connectButton.isEnabled = false
            disconnectButton.isEnabled = true
            statusText.text = "상태: Arduino WiFi 연결됨 ($currentIpAddress:$currentPort)"
            statusText.setTextColor(ContextCompat.getColor(this, android.R.color.holo_green_dark))
            
            // 제어 버튼들 활성화
            setControlButtonsEnabled(true)
        } else {
            connectButton.isEnabled = true
            disconnectButton.isEnabled = false
            statusText.text = "상태: Arduino WiFi 연결되지 않음"
            statusText.setTextColor(ContextCompat.getColor(this, android.R.color.holo_red_dark))
            
            // 제어 버튼들 비활성화
            setControlButtonsEnabled(false)
        }
    }
    
    private fun setControlButtonsEnabled(enabled: Boolean) {
        forwardButton.isEnabled = enabled
        backwardButton.isEnabled = enabled
        leftButton.isEnabled = enabled
        rightButton.isEnabled = enabled
        stopButton.isEnabled = enabled
        leftTurnButton.isEnabled = enabled
        rightTurnButton.isEnabled = enabled
        speedSeekBar.isEnabled = enabled
    }
    
    private fun updateSpeedText() {
        val speed = speedSeekBar.progress
        speedText.text = "속도: $speed%"
    }
    
    private fun log(message: String) {
        val timestamp = java.text.SimpleDateFormat("HH:mm:ss", java.util.Locale.getDefault()).format(java.util.Date())
        val logMessage = "[$timestamp] $message\n"
        logText.append(logMessage)
        
        // 로그가 너무 길어지면 앞부분 제거
        val lines = logText.text.split("\n")
        if (lines.size > 100) {
            val newLines = lines.takeLast(50)
            logText.text = newLines.joinToString("\n")
        }
        
        // 스크롤을 맨 아래로
        val scrollAmount = logText.layout.getLineTop(logText.lineCount) - logText.height
        if (scrollAmount > 0) {
            logText.scrollTo(0, scrollAmount)
        }
    }
    
    private fun showToast(message: String) {
        Toast.makeText(this, message, Toast.LENGTH_SHORT).show()
    }
    
    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        when (requestCode) {
            WIFI_PERMISSION_REQUEST -> {
                if (grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                    log("WiFi 권한 승인됨")
                } else {
                    log("WiFi 권한 거부됨")
                    showToast("WiFi 검색을 위해 위치 권한이 필요합니다")
                }
            }
        }
    }
    
    override fun onDestroy() {
        super.onDestroy()
        disconnectFromArduinoWiFi()
        executor.shutdown()
        heartbeatExecutor?.shutdown()
    }
}