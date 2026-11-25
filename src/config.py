"""
Configuration constants for Gesture Control System.
"""

import pyautogui

# Get screen dimensions
SCREEN_W, SCREEN_H = pyautogui.size()

# ═══════════════════════════════════════════════════════════
#  CAMERA & DISPLAY
# ═══════════════════════════════════════════════════════════
CAM_W, CAM_H        = 640, 480
WIN_W, WIN_H        = 960, 640

# ═══════════════════════════════════════════════════════════
#  CURSOR SMOOTHING
# ═══════════════════════════════════════════════════════════
SMOOTH_NORMAL       = 0.55      # responsive cursor tracking
SMOOTH_SLOW         = 0.18      # retain precision near traffic-light controls
CURSOR_HISTORY      = 8
CURSOR_REFERENCE_FPS = 30       # keeps smoothing consistent across callback rates
CURSOR_WORKSPACE_MIN = 0.12     # map this visible camera area to the full screen
CURSOR_WORKSPACE_MAX = 0.88
FINGER_EXTENSION_ANGLE = 150    # joint angle in degrees for an extended finger

# ═══════════════════════════════════════════════════════════
#  GESTURE TIMING
# ═══════════════════════════════════════════════════════════
GESTURE_HOLD_SEC    = 0.80      # hold for media and window-management gestures
CLICK_COOLDOWN      = 0.35
APP_COOLDOWN        = 2.0
VOLUME_REPEAT_INTERVAL = 0.18   # volume steps while a thumb gesture is held
PINCH_MAX_RATIO     = 0.28      # pinch entry distance relative to palm width
PINCH_RELEASE_RATIO = 0.60      # keep zoom active until fingers separate this far
PINCH_ZOOM_STEP     = 0.14      # pinch-distance change per zoom step
GESTURE_STABLE_FRAMES = 2       # consecutive detections required to switch gesture

# ═══════════════════════════════════════════════════════════
#  TRAFFIC-LIGHT ZONE (macOS buttons)
# ═══════════════════════════════════════════════════════════
# Located at top-left where close/minimise/maximise buttons are
TRAFFIC_ZONE_X      = 120
TRAFFIC_ZONE_Y      = 45

# ═══════════════════════════════════════════════════════════
#  TRANSITIONS
# ═══════════════════════════════════════════════════════════
PREV_GESTURE_WINDOW = 2.0       # time allowed to complete fist/palm transition

# ═══════════════════════════════════════════════════════════
#  HUD
# ═══════════════════════════════════════════════════════════
HUD_DUR         = 1.4       # flash message duration
SCAN_SPEED      = 2         # scanline animation speed

# ═══════════════════════════════════════════════════════════
#  COLORS
# ═══════════════════════════════════════════════════════════
C_CYAN    = (0, 255, 220)
C_MAGENTA = (255, 0, 180)
C_YELLOW  = (0, 230, 255)
C_GREEN   = (0, 255, 120)
C_ORANGE  = (30, 160, 255)
C_WHITE   = (220, 220, 220)
C_DIM     = (80, 80, 80)
C_BG      = (10, 12, 18)

# ═══════════════════════════════════════════════════════════
#  HAND LANDMARKS
# ═══════════════════════════════════════════════════════════
TIP = [4, 8, 12, 16, 20]    # finger tip indices
PIP = [3, 6, 10, 14, 18]    # proximal interphalangeal indices

# ═══════════════════════════════════════════════════════════
#  GESTURE LABELS
# ═══════════════════════════════════════════════════════════
SHORT_LABELS = {
    "POINT"    : "CURSOR MOVE",
    "PINCH"    : "PINCH: MOVE APART/CLOSE TO ZOOM",
    "THREE"    : "RIGHT CLICK",
    "TWO"      : "2 FINGERS: LEFT CLICK",
    "FOUR"     : "4 FINGERS: LEFT DOUBLE CLICK",
    "FIST"     : "FIST: MEDIA PLAY/PAUSE",
    "PALM"     : "PALM  [→ fist: QUIT APP]",
    "THUMB_UP" : "THUMBS UP: VOLUME UP",
    "THUMB_DOWN": "THUMBS DOWN: VOLUME DOWN",
    "IDX_RING" : "MAXIMISE: HOLD INDEX+RING OR HORNS",
    "UNKNOWN"  : "—",
    "NONE"     : "—",
}

HOLD_SECS = {
    "FIST"     : GESTURE_HOLD_SEC,
    "IDX_RING" : GESTURE_HOLD_SEC,
}
