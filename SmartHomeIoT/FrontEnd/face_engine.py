"""
face_engine.py — Smart Home Face Recognition Engine
Uses: face_recognition (dlib) — NO TensorFlow, NO DeepFace needed!
Works perfectly on Windows. Fast and accurate.

Install:
    pip install face_recognition
    pip install cmake  (if not installed)
    pip install dlib   (if face_recognition doesn't auto-install it)

Windows shortcut (no cmake needed):
    pip install face_recognition_models
    pip install https://github.com/jloh02/dlib/releases/download/v19.22/dlib-19.22.99-cp310-cp310-win_amd64.whl
    (choose the .whl that matches your Python version)
"""

import cv2
import os
import json
import shutil
import numpy as np
from datetime import datetime
import time as _time

# ── Paths ───────────────────────────────────────────────────────────
BASE_DIR        = os.path.join(os.path.dirname(__file__), "face_data")
DATASET_DIR     = os.path.join(BASE_DIR, "dataset")
EMBEDDINGS_PATH = os.path.join(BASE_DIR, "embeddings.json")
PROFILES_PATH   = os.path.join(BASE_DIR, "profiles.json")
VISITOR_LOG_DIR = os.path.join(BASE_DIR, "visitor_log")

os.makedirs(DATASET_DIR,     exist_ok=True)
os.makedirs(VISITOR_LOG_DIR, exist_ok=True)

# ── Config ──────────────────────────────────────────────────────────
# Lower = stricter match. 0.5 is balanced. 0.45 = more strict.
TOLERANCE = 0.50

# ── Default profile preferences ─────────────────────────────────────
DEFAULT_PREFS = {
    "light":     True,
    "fan_speed": 2,
    "dimmer":    70,
    "curtain":   False,
    "ac":        False,
    "inverter":  False,
    "music":     "",
    "greeting":  "Welcome home!"
}


# ══════════════════════════════════════════════════════════════════════
# PROFILE MANAGEMENT (unchanged)
# ══════════════════════════════════════════════════════════════════════

def load_profiles() -> dict:
    if not os.path.exists(PROFILES_PATH):
        return {}
    with open(PROFILES_PATH) as f:
        return json.load(f)

def save_profiles(profiles: dict):
    with open(PROFILES_PATH, "w") as f:
        json.dump(profiles, f, indent=2)

def get_profile(name: str) -> dict:
    profiles = load_profiles()
    merged   = DEFAULT_PREFS.copy()
    merged.update(profiles.get(name, {}))
    return merged

def save_profile(name: str, prefs: dict):
    profiles = load_profiles()
    profiles[name] = prefs
    save_profiles(profiles)

def list_registered_users() -> list:
    if not os.path.exists(DATASET_DIR):
        return []
    return [d for d in os.listdir(DATASET_DIR)
            if os.path.isdir(os.path.join(DATASET_DIR, d))]


# ══════════════════════════════════════════════════════════════════════
# EMBEDDINGS — face_recognition stores 128-dim face encodings
# ══════════════════════════════════════════════════════════════════════

def _load_embeddings() -> dict:
    if not os.path.exists(EMBEDDINGS_PATH):
        return {}
    try:
        with open(EMBEDDINGS_PATH) as f:
            return json.load(f)
    except Exception:
        return {}

def _save_embeddings(embeddings: dict):
    with open(EMBEDDINGS_PATH, "w") as f:
        json.dump(embeddings, f, indent=2)


# ══════════════════════════════════════════════════════════════════════
# REGISTRATION — headless, no camera window
# ══════════════════════════════════════════════════════════════════════

