"""Small synthetic controls for the log and trace readers. No game data is needed."""
import io
import unittest

from compare_traces import HEADER, EVENT, compare
from summarize_log import summarize


def frame(host, minute=1400, sequence=1, phase=1, seed=9, marker=0xC2,
          cargo=None, ordinal=1, order=0, late=0, overflow=0):
    events = [EVENT.pack(1, 10, 20, 30, 0, 0, 0, 0)]
    if cargo is not None:
        events.append(EVENT.pack(24, cargo, 0, 45, 0, 1, ordinal, 0))
    if order:
        events.append(EVENT.pack(10, order, 0, minute - late, 0, 0, 0, 0))
    events.append(EVENT.pack(29, 0, 0, 0, 15, 16, (marker << 24) + int(host), 0))
    events.append(EVENT.pack(5, 10, 20, 30, 0, 0, int(bool(order)), 0))
    size = HEADER.size + len(events) * EVENT.size
    return HEADER.pack(b"GRT1376A", 0x10007, size, minute, phase, sequence, overflow,
                       seed, 168 if host else 8, 0, 25, int(host), 0, 8064, 0) + b"".join(events)


def paired(a, b):
    return compare(io.BytesIO(a), io.BytesIO(b))


class TraceTests(unittest.TestCase):
    def test_local_fields_do_not_count_as_cargo(self):
        z = paired(frame(True, cargo=7), frame(False, cargo=7, ordinal=8))
        self.assertEqual(z["comparisons"]["cargo_links"]["different_frames"], 0)
        self.assertEqual(z["first_unequal_cargo_frame_excess"], [])

    def test_only_host_early(self):
        z = paired(frame(True, cargo=9), frame(False))
        self.assertEqual(z["comparisons"]["cargo_links"]["first_minute"], 1400)
        self.assertEqual(z["first_unequal_cargo_frame_excess"], [
            {"side": "host", "unit": "0x00000009", "carrier": "0x0000002D", "count": 1}])

    def test_order_shift(self):
        z = paired(frame(True, order=42), frame(False, order=42, late=1))
        self.assertEqual(z["orders_off_due_minute"], [0, 1])
        self.assertEqual(z["comparisons"]["orders"]["different_frames"], 1)

    def test_daily_then_minute(self):
        def sample(role):
            return frame(role, minute=1440, phase=2) + frame(role, minute=1440, sequence=2)
        z = paired(sample(True), sample(False))
        self.assertEqual((z["daily_frames"], z["minute_frames"]), (1, 1))

    def test_wrong_seat_seed_marker_gap_truncation_or_flag(self):
        host, guest = frame(True), frame(False)
        for bad in (host, b"", guest[:-1], guest[:-50], guest+b"partial", frame(False, seed=8),
                    frame(False, sequence=2), frame(False, minute=1401), frame(False, marker=0xC3),
                    frame(False, overflow=1), guest + frame(False, minute=1401, sequence=2)):
            with self.subTest(length=len(bad)), self.assertRaises(ValueError):
                paired(host, bad)


class LogTests(unittest.TestCase):
    def test_counts_by_peer(self):
        text = b"""SRLOG: End of Turn 1
SRLOG: MP Sync Check Passed - From Player 8, Type 2
SRLOG: MP Sync Check Passed - From Player 8, Type 3
SRLOG: End of Turn 3
SRLOG: MP Sync Check Passed - From Player 9, Type 3
SRLOG: Sync Error - From Player 9, Type 2
SRLOG: Sync Error - From Player 8, Type 3
SRLOG: Sync Error - unspecified
"""
        self.assertEqual(list(summarize(text.splitlines(), 8)),
                         [(1, 8, 1, 1, 0, 0), (3, 8, 0, 0, 1, 1)])

    def test_incomplete_or_concatenated(self):
        for text in (b"", b"SRLOG: Sync Error", b"SRLOG: End of Turn 1\nSRLOG: Log On.",
                     b"SRLOG: End of Turn 2\nSRLOG: End of Turn 1"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                list(summarize(text.splitlines(), 8))


if __name__ == "__main__":
    unittest.main()
