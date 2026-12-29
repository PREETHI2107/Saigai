package org.yazhi.saigai.model

import java.io.File
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Every catalogue phrase must have bundled Tamil and English audio clips in
 * res/raw, generated at build time by scripts/generate_phrase_audio.py with
 * Sarvam AI TTS. Those clips are what the app plays offline.
 */
class PhraseAudioTest {

    @Test
    fun `every phrase ships Tamil and English MP3 clips`() {
        val phrases = PhraseCatalog.parse(
            File("src/main/res/raw/phrases.json").readText(),
        )

        phrases.forEach { phrase ->
            val stem = phrase.id.replace('-', '_')
            listOf("ta", "en").forEach { lang ->
                val clip = File("src/main/res/raw/phrase_${stem}_$lang.mp3")
                assertTrue("missing audio clip ${clip.path}", clip.isFile)
                val bytes = clip.readBytes()
                assertTrue("clip too small: ${clip.path}", bytes.size > 512)
                val isMp3 = bytes.copyOfRange(0, 3).contentEquals("ID3".toByteArray()) ||
                    (bytes[0].toInt() and 0xFF) == 0xFF && (bytes[1].toInt() and 0xE0) == 0xE0
                assertTrue("not an MP3: ${clip.path}", isMp3)
            }
        }
    }
}
