let curtainStates = { living: false, bedroom: false, kitchen: false, balcony: false };

// ----------------------------------------
// Activity Log
// ----------------------------------------
function loadLog() {
  fetch('/get_log')
    .then(res => res.json())
    .then(entries => {
      const box = document.getElementById('activity-log');
      if (!box) return;
      if (entries.length === 0) {
        box.innerHTML = '<p style="color:var(--label-color); font-size:13px; text-align:center; padding:20px 0;">No activity yet. Start using the dashboard!</p>';
        return;
      }
      box.innerHTML = entries.map(e => `
        <div style="display:flex; align-items:center; gap:10px; padding:7px 10px; border-radius:8px; background:var(--input-bg); border:1px solid var(--card-border); font-size:13px;">
          <span style="font-size:16px;">${e.icon}</span>
          <span style="color:var(--body-color); flex:1;">${e.message}</span>
          <span style="color:var(--label-color); white-space:nowrap;">${e.time}</span>
        </div>`).join('');
    });
}

function clearLog() {
  fetch('/clear_log', { method: 'POST' }).then(() => loadLog());
}

// ----------------------------------------
// Toggle Light
// ----------------------------------------
function toggleLight(room = 'living') {
  fetch("/toggle_light", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ room })
  })
    .then(res => res.json())
    .then(data => {
      const el = document.getElementById(`${room}-light-status`);
      if (el) el.textContent = `Light is ${data.status.toUpperCase()}`;
      loadLog();
    });
}

// ----------------------------------------
// Fan Speed
// ----------------------------------------
function setFanSpeed(speed, room = 'living') {
  fetch("/set_fan_speed", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ speed: parseInt(speed), room }),
  })
    .then(res => res.json())
    .then(() => {
      const el = document.getElementById(`${room}-fan-status`);
      if (el) el.textContent = `Fan speed: ${speed}`;
      loadLog();
    });
}

// ----------------------------------------
// Temperature
// ----------------------------------------
function checkTemperature(room = 'living') {
  const temp = document.getElementById(`${room}-tempInput`).value;
  fetch("/check_temperature", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ temperature: parseFloat(temp), room }),
  })
    .then(res => res.json())
    .then(data => {
      const el = document.getElementById(`${room}-temp-message`);
      if (el) el.textContent = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Gas Leak
// ----------------------------------------
function detectGas() {
  const leak = Math.random() < 0.5;
  fetch("/detect_gas", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ leak }),
  })
    .then(res => res.json())
    .then(() => {
      document.getElementById("gas-status").innerText = leak ? "⚠️ Gas Leak Detected!" : "All clear";
      loadLog();
    });
}

// ----------------------------------------
// Door Lock
// ----------------------------------------
function unlockDoor() {
  const password = document.getElementById("doorPassword").value;
  fetch("/unlock_door", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password }),
  })
    .then(res => res.json())
    .then(data => {
      document.getElementById("lock-status").textContent =
        data.status === "success" ? "✅ Door Unlocked" : "❌ Incorrect Password";
      loadLog();
    });
}

// ----------------------------------------
// Plant Watering
// ----------------------------------------
function checkSoil(room = 'kitchen') {
  const dry = Math.random() < 0.5;
  const statusId = room === 'balcony' ? 'balcony-plant-status' : 'plant-status';
  fetch("/check_soil", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ dry }),
  })
    .then(res => res.json())
    .then(data => {
      const el = document.getElementById(statusId);
      if (el) el.innerText = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Curtains
// ----------------------------------------
function toggleCurtain(room = 'living') {
  curtainStates[room] = !curtainStates[room];
  fetch("/toggle_curtain", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ open: curtainStates[room], room }),
  })
    .then(res => res.json())
    .then(data => {
      const el = document.getElementById(`${room}-curtain-status`);
      if (el) el.textContent = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Smart Bell
// ----------------------------------------
function ringBell() {
  fetch("/ring_bell", { method: "POST" })
    .then(res => res.json())
    .then(data => {
      document.getElementById("bell-status").innerText = data.message;
      loadLog();
      setTimeout(() => {
        document.getElementById("bell-status").innerText = "No visitor";
      }, 3000);
    });
}

// ----------------------------------------
// Auto Door
// ----------------------------------------
function approachDoor() {
  fetch("/approach_door", { method: "POST" })
    .then(res => res.json())
    .then(data => {
      document.getElementById("auto-door-status").innerText = data.message;
      loadLog();
      setTimeout(() => {
        document.getElementById("auto-door-status").innerText = "No one nearby";
      }, 4000);
    });
}

// ----------------------------------------
// Intruder
// ----------------------------------------
function detectIntruder() {
  const intruder = Math.random() < 0.3;
  fetch("/detect_intruder", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ intruder }),
  })
    .then(res => res.json())
    .then(data => {
      document.getElementById("intruder-status").innerText = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Dimmer
// ----------------------------------------
function updateDimmer(value, room = 'living') {
  const el = document.getElementById(`${room}-dimmer-status`);
  if (el) el.textContent = `Brightness: ${value}%`;
  fetch("/set_dimmer", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ brightness: parseInt(value), room }),
  }).then(res => res.json()).then(() => loadLog());
}

// ----------------------------------------
// Motion Light
// ----------------------------------------
function detectMotion(room = 'living') {
  fetch("/motion_light", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ motion: true, room }),
  })
    .then(res => res.json())
    .then(data => {
      const el = document.getElementById(`${room}-motion-status`);
      if (el) el.textContent = `Motion detected! Light ${data.status}`;
      loadLog();
      setTimeout(() => { if (el) el.textContent = "Light is OFF"; }, 3000);
    });
}

// ----------------------------------------
// AC Toggle
// ----------------------------------------
function toggleAC(room = 'bedroom') {
  const btn = document.getElementById(`${room}-ac-btn`);
  const status = document.getElementById(`${room}-ac-status`);
  const isOn = status && status.textContent.includes('ON');
  const newState = !isOn;
  fetch("/toggle_ac", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: newState, room }),
  })
    .then(res => res.json())
    .then(() => {
      if (btn) btn.textContent = newState ? '❄️ Turn AC OFF' : '❄️ Turn AC ON';
      if (status) status.textContent = `AC is ${newState ? 'ON' : 'OFF'}`;
      loadLog();
    });
}

