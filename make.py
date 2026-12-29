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
        versionCode 2
        versionName "2.0"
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
        <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />
    <uses-permission android:name="android.permission.RECORD_AUDIO" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_SPECIAL_USE" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <application android:allowBackup="true" android:usesCleartextTraffic="true" android:label="@string/app_name" android:theme="@style/Theme.Material3.DayNight.NoActionBar">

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
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.ColorStateList
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.text.TextUtils
import android.view.Gravity
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat

class MainActivity : AppCompatActivity() {

    private lateinit var btnPermissions: Button
    private lateinit var tvScaleLabel: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val prefs = getSharedPreferences("amadeus_prefs", Context.MODE_PRIVATE)
        val neonBlue = Color.parseColor("#00E5FF")
        val darkBg = Color.parseColor("#050811")
        val cardBg = Color.parseColor("#0A1224")

        window.statusBarColor = darkBg
        window.navigationBarColor = darkBg

        val scrollView = ScrollView(this).apply {
            setBackgroundColor(darkBg)
            isFillViewport = true
        }

        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(56, 80, 56, 80)
        }

        // Заголовок в стиле терминала Amadeus
        layout.addView(TextView(this).apply {
            text = "[ AMADEUS SYSTEM // v2.0 ]"
            textSize = 22f
            typeface = Typeface.MONOSPACE
            setTypeface(typeface, Typeface.BOLD)
            setTextColor(neonBlue)
            gravity = Gravity.CENTER
            setPadding(0, 0, 0, 12)
        })

        layout.addView(TextView(this).apply {
            text = "NEURAL INTERFACE CONTROL PANEL"
            textSize = 11f
            typeface = Typeface.MONOSPACE
            setTextColor(Color.parseColor("#4D88A8"))
            gravity = Gravity.CENTER
            setPadding(0, 0, 0, 56)
        })

        // Кнопка управления всеми правами (Выдать / Забрать)
        btnPermissions = createNeonButton("", neonBlue, cardBg).apply {
            setOnClickListener { handlePermissionsAction() }
        }
        layout.addView(btnPermissions)

        // Блок настроек (Размер + Фоновая болтовня)
        val settingsBox = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(36, 36, 36, 36)
            background = GradientDrawable().apply {
                setColor(cardBg)
                setStroke(2, Color.parseColor("#006080"))
                cornerRadius = 18f
            }
            val lp = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            )
            lp.setMargins(0, 24, 0, 36)
            layoutParams = lp
        }

        // Ползунок размера модели
        val currentScale = prefs.getInt("pet_scale", 100)
        tvScaleLabel = TextView(this).apply {
            text = "МАСШТАБ МОДЕЛИ: $currentScale%"
            textSize = 14f
            typeface = Typeface.MONOSPACE
            setTextColor(neonBlue)
            setPadding(0, 0, 0, 16)
        }
        settingsBox.addView(tvScaleLabel)

        val seekBar = SeekBar(this).apply {
            max = 150 // диапазон от 50% до 200%
            progress = (currentScale - 50).coerceIn(0, 150)
            progressTintList = ColorStateList.valueOf(neonBlue)
            thumbTintList = ColorStateList.valueOf(neonBlue)
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(sb: SeekBar?, p: Int, fromUser: Boolean) {
                    val scaleVal = p + 50
                    tvScaleLabel.text = "МАСШТАБ МОДЕЛИ: $scaleVal%"
                    prefs.edit().putInt("pet_scale", scaleVal).apply()
                    PetOverlayService.instance?.updateScale(scaleVal)
                }
                override fun onStartTrackingTouch(sb: SeekBar?) {}
                override fun onStopTrackingTouch(sb: SeekBar?) {}
            })
        }
        settingsBox.addView(seekBar)

        // Разделитель
        settingsBox.addView(android.view.View(this).apply {
            setBackgroundColor(Color.parseColor("#102A45"))
            val lp = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 2)
            lp.setMargins(0, 32, 0, 32)
            layoutParams = lp
        })

        // Тумблер фоновой болтовни
        val switchChatter = Switch(this).apply {
            text = "АВТОНОМНАЯ РЕЧЬ (БОЛТОВНЯ)"
            textSize = 14f
            typeface = Typeface.MONOSPACE
            setTextColor(neonBlue)
            isChecked = prefs.getBoolean("random_chatter", true)
            thumbTintList = ColorStateList.valueOf(neonBlue)
            trackTintList = ColorStateList.valueOf(Color.parseColor("#004D66"))
            setOnCheckedChangeListener { _, isChecked ->
                prefs.edit().putBoolean("random_chatter", isChecked).apply()
                PetOverlayService.randomChatterEnabled = isChecked
            }
        }
        settingsBox.addView(switchChatter)
        // Разделитель перед настройкой личности
        settingsBox.addView(android.view.View(this).apply {
            setBackgroundColor(Color.parseColor("#102A45"))
            val lp = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 2)
            lp.setMargins(0, 32, 0, 24)
            layoutParams = lp
        })

        settingsBox.addView(TextView(this).apply {
            text = "ЛИЧНОСТЬ И ХАРАКТЕР (СИСТЕМНЫЙ ПРОМПТ):"
            textSize = 12f
            typeface = Typeface.MONOSPACE
            setTextColor(neonBlue)
            setPadding(0, 0, 0, 12)
        })

        val defaultPersona = "Ты система Амадеус. Отвечай коротко (1-2 предложения), живо, с легким сарказмом, как близкий друг. Без длинных лекций."
        val etPersona = EditText(this).apply {
            setText(prefs.getString("persona_prompt", defaultPersona))
            textSize = 12f
            typeface = Typeface.MONOSPACE
            setTextColor(Color.WHITE)
            setPadding(24, 20, 24, 20)
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#050811"))
                setStroke(2, Color.parseColor("#004D66"))
                cornerRadius = 12f
            }
        }
        settingsBox.addView(etPersona)

        settingsBox.addView(Button(this).apply {
            text = "СОХРАНИТЬ ХАРАКТЕР / ОЧИСТИТЬ ПАМЯТЬ"
            textSize = 11f
            typeface = Typeface.MONOSPACE
            setTextColor(neonBlue)
            setBackgroundColor(Color.parseColor("#08182B"))
            val lp = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT)
            lp.setMargins(0, 16, 0, 0)
            layoutParams = lp
            setOnClickListener {
                prefs.edit().putString("persona_prompt", etPersona.text.toString()).apply()
                PetOverlayService.clearMemory()
                Toast.makeText(this@MainActivity, "Характер обновлен, старый диалог очищен", Toast.LENGTH_SHORT).show()
            }
        })
        
        layout.addView(settingsBox)

        // Кнопка ЗАПУСТИТЬ
        layout.addView(createNeonButton("▶ ЗАПУСТИТЬ AMADEUS", neonBlue, Color.parseColor("#002633")).apply {
            setOnClickListener {
                if (!Settings.canDrawOverlays(this@MainActivity)) {
                    Toast.makeText(this@MainActivity, "Сначала выдай все права (кнопка выше)!", Toast.LENGTH_SHORT).show()
                    return@setOnClickListener
                }
                val i = Intent(this@MainActivity, PetOverlayService::class.java)
                if (Build.VERSION.SDK_INT >= 26) startForegroundService(i) else startService(i)
                Toast.makeText(this@MainActivity, "Система запущена. Сверни на рабочий стол.", Toast.LENGTH_SHORT).show()
            }
        })

        // Кнопка ОСТАНОВИТЬ
        layout.addView(createNeonButton("■ ОТКЛЮЧИТЬ СИСТЕМУ", Color.parseColor("#FF4D6D"), Color.parseColor("#1A050A")).apply {
            setOnClickListener {
                stopService(Intent(this@MainActivity, PetOverlayService::class.java))
                Toast.makeText(this@MainActivity, "Amadeus отключена.", Toast.LENGTH_SHORT).show()
            }
        })

        scrollView.addView(layout)
        setContentView(scrollView)
    }

    override fun onResume() {
        super.onResume()
        updatePermissionButtonState()
    }

    private fun createNeonButton(label: String, borderColor: Int, fillColor: Int): Button {
        return Button(this).apply {
            text = label
            textSize = 14f
            typeface = Typeface.MONOSPACE
            setTypeface(typeface, Typeface.BOLD)
            setTextColor(borderColor)
            isAllCaps = false
            setPadding(32, 36, 32, 36)
            background = GradientDrawable().apply {
                setColor(fillColor)
                setStroke(3, borderColor)
                cornerRadius = 18f
            }
            val lp = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            )
            lp.setMargins(0, 0, 0, 24)
            layoutParams = lp
        }
    }

    private fun hasAllPermissions(): Boolean {
        val overlayOk = Settings.canDrawOverlays(this)
        val audioOk = ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        val notifOk = if (Build.VERSION.SDK_INT >= 33) {
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
        } else true
        val accOk = isAccessibilityEnabled()
        return overlayOk && audioOk && notifOk && accOk
    }

    private fun isAccessibilityEnabled(): Boolean {
        val expected = "$packageName/${LauncherDetectorService::class.java.canonicalName}"
        val enabled = Settings.Secure.getString(contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES) ?: return false
        val splitter = TextUtils.SimpleStringSplitter(':')
        splitter.setString(enabled)
        while (splitter.hasNext()) {
            if (splitter.next().equals(expected, ignoreCase = true)) return true
        }
        return false
    }

    private fun updatePermissionButtonState() {
        val neonBlue = Color.parseColor("#00E5FF")
        val neonGreen = Color.parseColor("#00FF9D")
        if (hasAllPermissions()) {
            btnPermissions.text = "ПРАВА: ВСЕ АКТИВНЫ [ЗАБРАТЬ / НАСТРОИТЬ]"
            btnPermissions.setTextColor(neonGreen)
            (btnPermissions.background as GradientDrawable).setStroke(3, neonGreen)
        } else {
            btnPermissions.text = "ПРАВА: ТРЕБУЕТСЯ ДОСТУП [ВЫДАТЬ ВСЕ]"
            btnPermissions.setTextColor(neonBlue)
            (btnPermissions.background as GradientDrawable).setStroke(3, neonBlue)
        }
    }

    private fun handlePermissionsAction() {
        if (hasAllPermissions()) {
            Toast.makeText(this, "Открой «Разрешения» или «Спец. возможности», чтобы забрать права", Toast.LENGTH_LONG).show()
            startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")))
            return
        }

        if (!Settings.canDrawOverlays(this)) {
            Toast.makeText(this, "Шаг 1: Разреши показ поверх других окон", Toast.LENGTH_LONG).show()
            startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName")))
            return
        }

        val runtimePerms = mutableListOf<String>()
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            runtimePerms.add(Manifest.permission.RECORD_AUDIO)
        }
        if (Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            runtimePerms.add(Manifest.permission.POST_NOTIFICATIONS)
        }
        if (runtimePerms.isNotEmpty()) {
            ActivityCompat.requestPermissions(this, runtimePerms.toTypedArray(), 101)
            return
        }

        if (!isAccessibilityEnabled()) {
            Toast.makeText(this, "Последний шаг: Включи Amadeus в скачанных приложениях", Toast.LENGTH_LONG).show()
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
        }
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
import android.content.Context
import android.content.Intent
import android.graphics.PixelFormat
import android.media.MediaPlayer
import android.os.*
import android.speech.*
import android.speech.tts.TextToSpeech
import android.util.Base64
import android.view.*
import android.widget.ImageView
import androidx.core.app.NotificationCompat
import kotlinx.coroutines.*
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.util.Locale
import kotlin.random.Random

