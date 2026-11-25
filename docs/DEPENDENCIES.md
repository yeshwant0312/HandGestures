# Module Dependencies

This document shows how Python modules import and rely on one another.

## Import relationships

```text
main.py
├── src.config
├── src.gesture
├── src.hud
├── src.dispatch
├── src.state
├── cv2, mediapipe, numpy
└── Python standard library

src.config
└── pyautogui (screen dimensions)

src.state
├── src.config
└── threading, time, collections

src.helpers
├── src.config
├── src.state
├── pyautogui
└── math, os, sys, subprocess, time

src.gesture
├── src.config
├── src.helpers
└── math

src.dispatch
├── src.config
├── src.helpers
├── src.gesture
├── src.state
├── pyautogui
└── time

src.hud
├── src.config
├── src.helpers
├── src.state
├── cv2, mediapipe
└── time
```

`src.config` is the base project module. `src.state` imports only configuration, so helpers and action modules can share state without a circular import. `main.py` is the composition point that brings the modules together.

## External packages

The project dependencies are listed in [`../requirements.txt`](../requirements.txt):

- `opencv-python` (`cv2`) captures and displays camera frames.
- `mediapipe` locates hand landmarks using `hand_landmarker.task`.
- `pyautogui` sends cursor, keyboard, click, and screen-size operations.
- `numpy` prepares frame data for MediaPipe.

## Adding a feature

- **New gesture pose:** add classification in `src/gesture.py`; cover it in `tests/test_gesture_stability.py`.
- **New gesture action:** route it in `src/dispatch.py`; cover it in `tests/test_dispatch_click.py`.
- **New system shortcut/action:** implement it in `src/helpers.py` and call it from dispatch.
- **New shared setting or label:** add it to `src/config.py`.
- **New shared runtime value:** add it to `src/state.py`.
- **New HUD element:** draw it in `src/hud.py`.
