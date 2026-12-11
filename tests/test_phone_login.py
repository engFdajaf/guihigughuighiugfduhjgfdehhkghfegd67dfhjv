import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from factory import phonelogin as pl  # noqa: E402


class PhoneLoginTests(unittest.TestCase):
    def test_normalize_any_country(self):
        cases = {
            "01012345678": "+201012345678", "+201012345678": "+201012345678", "+2001012345678": "+201012345678",
            "00201012345678": "+201012345678", "٠١٠١٢٣٤٥٦٧٨": "+201012345678", "+1 (415) 555-2671": "+14155552671",
            "0096650 123 4567": "+966501234567", "966501234567": "+966501234567",
        }
        for src, want in cases.items():
            self.assertEqual(pl.normalize_phone(src), want, src)

    def test_describe_and_resend_words(self):
        app = NS(type=NS(name="APP"), next_type=NS(name="SMS"))
        how, nxt = pl.describe_sent(app)
        self.assertIn("777000", how)
        self.assertTrue(nxt)
        self.assertFalse(pl.describe_sent(NS(type=NS(name="SMS"), next_type=None))[1])
        self.assertTrue(pl.is_resend(" ارسال "))
        self.assertFalse(pl.is_resend("12345"))


if __name__ == "__main__":
    unittest.main()
