# Project File and Feature Guide

This guide explains what each project file contains, why it matters, and where to make changes.

## Project structure

```text
HandTrack-MacControl/
├── main.py
├── hand_landmarker.task
├── requirements.txt
├── README.md
├── docs/
│   ├── DEPENDENCIES.md
│   └── MODULAR_ARCHITECTURE.md
├── src/
│   ├── config.py
│   ├── dispatch.py
│   ├── gesture.py
│   ├── helpers.py
│   ├── hud.py
│   └── state.py
└── tests/
    ├── test_dispatch_click.py
    └── test_gesture_stability.py
```

## Application files

| File | Features included | Significance |
| :--- | :--- | :--- |
| [`main.py`](../main.py) | Webcam startup, MediaPipe setup, live processing loop, console legend, recognized-operation logging, and application exit. | Entry point. It passes detected gestures to dispatch and frames to the HUD, and prints each newly recognized non-cursor operation once. |
| [`src/gesture.py`](../src/gesture.py) | Finger-state analysis, gesture classification, pinch distance, and stable-frame filtering. | Defines how hand landmarks become gesture names. Change this file to add or adjust recognized hand poses. |
| [`src/dispatch.py`](../src/dispatch.py) | Cursor movement, left/right clicks, four-finger double-click, pinch zoom, maximize, quit, media, and volume routing. | Connects gesture names to computer actions. Change this file to alter what an already-recognized gesture does. |
| [`src/helpers.py`](../src/helpers.py) | Coordinate math, hold confirmation, zoom shortcuts, window controls, media and volume shortcuts, and app-launch helper. | Holds reusable operations used by dispatch; platform-specific keyboard actions are implemented here. |
| [`src/hud.py`](../src/hud.py) | Camera overlay, hand skeleton, gesture label, action hints, hold progress, cursor trail, and status messages. | Controls the live visual feedback. Change this file to alter what the HUD draws. |
| [`src/config.py`](../src/config.py) | Screen/camera dimensions, gesture thresholds and durations, cooldowns, labels, colors, and HUD settings. | Central place for tuning behavior and visual settings without changing action logic. |
| [`src/state.py`](../src/state.py) | Cursor coordinates, click/volume cooldowns, active gesture flags, hold timestamps, HUD messages, and MediaPipe callback data. | Shared runtime state used by the detector, dispatch, and HUD modules. |
| [`hand_landmarker.task`](../hand_landmarker.task) | MediaPipe hand-landmark model. | Required by `main.py` to locate hand landmarks in camera frames. |
| [`requirements.txt`](../requirements.txt) | Python package dependencies. | Used to install the libraries required to run the application. |

## Tests and supporting documentation

| File | What it checks or explains | Why it matters |
| :--- | :--- | :--- |
| [`tests/test_gesture_stability.py`](../tests/test_gesture_stability.py) | Gesture recognition, pinch detection, finger poses, and stabilization behavior. | Catches regressions in the conversion from landmarks to gesture names. |
| [`tests/test_dispatch_click.py`](../tests/test_dispatch_click.py) | Click/double-click behavior, gesture action routing, cooldowns, and cursor mapping. | Verifies that recognized gestures trigger the expected actions. |
| [`README.md`](../README.md) | Installation, controls, quick features, and file map. | Starting point for users running the project. |
| [`docs/DEPENDENCIES.md`](DEPENDENCIES.md) | Module import relationships and dependency flow. | Helps understand how modules connect and avoid circular imports. |

## Current gesture-to-action map

| Gesture | Action |
| :--- | :--- |
| Index finger | Move cursor |
| Index + middle | Left click |
| Four fingers, thumb folded | Left double-click |
| Three fingers | Right click |
| Thumb + index pinch | Zoom in/out by changing pinch distance |
| Index + ring, or index + pinky | Maximize window (hold) |
| Palm followed by fist | Quit current application |
| Fist (hold) | Media play/pause |
| Thumbs up/down | Increase/decrease volume |

## How a frame becomes an action

1. [`main.py`](../main.py) captures a camera frame and submits it to MediaPipe.
2. MediaPipe returns hand landmarks. [`src/gesture.py`](../src/gesture.py) classifies and stabilizes the pose.
3. [`src/dispatch.py`](../src/dispatch.py) selects the action and uses [`src/helpers.py`](../src/helpers.py) for keyboard or system operations.
4. [`src/state.py`](../src/state.py) tracks shared values and messages; [`src/hud.py`](../src/hud.py) displays them.

## Where to make common changes

- **Recognize a new hand pose:** update `classify_gesture()` in `src/gesture.py`, then add classification tests.
- **Change what a gesture does:** update the matching handler and route in `src/dispatch.py`, then add dispatch tests.
- **Change keyboard shortcuts or system actions:** update the relevant helper in `src/helpers.py`.
- **Tune sensitivity, cooldowns, or hold time:** update constants in `src/config.py`.
- **Change on-screen labels or hints:** update labels in `src/config.py` and drawing code in `src/hud.py`.
- **Change shared tracking or cooldown state:** update `src/state.py`.
- **Change setup, camera initialization, or the main loop:** update `main.py`.

Run the test suite from the project directory:

```powershell
python -m unittest discover -v
```