// ----------------------------------------
// Inverter Toggle (single button)
// ----------------------------------------
function toggleInverter(room = 'bedroom') {
  const currentStatus = document.getElementById(`${room}-inverter-status`).textContent.includes('ON');
  const newStatus = !currentStatus;
  fetch("/inverter", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: newStatus, room }),
  })
    .then(res => res.json())
    .then(data => {
      const el = document.getElementById(`${room}-inverter-status`);
      if (el) el.textContent = data.message;
      const btn = document.getElementById(`${room}-inverter-btn`);
      if (btn) btn.textContent = newStatus ? '⚡ Turn Inverter OFF' : '⚡ Turn Inverter ON';
      loadLog();
    });
}

// ----------------------------------------
// Schedule (with device dropdown)
// ----------------------------------------
function setSchedule(room = 'living') {
  const deviceEl = document.getElementById(`${room}-scheduleDevice`);
  const device = deviceEl ? deviceEl.value : 'light';
  const deviceLabel = deviceEl ? deviceEl.options[deviceEl.selectedIndex].text : '💡 Light';
  const onTime  = document.getElementById(`${room}-onTime`).value;
  const offTime = document.getElementById(`${room}-offTime`).value;
  if (!onTime || !offTime) {
    const el = document.getElementById(`${room}-schedule-status`);
    if (el) el.textContent = "Please select both ON and OFF times!";
    return;
  }
  fetch("/set_schedule", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ on: onTime, off: offTime, room, device }),
  })
    .then(res => res.json())
    .then(data => {
      const el = document.getElementById(`${room}-schedule-status`);
      if (el) el.textContent = `✅ ${data.message}`;
      loadLog();
      loadScheduleList(room);
    });
}

function loadScheduleList(room) {
  fetch("/get_schedules")
    .then(res => res.json())
    .then(all => {
      const mine = all.filter(s => s.room === room);
      const listEl = document.getElementById(`${room}-schedule-list`);
      if (!listEl) return;
      if (mine.length === 0) { listEl.innerHTML = ''; return; }
      listEl.innerHTML = '<div style="margin-top:6px; font-weight:600; color:var(--card-title-color);">Active schedules:</div>' +
        mine.map(s => `
          <div style="display:flex; justify-content:space-between; align-items:center; padding:5px 0; border-bottom:1px solid var(--card-border);">
            <span>${s.device} → ON ${s.on_time} / OFF ${s.off_time}</span>
            <button onclick="deleteSchedule('${s.room}','${s.device}')" style="font-size:11px; padding:2px 8px; margin:0;">❌</button>
          </div>`).join('');
    });
}

function deleteSchedule(room, device) {
  fetch("/delete_schedule", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ room, device }),
  }).then(() => loadScheduleList(room));
}

// ----------------------------------------
// Day/Night Light
// ----------------------------------------
function checkDaylight(isDark, room = 'living') {
  fetch("/daylight", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ dark: isDark, room }),
  })
    .then(res => res.json())
    .then(data => {
      const el = document.getElementById(`${room}-daylight-status`);
      if (el) el.textContent = `Light ${data.status}`;
      loadLog();
    });
}

// ----------------------------------------
// Room Occupancy
// ----------------------------------------
function roomOccupied(status, room = 'living') {
  fetch("/room_occupancy", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ occupied: status, room }),
  })
    .then(res => res.json())
    .then(data => {
      const el = document.getElementById(`${room}-room-status`);
      if (el) el.textContent = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Inverter
// ----------------------------------------
function setInverter(status, room = 'living') {
  fetch("/inverter", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status, room }),
  })
    .then(res => res.json())
    .then(data => {
      const el = document.getElementById(`${room}-inverter-status`);
      if (el) el.textContent = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Inverter Smart Power Control
// ----------------------------------------
function checkInverterStatus(room = 'living') {
  const battery = parseInt(document.getElementById(`${room}-batteryLevel`).value);
  fetch("/check_inverter_status", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ battery, room }),
  })
    .then(res => res.json())
    .then(data => {
      const el = document.getElementById(`${room}-inverterStatus`);
      if (el) el.textContent = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Gas Leak
// ----------------------------------------
function detectGas() {
  const leak = Math.random() < 0.5;
  fetch("/detect_gas", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ leak }),
  })
    .then(res => res.json())
    .then(() => {
      document.getElementById("gas-status").innerText = leak ? "⚠️ Gas Leak Detected!" : "All clear";
      loadLog();
    });
}

