import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src import dispatch, state
from src.config import (
    CURSOR_WORKSPACE_MAX, CURSOR_WORKSPACE_MIN, SCREEN_W, SCREEN_H
)
from src.helpers import lerp


class DispatchClickTests(unittest.TestCase):
    def setUp(self):
        state.last_click_time = 0.0
        state.two_finger_active = False
        state.four_finger_active = False
        state.idx_ring_active = False
        state.pinch_prev_ratio = None
        state.volume_gesture_active = None
        state.last_volume_time = 0.0

    def tearDown(self):
        state.two_finger_active = False
        state.four_finger_active = False
        state.idx_ring_active = False
        state.pinch_prev_ratio = None
        state.volume_gesture_active = None

    @patch("src.dispatch.pyautogui.click")
    def test_held_two_finger_gesture_clicks_once_until_release(self, click):
        clock = [10.0]
        with patch("src.dispatch.time.monotonic", side_effect=lambda: clock[0]):
            dispatch.dispatch("TWO", [])
            dispatch.dispatch("TWO", [])
            dispatch.dispatch("UNKNOWN", [])
            clock[0] = 11.0
            dispatch.dispatch("TWO", [])

        self.assertEqual(click.call_count, 2)

    @patch("src.dispatch.pyautogui.doubleClick")
    def test_held_four_finger_gesture_double_clicks_once_until_release(self, double_click):
        clock = [10.0]
        with patch("src.dispatch.time.monotonic", side_effect=lambda: clock[0]):
            dispatch.dispatch("FOUR", [])
            dispatch.dispatch("FOUR", [])
            dispatch.dispatch("UNKNOWN", [])
            clock[0] = 11.0
            dispatch.dispatch("FOUR", [])

        self.assertEqual(double_click.call_count, 2)

    @patch("src.dispatch.confirm_gesture", return_value=True)
    @patch("src.dispatch.win_maximise")
    def test_held_index_ring_gesture_maximises_window(self, maximise, _confirm):
        state.last_app_time = 0.0
        with patch(
            "src.dispatch.time.monotonic",
            side_effect=[10.0, 10.0, 12.1, 12.1],
        ):
            dispatch.dispatch("IDX_RING", [])
            dispatch.dispatch("IDX_RING", [])

        maximise.assert_called_once()

    @patch("src.dispatch.zoom_in")
    @patch("src.dispatch.zoom_out")
    def test_pinching_in_and_out_changes_zoom(self, zoom_out, zoom_in):
        landmarks = [SimpleNamespace(x=0.0, y=0.0) for _ in range(21)]
        landmarks[5] = SimpleNamespace(x=0.0, y=0.0)
        landmarks[17] = SimpleNamespace(x=1.0, y=0.0)
        landmarks[4] = SimpleNamespace(x=0.2, y=0.0)
        landmarks[8] = SimpleNamespace(x=0.3, y=0.0)

        dispatch.dispatch("PINCH", landmarks)
        landmarks[8] = SimpleNamespace(x=0.55, y=0.0)
        dispatch.dispatch("PINCH", landmarks)
        landmarks[8] = SimpleNamespace(x=0.3, y=0.0)
        dispatch.dispatch("PINCH", landmarks)

        zoom_in.assert_called_once()
        zoom_out.assert_called_once()

    @patch("src.dispatch.volume_down")
    @patch("src.dispatch.volume_up")
    @patch("src.dispatch.time.monotonic")
    def test_thumb_volume_repeats_while_held_and_stops_when_released(
        self, clock, volume_up, volume_down
    ):
        current_time = [10.0]
        clock.side_effect = lambda: current_time[0]
        dispatch.dispatch("THUMB_UP", [])
        current_time[0] = 10.1
        dispatch.dispatch("THUMB_UP", [])
        current_time[0] = 10.2
        dispatch.dispatch("THUMB_UP", [])
        current_time[0] = 10.21
        dispatch.dispatch("THUMB_DOWN", [])
        current_time[0] = 10.42
        dispatch.dispatch("THUMB_DOWN", [])
        dispatch.dispatch("UNKNOWN", [])
        current_time[0] = 10.7
        dispatch.dispatch("UNKNOWN", [])
        current_time[0] = 10.8
        dispatch.dispatch("THUMB_UP", [])

        self.assertEqual(volume_up.call_count, 3)
        self.assertEqual(volume_down.call_count, 2)

    def test_only_palm_to_fist_transition_is_detected(self):
        state.prev_gesture = "NONE"
        state.prev_gesture_t = 0.0
        with patch("src.dispatch.time.monotonic", side_effect=[1.0, 1.5, 2.0, 2.5]):
            self.assertIsNone(dispatch.check_transition("FIST"))
            self.assertIsNone(dispatch.check_transition("PALM"))
            self.assertEqual(dispatch.check_transition("FIST"), "PALM_TO_FIST")
            self.assertIsNone(dispatch.check_transition("PALM"))

    @patch("src.dispatch.pyautogui.moveTo")
    @patch("src.dispatch.time.monotonic", return_value=10.0)
    def test_cursor_moves_responsively_toward_finger(self, _clock, move_to):
        state.cursor_x = SCREEN_W * 0.5
        state.cursor_y = 0
        state.cursor_last_update = None
        landmarks = [SimpleNamespace(x=0.0, y=0.0) for _ in range(9)]
        landmarks[8] = SimpleNamespace(x=0.75, y=0.5)

        dispatch.dispatch_cursor(landmarks)

        mapped_x, _ = dispatch.map_cursor_position(0.75, 0.5)
        self.assertAlmostEqual(state.cursor_x, lerp(SCREEN_W * 0.5, mapped_x, 0.55))
        move_to.assert_called_once()

    def test_cursor_workspace_maps_to_all_screen_edges(self):
        self.assertEqual(
            dispatch.map_cursor_position(CURSOR_WORKSPACE_MIN, CURSOR_WORKSPACE_MIN),
            (0.0, 0.0),
        )
        self.assertEqual(
            dispatch.map_cursor_position(CURSOR_WORKSPACE_MAX, CURSOR_WORKSPACE_MAX),
            (SCREEN_W - 1, SCREEN_H - 1),
        )
        self.assertEqual(dispatch.map_cursor_position(0.0, 0.0), (0.0, 0.0))

    @patch("src.dispatch.pyautogui.moveTo")
    @patch("src.dispatch.time.monotonic", return_value=10.0)
    def test_cursor_snaps_to_screen_corners_inside_camera_frame(self, _clock, move_to):
        state.cursor_last_update = None
        landmarks = [SimpleNamespace(x=0.0, y=0.0) for _ in range(9)]
        landmarks[8] = SimpleNamespace(
            x=CURSOR_WORKSPACE_MIN, y=CURSOR_WORKSPACE_MIN
        )
        dispatch.dispatch_cursor(landmarks)
        self.assertEqual((state.cursor_x, state.cursor_y), (0.0, 0.0))

        landmarks[8] = SimpleNamespace(
            x=CURSOR_WORKSPACE_MAX, y=CURSOR_WORKSPACE_MAX
        )
        dispatch.dispatch_cursor(landmarks)
        self.assertEqual((state.cursor_x, state.cursor_y), (SCREEN_W - 1, SCREEN_H - 1))
        self.assertEqual(move_to.call_count, 2)


if __name__ == "__main__":
    unittest.main()
