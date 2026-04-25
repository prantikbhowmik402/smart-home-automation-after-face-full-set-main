import os
import importlib
import traceback

print("===== SMART HOME FULL DEBUG START =====\n")

# 1. Check important files exist
files = [
    "app.py",
    "ai_brain.py",
    "voice_engine.py",
    "gesture_control.py",
    "face_engine.py"
]

print("📁 Checking files...")
for f in files:
    if os.path.exists(f):
        print(f"✔ {f} found")
    else:
        print(f"❌ {f} MISSING")

print("\n")

# 2. Import check (syntax + dependency errors)
modules = [
    "app",
    "ai_brain",
    "voice_engine",
    "gesture_control",
    "face_engine"
]

print("📦 Checking imports...")
for m in modules:
    try:
        importlib.import_module(m)
        print(f"✔ {m} imported successfully")
    except Exception as e:
        print(f"❌ {m} ERROR:")
        traceback.print_exc()

print("\n")

# 3. Camera test
print("📷 Checking camera...")
try:
    import cv2
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        print("✔ Camera working")
    else:
        print("❌ Camera NOT opening")
    cap.release()
except Exception as e:
    print("❌ Camera error:", e)

print("\n")

# 4. Flask run test
print("🌐 Checking Flask app...")
try:
    from app import app
    print("✔ Flask app loaded successfully")
except Exception as e:
    print("❌ Flask error:")
    traceback.print_exc()

print("\n")

# 5. Voice engine test
print("🎤 Checking voice engine...")
try:
    import voice_engine
    print("✔ Voice engine loaded")
except Exception as e:
    print("❌ Voice engine error:")
    traceback.print_exc()

print("\n===== DEBUG COMPLETE =====")