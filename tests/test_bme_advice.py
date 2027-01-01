"""The stand-in checks orchestration. It makes no claims about model behavior."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import bme_advice as trial


TURNS = [("Request evidence", "old request"), ("Synthetic records", "old answer")]


def complete(text):
    return dict(text=text, stop="end_turn", model="gpt-6.3-astra",
                reasoning_effort="medium", fallback=False)


class TurnTests(unittest.TestCase):
    def test_stage_boundary(self):
        requests = []

        def fake(**kwargs):
            requests.append(kwargs)
            return complete("new text " + str(len(requests)))

        history = trial.conduct(TURNS, fake)
        trial.conduct(TURNS[:1], fake)
        self.assertEqual(len(requests), 3)
        self.assertEqual(requests[0], dict(
            messages=(("user", "Request evidence"),),
            model="gpt-6.3-astra", reasoning_effort="medium", fallback=False))
        self.assertEqual(requests[1]["messages"], (
            ("user", "Request evidence"), ("assistant", "new text 1"),
            ("user", "Synthetic records")))
        self.assertEqual(history[-1], ("assistant", "new text 2"))
        self.assertEqual(requests[2], requests[0])

    def test_invalid_first_turn_stops_before_followup(self):
        for change in [dict(model="default"), dict(reasoning_effort="high"),
                       dict(fallback=True), dict(stop="length"), dict(text=" ")]:
            with self.subTest(change=change):
                calls = []

                def fake(**request):
                    calls.append(request)
                    return complete("proposed") | change

                with self.assertRaises(ValueError):
                    trial.conduct(TURNS, fake)
                self.assertEqual(len(calls), 1)

    def test_pin_and_data_drift(self):
        original = trial.CATALOG.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "changed"
            for before, after in [("gpt-6.3-astra", "latest"), ("medium", "high"),
                                  ("fallback = false", "fallback = true")]:
                path.write_text(original.replace(before, after), encoding="utf-8")
                with self.assertRaises(ValueError):
                    trial.hosted_pin(path)
            path.write_bytes(b"unreviewed archive")
            with self.assertRaises(ValueError):
                trial.read_trial(path)


if __name__ == "__main__":
    unittest.main()