class PetOverlayService : Service(), TextToSpeech.OnInitListener {
    companion object {
        var instance: PetOverlayService? = null
        var randomChatterEnabled: Boolean = true
        private val chatHistory = mutableListOf<Pair<String, String>>()

        fun clearMemory() {
            chatHistory.clear()
        }
    }

    private lateinit var wm: WindowManager
    private lateinit var petView: ImageView
    private lateinit var params: WindowManager.LayoutParams
    private lateinit var tts: TextToSpeech
    private lateinit var sr: SpeechRecognizer
    private var mediaPlayer: MediaPlayer? = null
    private val scope = CoroutineScope(Dispatchers.Main + SupervisorJob())
    private var isSpeaking = false
    private var isWalking = false
    private var isListening = false

    private val idlePhrases = listOf(
        "Эй, не засиживайся слишком долго, ладно?",
        "Хм... интересно, о чем ты сейчас думаешь.",
        "Все системы работают стабильно. Скучновато даже.",
        "Если что, я тут. Просто позови, когда понадоблюсь.",
        "Похоже, сейчас ничего срочного не происходит."
    )

    override fun onCreate() {
        super.onCreate()
        instance = this
        val prefs = getSharedPreferences("amadeus_prefs", Context.MODE_PRIVATE)
        randomChatterEnabled = prefs.getBoolean("random_chatter", true)

        startNotification()
        tts = TextToSpeech(this, this)
        setupSpeech()
        setupOverlay(prefs.getInt("pet_scale", 100))
        startLifeCycle()
    }