def capture_faces(name: str, num_samples: int = 30):
    """
    Capture face images from webcam silently (no popup window).
    Uses OpenCV Haar cascade to detect face, saves cropped JPGs.
    Returns: (success: bool, message: str)
    """
    user_dir = os.path.join(DATASET_DIR, name)
    os.makedirs(user_dir, exist_ok=True)

    # Clear old images
    for f in os.listdir(user_dir):
        try:
            os.remove(os.path.join(user_dir, f))
        except Exception:
            pass

    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(cascade_path)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return False, "Camera not found — check webcam connection."

    count      = 0
    frame_num  = 0
    max_frames = num_samples * 20

    print(f"[FaceEngine] Capturing {num_samples} images for: {name}")

    try:
        while count < num_samples and frame_num < max_frames:
            ret, frame = cap.read()
            if not ret:
                break

            frame     = cv2.flip(frame, 1)
            gray      = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            frame_num += 1

            # Only save every 3rd frame so images are diverse
            if frame_num % 3 != 0:
                continue

            faces = face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100)
            )

            for (x, y, w, h) in faces:
                # Save full-size face crop (face_recognition needs larger images)
                padding = int(w * 0.2)
                x1 = max(0, x - padding)
                y1 = max(0, y - padding)
                x2 = min(frame.shape[1], x + w + padding)
                y2 = min(frame.shape[0], y + h + padding)
                face_crop = frame[y1:y2, x1:x2]
                # Save at 256x256 — bigger = better accuracy for dlib
                face_img  = cv2.resize(face_crop, (256, 256))
                img_path  = os.path.join(user_dir, f"{count + 1}.jpg")
                cv2.imwrite(img_path, face_img)
                count += 1
                print(f"[FaceEngine] Captured {count}/{num_samples}")
                if count >= num_samples:
                    break

            _time.sleep(0.05)  # small pause between frames
    finally:
        cap.release()

    if count < 8:
        return False, f"Only {count} images captured (need 8+). Sit closer and improve lighting."

    if name not in load_profiles():
        save_profile(name, DEFAULT_PREFS.copy())

    print(f"[FaceEngine] Done! {count} images for '{name}'.")
    return True, f"Captured {count} images for {name} ✅ — training model now..."


# ══════════════════════════════════════════════════════════════════════
# TRAINING — uses face_recognition to build 128-dim encodings
# ══════════════════════════════════════════════════════════════════════

