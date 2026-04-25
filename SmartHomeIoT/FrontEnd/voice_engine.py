"""
voice_engine.py — Improved Offline Voice Engine
Better accuracy with:
- Smaller buffer (faster response)
- Partial results (catches words faster)
- Noise filtering
- Better phrase matching
"""

import os, json, threading, queue

_listening     = False
_listen_thread = None
_result_queue  = queue.Queue()
_status        = {"listening": False, "last_command": "", "last_text": ""}

MODEL_PATH = os.path.join(os.path.dirname(__file__), "vosk-model")

# ══════════════════════════════════════════════════════
# COMMAND PARSER — Smart matching
# ══════════════════════════════════════════════════════

def parse_command(text):
    text = text.lower().strip()
    if not text or len(text) < 2:
        return None

    print(f"[Voice] Heard: '{text}'")
    cmd = {"raw": text, "action": None, "device": None, "value": None, "room": "living"}

    # Room detection
    if "bedroom" in text or "bed room" in text:
        cmd["room"] = "bedroom"
    elif "kitchen" in text:
        cmd["room"] = "kitchen"
    elif "balcony" in text:
        cmd["room"] = "balcony"

    # ── Light — many variations ────────────────────────
    light_on  = ["light on","lights on","turn on light","turn on the light",
                 "light on karo","on light","on the light","batti on","batti jalo"]
    light_off = ["light off","lights off","turn off light","turn off the light",
                 "light off karo","off light","batti off","batti band"]

    if any(w in text for w in light_on):
        cmd.update({"action":"on","device":"light"}); return cmd
    if any(w in text for w in light_off):
        cmd.update({"action":"off","device":"light"}); return cmd

    # ── Fan ────────────────────────────────────────────
    fan_on  = ["fan on","turn on fan","fan chalo","fan start","fan on karo",
               "pankha on","pankha chalo"]
    fan_off = ["fan off","turn off fan","fan band","fan stop","fan off karo",
               "pankha off","pankha band"]

    if any(w in text for w in fan_on):
        cmd.update({"action":"on","device":"fan","value":3}); return cmd
    if any(w in text for w in fan_off):
        cmd.update({"action":"off","device":"fan","value":0}); return cmd

    # Fan speed — "fan speed 3" or "speed three"
    if "fan speed" in text or "speed" in text:
        num_map = {"one":1,"two":2,"three":3,"four":4,"five":5,
                   "1":1,"2":2,"3":3,"4":4,"5":5}
        for word, num in num_map.items():
            if word in text:
                cmd.update({"action":"speed","device":"fan","value":num}); return cmd

    # ── AC ─────────────────────────────────────────────
    if any(w in text for w in ["ac on","a c on","air conditioner on","ac chalo"]):
        cmd.update({"action":"on","device":"ac"}); return cmd
    if any(w in text for w in ["ac off","a c off","air conditioner off","ac band"]):
        cmd.update({"action":"off","device":"ac"}); return cmd

    # ── Curtain ────────────────────────────────────────
    if any(w in text for w in ["curtain open","open curtain","open the curtain","parda kholo"]):
        cmd.update({"action":"open","device":"curtain"}); return cmd
    if any(w in text for w in ["curtain close","close curtain","close the curtain","parda band"]):
        cmd.update({"action":"close","device":"curtain"}); return cmd

    # ── Music ──────────────────────────────────────────
    if any(w in text for w in ["music stop","stop music","music band karo","band karo music"]):
        cmd.update({"action":"stop","device":"music"}); return cmd
    if any(w in text for w in ["music pause","pause music"]):
        cmd.update({"action":"pause","device":"music"}); return cmd
    if any(w in text for w in ["music resume","resume music","music play karo"]):
        cmd.update({"action":"pause","device":"music"}); return cmd  # toggle

    # "play [song]" — extract song name
    play_triggers = ["play music","play song","play gana","play the song","play"]
    for trigger in play_triggers:
        if trigger in text:
            song = text.split(trigger, 1)[-1].strip()
            # Remove filler words
            for filler in ["please","karo","do","now","abhi"]:
                song = song.replace(filler, "").strip()
            if song and len(song) > 1:
                cmd.update({"action":"play","device":"music","value":song}); return cmd
            elif not song:
                cmd.update({"action":"play","device":"music","value":""}); return cmd
            break

    # ── Stop voice ─────────────────────────────────────
    if any(w in text for w in ["stop listening","voice off","stop voice","quiet","band karo"]):
        cmd.update({"action":"stop_listening","device":"voice"}); return cmd

    return None  # Not recognized


# ══════════════════════════════════════════════════════
# LISTENER — Improved settings
# ══════════════════════════════════════════════════════

def _listen_worker(callback=None):
    global _listening, _status

    try:
        import vosk
        import pyaudio
    except ImportError as e:
        print(f"[Voice] Import error: {e}")
        _status["listening"] = False
        return

    if not os.path.exists(MODEL_PATH):
        print(f"[Voice] Model not found: {MODEL_PATH}")
        _status["listening"] = False
        return

    print("[Voice] Loading model...")
    model = vosk.Model(MODEL_PATH)
    rec   = vosk.KaldiRecognizer(model, 16000)
    rec.SetWords(True)  # Word-level confidence

    mic = pyaudio.PyAudio()

    # Find best input device
    input_device = None
    for i in range(mic.get_device_count()):
        info = mic.get_device_info_by_index(i)
        if info["maxInputChannels"] > 0:
            input_device = i
            print(f"[Voice] Mic: {info['name']}")
            break

    stream = mic.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=16000,
        input=True,
        input_device_index=input_device,
        frames_per_buffer=4096  # Smaller = faster response
    )
    stream.start_stream()
    _status["listening"] = True
    print("[Voice] 🎤 Listening... (speak clearly near mic)")

    partial_buffer = ""

    while _listening:
        try:
            data = stream.read(2048, exception_on_overflow=False)
        except Exception:
            continue

        if rec.AcceptWaveform(data):
            # Full sentence recognized
            result = json.loads(rec.Result())
            text   = result.get("text", "").strip()
            if text and len(text) > 1:
                _status["last_text"] = text
                cmd = parse_command(text)
                if cmd:
                    _status["last_command"] = cmd["raw"]
                    _result_queue.put(cmd)
                    if callback:
                        callback(cmd)
                    if cmd.get("action") == "stop_listening":
                        _listening = False
                        break
        else:
            # Partial result — show in real time
            partial = json.loads(rec.PartialResult())
            partial_text = partial.get("partial", "").strip()
            if partial_text and partial_text != partial_buffer:
                partial_buffer = partial_text
                _status["last_text"] = f"... {partial_text}"

    stream.stop_stream()
    stream.close()
    mic.terminate()
    _status["listening"] = False
    print("[Voice] 🔇 Stopped.")


# ══════════════════════════════════════════════════════
# PUBLIC API
# ══════════════════════════════════════════════════════

def start_listening(callback=None):
    global _listening, _listen_thread
    if _listening:
        return {"success": False, "message": "Already listening"}
    _listening = True
    _listen_thread = threading.Thread(
        target=_listen_worker, args=(callback,), daemon=True
    )
    _listen_thread.start()
    return {"success": True, "message": "Voice started — speak clearly!"}

def stop_listening():
    global _listening
    _listening = False
    _status["listening"] = False
    return {"success": True, "message": "Stopped"}

def get_status():
    return dict(_status)