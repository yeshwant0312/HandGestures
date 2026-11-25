import unittest
from types import SimpleNamespace

from src.gesture import GestureStabilizer, classify_gesture, is_pinch, joint_angle


def point(x, y):
    return SimpleNamespace(x=x, y=y)


class GestureStabilityTests(unittest.TestCase):
    def test_classifier_recognizes_index_ring_and_horns_poses(self):
        for extended_indices in ((0, 2), (0, 3)):
            landmarks = [point(0.5, 0.8) for _ in range(21)]
            landmarks[2] = point(0.45, 0.65)
            landmarks[3] = point(0.35, 0.65)
            landmarks[4] = point(0.35, 0.65)

            for i, (mcp, pip, tip) in enumerate(
                ((5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20))
            ):
                x = 0.2 + i * 0.04
                landmarks[mcp] = point(x, 0.5)
                landmarks[pip] = point(
                    x, 0.35 if i in extended_indices else 0.4
                )
                landmarks[tip] = point(
                    x, 0.2 if i in extended_indices else 0.5
                )

            self.assertEqual(classify_gesture(landmarks), "IDX_RING")

    def test_pinch_threshold_scales_with_hand_size(self):
        small_hand = [point(0, 0) for _ in range(21)]
        small_hand[4] = point(0.104, 0.10)
        small_hand[8] = point(0.10, 0.10)
        small_hand[5] = point(0.08, 0.12)
        small_hand[17] = point(0.12, 0.12)

        large_hand = [point(value.x * 2, value.y * 2) for value in small_hand]

        self.assertTrue(is_pinch(small_hand))
        self.assertTrue(is_pinch(large_hand))

        small_hand[8] = point(0.07, 0.10)
        self.assertFalse(is_pinch(small_hand))

    def test_classifier_recognizes_two_fingers_and_thumb_directions(self):
        landmarks = [point(0.5, 0.8) for _ in range(21)]
        landmarks[2] = point(0.45, 0.65)
        landmarks[3] = point(0.35, 0.65)
        landmarks[4] = point(0.25, 0.65)

        for mcp, pip, tip in ((5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20)):
            landmarks[mcp] = point(0.2 + mcp / 100, 0.5)
            landmarks[pip] = point(0.2 + mcp / 100, 0.62)
            landmarks[tip] = point(0.2 + mcp / 100, 0.60)

        self.assertEqual(classify_gesture(landmarks), "THUMB_DOWN")

        landmarks[4] = point(0.25, 0.3)
        self.assertEqual(classify_gesture(landmarks), "THUMB_UP")

        landmarks[4] = point(0.25, 0.65)
        for mcp, pip, tip in ((5, 6, 8), (9, 10, 12)):
            x = 0.2 + mcp / 100
            landmarks[mcp] = point(x, 0.5)
            landmarks[pip] = point(x, 0.35)
            landmarks[tip] = point(x, 0.2)
        self.assertEqual(classify_gesture(landmarks), "TWO")

    def test_classifier_recognizes_four_fingers_without_thumb(self):
        landmarks = [point(0.5, 0.8) for _ in range(21)]
        landmarks[2] = point(0.45, 0.65)
        landmarks[3] = point(0.35, 0.65)
        landmarks[4] = point(0.35, 0.65)
        for mcp, pip, tip in ((5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20)):
            x = 0.2 + mcp / 100
            landmarks[mcp] = point(x, 0.5)
            landmarks[pip] = point(x, 0.35)
            landmarks[tip] = point(x, 0.2)

        self.assertEqual(classify_gesture(landmarks), "FOUR")

    def test_gesture_change_requires_two_matching_detections(self):
        stabilizer = GestureStabilizer()

        self.assertEqual(stabilizer.update("FIST"), "NONE")
        self.assertEqual(stabilizer.update("FIST"), "FIST")
        self.assertEqual(stabilizer.update("PINCH"), "FIST")
        self.assertEqual(stabilizer.update("PINCH"), "PINCH")

    def test_cursor_gesture_activates_without_extra_stabilization_frame(self):
        stabilizer = GestureStabilizer()
        self.assertEqual(stabilizer.update("POINT"), "POINT")

    def test_joint_angle_is_consistent_for_rotated_extended_finger(self):
        mcp = point(0.1, 0.1)
        pip = point(0.2, 0.2)
        tip = point(0.3, 0.3)
        bent_tip = point(0.18, 0.28)

        self.assertGreaterEqual(joint_angle(mcp, pip, tip), 150)
        self.assertLess(joint_angle(mcp, pip, bent_tip), 150)

    def test_pinch_stays_active_until_fingers_separate(self):
        stabilizer = GestureStabilizer()

        self.assertEqual(stabilizer.update("PINCH", 0.2), "NONE")
        self.assertEqual(stabilizer.update("PINCH", 0.2), "PINCH")
        self.assertEqual(stabilizer.update("POINT", 0.4), "PINCH")
        self.assertEqual(stabilizer.update("POINT", 0.7), "POINT")
        self.assertEqual(stabilizer.update("POINT", 0.7), "POINT")

    def test_classifier_recognizes_pinch_as_distinct_from_thumb_pose(self):
        landmarks = [point(0.5, 0.8) for _ in range(21)]
        landmarks[2] = point(0.45, 0.65)
        landmarks[3] = point(0.35, 0.65)
        landmarks[4] = point(0.25, 0.65)
        landmarks[5] = point(0.25, 0.5)
        landmarks[6] = point(0.25, 0.7)
        landmarks[8] = point(0.25, 0.66)
        landmarks[9] = point(0.29, 0.5)
        landmarks[10] = point(0.29, 0.62)
        landmarks[12] = point(0.29, 0.60)
        landmarks[13] = point(0.33, 0.5)
        landmarks[14] = point(0.33, 0.62)
        landmarks[16] = point(0.33, 0.60)
        landmarks[17] = point(0.37, 0.5)
        landmarks[18] = point(0.37, 0.62)
        landmarks[20] = point(0.37, 0.60)

        self.assertEqual(classify_gesture(landmarks), "PINCH")

    def test_classifier_recognizes_touching_thumb_and_straight_index_as_pinch(self):
        landmarks = [point(0.5, 0.8) for _ in range(21)]
        landmarks[2] = point(0.45, 0.65)
        landmarks[3] = point(0.35, 0.4)
        landmarks[4] = point(0.251, 0.2)

        for i, (mcp, pip, tip) in enumerate(
            ((5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20))
        ):
            x = 0.25 + i * 0.04
            landmarks[mcp] = point(x, 0.5)
            landmarks[pip] = point(x, 0.35 if i == 0 else 0.4)
            landmarks[tip] = point(
                0.25 if i == 0 else x,
                0.2 if i == 0 else 0.5,
            )

        self.assertEqual(classify_gesture(landmarks), "PINCH")

    def test_missing_hand_resets_stabilizer_immediately(self):
        stabilizer = GestureStabilizer()
        stabilizer.update("POINT")
        stabilizer.update("POINT")

        self.assertEqual(stabilizer.update("NONE"), "NONE")
        self.assertEqual(stabilizer.update("PINCH"), "NONE")


if __name__ == "__main__":
    unittest.main()
