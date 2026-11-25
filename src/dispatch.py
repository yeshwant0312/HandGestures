"""
Gesture dispatch and action handling for Gesture Control System.
"""

import time
import pyautogui
from src.config import (
    SCREEN_W, SCREEN_H, CURSOR_REFERENCE_FPS, CURSOR_WORKSPACE_MIN,
    CURSOR_WORKSPACE_MAX, CLICK_COOLDOWN, APP_COOLDOWN, VOLUME_REPEAT_INTERVAL,
    GESTURE_HOLD_SEC, PINCH_ZOOM_STEP, PREV_GESTURE_WINDOW, SMOOTH_NORMAL
)
from src.helpers import (
    lerp, confirm_gesture, media_play_pause, volume_up,
    volume_down, zoom_in, zoom_out, win_maximise, win_quit
)
from src.gesture import pinch_distance_ratio
import src.state as state

# ═══════════════════════════════════════════════════════════
#  TRANSITION MACHINE  (PALM → FIST)
# ═══════════════════════════════════════════════════════════
def check_transition(current):
    """
    Detects when user transitions from PALM→FIST (quit). The previous gesture is remembered for
    PREV_GESTURE_WINDOW seconds so the user has time to make the
    transition naturally. Each transition fires only once per occurrence.
    """
    now = time.monotonic()
    previous = state.prev_gesture
    previous_time = state.prev_gesture_t
    if current == previous:
        return None

    state.prev_gesture = current
    state.prev_gesture_t = now
    if now - previous_time > PREV_GESTURE_WINDOW:
        return None
    if previous == "PALM" and current == "FIST":
        return "PALM_TO_FIST"
    return None

# ═══════════════════════════════════════════════════════════
#  DISPATCH ACTIONS
# ═══════════════════════════════════════════════════════════
def map_cursor_position(x, y):
    """Map the central camera workspace to the full screen."""
    span = CURSOR_WORKSPACE_MAX - CURSOR_WORKSPACE_MIN
    x = min(max((x - CURSOR_WORKSPACE_MIN) / span, 0.0), 1.0)
    y = min(max((y - CURSOR_WORKSPACE_MIN) / span, 0.0), 1.0)
    return x * (SCREEN_W - 1), y * (SCREEN_H - 1)


def dispatch_cursor(lm):
    """Handle cursor movement with index finger."""
    now = time.monotonic()
    target_x, target_y = map_cursor_position(lm[8].x, lm[8].y)
    if state.cursor_last_update is None:
        elapsed = 1.0 / CURSOR_REFERENCE_FPS
    else:
        elapsed = min(max(now - state.cursor_last_update, 0.0), 0.1)
    smooth = 1.0 - (1.0 - SMOOTH_NORMAL) ** (elapsed * CURSOR_REFERENCE_FPS)
    if target_x <= 2 or target_x >= SCREEN_W - 3:
        state.cursor_x = target_x
    else:
        state.cursor_x = lerp(state.cursor_x, target_x, smooth)
    if target_y <= 2 or target_y >= SCREEN_H - 3:
        state.cursor_y = target_y
    else:
        state.cursor_y = lerp(state.cursor_y, target_y, smooth)
    state.cursor_last_update = now
    pyautogui.moveTo(state.cursor_x, state.cursor_y)
    state.cursor_history.append((int(state.cursor_x), int(state.cursor_y)))

def dispatch_two_finger_click(now):
    """Click once when the two-finger gesture starts."""
    if now - state.last_click_time > CLICK_COOLDOWN:
        pyautogui.click()
        state.last_click_time = now
        state.flash_message("● LEFT CLICK")

def dispatch_three_fingers(now):
    """Handle three-finger gesture (right click)."""
    if now - state.last_click_time > CLICK_COOLDOWN:
        pyautogui.rightClick()
        state.last_click_time = now
        state.flash_message("● RIGHT CLICK")