// ----------------------------------------
// Smoke
// ----------------------------------------
function detectSmoke() {
  const detected = Math.random() < 0.5;
  fetch("/detect_smoke", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ smoke: detected }),
  })
    .then(res => res.json())
    .then(data => {
      document.getElementById("smoke-status").innerText = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Voice Feedback
// ----------------------------------------
function speakFeedback(text) {
  fetch("/voice_feedback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  }).then(res => res.json()).then(() => loadLog());
  const msg = new SpeechSynthesisUtterance(text);
  window.speechSynthesis.speak(msg);
}

// ----------------------------------------
// Water Level
// ----------------------------------------
function checkWaterLevel(value) {
  fetch("/water_level", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ level: parseInt(value) }),
  })
    .then(res => res.json())
    .then(data => {
      document.getElementById("water-status").innerText = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Energy Usage
// ----------------------------------------
function showEnergyUsage() {
  fetch("/energy_usage")
    .then(res => res.json())
    .then(data => {
      document.getElementById("energy-status").innerText = `Usage: ${data.usage} Watts`;
      loadLog();
    });
}

// ----------------------------------------
// Face Recognition System
// ----------------------------------------

function faceShowTask(msg, visible = true, spinning = false) {
  const bar      = document.getElementById('face-task-bar');
  const msgEl    = document.getElementById('face-task-msg');
  const spinner  = document.getElementById('face-task-spinner');
  if (bar)     bar.style.display   = visible ? 'flex' : 'none';
  if (msgEl)   msgEl.textContent   = msg;
  if (spinner) spinner.style.display = spinning ? 'inline-block' : 'none';
}

function faceRecognize() {
  const btn = document.getElementById('face-scan-btn');
  if (btn) { btn.disabled = true; btn.textContent = '⏳ Scanning...'; }
  faceShowTask('📷 Camera opening — look at the camera!', true, true);
  const resultEl = document.getElementById('face-result');
  if (resultEl) resultEl.textContent = '';

  fetch('/face/recognize', { method: 'POST' })
    .then(res => res.json())
    .then(data => {
      if (!data.success) {
        faceShowTask('❌ ' + data.message, true, false);
        if (btn) { btn.disabled = false; btn.textContent = '📷 Scan & Identify Face'; }
      }
      // Success: face_task + face_recognized socket events will update UI
    })
    .catch(() => {
      faceShowTask('❌ Server error — is Flask running?', true, false);
      if (btn) { btn.disabled = false; btn.textContent = '📷 Scan & Identify Face'; }
    });
}

// Re-enable scan button when face_recognized fires
function _faceResetScanBtn() {
  const btn = document.getElementById('face-scan-btn');
  if (btn) { btn.disabled = false; btn.textContent = '📷 Scan & Identify Face'; }
}

function faceRegister() {
  const name = document.getElementById('face-reg-name').value.trim();
  if (!name) { alert('Please enter a name first!'); return; }
  const btn = document.getElementById('face-reg-btn');
  if (btn) { btn.disabled = true; btn.textContent = '⏳ Registering...'; }
  faceShowTask(`📸 Camera opening for "${name}" — look at the camera, move slowly side to side...`, true, true);

  fetch('/face/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name })
  })
    .then(res => res.json())
    .then(data => {
      if (!data.success) {
        faceShowTask('❌ ' + data.message, true, false);
        if (btn) { btn.disabled = false; btn.textContent = '📸 Register Face'; }
      } else {
        // Registration started — progress comes via face_task socket events
        faceShowTask(`⏳ Capturing images for "${name}"... stay in frame!`, true, true);
      }
    })
    .catch(() => {
      faceShowTask('❌ Server error — is Flask running?', true, false);
      if (btn) { btn.disabled = false; btn.textContent = '📸 Register Face'; }
    });
}

function faceTrain() {
  faceShowTask('🧠 Training model with all registered faces...', true, true);
  fetch('/face/train', { method: 'POST' })
    .then(r => r.json())
    .then(data => {
      faceShowTask(data.success ? `✅ ${data.message}` : `❌ ${data.message}`, true, false);
      if (data.success) {
        setTimeout(() => faceLoadUsers(), 400);
        if (typeof showToast === 'function') showToast('✅ Model trained! Face scanning is ready.');
      }
    })
    .catch(() => faceShowTask('❌ Train failed — server error', true, false));
}

function faceLoadUsers() {
  fetch('/face/users')
    .then(res => res.json())
    .then(data => {
      const container = document.getElementById('face-users-list');
      if (!container) return;
      if (!data.users || data.users.length === 0) {
        container.innerHTML = '<p style="font-size:13px; color:var(--label-color);">No users registered yet. Register someone above!</p>';
        return;
      }
      container.innerHTML = data.users.map(name => {
        const p = data.profiles[name] || {};
        return `
        <div class="face-user-card" id="face-card-${name}" style="background:var(--input-bg); border:1px solid var(--card-border); border-radius:12px; margin-bottom:10px; overflow:hidden;">
          <!-- Collapsed Header — always visible -->
          <div onclick="toggleFaceCard('${name}')"
            style="display:flex; justify-content:space-between; align-items:center; padding:12px 16px; cursor:pointer; user-select:none;">
            <div style="display:flex; align-items:center; gap:12px;">
              <div style="width:38px; height:38px; border-radius:50%; background:linear-gradient(135deg,#1565c0,#0288d1);
                          display:flex; align-items:center; justify-content:center; font-size:18px; flex-shrink:0;">👤</div>
              <div>
                <div style="font-size:15px; font-weight:600; color:var(--card-title-color);">${name}</div>
                <div style="font-size:11px; color:var(--label-color); margin-top:1px;">
                  💡${p.light?'ON':'OFF'} &nbsp;🌀${p.fan_speed||0} &nbsp;🔆${p.dimmer||70}% &nbsp;❄️${p.ac?'ON':'OFF'}
                  ${p.music ? '&nbsp;🎵 '+p.music.substring(0,15)+(p.music.length>15?'...':'') : ''}
                </div>
              </div>
            </div>
            <div style="display:flex; align-items:center; gap:8px;">
              <button onclick="event.stopPropagation(); faceDeleteUser('${name}')"
                style="font-size:11px; padding:4px 10px; margin:0; background:linear-gradient(135deg,#c62828,#b71c1c);">🗑</button>
              <span id="face-card-arrow-${name}" style="font-size:14px; color:var(--label-color); transition:transform 0.2s;">▼</span>
            </div>
          </div>

          <!-- Expanded Details — hidden by default -->
          <div id="face-card-details-${name}" style="display:none; padding:0 16px 16px; border-top:1px solid var(--card-border);">
            <div style="padding-top:12px; display:grid; grid-template-columns:1fr 1fr; gap:10px; font-size:13px;">
              <label style="margin:0; color:var(--label-color);">💡 Light
                <select onchange="faceUpdateProfile('${name}','light',this.value==='true')" style="margin:4px 0 0; padding:6px;">
                  <option value="true"  ${p.light  ? 'selected':''}>ON</option>
                  <option value="false" ${!p.light ? 'selected':''}>OFF</option>
                </select>
              </label>
              <label style="margin:0; color:var(--label-color);">🌀 Fan Speed
                <select onchange="faceUpdateProfile('${name}','fan_speed',parseInt(this.value))" style="margin:4px 0 0; padding:6px;">
                  ${[0,1,2,3,4,5].map(v=>`<option value="${v}" ${p.fan_speed===v?'selected':''}>${v}</option>`).join('')}
                </select>
              </label>
              <label style="margin:0; color:var(--label-color);">🔆 Dimmer %
                <input type="number" min="0" max="100" value="${p.dimmer||70}"
                  onchange="faceUpdateProfile('${name}','dimmer',parseInt(this.value))"
                  style="margin:4px 0 0; padding:6px;">
              </label>
              <label style="margin:0; color:var(--label-color);">🪟 Curtain
                <select onchange="faceUpdateProfile('${name}','curtain',this.value==='true')" style="margin:4px 0 0; padding:6px;">
                  <option value="false" ${!p.curtain ? 'selected':''}>Closed</option>
                  <option value="true"  ${p.curtain  ? 'selected':''}>Open</option>
                </select>
              </label>
              <label style="margin:0; color:var(--label-color);">❄️ AC
                <select onchange="faceUpdateProfile('${name}','ac',this.value==='true')" style="margin:4px 0 0; padding:6px;">
                  <option value="false" ${!p.ac ? 'selected':''}>OFF</option>
                  <option value="true"  ${p.ac  ? 'selected':''}>ON</option>
                </select>
              </label>
              <label style="margin:0; color:var(--label-color);">💬 Greeting
                <input type="text" value="${p.greeting||'Welcome home!'}"
                  onchange="faceUpdateProfile('${name}','greeting',this.value)"
                  style="margin:4px 0 0; padding:6px;">
              </label>
            </div>
            <label style="margin:10px 0 0; color:var(--label-color); display:block;">
              🎵 Auto-play Music
              <small style="color:var(--label-color); font-size:11px;">(plays when you enter)</small>
              <input type="text" value="${p.music||''}"
                placeholder="e.g. Arijit Singh hits / lo-fi beats"
                onchange="faceUpdateProfile('${name}','music',this.value)"
                style="margin:4px 0 0; padding:8px; width:100%; border-radius:8px;">
            </label>
          </div>
        </div>`;
      }).join('');
    });
}

function toggleFaceCard(name) {
  const details = document.getElementById(`face-card-details-${name}`);
  const arrow   = document.getElementById(`face-card-arrow-${name}`);
  if (!details) return;
  const isOpen = details.style.display !== 'none';
  details.style.display = isOpen ? 'none' : 'block';
  if (arrow) arrow.style.transform = isOpen ? '' : 'rotate(180deg)';
}

const _profileCache = {};
function faceUpdateProfile(name, key, value) {
  if (!_profileCache[name]) _profileCache[name] = {};
  _profileCache[name][key] = value;
  clearTimeout(_profileCache[name]._timer);
  _profileCache[name]._timer = setTimeout(() => {
    fetch('/face/users')
      .then(r => r.json())
      .then(data => {
        const current = data.profiles[name] || {};
        const updated = { ...current, ..._profileCache[name] };
        delete updated._timer;
        fetch('/face/profile', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name, prefs: updated })
        }).then(() => loadLog());
      });
  }, 800);
}

