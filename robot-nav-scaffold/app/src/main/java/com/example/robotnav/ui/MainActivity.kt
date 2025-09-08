package com.example.robotnav.ui

import android.annotation.SuppressLint
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.appcompat.app.AppCompatActivity
import com.example.robotnav.R
import com.example.robotnav.service.ServiceController
import timber.log.Timber

class MainActivity : AppCompatActivity() {
    private lateinit var webView: WebView

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        Timber.plant(Timber.DebugTree())

        webView = findViewById(R.id.webview)
        webView.settings.javaScriptEnabled = true
        webView.settings.mediaPlaybackRequiresUserGesture = false
        webView.webViewClient = WebViewClient()
        webView.webChromeClient = WebChromeClient()
        webView.addJavascriptInterface(AndroidBridge(), "AndroidBridge")

        // Load dashboard (replace with your asset or remote URL)
        webView.loadUrl(getString(R.string.webview_asset))

        // Example: start service when page requests
        ServiceController.ensureRunning(this)
    }

    inner class AndroidBridge {
        @JavascriptInterface
        fun startAutoNav(goalJson: String) {
            Timber.d("Start auto with goal: $goalJson")
            // TODO: parse Waypoint & send to RobotService
        }
        @JavascriptInterface
        fun sendManual(cmd: String) {
            Timber.d("Manual command: $cmd")
            // Proxy to RobotService queue
        }
        @JavascriptInterface
        fun aiResult(json: String) {
            Timber.d("AI result: $json")
            // Forward to learning API if needed
        }
    }
}