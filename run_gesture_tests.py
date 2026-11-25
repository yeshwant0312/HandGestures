"""Run the requested gesture tests and print/save their readable results."""

import io
import sys
import unittest
from pathlib import Path


def main():
    suite = unittest.TestSuite()
    loader = unittest.defaultTestLoader
    for module_name in (
        "tests.test_gesture_stability",
        "tests.test_dispatch_click",
    ):
        suite.addTests(loader.loadTestsFromName(module_name))

    output = io.StringIO()
    result = unittest.TextTestRunner(stream=output, verbosity=2).run(suite)
    results_text = output.getvalue()
    results_path = Path(__file__).with_name("gesture_test_results.txt")
    results_path.write_text(results_text, encoding="utf-8")
    print(results_text, end="")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