function faceDeleteUser(name) {
  if (!confirm(`Delete ${name}'s face data and profile?`)) return;
  fetch('/face/delete', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name })
  })
    .then(() => { faceLoadUsers(); loadLog(); });
}

// ----------------------------------------
// Music Player — HTML5 Audio
// ----------------------------------------

function _playAudio(audioUrl, title) {
  const audio    = document.getElementById('music-audio');
  const titleEl  = document.getElementById('music-title');
  const statusEl = document.getElementById('music-status-text');
  if (!audio) return;

  audio.src   = audioUrl;
  audio.style.display = 'block';
  audio.load();
  audio.play()
    .then(() => {
      if (titleEl)  titleEl.textContent  = '▶ ' + title;
      if (statusEl) statusEl.textContent = 'playing';
    })
    .catch(err => {
      if (titleEl)  titleEl.textContent  = '⚠️ ' + title + ' (click play on player)';
      if (statusEl) statusEl.textContent = 'click play above';
      console.log('Autoplay blocked:', err);
    });

  audio.onended = () => {
    if (statusEl) statusEl.textContent = 'ended';
  };
}

function musicSearchAndPlay(query) {
  const titleEl  = document.getElementById('music-title');
  const statusEl = document.getElementById('music-status-text');
  if (titleEl)  titleEl.textContent  = `🔍 Searching: ${query}...`;
  if (statusEl) statusEl.textContent = 'Loading... (10-15 sec)';

  fetch('/music/search', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query })
  })
    .then(r => r.json())
    .then(data => {
      if (!data.success) {
        if (titleEl)  titleEl.textContent  = '❌ Not found: ' + query;
        if (statusEl) statusEl.textContent = data.message || 'Error';
        return;
      }
      _playAudio(data.audio_url, data.title);
      loadLog();
    })
    .catch(() => {
      if (titleEl)  titleEl.textContent  = '❌ Network error';
      if (statusEl) statusEl.textContent = 'Error';
    });
}

function musicPlay() {
  const query = document.getElementById('music-search-input').value.trim();
  if (!query) { alert('Please enter a song name!'); return; }
  musicSearchAndPlay(query);
}

function musicStop() {
  const audio    = document.getElementById('music-audio');
  const titleEl  = document.getElementById('music-title');
  const statusEl = document.getElementById('music-status-text');
  if (audio) { audio.pause(); audio.src = ''; audio.style.display = 'none'; }
  if (titleEl)  titleEl.textContent  = 'No song playing';
  if (statusEl) statusEl.textContent = 'Stopped';
  loadLog();
}

function musicVolume(val) {
  const audio = document.getElementById('music-audio');
  if (audio) audio.volume = parseInt(val) / 100;
}

