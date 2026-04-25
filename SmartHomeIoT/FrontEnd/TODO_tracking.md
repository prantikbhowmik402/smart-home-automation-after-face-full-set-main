# Fix TODO for SmartHomeIoT Project — Implementation Tracker

## P0 — Critical (Crashes / Data Corruption)
- [ ] 1. Remove `cv2.imshow()` / `cv2.waitKey()` from `gesture_loop()` in `app.py`
- [ ] 2. Add thread locks around `rooms`, `schedules`, `activity_log`, `face_task_status` mutations in `app.py`
- [ ] 3. Wrap camera access in `try/finally` to ensure `cap.release()` in `face_engine.py`
- [ ] 4. Add file locks to JSON writes in `energy_engine.py` and `memory_engine.py`

## P1 — High (Broken Features)
- [ ] 5. Add `balcony: false` to `curtainStates` in `script.js`
- [ ] 6. Fix `minto()` to handle day wrap-around in `ai_brain.py`
- [ ] 7. Remove dead `toggleVoice()` / `startVoice()` / `stopVoice()` code from `script.js`

## P2 — Medium / Minor
- [ ] 8. Delete `tempCodeRunnerFile.py` and outdated `create_embeddings.py`
- [ ] 9. Consolidate duplicate `/memory/clear_chat` and `/ai/clear_chat` in `app.py`
- [ ] 10. Add input validation to `/ai/set_location`, `/ai/start_auto` in `app.py`

