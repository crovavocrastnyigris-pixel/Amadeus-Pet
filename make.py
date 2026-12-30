import os, shutil, subprocess

dirs = [
    "app/src/main/java/com/amadeus/pet",
    "app/src/main/res/drawable",
    "app/src/main/res/xml",
    "app/src/main/res/values"
]

for d in dirs:
    os.makedirs(d, exist_ok=True)

gifs = ["Talk", "Loading", "Loading2", "Dance", "Guitar", "Go"]
for g in gifs:
    for fname in [f"{g}.gif", f"{g.lower()}.gif"]:
        if os.path.exists(fname):
            shutil.copy(fname, f"app/src/main/res/drawable/{g.lower()}.gif")
            break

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
        minSdk 28
        targetSdk 34
        versionCode 3
        versionName "3.0"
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
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MICROPHONE" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <queries>
        <intent>
            <action android:name="android.speech.RecognitionService" />
        </intent>
    </queries>
    <application android:allowBackup="true" android:usesCleartextTraffic="true" android:label="@string/app_name" android:theme="@style/Theme.Material3.DayNight.NoActionBar">
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
        <service android:name=".PetOverlayService" android:enabled="true" android:exported="false" android:foregroundServiceType="specialUse|microphone">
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

        layout.addView(TextView(this).apply {
            text = "[ AMADEUS SYSTEM // v3.0 ]"
            textSize = 22f
            typeface = Typeface.MONOSPACE
            setTypeface(typeface, Typeface.BOLD)
            setTextColor(neonBlue)
            gravity = Gravity.CENTER
            setPadding(0, 0, 0, 12)
        })

        layout.addView(TextView(this).apply {
            text = "ANIMATED NEURAL CORE"
            textSize = 11f
            typeface = Typeface.MONOSPACE
            setTextColor(Color.parseColor("#4D88A8"))
            gravity = Gravity.CENTER
            setPadding(0, 0, 0, 48)
        })

        btnPermissions = createNeonButton("", neonBlue, cardBg).apply {
            setOnClickListener { handlePermissionsAction() }
        }
        layout.addView(btnPermissions)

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
            lp.setMargins(0, 16, 0, 32)
            layoutParams = lp
        }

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
            max = 150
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

        settingsBox.addView(android.view.View(this).apply {
            setBackgroundColor(Color.parseColor("#102A45"))
            val lp = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 2)
            lp.setMargins(0, 28, 0, 28)
            layoutParams = lp
        })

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

        settingsBox.addView(android.view.View(this).apply {
            setBackgroundColor(Color.parseColor("#102A45"))
            val lp = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 2)
            lp.setMargins(0, 28, 0, 24)
            layoutParams = lp
        })

        settingsBox.addView(TextView(this).apply {
            text = "ЛИЧНОСТЬ И ХАРАКТЕР:"
            textSize = 12f
            typeface = Typeface.MONOSPACE
            setTextColor(neonBlue)
            setPadding(0, 0, 0, 12)
        })

        val defaultPersona = "Ты система Амадеус. Отвечай коротко (1-2 предложения), живо, с легким сарказмом, как близкий друг."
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
            text = "СОХРАНИТЬ ХАРАКТЕР / СБРОС ПАМЯТИ"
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
                Toast.makeText(this@MainActivity, "Характер сохранен, память очищена", Toast.LENGTH_SHORT).show()
            }
        })

        layout.addView(settingsBox)

        layout.addView(createNeonButton("▶ ЗАПУСТИТЬ AMADEUS", neonBlue, Color.parseColor("#002633")).apply {
            setOnClickListener {
                if (!Settings.canDrawOverlays(this@MainActivity)) {
                    Toast.makeText(this@MainActivity, "Сначала выдай все права (кнопка выше)!", Toast.LENGTH_SHORT).show()
                    return@setOnClickListener
                }
                val i = Intent(this@MainActivity, PetOverlayService::class.java)
                if (Build.VERSION.SDK_INT >= 26) startForegroundService(i) else startService(i)
                Toast.makeText(this@MainActivity, "Amadeus и синяя кнопка голоса запущены!", Toast.LENGTH_SHORT).show()
            }
        })

        layout.addView(createNeonButton("■ ОТКЛЮЧИТЬ СИСТЕМУ", Color.parseColor("#FF4D6D"), Color.parseColor("#1A050A")).apply {
            setOnClickListener {
                stopService(Intent(this@MainActivity, PetOverlayService::class.java))
                Toast.makeText(this@MainActivity, "Система отключена.", Toast.LENGTH_SHORT).show()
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

    private fun updatePermissionButtonState() {
        if (!::btnPermissions.isInitialized) return
        if (hasAllPermissions()) {
            btnPermissions.text = "✓ ВСЕ ПРАВА ВЫДАНЫ (СБРОС)"
            (btnPermissions.background as? GradientDrawable)?.setStroke(3, Color.parseColor("#00E676"))
            btnPermissions.setTextColor(Color.parseColor("#00E676"))
        } else {
            btnPermissions.text = "⚠ ВЫДАТЬ ВСЕ ПРАВА"
            (btnPermissions.background as? GradientDrawable)?.setStroke(3, Color.parseColor("#FF5252"))
            btnPermissions.setTextColor(Color.parseColor("#FF5252"))
        }
    }

    private fun handlePermissionsAction() {
        if (hasAllPermissions()) {
            startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")))
            return
        }
        if (!Settings.canDrawOverlays(this)) {
            startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName")))
            return
        }
        val perms = mutableListOf<String>()
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            perms.add(Manifest.permission.RECORD_AUDIO)
        }
        if (Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            perms.add(Manifest.permission.POST_NOTIFICATIONS)
        }
        if (perms.isNotEmpty()) {
            ActivityCompat.requestPermissions(this, perms.toTypedArray(), 101)
            return
        }
        if (!isAccessibilityEnabled()) {
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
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
        return enabled.split(':').any { it.equals(expected, ignoreCase = true) }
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
                        if (pkg.contains("systemui") || pkg == packageName || pkg.contains("inputmethod") || pkg.contains("volume")) return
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
import android.graphics.*
import android.graphics.drawable.AnimatedImageDrawable
import android.graphics.drawable.GradientDrawable
import android.media.MediaPlayer
import android.os.*
import android.speech.*
import android.speech.tts.TextToSpeech
import android.util.Base64
import android.view.*
import android.widget.ImageView
import android.widget.TextView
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
    private lateinit var micBtn: TextView
    private lateinit var petParams: WindowManager.LayoutParams
    private lateinit var btnParams: WindowManager.LayoutParams
    private lateinit var tts: TextToSpeech
    private lateinit var sr: SpeechRecognizer
    private var mediaPlayer: MediaPlayer? = null
    private val scope = CoroutineScope(Dispatchers.Main + SupervisorJob())

    private var currentAnimRes = 0
    private var isSpeaking = false
    private var isBusyAction = false
    private var isListening = false
    private var actionJob: Job? = null

    private val idlePhrases = listOf(
        "Эй, не засиживайся слишком долго, ладно?",
        "Хм... интересно, о чем ты сейчас думаешь.",
        "Все системы работают стабильно. Скучновато даже.",
        "Если что, я тут. Просто нажми синюю кнопку, когда понадоблюсь."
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
        setupMicButton()
        startLifeCycle()
    }

    private fun playGif(resId: Int) {
        if (currentAnimRes == resId) return
        currentAnimRes = resId
        try {
            val source = ImageDecoder.createSource(resources, resId)
            val drawable = ImageDecoder.decodeDrawable(source)
            petView.setImageDrawable(drawable)
            if (drawable is AnimatedImageDrawable) {
                drawable.start()
            }
        } catch (_: Exception) {
            petView.setImageResource(resId)
        }
    }

    private fun playIdleGif() {
        val choice = if (Random.nextBoolean()) R.drawable.loading else R.drawable.loading2
        playGif(choice)
    }

    private fun setupOverlay(scalePercent: Int) {
        wm = getSystemService(WINDOW_SERVICE) as WindowManager
        petView = ImageView(this).apply {
            scaleType = ImageView.ScaleType.FIT_CENTER
        }
        val m = resources.displayMetrics
        val baseW = m.widthPixels * 0.34f
        val factor = scalePercent / 100f
        val w = (baseW * factor).toInt()
        val h = (w * 1.55f).toInt()

        petParams = WindowManager.LayoutParams(
            w, h,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = m.widthPixels - w - 30
            y = m.heightPixels - h - 180
        }

        petView.setOnTouchListener(object : View.OnTouchListener {
            var ix = 0; var iy = 0; var tx = 0f; var ty = 0f
            override fun onTouch(v: View, e: MotionEvent): Boolean {
                when (e.action) {
                    MotionEvent.ACTION_DOWN -> { ix = petParams.x; iy = petParams.y; tx = e.rawX; ty = e.rawY; return true }
                    MotionEvent.ACTION_MOVE -> {
                        petParams.x = ix + (e.rawX - tx).toInt()
                        petParams.y = iy + (e.rawY - ty).toInt()
                        wm.updateViewLayout(petView, petParams)
                        return true
                    }
                }
                return false
            }
        })
        wm.addView(petView, petParams)
        playIdleGif()
    }

    private fun setupMicButton() {
        val m = resources.displayMetrics
        val size = (m.density * 56).toInt()

        micBtn = TextView(this).apply {
            text = "◉"
            textSize = 22f
            gravity = Gravity.CENTER
            setTextColor(Color.parseColor("#00E5FF"))
            background = GradientDrawable().apply {
                shape = GradientDrawable.OVAL
                setColor(Color.parseColor("#CC050811"))
                setStroke((m.density * 3).toInt(), Color.parseColor("#00E5FF"))
            }
        }

        btnParams = WindowManager.LayoutParams(
            size, size,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = (m.density * 24).toInt()
            y = m.heightPixels - size - (m.density * 140).toInt()
        }

        micBtn.setOnTouchListener(object : View.OnTouchListener {
            var ix = 0; var iy = 0; var tx = 0f; var ty = 0f; var isClick = false
            override fun onTouch(v: View, e: MotionEvent): Boolean {
                when (e.action) {
                    MotionEvent.ACTION_DOWN -> {
                        ix = btnParams.x; iy = btnParams.y; tx = e.rawX; ty = e.rawY; isClick = true
                        return true
                    }
                    MotionEvent.ACTION_MOVE -> {
                        val dx = (e.rawX - tx).toInt(); val dy = (e.rawY - ty).toInt()
                        if (Math.abs(dx) > 12 || Math.abs(dy) > 12) isClick = false
                        btnParams.x = ix + dx; btnParams.y = iy + dy
                        wm.updateViewLayout(micBtn, btnParams)
                        return true
                    }
                    MotionEvent.ACTION_UP -> {
                        if (isClick) interruptAndListen()
                        return true
                    }
                }
                return false
            }
        })
        wm.addView(micBtn, btnParams)
    }
    private fun setMicHighlight(active: Boolean) {
        val bg = micBtn.background as? GradientDrawable ?: return
        val color = if (active) Color.parseColor("#00FF9D") else Color.parseColor("#00E5FF")
        micBtn.setTextColor(color)
        bg.setStroke((resources.displayMetrics.density * 3).toInt(), color)
    }

    fun updateScale(scalePercent: Int) {
        if (!::petView.isInitialized || !::petParams.isInitialized) return
        val m = resources.displayMetrics
        val baseW = m.widthPixels * 0.34f
        val factor = scalePercent / 100f
        petParams.width = (baseW * factor).toInt()
        petParams.height = (petParams.width * 1.55f).toInt()
        try { wm.updateViewLayout(petView, petParams) } catch (_: Exception) {}
    }

    fun setHomeVisibility(isHome: Boolean) {
        scope.launch {
            val vis = if (isHome) View.VISIBLE else View.GONE
            if (petView.visibility != vis) petView.visibility = vis
            if (micBtn.visibility != vis) micBtn.visibility = vis
        }
    }

    private fun startLifeCycle() {
        scope.launch {
            while (isActive) {
                delay(Random.nextLong(6000, 11000))
                if (!isSpeaking && !isBusyAction && !isListening && petView.visibility == View.VISIBLE) {
                    playIdleGif()
                }
            }
        }
        scope.launch {
            while (isActive) {
                delay(Random.nextLong(14000, 26000))
                if (!isSpeaking && !isBusyAction && !isListening && petView.visibility == View.VISIBLE) {
                    actionJob = launch {
                        when (Random.nextInt(3)) {
                            0 -> walkSmoothly()
                            1 -> playLongAnim(R.drawable.dance, Random.nextInt(3, 11))
                            2 -> playLongAnim(R.drawable.guitar, Random.nextInt(3, 11))
                        }
                    }
                }
            }
        }
        scope.launch {
            while (isActive) {
                delay(Random.nextLong(180000, 420000))
                if (randomChatterEnabled && !isSpeaking && !isBusyAction && !isListening && petView.visibility == View.VISIBLE) {
                    askLocalBrain("Скажи одну короткую спонтанную фразу от себя, чтобы разбавить тишину.")
                }
            }
        }
    }

    private suspend fun playLongAnim(resId: Int, loops: Int) {
        isBusyAction = true
        petView.scaleX = 1f
        playGif(resId)
        delay(loops * 1800L)
        isBusyAction = false
        if (!isSpeaking && !isListening) playIdleGif()
    }

    private suspend fun walkSmoothly() {
        isBusyAction = true
        val sw = resources.displayMetrics.widthPixels
        val maxTarget = (sw - petParams.width - 20).coerceAtLeast(30)
        val target = Random.nextInt(20, maxTarget)
        val goRight = target > petParams.x
        petView.scaleX = if (goRight) 1f else -1f
        playGif(R.drawable.go)

        val loops = Random.nextInt(1, 3)
        val totalMs = loops * 1600L
        val steps = (totalMs / 16L).coerceAtLeast(30L)
        val startX = petParams.x.toFloat()
        val deltaX = (target - startX) / steps

        for (step in 1..steps) {
            if (!scope.isActive || isListening || isSpeaking) break
            petParams.x = (startX + deltaX * step).toInt()
            wm.updateViewLayout(petView, petParams)
            delay(16L)
        }
        petView.scaleX = 1f
        isBusyAction = false
        if (!isSpeaking && !isListening) playIdleGif()
    }
    private var audioRecord: android.media.AudioRecord? = null
    private var recordJob: Job? = null

    private fun interruptAndListen() {
        if (isListening) {
            isListening = false
            return
        }
        actionJob?.cancel()
        isBusyAction = false
        petView.scaleX = 1f
        try { mediaPlayer?.stop() } catch (_: Exception) {}
        tts.stop()
        isSpeaking = false

        isListening = true
        setMicHighlight(true)
        micBtn.text = "■"
        playIdleGif()

        recordJob = scope.launch(Dispatchers.IO) {
            val sampleRate = 16000
            val bufSize = android.media.AudioRecord.getMinBufferSize(
                sampleRate,
                android.media.AudioFormat.CHANNEL_IN_MONO,
                android.media.AudioFormat.ENCODING_PCM_16BIT
            ).coerceAtLeast(4096)

            val pcmOut = java.io.ByteArrayOutputStream()
            try {
                val rec = android.media.AudioRecord(
                    android.media.MediaRecorder.AudioSource.MIC,
                    sampleRate,
                    android.media.AudioFormat.CHANNEL_IN_MONO,
                    android.media.AudioFormat.ENCODING_PCM_16BIT,
                    bufSize
                )
                audioRecord = rec
                rec.startRecording()
                val buf = ByteArray(bufSize)
                val startTime = System.currentTimeMillis()
                while (isListening && System.currentTimeMillis() - startTime < 12000) {
                    val read = rec.read(buf, 0, buf.size)
                    if (read > 0) pcmOut.write(buf, 0, read)
                }
                rec.stop()
                rec.release()
            } catch (_: Exception) {}

            isListening = false
            val pcmData = pcmOut.toByteArray()
            withContext(Dispatchers.Main) {
                micBtn.text = "…"
                (micBtn.background as? GradientDrawable)?.setStroke(
                    (resources.displayMetrics.density * 3).toInt(),
                    Color.parseColor("#FFD600")
                )
                micBtn.setTextColor(Color.parseColor("#FFD600"))
            }

            if (pcmData.size > 3200) {
                val wavBytes = addWavHeader(pcmData, sampleRate)
                val b64In = Base64.encodeToString(wavBytes, Base64.NO_WRAP)
                sendAudioToBrain(b64In)
            } else {
                withContext(Dispatchers.Main) { resetMicBtn() }
            }
        }
    }

    private fun resetMicBtn() {
        micBtn.text = "◉"
        setMicHighlight(false)
        if (!isSpeaking) playIdleGif()
    }

    private fun addWavHeader(pcm: ByteArray, rate: Int): ByteArray {
        val totalDataLen = pcm.size + 36
        val byteRate = rate * 2
        val header = java.nio.ByteBuffer.allocate(44).order(java.nio.ByteOrder.LITTLE_ENDIAN)
        header.put("RIFF".toByteArray())
        header.putInt(totalDataLen)
        header.put("WAVE".toByteArray())
        header.put("fmt ".toByteArray())
        header.putInt(16)
        header.putShort(1)
        header.putShort(1)
        header.putInt(rate)
        header.putInt(byteRate)
        header.putShort(2)
        header.putShort(16)
        header.put("data".toByteArray())
        header.putInt(pcm.size)
        return header.array() + pcm
    }

    private fun setupSpeech() {}

    private fun askLocalBrain(userMessage: String) {
        scope.launch {
            sendPromptToServer(userMessage, "")
        }
    }

    private fun sendAudioToBrain(audioInB64: String) {
        scope.launch {
            sendPromptToServer("", audioInB64)
        }
    }

    private suspend fun sendPromptToServer(userMessage: String, audioInB64: String) {
        playIdleGif()
        val prefs = getSharedPreferences("amadeus_prefs", Context.MODE_PRIVATE)
        val persona = prefs.getString("persona_prompt", "Ты система Амадеус. Отвечай коротко (1-2 предложения), живо, с легким сарказмом, как близкий друг.") ?: ""

        if (userMessage.isNotBlank()) {
            chatHistory.add("user" to userMessage)
            while (chatHistory.size > 12) chatHistory.removeAt(0)
        }

        val result = withContext(Dispatchers.IO) {
            try {
                val url = URL("http://127.0.0" + ".1:8000/chat")
                val conn = (url.openConnection() as HttpURLConnection).apply {
                    requestMethod = "POST"
                    setRequestProperty("Content-Type", "application/json; charset=UTF-8")
                    connectTimeout = 5000
                    readTimeout = 90000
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
                    if (userMessage.isNotBlank()) put("text", userMessage)
                    if (audioInB64.isNotBlank()) put("audio_in_base64", audioInB64)
                }
                conn.outputStream.use { it.write(payload.toString().toByteArray(Charsets.UTF_8)) }
                if (conn.responseCode == 200) {
                    JSONObject(conn.inputStream.bufferedReader().use { it.readText() })
                } else null
            } catch (_: Exception) {
                null
            }
        }

        resetMicBtn()

        if (result != null) {
            val heardText = result.optString("user_text", "")
            if (audioInB64.isNotBlank() && heardText.isNotBlank()) {
                chatHistory.add("user" to heardText)
                while (chatHistory.size > 12) chatHistory.removeAt(0)
            }
            val replyText = result.optString("text", "")
            val audioBase64 = result.optString("audio_base64", "")
            if (replyText.isNotBlank()) {
                chatHistory.add("assistant" to replyText)
                while (chatHistory.size > 12) chatHistory.removeAt(0)
            }
            if (audioBase64.isNotBlank()) {
                playClonedAudio(audioBase64)
            } else if (replyText.isNotBlank()) {
                speakFallback(replyText)
            }
        }
    }

    private fun playClonedAudio(b64: String) {
        try {
            val audioBytes = Base64.decode(b64, Base64.DEFAULT)
            val tempWav = File(cacheDir, "amadeus_voice.wav")
            tempWav.writeBytes(audioBytes)

            mediaPlayer?.release()
            isSpeaking = true
            playGif(R.drawable.talk)

            mediaPlayer = MediaPlayer().apply {
                setDataSource(tempWav.absolutePath)
                setOnCompletionListener {
                    isSpeaking = false
                    playIdleGif()
                }
                setOnErrorListener { _, _, _ ->
                    isSpeaking = false
                    playIdleGif()
                    true
                }
                prepare()
                start()
            }
        } catch (_: Exception) {
            isSpeaking = false
            playIdleGif()
        }
    }

    private fun speakFallback(t: String) {
        isSpeaking = true
        playGif(R.drawable.talk)
        tts.speak(t, TextToSpeech.QUEUE_FLUSH, null, "amadeus")
        scope.launch {
            delay((t.length * 75L).coerceAtLeast(1500L))
            isSpeaking = false
            playIdleGif()
        }
    }

    override fun onInit(status: Int) {
        if (status == TextToSpeech.SUCCESS) {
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
        val notif = NotificationCompat.Builder(this, id)
            .setContentTitle("Система Amadeus v3.0 активна")
            .setContentText("Только на рабочем столе")
            .setSmallIcon(android.R.drawable.ic_dialog_info)
            .build()

        if (Build.VERSION.SDK_INT >= 34) {
            val hasMic = androidx.core.content.ContextCompat.checkSelfPermission(
                this, android.Manifest.permission.RECORD_AUDIO
            ) == android.content.pm.PackageManager.PERMISSION_GRANTED
            val fgsType = if (hasMic) {
                android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE or
                android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE
            } else {
                android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE
            }
            startForeground(1, notif, fgsType)
        } else {
            startForeground(1, notif)
        }
    }

        
    override fun onDestroy() {
        super.onDestroy()
        instance = null
        scope.cancel()
        mediaPlayer?.release()
        wm.removeView(petView)
        wm.removeView(micBtn)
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