// ----------------------------------------
// Fire Alert
// ----------------------------------------
function fireAlert() {
  fetch("/fire_alert", { method: "POST" })
    .then(res => res.json())
    .then(data => {
      document.getElementById("fire-status").innerText = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Rain Detection
// ----------------------------------------
function detectRain() {
  fetch("/detect_rain", { method: "POST" })
    .then(res => res.json())
    .then(data => {
      document.getElementById("rain-status").innerText = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Pet Feeder
// ----------------------------------------
function feedPet() {
  fetch("/feed_pet", { method: "POST" })
    .then(res => res.json())
    .then(data => {
      document.getElementById("pet-status").innerText = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Pet Feeder Automation
// ----------------------------------------
function setPetFeederAutomation() {
  const feedTime = document.getElementById("feedTime").value;
  const graceDelay = parseInt(document.getElementById("graceDelay").value);
  if (!feedTime || isNaN(graceDelay)) {
    document.getElementById("pet-feeder-status").innerText = "❗ Please enter both feeding time and grace delay.";
    return;
  }
  fetch("/set_pet_feeder_automation", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ time: feedTime, delay: graceDelay }),
  })
    .then(res => res.json())
    .then(data => {
      document.getElementById("pet-feeder-status").innerText = data.message;
      loadLog();
    });
}

// ----------------------------------------
// Search / Filter Cards
// ----------------------------------------
function filterCards() {
  const input = document.getElementById("searchInput").value.toLowerCase();
  const cards = document.querySelectorAll(".card");
  cards.forEach(card => {
    card.style.display = card.innerText.toLowerCase().includes(input) ? "block" : "none";
  });
}

// ----------------------------------------
// Voice Commands — Vosk Offline (Server Side)
// ----------------------------------------
let _voiceListening = false;

// ════════════════════════════════════════════════════
// ROOM VOICE BUTTON — Kitty AI mic shortcut per room
// Records audio → Whisper → /ai/chat → performs action
// ════════════════════════════════════════════════════

let _roomVoiceActive = false;
let _roomMediaRecorder = null;
let _roomAudioChunks = [];

async function startRoomVoice(room) {
  if (_roomVoiceActive) return; // Already recording

  const btn       = document.getElementById(`room-voice-btn-${room}`);
  const resultBox = document.getElementById(`room-voice-result-${room}`);

  // Mic permission
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch (err) {
    if (resultBox) {
      resultBox.style.display = 'block';
      resultBox.textContent = '❌ Mic access denied! Allow microphone in browser settings.';
      setTimeout(() => { resultBox.style.display = 'none'; }, 4000);
    }
    return;
  }

  _roomVoiceActive = true;
  _roomAudioChunks = [];

  // Choose best MIME type
  const mimeType = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
    ? 'audio/webm;codecs=opus'
    : MediaRecorder.isTypeSupported('audio/webm') ? 'audio/webm'
    : MediaRecorder.isTypeSupported('audio/ogg;codecs=opus') ? 'audio/ogg;codecs=opus'
    : 'audio/mp4';

  try {
    _roomMediaRecorder = new MediaRecorder(stream, { mimeType });
  } catch(e) {
    _roomMediaRecorder = new MediaRecorder(stream);
  }

  _roomMediaRecorder.ondataavailable = (e) => {
    if (e.data && e.data.size > 0) _roomAudioChunks.push(e.data);
  };

  _roomMediaRecorder.onstop = async () => {
    stream.getTracks().forEach(t => t.stop());

    if (_roomAudioChunks.length === 0) { _resetRoomVoiceBtn(room); return; }

    // Update UI — processing
    if (btn) { btn.innerHTML = '⏳ <span>Processing...</span>'; btn.disabled = true; }
    if (resultBox) { resultBox.style.display = 'block'; resultBox.textContent = '⏳ Kitty is listening...'; }

    // Send audio to Whisper
    const actualMime = _roomMediaRecorder.mimeType || mimeType;
    const blob = new Blob(_roomAudioChunks, { type: actualMime });
    _roomAudioChunks = [];

    const ext = actualMime.includes('ogg') ? '.ogg' : actualMime.includes('mp4') ? '.mp4' : '.webm';
    const formData = new FormData();
    formData.append('audio', blob, `voice${ext}`);

    try {
      // Step 1: Whisper transcription
      const whisperRes = await fetch('/voice/whisper', { method: 'POST', body: formData });
      const whisperData = await whisperRes.json();

      if (!whisperData.success || !whisperData.text) {
        if (resultBox) resultBox.textContent = `❌ ${whisperData.error || 'Could not understand — try again'}`;
        setTimeout(() => { if (resultBox) resultBox.style.display = 'none'; }, 3500);
        _resetRoomVoiceBtn(room);
        return;
      }

      const spokenText = whisperData.text;
      if (resultBox) resultBox.textContent = `🎤 "${spokenText}" — Sending to Kitty...`;

      // Step 2: Send to Kitty AI with room context
      const chatRes = await fetch('/ai/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: `[${room} room] ${spokenText}`,
          lat: typeof _gpsLat !== 'undefined' ? _gpsLat : null,
          lon: typeof _gpsLon !== 'undefined' ? _gpsLon : null
        })
      });
      const chatData = await chatRes.json();

      const reply = chatData.reply || 'Done!';
      const actions = chatData.actions || [];

      // Show result notification
      if (resultBox) {
        const actionSummary = actions.length
          ? ` ✅ ${actions.map(a => `${a.room} ${a.device}`).join(', ')}`
          : '';
        resultBox.innerHTML = `🤖 <strong>${reply.substring(0, 80)}${reply.length > 80 ? '...' : ''}</strong>${actionSummary}`;
      }

      // Show toast notification
      if (typeof showToast === 'function') showToast(`🤖 ${reply.substring(0, 60)}`);

      if (actions.length && typeof loadLog === 'function') loadLog();

      // Auto-hide result after 5 seconds
      setTimeout(() => { if (resultBox) resultBox.style.display = 'none'; }, 5000);

    } catch (err) {
      if (resultBox) resultBox.textContent = '❌ Server error — is Flask running?';
      setTimeout(() => { if (resultBox) resultBox.style.display = 'none'; }, 4000);
    }

    _resetRoomVoiceBtn(room);
  };

  // Start recording
  _roomMediaRecorder.start();

  // UI — recording state
  if (btn) {
    btn.innerHTML = '⏹ <span>Stop</span>';
    btn.style.background = 'linear-gradient(135deg,#c62828,#b71c1c)';
    btn.style.boxShadow = '0 4px 18px rgba(239,83,80,0.5)';
    btn.disabled = false;
    btn.onclick = () => _stopRoomRecording();
  }
  if (resultBox) {
    resultBox.style.display = 'block';
    resultBox.textContent = '🔴 Recording... press ⏹ to stop (max 8 sec)';
  }

  // Auto-stop after 8 seconds
  setTimeout(() => { if (_roomVoiceActive) _stopRoomRecording(); }, 8000);
}

function _stopRoomRecording() {
  if (_roomMediaRecorder && _roomMediaRecorder.state !== 'inactive') {
    _roomMediaRecorder.stop();
  }
  _roomVoiceActive = false;
}

function _resetRoomVoiceBtn(room) {
  _roomVoiceActive = false;
  const btn = document.getElementById(`room-voice-btn-${room}`);
  if (btn) {
    btn.innerHTML = '🎤 <span>Speak</span>';
    btn.style.background = 'linear-gradient(135deg,#4a0080,#9c27b0)';
    btn.style.boxShadow = '0 4px 18px rgba(156,39,176,0.5)';
    btn.disabled = false;
    btn.onclick = () => startRoomVoice(room);
  }
}

// Process the spoken command
// Old browser voice functions removed — now using Vosk server-side


// ═══════════════════════════════════════════════════════════════════
// NEW FEATURES JAVASCRIPT
// Add this entire block at the bottom of script.js (or in index.html)
// Covers: TTS, Energy Dashboard, Push Notifications, Memory Stats
// ═══════════════════════════════════════════════════════════════════


// ════════════════════════════════════════════════════
// FEATURE 1 — KITTY TEXT-TO-SPEECH (en-IN accent)
// ════════════════════════════════════════════════════

const KittyTTS = {
  enabled:  false,  // Default OFF — user must click 🔊 button to enable
  voice:    null,
  rate:     0.95,
  pitch:    1.1,
  volume:   0.9,

  // Find best Indian English voice
  _findVoice() {
    const voices = window.speechSynthesis.getVoices();
    // Priority order: en-IN > en-GB > en-US
    return (
      voices.find(v => v.lang === "en-IN") ||
      voices.find(v => v.lang.startsWith("en-IN")) ||
      voices.find(v => v.lang === "en-GB") ||
      voices.find(v => v.lang.startsWith("en")) ||
      voices[0] || null
    );
  },

  // Speak a message
  speak(text) {
    if (!this.enabled || !text) return;
    if (!window.speechSynthesis) return;

    // Cancel any current speech
    window.speechSynthesis.cancel();

    // Clean text — remove emojis and markdown for cleaner TTS
    const cleanText = text
      .replace(/[\u{1F300}-\u{1FFFF}]/gu, "")  // emojis
      .replace(/[✅❌⚠️🔔💡🌀❄️🪟🔆]/g, "")
      .replace(/\*\*/g, "")
      .replace(/→/g, ", changed to,")
      .trim();

    if (!cleanText) return;

    const utterance      = new SpeechSynthesisUtterance(cleanText);
    utterance.lang       = "en-IN";
    utterance.rate       = this.rate;
    utterance.pitch      = this.pitch;
    utterance.volume     = this.volume;

    // Load voice (voices load async)
    if (!this.voice) this.voice = this._findVoice();
    if (this.voice) utterance.voice = this.voice;

    window.speechSynthesis.speak(utterance);
  },

  toggle() {
    this.enabled = !this.enabled;
    const btn = document.getElementById("tts-toggle-btn");
    if (btn) {
      btn.textContent = this.enabled ? "🔊 Kitty Voice: ON" : "🔇 Kitty Voice: OFF";
      btn.style.background = this.enabled
        ? "linear-gradient(135deg,#1565c0,#0288d1)"
        : "linear-gradient(135deg,#424242,#616161)";
    }
    if (!this.enabled) window.speechSynthesis.cancel();
    return this.enabled;
  },

  // Voices load asynchronously — preload on page ready
  preload() {
    if (window.speechSynthesis.onvoiceschanged !== undefined) {
      window.speechSynthesis.onvoiceschanged = () => {
        this.voice = this._findVoice();
        console.log("[TTS] Voice loaded:", this.voice?.name, this.voice?.lang);
      };
    }
    // Trigger voice loading
    window.speechSynthesis.getVoices();
  }
};

// Preload TTS voices on page load
KittyTTS.preload();

// ── TTS is hooked directly inside appendJarvisMsg in index.html ──
// (KittyTTS object is defined here in script.js and used there)
// No patching needed — script.js loads first, KittyTTS is available globally.

// ── TTS Toggle is handled by the 🔇/🔊 button in index.html ──────
// toggleKittyTTS() is defined in index.html and controls KittyTTS.enabled



// ════════════════════════════════════════════════════
// FEATURE 2 — ENERGY ANALYTICS DASHBOARD
// ════════════════════════════════════════════════════

const ROOM_EMOJI  = { living: "🛋️", bedroom: "🛏️", kitchen: "🍳", balcony: "🌿" };
const DEVICE_EMOJI = { light: "💡", fan_speed: "🌀", ac: "❄️", inverter: "⚡", dimmer: "🔆", curtain: "🪟" };

function refreshEnergy() {
  loadEnergyToday();
  loadEnergyWeekly();
  loadEnergyTop();
  loadEnergyEvents();
}

// ── Today Summary ──────────────────────────────────
function loadEnergyToday() {
  fetch("/energy/today")
    .then(r => r.json())
    .then(data => {
      const el = id => document.getElementById(id);

      if (el("en-live-watts"))  el("en-live-watts").textContent  = `${data.live_watts || 0} W`;
      if (el("en-today-kwh"))   el("en-today-kwh").textContent   = `${data.total_kwh || 0} kWh`;
      if (el("en-today-cost"))  el("en-today-cost").textContent  = `₹${data.cost_inr || 0}`;
      if (el("en-today-events"))el("en-today-events").textContent= data.total_events || 0;

      // Room breakdown
      const roomEl = el("en-room-breakdown");
      if (roomEl) {
        const rooms = data.room_kwh || {};
        if (Object.keys(rooms).length === 0) {
          roomEl.innerHTML = "<span>No data yet — use devices first</span>";
        } else {
          roomEl.innerHTML = Object.entries(rooms)
            .sort((a, b) => b[1] - a[1])
            .map(([room, kwh]) =>
              `<div style="display:flex; justify-content:space-between; border-bottom:1px solid var(--card-border); padding:2px 0;">
                 <span>${ROOM_EMOJI[room] || "🏠"} ${room.charAt(0).toUpperCase() + room.slice(1)}</span>
                 <span style="color:#FFB347; font-weight:600;">${kwh} kWh</span>
               </div>`
            ).join("");
        }
      }
    })
    .catch(() => console.log("[Energy] Today fetch failed"));
}

// ── Weekly Chart ───────────────────────────────────
function loadEnergyWeekly() {
  fetch("/energy/weekly")
    .then(r => r.json())
    .then(days => {
      const chartEl  = document.getElementById("en-weekly-chart");
      const labelEl  = document.getElementById("en-weekly-labels");
      if (!chartEl || !labelEl) return;

      const maxKwh = Math.max(...days.map(d => d.total_kwh), 0.001);

      chartEl.innerHTML = days.map(day => {
        const pct    = Math.round((day.total_kwh / maxKwh) * 80);
        const height = Math.max(pct, 4);
        const color  = day.total_kwh > 1 ? "#FFB347" : day.total_kwh > 0.1 ? "#81d4fa" : "#37474f";
        return `<div style="flex:1; display:flex; flex-direction:column; align-items:center; gap:2px;">
          <span style="font-size:10px; color:#FFB347; font-weight:600;">${day.total_kwh > 0 ? day.total_kwh : ''}</span>
          <div title="${day.label}: ${day.total_kwh} kWh"
               style="width:100%; height:${height}px; background:${color};
                      border-radius:4px 4px 0 0; transition:height 0.5s ease;
                      min-height:4px; cursor:pointer;"
               onclick="showToast('${day.label}: ${day.total_kwh} kWh — ₹${day.cost_inr}')">
          </div>
        </div>`;
      }).join("");

      labelEl.innerHTML = days.map(day =>
        `<div style="flex:1; text-align:center; font-size:11px; color:var(--label-color);">${day.label}</div>`
      ).join("");
    })
    .catch(() => console.log("[Energy] Weekly fetch failed"));
}

// ── Top Consumers ──────────────────────────────────
function loadEnergyTop() {
  fetch("/energy/top")
    .then(r => r.json())
    .then(consumers => {
      const el = document.getElementById("en-top-consumers");
      if (!el) return;
      if (!consumers || consumers.length === 0) {
        el.innerHTML = "<span>No data yet</span>";
        return;
      }
      el.innerHTML = consumers.slice(0, 5)
        .map(c => {
          const [room, device] = c.device.split(" ");
          return `<div style="display:flex; justify-content:space-between; border-bottom:1px solid var(--card-border); padding:2px 0;">
            <span>${DEVICE_EMOJI[device] || "⚡"} ${c.device}</span>
            <span style="color:#ce93d8; font-weight:600;">${c.kwh} kWh</span>
          </div>`;
        }).join("");
    });
}

// ── Recent Events ──────────────────────────────────
function loadEnergyEvents() {
  fetch("/energy/events?n=15")
    .then(r => r.json())
    .then(events => {
      const el = document.getElementById("en-recent-events");
      if (!el) return;
      if (!events || events.length === 0) {
        el.innerHTML = "<span>No events yet — toggle some devices!</span>";
        return;
      }
      el.innerHTML = events.map(ev => {
        const stateStr = typeof ev.state === "boolean"
          ? (ev.state ? "ON" : "OFF")
          : String(ev.state);
        const kwh = ev.kwh_this_session > 0
          ? `<span style="color:#FFB347; margin-left:6px;">${ev.kwh_this_session} kWh</span>`
          : "";
        return `<div style="display:flex; gap:8px; align-items:center; border-bottom:1px solid var(--card-border); padding:3px 0;">
          <span style="color:var(--label-color); white-space:nowrap; font-size:11px;">${ev.time}</span>
          <span>${DEVICE_EMOJI[ev.device] || "⚡"}</span>
          <span style="flex:1;">${ev.room} ${ev.device} → ${stateStr}</span>
          ${kwh}
          <span style="color:#81d4fa; font-size:11px;">${ev.watts}W</span>
        </div>`;
      }).join("");
    });
}

// ── Energy auto-refresh on tab switch ──────────────────────────────
// switchRoom is defined in index.html. After it runs, it calls
// _onRoomSwitch(room) if defined — we hook in here safely.
let _energyInterval = null;

function _onRoomSwitch(room) {
  clearInterval(_energyInterval);
  if (room === "common") {
    refreshEnergy();
    _energyInterval = setInterval(refreshEnergy, 30000);
  }
}


// ════════════════════════════════════════════════════
// FEATURE 3 — PUSH NOTIFICATIONS
// ════════════════════════════════════════════════════

let _notificationsEnabled = false;

// Check current permission status on load
function checkNotificationStatus() {
  const statusEl = document.getElementById("notif-status");
  const btn      = document.getElementById("notif-enable-btn");
  if (!statusEl) return;

  if (!("Notification" in window)) {
    statusEl.innerHTML = "❌ This browser doesn't support notifications";
    if (btn) btn.disabled = true;
    return;
  }

  if (Notification.permission === "granted") {
    statusEl.innerHTML = '<span style="color:#66bb6a;">✅ Notifications enabled — you will receive alerts!</span>';
    _notificationsEnabled = true;
    if (btn) btn.textContent = "🔕 Disable";
  } else if (Notification.permission === "denied") {
    statusEl.innerHTML = '❌ Notifications blocked — go to browser Settings → Site Settings → Notifications → Allow';
    if (btn) btn.disabled = true;
  } else {
    statusEl.innerHTML = '🔔 Click "Enable Alerts" to receive push notifications';
  }
}

function enableNotifications() {
  if (!("Notification" in window)) {
    showToast("❌ Browser doesn't support notifications");
    return;
  }

  Notification.requestPermission().then(permission => {
    const statusEl = document.getElementById("notif-status");
    if (permission === "granted") {
      _notificationsEnabled = true;
      if (statusEl) statusEl.innerHTML = '<span style="color:#66bb6a;">✅ Notifications enabled!</span>';
      showToast("🔔 Notifications enabled!");
      // Send subscription info to server
      fetch("/push/subscribe", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ type: "browser", granted: true })
      });
    } else {
      if (statusEl) statusEl.innerHTML = "❌ Permission denied — check browser settings";
    }
  });
}

