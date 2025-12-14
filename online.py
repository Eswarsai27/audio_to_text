import sqlite3
import requests
import time

DB_FILE = "transcriptions.db"

def is_online():
    try:
        requests.get("https://google.com", timeout=3)
        return True
    except:
        return False

def validate_unknown_words(user_id):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        SELECT id, word FROM unknown_words
        WHERE user_id=? AND validated=0
    """, (user_id,))

    rows = cur.fetchall()

    for wid, word in rows:
        try:
            r = requests.get(
                f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}",
                timeout=5
            )
            if r.status_code == 200:
                meaning = r.json()[0]["meanings"][0]["definitions"][0]["definition"]
                cur.execute("""
                    UPDATE unknown_words
                    SET meaning=?, validated=1
                    WHERE id=?
                """, (meaning, wid))
                print(f"🌐 Learned online: {word}")
        except:
            pass

    conn.commit()
    conn.close()

def auto_sync_loop(user_id):
    print("🔁 Auto online sync thread started")

    while True:
        if is_online():
            validate_unknown_words(user_id)
        time.sleep(15)  # check every 15 seconds
