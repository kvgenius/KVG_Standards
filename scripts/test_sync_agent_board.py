"""Tests for apply_block. Run: python -m unittest scripts/test_sync_agent_board.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sync_agent_board import START, END, apply_block  # noqa: E402

BLOCK = f"{START}\nbody v1\n{END}\n"
BLOCK2 = f"{START}\nbody v2\n{END}\n"


class ApplyBlock(unittest.TestCase):
    def test_empty_file(self):
        self.assertEqual(apply_block("", BLOCK), f"{START}\nbody v1\n{END}\n")

    def test_append_keeps_existing_text(self):
        out = apply_block("# Mine\n\nrules\n", BLOCK)
        self.assertTrue(out.startswith("# Mine\n\nrules\n\n" + START))

    def test_idempotent(self):
        once = apply_block("# Mine\n", BLOCK)
        self.assertEqual(apply_block(once, BLOCK), once)

    def test_refresh_only_touches_markers(self):
        old = f"top\n\n{START}\nOLD\n{END}\n\nbottom\n"
        self.assertEqual(apply_block(old, BLOCK2), f"top\n\n{START}\nbody v2\n{END}\n\nbottom\n")

    def test_crlf_preserved(self):
        old = "a\r\nb\r\n"
        out = apply_block(old, BLOCK)
        self.assertNotIn("\n\n", out.replace("\r\n", ""))
        self.assertTrue(out.startswith(old))
        self.assertEqual(apply_block(out, BLOCK), out)

    def test_malformed(self):
        with self.assertRaises(ValueError):
            apply_block(f"{START}\nno end\n", BLOCK)
        with self.assertRaises(ValueError):
            apply_block(f"{END}\n{START}\n", BLOCK)
        with self.assertRaises(ValueError):
            apply_block(BLOCK + BLOCK, BLOCK)


if __name__ == "__main__":
    unittest.main()
