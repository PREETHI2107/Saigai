package org.yazhi.saigai.tts

import android.content.Context
import android.media.MediaPlayer
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import java.util.Locale
import org.yazhi.saigai.model.LanguageMode
import org.yazhi.saigai.model.Phrase

enum class SpeakerStatus {
    INITIALISING,
    READY,
    TAMIL_VOICE_MISSING,
    UNAVAILABLE,
}

/**
 * Speech output for Quick Cards (M1).
 *
 * Primary path: bundled MP3 clips in `res/raw/phrase_<id>_{ta,en}.mp3`, generated
 * at build time with Sarvam AI Text-to-Speech (Bulbul v3) by
 * `scripts/generate_phrase_audio.py`. This gives every device a Tamil voice,
 * including budget phones that ship without an offline Tamil TTS pack, and
 * needs no network permission at runtime (design doc §6).
 *
 * Fallback: if a clip is ever missing, Android's native offline TTS speaks the
 * phrase, preserving the M1 behaviour. "Both" plays Tamil then English
 * sequentially in either path.
 */
class PhraseSpeaker(
    private val appContext: Context,
    private val phrases: List<Phrase>,
) {

    var status by mutableStateOf(SpeakerStatus.INITIALISING)
        private set

    private var tts: TextToSpeech? = null
    private var ttsReady = false
    private var tamilAvailable = false
    private var bundledComplete = false

    private var player: MediaPlayer? = null
    private var pendingEnglish: String? = null
    private var generation = 0

    private val tamil = Locale("ta", "IN")
    private val english = Locale("en", "IN")

    fun start() {
        if (tts != null) return
        bundledComplete = allBundledClipsPresent()
        if (bundledComplete) status = SpeakerStatus.READY
        // TTS is still initialised as a fallback if a bundled clip is missing.
        tts = TextToSpeech(appContext) { initStatus -> onInitialised(initStatus) }
    }

    fun stop() {
        generation++
        pendingEnglish = null
        releasePlayer()
        tts?.stop()
        tts?.shutdown()
        tts = null
        ttsReady = false
    }

    private fun onInitialised(initStatus: Int) {
        val engine = tts ?: return
        if (initStatus != TextToSpeech.SUCCESS) {
            ttsReady = false
            status = if (bundledComplete) SpeakerStatus.READY else SpeakerStatus.UNAVAILABLE
            return
        }
        ttsReady = true
        tamilAvailable = engine.isLanguageAvailable(tamil) >= TextToSpeech.LANG_AVAILABLE
        engine.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(utteranceId: String?) = Unit

            override fun onDone(utteranceId: String?) {
                val next = pendingEnglish ?: return
                pendingEnglish = null
                speakNow(next, english)
            }

            @Suppress("OVERRIDE_DEPRECATION")
            override fun onError(utteranceId: String?) {
                pendingEnglish = null
            }
        })
        status = when {
            bundledComplete -> SpeakerStatus.READY
            tamilAvailable -> SpeakerStatus.READY
            else -> SpeakerStatus.TAMIL_VOICE_MISSING
        }
    }

    fun speak(phrase: Phrase, mode: LanguageMode) {
        generation++
        pendingEnglish = null
        releasePlayer()
        tts?.stop()

        val requested = buildList {
            if (mode.showsTamil()) add("ta")
            if (mode.showsEnglish()) add("en")
        }
        val clips = requested.map { clipRes(phrase.id, it) }
        if (clips.isNotEmpty() && clips.all { it != 0 }) {
            playClips(clips, index = 0, expectedGeneration = generation)
            return
        }
        speakWithTts(phrase, mode)
    }

    private fun playClips(clips: List<Int>, index: Int, expectedGeneration: Int) {
        if (expectedGeneration != generation) return
        val resId = clips.getOrNull(index) ?: return
        val mp = MediaPlayer.create(appContext, resId)
        if (mp == null) {
            // Corrupt or unreadable resource: try the next clip rather than crash.
            playClips(clips, index + 1, expectedGeneration)
            return
        }
        player = mp
        mp.setOnCompletionListener { finished ->
            finished.release()
            if (player === finished) player = null
            playClips(clips, index + 1, expectedGeneration)
        }
        mp.setOnErrorListener { failed, _, _ ->
            failed.release()
            if (player === failed) player = null
            playClips(clips, index + 1, expectedGeneration)
            true
        }
        mp.start()
    }

    private fun speakWithTts(phrase: Phrase, mode: LanguageMode) {
        if (!ttsReady) {
            // Bundled audio is missing and TTS is unavailable: surface it, never go silent.
            status = SpeakerStatus.UNAVAILABLE
            return
        }
        when {
            tamilAvailable && mode.showsTamil() -> {
                if (mode.showsEnglish()) pendingEnglish = phrase.en
                speakNow(phrase.ta, tamil)
            }
            mode.showsEnglish() -> speakNow(phrase.en, english)
            else -> {
                // Tamil requested but no Tamil voice: fall back to English rather than silence,
                // and let the UI surface tts_tamil_missing.
                speakNow(phrase.en, english)
            }
        }
    }

    private fun speakNow(text: String, locale: Locale) {
        val engine = tts ?: return
        engine.language = locale
        engine.speak(text, TextToSpeech.QUEUE_FLUSH, null, UTTERANCE_ID)
    }

    private fun releasePlayer() {
        player?.let { mp ->
            runCatching { mp.stop() }
            mp.release()
        }
        player = null
    }

    private fun allBundledClipsPresent(): Boolean = phrases.all { phrase ->
        clipRes(phrase.id, "ta") != 0 && clipRes(phrase.id, "en") != 0
    }

    private fun clipRes(phraseId: String, lang: String): Int {
        val name = "phrase_${phraseId.replace('-', '_')}_$lang"
        return appContext.resources.getIdentifier(name, "raw", appContext.packageName)
    }

    private companion object {
        const val UTTERANCE_ID = "saigai-phrase"
    }
}
