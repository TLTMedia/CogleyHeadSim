# Will Cogley Robot Head α2.0 - Virtual 3D Digital Twin & ARKit 52 Test Harness

A modular, real-time WebGL/WebGPU virtual digital twin of the **Will Cogley Robot Head α2.0** animatronic system. Built to test speech-to-expression AI pipelines (Qwen-Omni / Audio2Expression / MediaPipe) before streaming to physical micro-servos.

---

## 🌟 Key Features

1. **Automated CAD Processing via Blender (`bpy`)**:
   - Converts the original 164 MB CAD assembly (`Reference Assembly.obj`) into a lightweight, Draco-compressed 4.7 MB `.glb`.
   - Automatically classifies moving mechanisms (`Jaw`, `Eyes`, `Eyelids`, `Eyebrows`, `Lips`, `Tongue`) and assigns exact hinge/gimbal rotation pivots.
   - Merges 173 static frame parts into a single mesh for 60+ FPS WebGL rendering.
2. **Discrete Multi-Body Linkage Transmission (Zero Mesh Clipping)**:
   - Full spatial kinematic loop-closure: servo horns rotate on splines, pushrods swivel between ball pins, bell-cranks rotate concentrically on shoulder screws.
   - 4-bar parallel jaw suspension: left & right suspension arms (`Jaw_Link_L`, `Jaw_Link_R`) rotate around upper M4 shoulder screws (`sshe-m4-5-5-a2.002` and `.003`), while the lower jaw carriage (`Jaw_Base`) articulates smoothly on lower shoulder screws.
   - Eyebrow sliders move strictly linearly along skull tracks, driven by servo horn eccentric arcs.
   - 100% zero clipping through fasteners, screws, and chassis.
   - Slew-rate velocity limiting (~550°/s) to accurately model physical servo actuator dynamics.
3. **Modular WebSocket API Hub**:
   - Central message hub bridging ARKit 52 senders (MediaPipe webcam, Python AI pipelines) to the 3D viewer.
   - Supports both `arkit52` blendshapes and direct `servos` angle telemetry.
4. **MediaPipe ARKit 52 Live Webcam Sender**:
   - Standalone browser client that tracks your face via webcam using Google MediaPipe Tasks-Vision and broadcasts all 52 blendshapes in real time.
5. **Python Test Client**:
   - Ready-to-run script simulating speech cadence, phonemes, eye blinks, and gaze shifts.

---

## 🚀 Quick Start Guide

### 1. Start the WebSocket & Web Server
From the project root:
```bash
cd VirtualHead/server
node server.js
```
The server will start on port `8080`:
- **3D Virtual Head Viewer**: `http://localhost:8080/virtual_head.html`
- **Webcam MediaPipe Sender**: `http://localhost:8080/mediapipe_sender.html`

### 2. Test with the Python Speech Simulator
In another terminal, run:
```bash
python VirtualHead/scripts/mock_pipeline_sender.py
```
Open `http://localhost:8080/virtual_head.html` to watch the 3D robot head speak and track gaze in real time!

### 3. Test with Your Own Face (Webcam)
1. Open `http://localhost:8080/mediapipe_sender.html` in your browser.
2. Click **Start Webcam**.
3. Open `http://localhost:8080/virtual_head.html` (in another window or side-by-side).
4. As you open your mouth, smile, frown, blink, or raise your eyebrows, the robot head mirrors your facial expressions!

---

## 🔄 Re-running the Automated Blender Pipeline

If you modify the CAD assembly in `Printing and Assembly/`:
```bash
"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b -P VirtualHead/scripts/build_cogley_model.py
```
This automatically updates `VirtualHead/web/assets/cogley_head.glb`.

---

## 📡 WebSocket API Specification

Connect to `ws://localhost:8080`.

### Send ARKit 52 Packet:
```json
{
  "type": "arkit52",
  "timestamp": 1731379200000,
  "blendshapes": {
    "jawOpen": 0.65,
    "mouthSmileLeft": 0.40,
    "mouthSmileRight": 0.40,
    "eyeBlinkLeft": 0.0,
    "eyeBlinkRight": 0.0,
    "eyeLookInLeft": 0.15,
    "browInnerUp": 0.30
  }
}
```

### Send Direct Servo Angles Packet:
```json
{
  "type": "servos",
  "servos": {
    "JL": 70,
    "JR": 110,
    "LR": 90,
    "UD": 105,
    "TL": 140,
    "TR": 50,
    "BL": 50,
    "BR": 120,
    "LO": 90,
    "LI": 90,
    "RI": 90,
    "RO": 90
  }
}
```