function sendTestNotification() {
  fetch("/push/test", { method: "POST" })
    .then(() => showToast("🧪 Test notification sent!"));
}

// ── Show in-app notification (via Socket.IO) ──────
// Add this socket listener in your index.html script section:
/*
  socket.on("push_notification", function(data) {
    showPushNotification(data.title, data.body, data.tag);
  });
*/

function showPushNotification(title, body, tag = "smarthome") {
  // In-app toast
  showToast(`${title}: ${body}`);

  // Native browser notification (if permitted)
  if (_notificationsEnabled && Notification.permission === "granted") {
    new Notification(title, {
      body:    body,
      icon:    "/static/icon-192.png",
      badge:   "/static/icon-192.png",
      tag:     tag,
      vibrate: [200, 100, 200],
    });
  }
}

// ── Trigger notifications from existing events ────
// Patch log_action equivalent on frontend:
// In your socket.on("log_update") handler in index.html,
// add this after updating the log box:
/*
  // Auto-notify on critical events
  if (entries[0]) {
    const msg = entries[0].message;
    const icon = entries[0].icon;
    const critical = ["⚠️","🚨","🔥","❌","🔒"];
    const aiChange = icon === "🤖";
    const schedule = icon === "⏰";

    if (critical.includes(icon)) {
      showPushNotification("🏠 Smart Home Alert", msg, "alert");
    } else if (aiChange) {
      showPushNotification("🤖 AI Auto-Control", msg, "ai");
    } else if (schedule) {
      showPushNotification("⏰ Schedule", msg, "schedule");
    }
  }
*/