def train_model():
    """
    Build face encodings from saved images using face_recognition (dlib).
    No TensorFlow needed. Fast and reliable.
    Returns: (success: bool, message: str)
    """
    try:
        import face_recognition
    except ImportError:
        return False, "face_recognition not installed! Run: pip install face_recognition"

    users = list_registered_users()
    if not users:
        return False, "No registered users found. Register first."

    all_embeddings = {}
    total_ok  = 0
    total_fail = 0

    print(f"[FaceEngine] Training for: {users}")

    for name in users:
        user_dir = os.path.join(DATASET_DIR, name)
        encodings = []

        img_files = [f for f in os.listdir(user_dir)
                     if f.lower().endswith((".jpg", ".jpeg", ".png"))]

        if not img_files:
            print(f"[FaceEngine] No images for {name} — skipping")
            continue

        for img_file in img_files:
            img_path = os.path.join(user_dir, img_file)
            try:
                img = face_recognition.load_image_file(img_path)
                # Use hog model (fast) — change to "cnn" for better accuracy if you have GPU
                face_encs = face_recognition.face_encodings(img, model="hog")
                if face_encs:
                    encodings.append(face_encs[0].tolist())
                    total_ok += 1
                else:
                    total_fail += 1
                    print(f"[FaceEngine] No face in {img_file} — skip")
            except Exception as e:
                total_fail += 1
                print(f"[FaceEngine] Error on {img_file}: {e}")

        if encodings:
            all_embeddings[name] = {
                "encodings":  encodings,
                "count":      len(encodings),
                "trained_at": datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            print(f"[FaceEngine] {name}: {len(encodings)} encodings built ✅")
        else:
            print(f"[FaceEngine] WARNING: no valid faces for {name}")

    if not all_embeddings:
        return False, "No encodings built. Re-register with better lighting — face must be clearly visible."

    _save_embeddings(all_embeddings)
    msg = f"Model trained: {len(all_embeddings)} user(s), {total_ok} images"
    if total_fail:
        msg += f" ({total_fail} skipped — no face detected)"
    print(f"[FaceEngine] {msg}")
    return True, msg


# ══════════════════════════════════════════════════════════════════════
# PALM DETECTION HELPER (for music auto-play feature)
# ══════════════════════════════════════════════════════════════════════

def _is_palm_open(landmarks) -> bool:
    lm             = landmarks
    tips           = [8, 12, 16, 20]
    mcps           = [5,  9, 13, 17]
    extended_count = sum(1 for tip, mcp in zip(tips, mcps) if lm[tip].y < lm[mcp].y)
    spread         = abs(lm[8].x - lm[20].x)
    hand_size      = ((lm[0].x - lm[12].x)**2 + (lm[0].y - lm[12].y)**2) ** 0.5
    cond1 = extended_count >= 3
    cond2 = spread > 0.15
    cond3 = hand_size > 0.25
    return (cond1 and cond2) or (cond1 and cond3) or extended_count >= 4


# ══════════════════════════════════════════════════════════════════════
# RECOGNITION — headless, no camera window, with live progress updates
# ══════════════════════════════════════════════════════════════════════

def recognize_face(confidence_threshold: float = TOLERANCE, progress_callback=None):
    """
    Scan webcam and recognize face using face_recognition (dlib).
    No TensorFlow, no DeepFace. Works on Windows.
    progress_callback(msg): called live so UI shows real progress.
    Returns: dict — success, name, confidence, profile, play_music, message
    """
    try:
        import face_recognition
    except ImportError:
        return {
            "success": False, "name": "Unknown", "confidence": 0,
            "play_music": False,
            "message": "face_recognition not installed! Run: pip install face_recognition"
        }

    embeddings = _load_embeddings()
    if not embeddings:
        return {
            "success": False, "name": "Unknown", "confidence": 0,
            "play_music": False,
            "message": "No trained model. Please register and train first."
        }

    # Build known encodings list
    known_names     = []
    known_encodings = []
    for person_name, data in embeddings.items():
        for enc in data.get("encodings", []):
            known_names.append(person_name)
            known_encodings.append(np.array(enc, dtype=np.float64))

    if not known_encodings:
        return {
            "success": False, "name": "Unknown", "confidence": 0,
            "play_music": False,
            "message": "No encodings found. Please train the model first."
        }

    # MediaPipe palm detection (optional)
    try:
        import mediapipe as mp
        mp_hands  = mp.solutions.hands
        hands_det = mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.5
        )
        USE_MP = True
    except ImportError:
        USE_MP    = False
        hands_det = None

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return {
            "success": False, "name": "Unknown", "confidence": 0,
            "play_music": False,
            "message": "Camera not found — check webcam connection."
        }

    # Camera warmup — discard first 10 blurry frames
    for _ in range(10):
        cap.read()
        _time.sleep(0.03)

    if progress_callback:
        progress_callback("📷 Camera ready — please look at the camera...")

    result            = {"success": False, "name": "Unknown", "confidence": 0, "play_music": False}
    attempts          = 0
    max_attempts      = 80   # ~8–10 seconds
    palm_frames       = 0
    recognition_votes = {}
    last_frame        = None
    faces_seen        = 0

    print("[FaceEngine] Recognition started (face_recognition/dlib)...")

    try:
        while attempts < max_attempts:
            ret, frame = cap.read()
            if not ret:
                break

            frame      = cv2.flip(frame, 1)
            last_frame = frame.copy()
            attempts  += 1

            # Progress update every 15 frames
            if progress_callback and attempts % 15 == 0:
                pct = int(attempts / max_attempts * 100)
                if faces_seen > 0:
                    progress_callback(f"👤 Face detected! Matching... {pct}%")
                else:
                    progress_callback(f"🔍 Scanning... {pct}% — move closer if needed")

            # face_recognition works on RGB
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Resize to 1/2 for speed — still accurate enough
            small_rgb = cv2.resize(rgb, (0, 0), fx=0.5, fy=0.5)

            # Detect face locations
            face_locations = face_recognition.face_locations(small_rgb, model="hog")

            if face_locations:
                faces_seen += 1
                # Scale locations back up
                face_locations_full = [
                    (top*2, right*2, bottom*2, left*2)
                    for (top, right, bottom, left) in face_locations
                ]
                # Get encodings for detected faces
                live_encodings = face_recognition.face_encodings(rgb, face_locations_full)

                for live_enc in live_encodings:
                    # Compare against all known encodings
                    distances = face_recognition.face_distance(known_encodings, live_enc)
                    best_idx  = int(np.argmin(distances))
                    best_dist = float(distances[best_idx])
                    best_name = known_names[best_idx]

                    # Lower distance = better match. Threshold = 0.50
                    if best_dist < confidence_threshold:
                        # Convert distance to confidence % (0.0=100%, 0.5=0%)
                        confidence_pct = round((1.0 - best_dist / confidence_threshold) * 100, 1)
                        recognition_votes[best_name] = recognition_votes.get(best_name, 0) + 1
                        print(f"[FaceEngine] Vote: {best_name} ({confidence_pct:.1f}%) dist={best_dist:.3f}")

                        if progress_callback:
                            progress_callback(f"✨ Possible match: {best_name} ({confidence_pct:.0f}%) — confirming...")

                        # Need 3 votes to confirm
                        if recognition_votes.get(best_name, 0) >= 3 and not result["success"]:
                            result.update({
                                "success":    True,
                                "name":       best_name,
                                "confidence": confidence_pct,
                                "profile":    get_profile(best_name),
                                "message":    f"Welcome, {best_name}! ({confidence_pct:.0f}% match)"
                            })
                    else:
                        print(f"[FaceEngine] Unknown face, dist={best_dist:.3f}")

            # Palm detection for music
            if USE_MP:
                hr = hands_det.process(rgb)
                if hr.multi_hand_landmarks:
                    for hl in hr.multi_hand_landmarks:
                        if _is_palm_open(hl.landmark):
                            palm_frames += 1

            if result["success"] and attempts >= 10:
                break

            _time.sleep(0.08)  # ~12fps

    finally:
        cap.release()
        if USE_MP and hands_det:
            hands_det.close()

    # Final result
    if result["success"]:
        result["play_music"] = palm_frames >= 3
        suffix = " 🖐 Music will play!" if result["play_music"] else ""
        result["message"] += suffix
        print(f"[FaceEngine] Recognized: {result['name']} ({result['confidence']}%)")
    else:
        _save_visitor_snapshot(last_frame)
        if faces_seen == 0:
            result["message"] = "No face detected — sit closer and ensure good lighting."
        else:
            result["message"] = "Face detected but not recognized — try re-registering."
        print("[FaceEngine] Recognition failed")

    return result


