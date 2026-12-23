# AeroAssist 1.0: funkcje produktu / возможности / features

## Reliability
- **Camera choice** — Settings → *Camera*: pick a camera and press *Detect cameras* (only while control is stopped). The choice applies on the next start.
- **Emergency hotkey `Ctrl+Shift+F9`** — pauses/resumes cursor control from any program (a high beep = started, a low beep = stopped). Ctrl+Alt is avoided on purpose: it equals AltGr on Polish/Ukrainian layouts. If another program owns the shortcut, Settings says so.
- **Eye calibration** — Settings → *Calibrate eyes*: look at the camera with eyes open, then close them at the beep. The blink threshold is stored; *Restore automatic* returns to the old start-up estimate.
- **Several monitors** — Settings → *Screen controlled by head*: primary, one numbered monitor, or all monitors.

## Convenience
- **First-run wizard** — language, camera, eye and cursor calibration; reopen via Settings → *Run the wizard again*.
- **Tray** — icon with Show / Start-Stop / Voice assistant / Keyboard / Exit. *Close to tray* keeps the program running when the window is closed.
- **Autostart** — Settings → *Start with Windows* (starts hidden in the tray, `--minimized`).
- **Gesture settings** — double-click hold time, voice-assistant hold time, scroll speed, or switch eye gestures off.
- **Dwell click** — click by holding the cursor still (time and radius adjustable); a ring around the cursor shows progress. For people who cannot blink.

## Files
- Settings and calibration: `%LOCALAPPDATA%\AeroAssist\`
- Log: `%LOCALAPPDATA%\AeroAssist\logs\aeroassist.log` (rotating, 3 backups)
- Only one copy can run at a time.

## Building
```powershell
venv\Scripts\python.exe -m pip install -r requirements-dev.txt
powershell -ExecutionPolicy Bypass -File installer\build.ps1
```
Produces the one-folder build `dist\AeroAssist\AeroAssist.exe` (one-file would unpack the heavy mediapipe on every start). If Inno Setup 6 is installed, `installer\AeroAssist.iss` is compiled to `installer\Output\AeroAssist-Setup-1.0.0.exe`.

## Setup behaviour
- While the setup wizard, calibrations, eye calibration or the tutorial is open and tracking is running, the cursor is confined to that window (it cannot leave the program). Stopping control (`Ctrl+Shift+F9`) frees it.
- Tracking started by a setup window is switched off again when the last setup window closes. Tracking you started yourself is left running.
- Eye calibration gives about 8 s to get ready, 7 s with open eyes and 8 s with closed eyes (beeps mark each phase).
- Only one face is tracked (the first one MediaPipe locks onto); extra people in the picture are ignored once tracking has started.
- **Tutorial** (main window or last wizard page): practise every gesture in a mode where nothing is really clicked.

## Language and voice (current)
- Interface, installer and voice commands are Polish only.
- Speech is recognised offline with Vosk (no internet, no request limit). The model is bundled in the installer; developers fetch it with `python scripts/get_speech_model.py`.