def dispatch_four_fingers(now):
    """Double-click once when the four-finger gesture starts."""
    if now - state.last_click_time > CLICK_COOLDOWN:
        pyautogui.doubleClick()
        state.last_click_time = now
        state.flash_message("● LEFT DOUBLE CLICK")

def dispatch_pinch_zoom(lm):
    """Map changes in pinch width to incremental application zoom."""
    ratio = pinch_distance_ratio(lm)
    previous_ratio = state.pinch_prev_ratio
    if previous_ratio is not None:
        change = ratio - previous_ratio
        if change > PINCH_ZOOM_STEP:
            zoom_in()
            state.flash_message("＋ ZOOM IN")
            state.pinch_prev_ratio = ratio
        elif change < -PINCH_ZOOM_STEP:
            zoom_out()
            state.flash_message("− ZOOM OUT")
            state.pinch_prev_ratio = ratio
    else:
        state.pinch_prev_ratio = ratio

def dispatch_fist(now):
    """Handle fist gesture (media play/pause)."""
    if confirm_gesture("FIST") and now - state.last_media_time > APP_COOLDOWN:
        media_play_pause()
        state.last_media_time = now
        state.flash_message("⏯  MEDIA PLAY/PAUSE")

def dispatch_idx_ring(now):
    """Maximise the active window when index+ring is held."""
    if (
        not state.idx_ring_active
        and confirm_gesture("IDX_RING")
        and now - state.last_app_time > APP_COOLDOWN
    ):
        win_maximise()
        state.last_app_time = now
        state.idx_ring_active = True
        state.flash_message("⬜  WINDOW MAXIMISED")

# ═══════════════════════════════════════════════════════════
#  MAIN DISPATCH
# ═══════════════════════════════════════════════════════════
def dispatch(gesture, lm):
    """
    Main gesture dispatch function. Routes gestures to appropriate handlers.
    """
    now = time.monotonic()
    if gesture != "PINCH":
        state.pinch_prev_ratio = None
    if gesture != "TWO":
        state.two_finger_active = False
    if gesture != "FOUR":
        state.four_finger_active = False
    if gesture != "IDX_RING":
        state.idx_ring_active = False
    if gesture not in ("THUMB_UP", "THUMB_DOWN"):
        state.volume_gesture_active = None

    # ── transition check: PALM→FIST ────────────────────────
    transition = check_transition(gesture)
    if transition == "PALM_TO_FIST":
        win_quit()
        state.flash_message("✕  QUIT APP  (Cmd+Q)")
        return

    # ── route to appropriate handler ──────────────────────────
    if gesture == "POINT":
        dispatch_cursor(lm)
    elif gesture == "THREE":
        dispatch_three_fingers(now)
    elif gesture == "FOUR":
        if not state.four_finger_active:
            dispatch_four_fingers(now)
        state.four_finger_active = True
    elif gesture == "TWO":
        if not state.two_finger_active:
            dispatch_two_finger_click(now)
        state.two_finger_active = True
    elif gesture == "PINCH":
        dispatch_pinch_zoom(lm)
    elif gesture == "FIST":
        dispatch_fist(now)
    elif gesture == "IDX_RING":
        dispatch_idx_ring(now)
    elif gesture == "THUMB_UP":
        if (
            state.volume_gesture_active != gesture
            or now - state.last_volume_time >= VOLUME_REPEAT_INTERVAL
        ):
            volume_up()
            state.last_volume_time = now
            state.flash_message("🔊 VOLUME UP")
            state.volume_gesture_active = gesture
    elif gesture == "THUMB_DOWN":
        if (
            state.volume_gesture_active != gesture
            or now - state.last_volume_time >= VOLUME_REPEAT_INTERVAL
        ):
            volume_down()
            state.last_volume_time = now
            state.flash_message("🔉 VOLUME DOWN")
            state.volume_gesture_active = gesture
