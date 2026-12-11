# -*- coding: utf-8 -*-
"""الاذاعة بتوصل النص كامل حتى لو فيه ايموجي (🌿): Str بتاع Pyrogram بيقطّع بـ UTF-16 فكان آخر حرف بيضيع."""
import struct
import unittest
from pathlib import Path


def _load():
    path = Path(__file__).resolve().parents[1] / "factory" / "formatcopy.py"
    src = path.read_text(encoding="utf-8").replace("from .app import app as _app", "raise ImportError('skip')")
    ns = {}
    exec(compile(src, str(path), "exec"), ns)
    return ns


def _add(s):
    return "".join("".join(chr(i) for i in struct.unpack("<HH", ch.encode("utf-16le")))
                   if ord(ch) > 0xFFFF else ch for ch in s)


class FakeStr(str):                      # نفس سلوك pyrogram.types.Str في التقطيع
    def __getitem__(self, item):
        return _add(str(self))[item].encode("utf-16", "surrogatepass").decode("utf-16")


class ClipTests(unittest.TestCase):
    def test_pyrogram_str_keeps_last_chars(self):
        clip = _load()["clip"]
        for text in ("مصنع ميوزك و حمايه ✨🌿\n\n@SourceNava_bot", "🌿🌿🌿 end", "plain text"):
            out, _ = clip(FakeStr(text), [], 4096)
            self.assertEqual(out, text)

    def test_limit_counts_utf16_units(self):
        clip = _load()["clip"]
        out, ents = clip("🌿" * 10, [{"type": "bold", "offset": 0, "length": 20}], 7)
        self.assertEqual(out, "🌿" * 3)
        self.assertEqual(ents[0]["length"], 6)


if __name__ == "__main__":
    unittest.main()