// ════════════════════════════════════════════════════
// FEATURE 4 — PERSISTENT MEMORY UI
// ════════════════════════════════════════════════════

function loadMemoryStats() {
  fetch("/memory/stats")
    .then(r => r.json())
    .then(data => {
      const statsEl = document.getElementById("memory-stats-box");
      const factsEl = document.getElementById("memory-facts-box");
      if (statsEl) {
        statsEl.innerHTML = `
          <div>💬 Total conversations: <strong style="color:var(--card-title-color);">${data.total_messages}</strong></div>
          <div>🧠 Learned facts: <strong style="color:#ce93d8;">${data.learned_facts}</strong></div>
          <div>📜 Stored messages: <strong style="color:#81d4fa;">${data.history_count}</strong></div>
          <div>🕐 Last chat: <strong style="color:var(--label-color);">${data.last_updated || "Never"}</strong></div>
        `;
      }
      if (factsEl && data.facts && data.facts.length > 0) {
        factsEl.style.display = "block";
        factsEl.innerHTML = "<strong style='color:var(--card-title-color);'>🧠 What Kitty knows about you:</strong><br>" +
          data.facts.map(f => `• ${f}`).join("<br>");
      }
    })
    .catch(() => {
      const el = document.getElementById("memory-stats-box");
      if (el) el.innerHTML = "⚠️ Could not load memory stats";
    });
}

