import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class FakeR:
    def __init__(self): self.kv = {}
    def get(self, k): return self.kv.get(k)
    def set(self, k, v, ex=None): self.kv[k] = v
    def delete(self, k): self.kv.pop(k, None)

def load(fail_send=False):
    r = FakeR(); log = []
    nid = [100]
    def send(chat, text):
        if fail_send: raise RuntimeError("Forbidden")
        nid[0] += 1; log.append(("send", chat, text, nid[0])); return types.SimpleNamespace(id=nid[0])
    app = types.SimpleNamespace(send_message=send,
                                pin_chat_message=lambda chat, mid, disable_notification=False: log.append(("pin", chat, mid)),
                                delete_messages=lambda chat, mid: log.append(("del", chat, mid)))
    ns = {"r": r, "hmshelp": "H", "app": app, "jk_owner_id": lambda: 42}
    src = open(os.path.join(ROOT, "bot/parts/54_no_assistant_notice.py"), encoding="utf-8").read()
    src = src.replace("_na_th.Thread(target=_jk54_loop, daemon=True).start()", "")
    exec(compile(src, "54", "exec"), ns)
    return ns, r, log

TEXT = "- مافيش حساب مساعد في البوت اضف حساب مساعد الان ⚠️"

class Notice(unittest.TestCase):
    def test_hourly_pinned_and_replaced(self):
        ns, r, log = load()
        self.assertEqual(ns["jk54_tick"](10_000), "sent")
        self.assertEqual(log[:2], [("send", 42, TEXT, 101), ("pin", 42, 101)])
        self.assertEqual(ns["jk54_tick"](10_000 + 3599), "wait")
        self.assertEqual(ns["jk54_tick"](10_000 + 3600), "sent")
        self.assertIn(("pin", 42, 102), log); self.assertIn(("del", 42, 101), log)     # old one removed, new one pinned
        self.assertEqual(r.get("H:NoAssistNoticeMsg"), "42|102")

    def test_restart_does_not_repeat_early(self):
        ns, r, log = load(); ns["jk54_tick"](50_000)
        ns2, _, log2 = load(); ns2["r"].kv.update(r.kv)
        self.assertEqual(ns2["jk54_tick"](50_000 + 600), "wait"); self.assertEqual(log2, [])

    def test_linking_removes_pinned_notice_and_stops(self):
        ns, r, log = load(); ns["jk54_tick"](10_000)
        r.set("H:AssistSession", "sess")
        self.assertEqual(ns["jk54_tick"](10_000 + 7200), "linked")
        self.assertIn(("del", 42, 101), log); self.assertIsNone(r.get("H:NoAssistNoticeMsg"))
        n = len(log); self.assertEqual(ns["jk54_tick"](10_000 + 20_000), "linked"); self.assertEqual(len(log), n)
        r.delete("H:AssistSession")                                                     # unlinked later: notice returns
        self.assertEqual(ns["jk54_tick"](10_000 + 20_000), "sent")

    def test_failed_send_retries_in_five_minutes(self):
        ns, r, log = load(fail_send=True)
        self.assertEqual(ns["jk54_tick"](10_000), "failed")
        self.assertEqual(ns["jk54_tick"](10_000 + 299), "wait")
        self.assertEqual(ns["jk54_tick"](10_000 + 300), "failed")

if __name__ == "__main__":
    unittest.main()
