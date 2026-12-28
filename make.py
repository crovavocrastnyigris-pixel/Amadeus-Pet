import os, shutil, subprocess

dirs = [
    "app/src/main/java/com/amadeus/pet",
    "app/src/main/res/drawable",
    "app/src/main/res/xml",
    "app/src/main/res/values"
]
for d in dirs:
    os.makedirs(d, exist_ok=True)

for img in ["idle", "blink", "talk", "think", "happy", "walk"]:
    if os.path.exists(f"{img}.png"):
        shutil.copy(f"{img}.png", f"app/src/main/res/drawable/{img}.png")

files = {}

files["settings.gradle"] = """pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral() }
}
rootProject.name = "Amadeus"
include ":app"
"""

files["build.gradle"] = """plugins {
    id "com.android.application" version "8.2.2" apply false
    id "org.jetbrains.kotlin.android" version "1.9.22" apply false
}
"""

files["gradle.properties"] = """org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
"""

files["app/build.gradle"] = """plugins {
    id "com.android.application"
    id "org.jetbrains.kotlin.android"
}
android {
    namespace "com.amadeus.pet"
    compileSdk 34
    defaultConfig {
        applicationId "com.amadeus.pet"
        minSdk 26
        targetSdk 34
        versionCode 1
        versionName "1.0"
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17
        targetCompatibility JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
dependencies {
    implementation "androidx.core:core-ktx:1.12.0"
    implementation "androidx.appcompat:appcompat:1.6.1"
    implementation "com.google.android.material:material:1.11.0"
    implementation "org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3"
}
"""

files["app/src/main/res/values/strings.xml"] = """<resources>
    <string name="app_name">Amadeus</string>
    <string name="acc_desc">Детектор рабочего стола для Amadeus</string>
</resources>
"""