# ══════════════════════════════════════════════════════════════════════
# VISITOR LOG
# ══════════════════════════════════════════════════════════════════════

def _save_visitor_snapshot(frame):
    if frame is None:
        return
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path      = os.path.join(VISITOR_LOG_DIR, f"unknown_{timestamp}.jpg")
        cv2.imwrite(path, frame)
        print(f"[FaceEngine] Visitor snapshot: {path}")
        snapshots = sorted(os.listdir(VISITOR_LOG_DIR))
        while len(snapshots) > 20:
            os.remove(os.path.join(VISITOR_LOG_DIR, snapshots.pop(0)))
    except Exception as e:
        print(f"[FaceEngine] Snapshot error: {e}")

def get_visitor_log() -> list:
    if not os.path.exists(VISITOR_LOG_DIR):
        return []
    files  = sorted(os.listdir(VISITOR_LOG_DIR), reverse=True)
    result = []
    for f in files:
        if f.endswith(".jpg"):
            parts = f.replace("unknown_", "").replace(".jpg", "")
            try:
                dt    = datetime.strptime(parts, "%Y%m%d_%H%M%S")
                label = dt.strftime("%d %b %Y, %I:%M:%S %p")
            except Exception:
                label = f
            result.append({"filename": f, "time": label})
    return result


# ══════════════════════════════════════════════════════════════════════
# DELETE USER
# ══════════════════════════════════════════════════════════════════════

def delete_user(name: str) -> bool:
    user_dir = os.path.join(DATASET_DIR, name)
    if os.path.exists(user_dir):
        shutil.rmtree(user_dir)
    profiles = load_profiles()
    profiles.pop(name, None)
    save_profiles(profiles)
    embeddings = _load_embeddings()
    if name in embeddings:
        del embeddings[name]
        _save_embeddings(embeddings)
        print(f"[FaceEngine] Deleted: {name}")
    return True


# ══════════════════════════════════════════════════════════════════════
# UTILITY
# ══════════════════════════════════════════════════════════════════════

def get_engine_info() -> dict:
    embeddings = _load_embeddings()
    users      = list_registered_users()
    return {
        "engine":           "face_recognition (dlib)",
        "model":            "HOG + 128-dim face encodings",
        "threshold":        TOLERANCE,
        "registered_users": users,
        "trained_users":    list(embeddings.keys()),
        "total_encodings":  sum(d.get("count", 0) for d in embeddings.values()),
        "embeddings_file":  os.path.exists(EMBEDDINGS_PATH),
        "visitor_snapshots":len(os.listdir(VISITOR_LOG_DIR)) if os.path.exists(VISITOR_LOG_DIR) else 0,
    }