function clearKittyMemory() {
  if (!confirm("Clear Kitty's chat history? (Learned facts will be kept)")) return;
  fetch("/memory/clear_chat", { method: "POST" })
    .then(r => r.json())
    .then(() => {
      showToast("🗑 Chat history cleared — learned facts are kept!");
      // Also clear UI chat box
      const box = document.getElementById("kitty-chat-box");
      if (box) box.innerHTML = `<div data-placeholder style="text-align:center; padding:30px 0;">
        <div style="font-size:36px; margin-bottom:10px;">🤖</div>
        <div style="font-size:13px; color:var(--label-color);">Memory cleared! Kitty is ready 🐱</div>
      </div>`;
      loadMemoryStats();
    });
}

function teachKitty() {
  const input = document.getElementById("memory-fact-input");
  const fact  = input?.value.trim();
  if (!fact) { showToast("❌ Please enter something to teach Kitty!"); return; }
  fetch("/memory/learn", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ fact })
  })
    .then(() => {
      showToast(`✅ Kitty learned: "${fact}"`);
      if (input) input.value = "";
      loadMemoryStats();
    });
}


// ════════════════════════════════════════════════════
// UTILITY — Toast notification (in-app snackbar)
// ════════════════════════════════════════════════════

function showToast(message, duration = 3500) {
  // Remove existing toast
  document.getElementById("_smarthome_toast")?.remove();

  const toast = document.createElement("div");
  toast.id    = "_smarthome_toast";
  toast.style.cssText = `
    position: fixed; bottom: 24px; left: 50%; transform: translateX(-50%);
    background: rgba(30,40,50,0.95); color: #e0f7fa;
    padding: 12px 24px; border-radius: 50px;
    border: 1px solid rgba(79,195,247,0.3);
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    font-size: 14px; font-weight: 500;
    z-index: 9999; backdrop-filter: blur(10px);
    transition: opacity 0.3s ease;
    max-width: 90vw; text-align: center;
    white-space: nowrap; overflow: hidden;
    text-overflow: ellipsis;
  `;
  toast.textContent = message;
  document.body.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = "0";
    setTimeout(() => toast.remove(), 400);
  }, duration);
}


// ════════════════════════════════════════════════════
// INIT — Run on DOM ready
// ════════════════════════════════════════════════════

document.addEventListener("DOMContentLoaded", () => {
  checkNotificationStatus();
  // Load memory stats if already on common tab
  if (localStorage.getItem("activeRoom") === "common") {
    setTimeout(() => { loadMemoryStats(); refreshEnergy(); }, 500);
  }
});