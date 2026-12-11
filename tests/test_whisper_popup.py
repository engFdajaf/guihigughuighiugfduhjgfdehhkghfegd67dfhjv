import asyncio
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

PART = Path(__file__).resolve().parents[1] / "bot" / "parts"


class FakeDB(dict):
    def set(self, k, v):
        self[k] = v

    def delete(self, k):
        self.pop(k, None)


class FakeApp:
    def __getattr__(self, name):
        return lambda *a, **k: (lambda fn: fn)


def build(dev=False):
    sent = []

    class C:
        me = NS(username="mybot")

        async def send_message(self, chat, text, **kw):
            sent.append((chat, text))
    ns = {"app": FakeApp(), "filters": NS(regex=lambda x: x), "wsdb": FakeDB(), "PROGRAMMER_ID": 1,
          "dev_pls": lambda u, c: dev, "enums": NS(ParseMode=NS(MARKDOWN="md"))}
    exec(compile((PART / "71_whisper_popup.py").read_text(encoding="utf-8"), "71", "exec"), ns)
    ns["C"], ns["sent"] = C(), sent
    return ns


def query(data, uid):
    out = {"answers": [], "deleted": False, "stopped": False}

    async def answer(*a, **k):
        out["answers"].append((a, k))

    async def delete():
        out["deleted"] = True
    q = NS(data=data, from_user=NS(id=uid, first_name="x"), answer=answer,
           message=NS(chat=NS(id=-100), delete=delete))
    q.stop_propagation = lambda: out.__setitem__("stopped", True)
    return q, out


class WhisperPopup(unittest.TestCase):
    def run_cb(self, ns, data, uid):
        q, out = query(data, uid)
        asyncio.run(ns["jk_hms_callback"](ns["C"], q))
        return out

    def test_recipient_sees_popup_with_text(self):
        ns = build()
        ns["wsdb"]["hms-a1"] = {"to": 5, "from": 6, "text": "<b>بحبك</b>", "plain": "بحبك"}
        out = self.run_cb(ns, "jkhms_open:a1", 5)
        (args, kw), = out["answers"]
        self.assertEqual(args[0], "بحبك")
        self.assertTrue(kw["show_alert"])
        self.assertTrue(out["stopped"])

    def test_old_whisper_without_plain_is_stripped(self):
        ns = build()
        ns["wsdb"]["hms-a2"] = {"to": 5, "from": 6, "text": "<b>هلا</b> &amp; مرحبا"}
        out = self.run_cb(ns, "jkhms_open:a2", 6)
        self.assertEqual(out["answers"][0][0][0], "هلا & مرحبا")

    def test_stranger_is_refused_and_owners_are_told(self):
        ns = build()
        ns["wsdb"]["hms-a3"] = {"to": 5, "from": 6, "plain": "سر"}
        out = self.run_cb(ns, "jkhms_open:a3", 99)
        self.assertNotEqual(out["answers"][0][0][0], "سر")
        self.assertEqual(sorted(c for c, _ in ns["sent"]), [5, 6])
        self.run_cb(ns, "jkhms_open:a3", 99)          # second try: no repeat notification
        self.assertEqual(len(ns["sent"]), 2)

    def test_long_or_media_whisper_opens_private_chat(self):
        ns = build()
        ns["wsdb"]["hms-a4"] = {"to": 5, "from": 6, "plain": "ا" * 201}
        ns["wsdb"]["hms-a5"] = {"to": 5, "from": 6, "file": "FILE"}
        for hid in ("a4", "a5"):
            out = self.run_cb(ns, f"jkhms_open:{hid}", 5)
            self.assertEqual(out["answers"][0][1], {"url": f"t.me/mybot?start=openhms{hid}"})

    def test_delete_by_recipient_sender_and_dev_only(self):
        ns = build()
        for uid, ok in ((5, True), (6, True), (99, False)):
            ns["wsdb"]["hms-d"] = {"to": 5, "from": 6, "plain": "x"}
            out = self.run_cb(ns, "jkhms_del:d", uid)
            self.assertEqual(out["deleted"], ok, uid)
            self.assertEqual("hms-d" in ns["wsdb"], not ok, uid)
        ns = build(dev=True)
        ns["wsdb"]["hms-d"] = {"to": 5, "from": 6, "plain": "x"}
        self.assertTrue(self.run_cb(ns, "jkhms_del:d", 99)["deleted"])

    def test_expired(self):
        out = self.run_cb(build(), "jkhms_open:zz", 5)
        self.assertTrue(out["answers"][0][1]["show_alert"])


class SourceWiring(unittest.TestCase):
    def test_group_flow_uses_new_buttons(self):
        mod = (PART / "03_moderation.py").read_text(encoding="utf-8")
        self.assertIn("اضغط لإرسال الهمسه ♥", mod)
        self.assertIn('"target":m .reply_to_message .id', mod)
        priv = (PART / "09_mute_whisper.py").read_text(encoding="utf-8")
        for needle in ("jkhms_open:", "jkhms_del:", "وصلتك همسه جديده من", "فتح الهمسه", "حذف الهمسه"):
            self.assertIn(needle, priv)


if __name__ == "__main__":
    unittest.main()