    private fun setupOverlay(scalePercent: Int) {
        wm = getSystemService(WINDOW_SERVICE) as WindowManager
        petView = ImageView(this).apply {
            setImageResource(R.drawable.idle)
            scaleType = ImageView.ScaleType.FIT_CENTER
        }
        val m = resources.displayMetrics
        val baseW = m.widthPixels * 0.32f
        val factor = scalePercent / 100f
        val w = (baseW * factor).toInt()
        val h = (w * 1.6f).toInt()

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
                    MotionEvent.ACTION_DOWN -> { ix = params.x; iy = params.y; tx = e.rawX; ty = e.rawY; click = true }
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

    fun updateScale(scalePercent: Int) {
        if (!::petView.isInitialized || !::params.isInitialized) return
        val m = resources.displayMetrics
        val baseW = m.widthPixels * 0.32f
        val factor = scalePercent / 100f
        params.width = (baseW * factor).toInt()
        params.height = (params.width * 1.6f).toInt()
        try { wm.updateViewLayout(petView, params) } catch (_: Exception) {}
    }

    fun setHomeVisibility(isHome: Boolean) {
        scope.launch { petView.visibility = if (isHome) View.VISIBLE else View.GONE }
    }

    private fun reactToHeadpat() {
        scope.launch {
            petView.setImageResource(R.drawable.happy)
            askLocalBrain("Пользователь погладил тебя по голове. Отреагируй коротко в своем характере.")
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
        scope.launch {
            while (isActive) {
                delay(Random.nextLong(180000, 420000))
                if (randomChatterEnabled && !isSpeaking && !isWalking && !isListening && petView.visibility == View.VISIBLE) {
                    askLocalBrain("Скажи одну короткую спонтанную фразу от себя, чтобы разбавить тишину.")
                }
            }
        }
    }
    private suspend fun walkAcrossScreen() {
        isWalking = true
        val sw = resources.displayMetrics.widthPixels
        val maxTarget = (sw - params.width - 20).coerceAtLeast(30)
        val target = Random.nextInt(20, maxTarget)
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
                if (t.isNotBlank()) askLocalBrain(t) else petView.setImageResource(R.drawable.idle)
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

    private fun askLocalBrain(userMessage: String) {
        scope.launch {
            petView.setImageResource(R.drawable.think)
            val prefs = getSharedPreferences("amadeus_prefs", Context.MODE_PRIVATE)
            val persona = prefs.getString("persona_prompt", "Ты система Амадеус. Отвечай коротко и живо.") ?: ""

            chatHistory.add("user" to userMessage)
            while (chatHistory.size > 12) {
                chatHistory.removeAt(0)
            }

            val result = withContext(Dispatchers.IO) {
                                try {
                    val url = URL("http://127.0.0" + ".1:8000/chat")
                    val conn = (url.openConnection() as HttpURLConnection).apply {
                        requestMethod = "POST"
                        setRequestProperty("Content-Type", "application/json; charset=UTF-8")
                        connectTimeout = 5000
                        readTimeout = 30000
                        doOutput = true
                    }

                    val historyArray = JSONArray()
                    for ((role, text) in chatHistory) {
                        historyArray.put(JSONObject().apply {
                            put("role", role)
                            put("content", text)
                        })
                    }

                    val payload = JSONObject().apply {
                        put("persona", persona)
                        put("history", historyArray)
                    }

                    conn.outputStream.use { it.write(payload.toString().toByteArray(Charsets.UTF_8)) }

                    if (conn.responseCode == 200) {
                        val respStr = conn.inputStream.bufferedReader().use { it.readText() }
                        JSONObject(respStr)
                    } else null
                } catch (_: Exception) {
                    null
                }
            }

            if (result != null) {
                val replyText = result.optString("text", "")
                val audioBase64 = result.optString("audio_base64", "")
                if (replyText.isNotBlank()) {
                    chatHistory.add("assistant" to replyText)
                    while (chatHistory.size > 12) {
                        chatHistory.removeAt(0)
                    }
                }
                if (audioBase64.isNotBlank()) {
                    playClonedAudio(audioBase64)
                } else {
                    speakFallback(replyText.ifBlank { "Хм, я задумалась." })
                }
            } else {
                speakFallback(idlePhrases.random())
            }
        }
    }

    private fun playClonedAudio(base64Audio: String) {
        try {
            val audioBytes = Base64.decode(base64Audio, Base64.DEFAULT)
            val tempWav = File(cacheDir, "amadeus_voice.wav")
            tempWav.writeBytes(audioBytes)

            mediaPlayer?.release()
            isSpeaking = true
            petView.setImageResource(R.drawable.talk)

            mediaPlayer = MediaPlayer().apply {
                setDataSource(tempWav.absolutePath)
                setOnCompletionListener {
                    isSpeaking = false
                    petView.setImageResource(R.drawable.idle)
                }
                setOnErrorListener { _, _, _ ->
                    isSpeaking = false
                    petView.setImageResource(R.drawable.idle)
                    true
                }
                prepare()
                start()
            }
        } catch (_: Exception) {
            isSpeaking = false
            petView.setImageResource(R.drawable.idle)
        }
    }

    private fun speakFallback(t: String) {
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
            .build())
    }

    override fun onDestroy() {
        super.onDestroy()
        instance = null
        scope.cancel()
        mediaPlayer?.release()
        wm.removeView(petView)
        tts.shutdown()
        sr.destroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null
}
"""

for path, content in files.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

subprocess.run(["gradle", "wrapper", "--gradle-version", "8.5"], check=True)
os.chmod("gradlew", 0o755)
subprocess.run(["./gradlew", "assembleDebug"], check=True)
