import queue, json, os, sqlite3
import sounddevice as sd
from vosk import Model, KaldiRecognizer
from datetime import datetime
from langdetect import detect

DB_FILE = "transcriptions.db"
AUDIO_DIR = "audio_clips"

os.makedirs(AUDIO_DIR, exist_ok=True)
q = queue.Queue()

models = {
    "en": Model("models/vosk-model-small-en-us-0.15"),
    "hi": Model("models/vosk-model-small-hi-0.22"),
    "es": Model("models/vosk-model-small-es-0.42")
}



def callback(indata, frames, time, status):
    q.put(bytes(indata))

def save(user_id, text, language):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO transcripts (user_id,text,language,timestamp)
    VALUES (?,?,?,?)
    """, (user_id, text, language,
          datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def get_known_words():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT word FROM unknown_words WHERE validated=1")
    words = {w[0].lower() for w in cur.fetchall()}
    conn.close()
    return words

def start_transcriber(user_id):
    samplerate = 16000
    recs = {l: KaldiRecognizer(models[l], samplerate) for l in models}

    with sd.RawInputStream(
    samplerate=samplerate,
    blocksize=8000,
    dtype="int16",
    channels=1,
    device=1,   # 👈 FORCE Realtek Microphone
    callback=callback
    ):

        print("🎤 Listening (EN | HI | ES)")
        while True:
            data = q.get()
            for lang, rec in recs.items():
                if rec.AcceptWaveform(data):
                    text = json.loads(rec.Result()).get("text", "")
                    if text:
                        detected = detect(text)

                        save(user_id, text, detected)
                        print(f"[{detected}] {text}")

                        known_words = get_known_words()

                        for word in text.split():
                            if word.lower() not in known_words:
                                conn = sqlite3.connect(DB_FILE)
                                cur = conn.cursor()
                                cur.execute("""
                                    INSERT INTO unknown_words (user_id, word, language)
                                    VALUES (?,?,?)
                                """, (user_id, word.lower(), detected))
                                conn.commit()
                                conn.close()

                    break