files["app/src/main/res/xml/accessibility_config.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeWindowStateChanged"
    android:accessibilityFeedbackType="feedbackGeneric"
    android:notificationTimeout="100"
    android:canRetrieveWindowContent="false"
    android:description="@string/acc_desc" />
"""

files["app/src/main/AndroidManifest.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />
    <uses-permission android:name="android.permission.RECORD_AUDIO" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_SPECIAL_USE" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <application android:allowBackup="true" android:label="@string/app_name" android:theme="@style/Theme.Material3.DayNight">
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
        <service android:name=".PetOverlayService" android:enabled="true" android:exported="false" android:foregroundServiceType="specialUse">
            <property android:name="android.app.property.SPECIAL_USE_FGS_SUBTYPE" android:value="desktop_pet"/>
        </service>
        <service android:name=".LauncherDetectorService" android:permission="android.permission.BIND_ACCESSIBILITY_SERVICE" android:exported="true">
            <intent-filter>
                <action android:name="android.accessibilityservice.AccessibilityService" />
            </intent-filter>
            <meta-data android:name="android.accessibilityservice" android:resource="@xml/accessibility_config" />
        </service>
    </application>
</manifest>
"""
files["app/src/main/java/com/amadeus/pet/MainActivity.kt"] = """package com.amadeus.pet
import android.Manifest
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(60, 100, 60, 60)
        }
        layout.addView(TextView(this).apply {
            text = "Система AMADEUS (v1.0)"
            textSize = 24f
            setPadding(0, 0, 0, 40)
        })
        layout.addView(Button(this).apply {
            text = "1. Разрешить показ поверх окон"
            setOnClickListener {
                startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName")))
            }
        })
        layout.addView(Button(this).apply {
            text = "2. Разрешить микрофон и уведомления"
            setOnClickListener {
                val p = mutableListOf(Manifest.permission.RECORD_AUDIO)
                if (Build.VERSION.SDK_INT >= 33) p.add(Manifest.permission.POST_NOTIFICATIONS)
                ActivityCompat.requestPermissions(this@MainActivity, p.toTypedArray(), 101)
            }
        })
        layout.addView(Button(this).apply {
            text = "3. Включить детектор рабочего стола"
            setOnClickListener {
                startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
                Toast.makeText(this@MainActivity, "Включи Amadeus в скачанных приложениях", Toast.LENGTH_LONG).show()
            }
        })
        layout.addView(Button(this).apply {
            text = "ЗАПУСТИТЬ AMADEUS"
            setPadding(0, 40, 0, 40)
            setOnClickListener {
                if (!Settings.canDrawOverlays(this@MainActivity)) {
                    Toast.makeText(this@MainActivity, "Сначала нажми кнопку 1!", Toast.LENGTH_SHORT).show()
                    return@setOnClickListener
                }
                val i = Intent(this@MainActivity, PetOverlayService::class.java)
                if (Build.VERSION.SDK_INT >= 26) startForegroundService(i) else startService(i)
                Toast.makeText(this@MainActivity, "Запущено! Сверни на рабочий стол", Toast.LENGTH_LONG).show()
            }
        })
        setContentView(layout)
    }
}
"""

files["app/src/main/java/com/amadeus/pet/LauncherDetectorService.kt"] = """package com.amadeus.pet
import android.accessibilityservice.AccessibilityService
import android.content.Intent
import android.content.pm.PackageManager
import android.view.accessibility.AccessibilityEvent

class LauncherDetectorService : AccessibilityService() {
    private var launchers = setOf<String>()
    override fun onServiceConnected() {
        super.onServiceConnected()
        val infos = packageManager.queryIntentActivities(
            Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME),
            PackageManager.MATCH_DEFAULT_ONLY
        )
        launchers = infos.map { it.activityInfo.packageName }.toSet()
    }
    override fun onAccessibilityEvent(e: AccessibilityEvent?) {
        if (e?.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) {
            val pkg = e.packageName?.toString() ?: return
            if (pkg == "com.android.systemui" || pkg == packageName) return
            PetOverlayService.instance?.setHomeVisibility(launchers.contains(pkg))
        }
    }
    override fun onInterrupt() {}
}
"""

files["app/src/main/java/com/amadeus/pet/PetOverlayService.kt"] = """package com.amadeus.pet
import android.app.*
import android.content.Intent
import android.graphics.PixelFormat
import android.os.*
import android.speech.*
import android.speech.tts.TextToSpeech
import android.view.*
import android.widget.ImageView
import androidx.core.app.NotificationCompat
import kotlinx.coroutines.*
import java.util.Locale
import kotlin.random.Random

class PetOverlayService : Service(), TextToSpeech.OnInitListener {
    companion object { var instance: PetOverlayService? = null }
    private lateinit var wm: WindowManager
    private lateinit var petView: ImageView
    private lateinit var params: WindowManager.LayoutParams
    private lateinit var tts: TextToSpeech
    private lateinit var sr: SpeechRecognizer
    private val scope = CoroutineScope(Dispatchers.Main + SupervisorJob())
    private var isSpeaking = false
    private var isWalking = false
    private var isListening = false

    override fun onCreate() {
        super.onCreate()
        instance = this
        startNotification()
        tts = TextToSpeech(this, this)
        setupSpeech()
        setupOverlay()
        startLifeCycle()
    }

    private fun setupOverlay() {
        wm = getSystemService(WINDOW_SERVICE) as WindowManager
        petView = ImageView(this).apply {
            setImageResource(R.drawable.idle)
            scaleType = ImageView.ScaleType.FIT_CENTER
        }
        val m = resources.displayMetrics
        val w = (m.widthPixels * 0.32).toInt()
        val h = (w * 1.8).toInt()
        params = WindowManager.LayoutParams(
            w, h,
            if (Build.VERSION.SDK_INT >= 26) WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
            else WindowManager.LayoutParams.TYPE_PHONE,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = m.widthPixels - w - 40
            y = m.heightPixels - h - 150
        }
        petView.setOnTouchListener(object : View.OnTouchListener {
            var ix = 0; var iy = 0; var tx = 0f; var ty = 0f; var click = false
            override fun onTouch(v: View, e: MotionEvent): Boolean {
                when (e.action) {
                    MotionEvent.ACTION_DOWN -> { ix = params.x; iy = params.y; tx = e.rawX; ty = e.rawY; click = true; return true }
                    MotionEvent.ACTION_MOVE -> {
                        val dx = (e.rawX - tx).toInt(); val dy = (e.rawY - ty).toInt()
                        if (Math.abs(dx) > 12 || Math.abs(dy) > 12) click = false
                        params.x = ix + dx; params.y = iy + dy
                        wm.updateViewLayout(petView, params)
                        return true
                    }
                    MotionEvent.ACTION_UP -> {
                        if (click) {
                            if (e.y < petView.height * 0.33) reactToHeadpat() else startListening()
                        }
                        return true
                    }
                }
                return false
            }
        })
        wm.addView(petView, params)
    }

    fun setHomeVisibility(isHome: Boolean) {
        scope.launch { petView.visibility = if (isHome) View.VISIBLE else View.GONE }
    }

    private fun reactToHeadpat() {
        scope.launch {
            petView.setImageResource(R.drawable.happy)
            speak("Хватит гладить, я вообще-то занята.")
            delay(2500)
            if (!isSpeaking && !isWalking) petView.setImageResource(R.drawable.idle)
        }
    }

    private fun startLifeCycle() {
        scope.launch {
            while (isActive) {
                delay(Random.nextLong(3000, 6500))
                if (!isSpeaking && !isWalking && !isListening && petView.visibility == View.VISIBLE) {
                    petView.setImageResource(R.drawable.blink)
                    delay(180)
                    if (!isSpeaking && !isWalking && !isListening) petView.setImageResource(R.drawable.idle)
                }
            }
        }
        scope.launch {
            while (isActive) {
                delay(Random.nextLong(15000, 30000))
                if (!isSpeaking && !isListening && petView.visibility == View.VISIBLE) walkAcrossScreen()
            }
        }
    }

    private suspend fun walkAcrossScreen() {
        isWalking = true
        val sw = resources.displayMetrics.widthPixels
        val target = Random.nextInt(20, (sw - params.width - 20).coerceAtLeast(30))
        val right = target > params.x
        petView.scaleX = if (right) -1f else 1f
        petView.setImageResource(R.drawable.walk)
        while (Math.abs(params.x - target) > 10 && !isListening && !isSpeaking) {
            params.x += if (right) 8 else -8
            wm.updateViewLayout(petView, params)
            delay(35)
        }
        petView.scaleX = 1f
        petView.setImageResource(R.drawable.idle)
        isWalking = false
    }

    private fun startListening() {
        isListening = true
        petView.setImageResource(R.drawable.think)
        val i = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, "ru-RU")
        }
        try { sr.startListening(i) } catch (e: Exception) { isListening = false; petView.setImageResource(R.drawable.idle) }
    }

    private fun setupSpeech() {
        sr = SpeechRecognizer.createSpeechRecognizer(this)
        sr.setRecognitionListener(object : RecognitionListener {
            override fun onResults(r: Bundle?) {
                isListening = false
                val t = r?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull() ?: ""
                if (t.isNotBlank()) respond(t) else petView.setImageResource(R.drawable.idle)
            }
            override fun onError(e: Int) { isListening = false; petView.setImageResource(R.drawable.idle) }
            override fun onReadyForSpeech(p: Bundle?) {}
            override fun onBeginningOfSpeech() {}
            override fun onRmsChanged(p: Float) {}
            override fun onBufferReceived(p: ByteArray?) {}
            override fun onEndOfSpeech() {}
            override fun onPartialResults(p: Bundle?) {}
            override fun onEvent(p: Int, p1: Bundle?) {}
        })
    }

    private fun respond(t: String) {
        scope.launch {
            petView.setImageResource(R.drawable.think)
            delay(600)
            val reply = when {
                t.contains("привет", true) -> "Привет. Я на месте, слежу за системой."
                t.contains("как дела", true) -> "Нормально. Заряд в норме, работаю в штатном режиме."
                t.contains("кто ты", true) -> "Я система Амадеус. Твой персональный ассистент."
                else -> "Я тебя услышала: $t. Скоро подключим мой основной мозг."
            }
            speak(reply)
        }
    }

    private fun speak(t: String) {
        isSpeaking = true
        petView.setImageResource(R.drawable.talk)
        tts.speak(t, TextToSpeech.QUEUE_FLUSH, null, "amadeus")
        scope.launch {
            delay((t.length * 75L).coerceAtLeast(1500L))
            isSpeaking = false
            petView.setImageResource(R.drawable.idle)
        }
    }

    override fun onInit(s: Int) {
        if (s == TextToSpeech.SUCCESS) {
            tts.language = Locale("ru", "RU")
            tts.setPitch(1.08f)
        }
    }

    private fun startNotification() {
        val id = "amadeus_ch"
        if (Build.VERSION.SDK_INT >= 26) {
            getSystemService(NotificationManager::class.java).createNotificationChannel(
                NotificationChannel(id, "Amadeus", NotificationManager.IMPORTANCE_LOW)
            )
        }
        startForeground(1, NotificationCompat.Builder(this, id)
            .setContentTitle("Система Amadeus активна")
            .setContentText("Только на рабочем столе")
            .setSmallIcon(android.R.drawable.ic_dialog_info)
            .build()
        )
    }

    override fun onDestroy() {
        super.onDestroy()
        instance = null
        scope.cancel()
        wm.removeView(petView)
        tts.shutdown()
        sr.destroy()
    }

    override fun onBind(i: Intent?): IBinder? = null
}
"""

for path, content in files.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

subprocess.run(["gradle", "wrapper", "--gradle-version", "8.5"], check=True)
os.chmod("gradlew", 0o755)
subprocess.run(["./gradlew", "assembleDebug"], check=True)
