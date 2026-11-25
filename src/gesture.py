"""
Gesture classification and detection for Gesture Control System.
"""

import math
from src.config import (
    CAM_W, CAM_H, FINGER_EXTENSION_ANGLE, GESTURE_STABLE_FRAMES,
    PINCH_MAX_RATIO, PINCH_RELEASE_RATIO, TIP, PIP
)
from src.helpers import dist

MCP = [2, 5, 9, 13, 17]


class GestureStabilizer:
    """Require consecutive detections before changing the active gesture."""

    def __init__(self):
        self.candidate = None
        self.candidate_frames = 0
        self.stable_gesture = "NONE"

    def update(self, gesture, pinch_ratio=None):
        if gesture == "NONE":
            self.candidate = None
            self.candidate_frames = 0
            self.stable_gesture = "NONE"
            return self.stable_gesture

        if (
            self.stable_gesture == "PINCH"
            and gesture != "PINCH"
            and pinch_ratio is not None
            and pinch_ratio < PINCH_RELEASE_RATIO
        ):
            self.candidate = "PINCH"
            self.candidate_frames = 0
            return self.stable_gesture

        if gesture == self.candidate:
            self.candidate_frames += 1
        else:
            self.candidate = gesture
            self.candidate_frames = 1

        required_frames = 1 if gesture == "POINT" else GESTURE_STABLE_FRAMES
        if self.candidate_frames >= required_frames:
            self.stable_gesture = gesture
        return self.stable_gesture


def joint_angle(a, b, c):
    """Return the angle at b using 3D landmark coordinates."""
    ab = (
        (a.x - b.x) * CAM_W,
        (a.y - b.y) * CAM_H,
        (getattr(a, "z", 0.0) - getattr(b, "z", 0.0)) * CAM_W,
    )
    cb = (
        (c.x - b.x) * CAM_W,
        (c.y - b.y) * CAM_H,
        (getattr(c, "z", 0.0) - getattr(b, "z", 0.0)) * CAM_W,
    )
    ab_length = math.sqrt(sum(component * component for component in ab))
    cb_length = math.sqrt(sum(component * component for component in cb))
    if ab_length == 0 or cb_length == 0:
        return 0.0
    cosine = sum(x * y for x, y in zip(ab, cb)) / (ab_length * cb_length)
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


def pinch_distance_ratio(lm):
    """Return thumb-index distance relative to palm width."""
    palm_width = dist(lm[5], lm[17])
    if palm_width == 0:
        return 1.0
    return dist(lm[4], lm[8]) / palm_width


def is_pinch(lm):
    """Detect a thumb-index pinch relative to hand size."""
    return pinch_distance_ratio(lm) < PINCH_MAX_RATIO


# ═══════════════════════════════════════════════════════════
#  GESTURE CLASSIFICATION
# ═══════════════════════════════════════════════════════════
def finger_states(lm):
    """
    Determine which fingers are extended.
    Returns a list of booleans: [thumb, index, middle, ring, pinky]
    """
    wrist = lm[0]
    thumb_extended = dist(lm[4], wrist) > dist(lm[3], wrist) * 1.12
    up = [thumb_extended]
    for i in range(1, 5):
        up.append(
            joint_angle(lm[MCP[i]], lm[PIP[i]], lm[TIP[i]])
            >= FINGER_EXTENSION_ANGLE
        )
    return up

def classify_gesture(lm):
    """
    Classify the hand gesture based on landmarks.
    
    Returns one of:
        POINT, PINCH, FOUR, THREE, TWO, FIST, PALM, THUMB_UP, THUMB_DOWN,
        IDX_RING, UNKNOWN
    """
    up = finger_states(lm)
    n  = sum(up)
    thumb, index, middle, ring, pinky = up

    # Thumb-index contact identifies a pinch even if the index still looks extended.
    if thumb and is_pinch(lm) and not middle and not ring and not pinky:
        return "PINCH"
    if thumb and not index and not middle and not ring and not pinky:
        return "THUMB_UP" if lm[4].y < lm[2].y else "THUMB_DOWN"

    if n == 0:                                              return "FIST"
    if n == 5:                                              return "PALM"
    if index and middle and ring and pinky and not thumb:   return "FOUR"
    if index  and not middle and not ring  and not pinky:              return "POINT"
    if index  and middle and not ring and not pinky:                   return "TWO"
    if index  and middle and ring and not pinky:                       return "THREE"
    if index and not middle and (ring != pinky):                       return "IDX_RING"
    return "UNKNOWN"
