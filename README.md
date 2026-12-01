## Project Maintainer

Yeshwant Malladi

## Project Overview

A real-time hand gesture recognition and computer control system
using Python, OpenCV and MediaPipe.
# 🖱️ Hand Gesture Control

[![Platform: macOS](https://img.shields.io/badge/Platform-macOS-000000?logo=apple&logoColor=white)](https://apple.com)
[![Python: 3.14](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://python.org)

> Control your computer in the air. This project uses your webcam to track hand gestures for cursor movement, clicking, zooming, volume, and window management.
> Hand tracking uses MediaPipe and the bundled `hand_landmarker.task` model. Gesture classification and computer actions are implemented in this project.

---

## ⚡ Quick Features
* **Air Navigation**: Move your index finger to control the system cursor.
* **Cursor Feedback**: Shows the live cursor position, hand landmarks, and a movement trail in the HUD.
* **Smart Gestures**: Use two fingers to left-click, pinch and move fingers to zoom, and thumbs-up/down to adjust volume.
* **HUD Overlay**: A real-time overlay with hand landmarks, scan lines, and live gesture labels.
* **Terminal Operation Log**: Prints each newly recognized non-cursor operation once, without repeating while the gesture is held.

---

## 🎮 How to Control

| Gesture | Action |
| :--- | :--- |
| ☝ **1 Finger (Index)** | Move Cursor (move within the camera frame to reach screen edges) |
| ✌ **Two fingers (Index + Middle)** | Left Click |
| **Four fingers (without thumb)** | Left Double Click |
| 🤏 **Pinch (Index + Thumb)** | Move fingers apart/closer to zoom |
| 3️⃣ **3 Fingers** | Right Click |
| 👍 **Thumbs up (hold)** | Continuously increase volume |
| 👎 **Thumbs down (hold)** | Continuously decrease volume |
| 🖐 → ✊ **Palm to Fist** | Quit Application |
| 🤘 **Horns (Index + Pinky) or Index + Ring (hold)** | Maximize Window |
| ✊ **Fist Hold** | Media Play/Pause |

---

## 📁 Project Files

| File | Features and significance |
| :--- | :--- |
| [`main.py`](main.py) | Starts the webcam, MediaPipe detector, HUD, and main loop; connects detection, gesture dispatch, and rendering; logs recognized non-cursor operations in the terminal. |
| [`src/gesture.py`](src/gesture.py) | Converts hand landmarks into gesture names and stabilizes detections. |
| [`src/dispatch.py`](src/dispatch.py) | Maps recognized gestures to cursor movement, clicks, zoom, maximize/quit, media, and volume actions. |
| [`src/helpers.py`](src/helpers.py) | Implements reusable math, hold confirmation, and operating-system keyboard/media/window actions. |
| [`src/hud.py`](src/hud.py) | Draws the camera preview, hand landmarks, gesture labels, hints, and status messages. |
| [`src/config.py`](src/config.py) | Holds camera/screen dimensions, gesture thresholds and timings, labels, and visual settings. |
| [`src/state.py`](src/state.py) | Stores shared runtime state such as cursor position, cooldowns, active gestures, and HUD messages. |
| [`hand_landmarker.task`](hand_landmarker.task) | MediaPipe hand-landmark model loaded by `main.py` for hand tracking. |
| [`requirements.txt`](requirements.txt) | Lists the Python packages required to run the application. |
| [`tests/test_gesture_stability.py`](tests/test_gesture_stability.py) | Tests gesture classification, pinch handling, and gesture stabilization. |
| [`tests/test_dispatch_click.py`](tests/test_dispatch_click.py) | Tests dispatched actions, click behavior, cooldowns, and cursor mapping. |
| [`docs/MODULAR_ARCHITECTURE.md`](docs/MODULAR_ARCHITECTURE.md) | Detailed module roles, gesture flow, and guidance for where to make changes. |
| [`docs/DEPENDENCIES.md`](docs/DEPENDENCIES.md) | Shows module imports and dependency relationships. |

For detailed architecture and feature-to-file guidance, see [`docs/MODULAR_ARCHITECTURE.md`](docs/MODULAR_ARCHITECTURE.md).

---

## 🚀 Setup & Installation

### 1️⃣ Prerequisites
This project requires **Python**.

### 2️⃣ Create a Virtual Environment
It is highly recommended to use a virtual environment to keep your dependencies organized.

```bash
# Clone the repository.
git clone <repository-url>
# Create the environment
python3.11 -m venv gesture_env

```
Activate the enviourment with-

For mac:

`source gesture_env/bin/activate`

For windows:

`./gesture_env/Scripts/Activate.ps1`

### 3️⃣ Install Dependencies

While your environment is active, install the necessary AI and automation libraries:
```bash
pip install -r requirements.txt
```
### 4️⃣. System Permissions
```
 For the script to control your mouse, you must manually grant permissions in System Settings > Privacy & Security:

    Camera: Allow your Terminal to access the camera for hand tracking.

    Accessibility: Toggle Terminal (or VS Code) ON. This allows the script to move the cursor and click.
```

🛠️ Usage
1. Open your terminal and navigate to your project folder.
2. Run the script:
   
```bash
cd HandTrack-MacControl
python3 main.py

```
3. Press 'Q' while focusing on the HUD window to exit.
## 🎨 Customization

Change gesture labels, thresholds, timings, and colors in [`src/config.py`](src/config.py). To change which action a gesture performs, edit [`src/dispatch.py`](src/dispatch.py). To change HUD drawing or hints, edit [`src/hud.py`](src/hud.py).
