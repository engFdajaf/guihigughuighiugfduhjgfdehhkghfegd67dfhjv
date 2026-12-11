"""No duplicate reply keywords across normal / random / global / global-random replies."""
import os, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "bot", "parts", "30_reply_dedup.py")
H = "H"  # hmshelp


class FakeR:
    def __init__(self): self.kv, self.sets = {}, {}
    def get(self, k): return self.kv.get(k)
    def set(self, k, v, ex=None, nx=False, **kw):
        if nx and k in self.kv: return False
        self.kv[k] = str(v); return True
    def delete(self, *ks):
        for k in ks: self.kv.pop(k, None); self.sets.pop(k, None)
    def smembers(self, k): return set(self.sets.get(k, ()))
    def sadd(self, k, *v): self.sets.setdefault(k, set()).update(v)


class Txt(str):
    @property
    def html(self): return str(self)


class Msg:
    def __init__(self, uid, text=None, cid=-100):
        self.from_user = type("U", (), {"id": uid})()
        self.chat = type("C", (), {"id": cid})()
        self.text = Txt(text) if text is not None else None
        self.replies = []
    def reply(self, t, **kw): self.replies.append(t)


def make():
    r = FakeR()
    ns = {"hmshelp": H, "r": r, "filters": type("F", (), {"group": 1})(),
          "app": type("A", (), {"on_message": staticmethod(lambda *a, **k: (lambda f: f))})(),
          "devp_pls": lambda u, c: True, "dev2_pls": lambda u, c: True, "admin_pls": lambda u, c: True}
    exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), ns)
    return ns, r


def start(r, uid, flag, cid=-100): r.kv[f"{cid}:{flag}:{uid}{H}"] = "1"


class T(unittest.TestCase):
    def test_normal_keyword_blocked_when_normal_exists(self):
        ns, r = make(); r.kv[f"جوكر:filterInfo:-100{H}"] = "x"
        start(r, 1, "addFilter"); m = Msg(1, "جوكر")
        self.assertTrue(ns["rd_guard"](None, m)); self.assertIn("مسبقًا", m.replies[0])
        self.assertIsNone(r.get(f"-100:addFilter:1{H}"))

    def test_normal_blocked_by_random_global_and_building(self):
        for key in (f"جوكر:randomFilter:-100{H}", f"جوكر:filterInfo:{H}", f"جوكر:randomFilter:{H}"):
            ns, r = make(); r.kv[key] = "1"; start(r, 1, "addFilter")
            self.assertTrue(ns["rd_guard"](None, Msg(1, "جوكر")), key)
        ns, r = make(); r.sets[f"جوكر:randomfilter:-100{H}"] = {"a"}; start(r, 1, "addFilter")
        self.assertTrue(ns["rd_guard"](None, Msg(1, "جوكر")))

    def test_free_keyword_passes_and_claims(self):
        ns, r = make(); start(r, 1, "addFilter")
        self.assertFalse(ns["rd_guard"](None, Msg(1, "جوكر")))
        self.assertEqual(r.get(f"جوكر:replyOwner:-100{H}"), "1")

    def test_two_admins_same_keyword_second_blocked(self):
        ns, r = make(); start(r, 1, "addFilter"); start(r, 2, "addFilter")
        self.assertFalse(ns["rd_guard"](None, Msg(1, "جوكر")))
        self.assertTrue(ns["rd_guard"](None, Msg(2, "جوكر")))

    def test_content_step_rechecks_race(self):
        ns, r = make(); r.kv[f"-100:addFilter2:2{H}"] = "جوكر"
        r.kv[f"جوكر:filterInfo:-100{H}"] = "done by someone else"
        m = Msg(2, "جوكر نايم"); self.assertTrue(ns["rd_guard"](None, m))
        self.assertIsNone(r.get(f"-100:addFilter2:2{H}"))

    def test_content_step_ok_releases_marker(self):
        ns, r = make(); start(r, 1, "addFilter"); ns["rd_guard"](None, Msg(1, "جوكر"))
        r.kv[f"-100:addFilter2:1{H}"] = "جوكر"; r.delete(f"-100:addFilter:1{H}")
        self.assertFalse(ns["rd_guard"](None, Msg(1, "جوكر نايم")))
        self.assertIsNone(r.get(f"جوكر:replyOwner:-100{H}"))

    def test_global_blocked_and_group_blocked_by_global(self):
        ns, r = make(); r.kv[f"جوكر:filterInfo:{H}"] = "x"; start(r, 1, "addFilterG")
        self.assertTrue(ns["rd_guard"](None, Msg(1, "جوكر")))
        ns, r = make(); r.kv[f"جوكر:filterInfo:-100{H}"] = "x"; start(r, 1, "addFilterRG")
        self.assertTrue(ns["rd_guard"](None, Msg(1, "جوكر")))

    def test_random_flow_and_duplicate_answer(self):
        ns, r = make(); start(r, 1, "addFilterR")
        self.assertFalse(ns["rd_guard"](None, Msg(1, "جوكر")))
        r.delete(f"-100:addFilterR:1{H}"); r.kv[f"-100:addFilterR2:1{H}"] = "جوكر"
        self.assertFalse(ns["rd_guard"](None, Msg(1, "اجابة 1")))   # own answers don't block
        r.sadd(f"جوكر:randomfilter:-100{H}", "اجابة 1")
        m = Msg(1, "اجابة 1"); self.assertTrue(ns["rd_guard"](None, m))  # same answer twice
        self.assertFalse(ns["rd_guard"](None, Msg(1, "تم")))
        self.assertIsNone(r.get(f"جوكر:replyOwner:-100{H}"))

    def test_random_second_builder_blocked(self):
        ns, r = make(); start(r, 1, "addFilterR"); start(r, 2, "addFilterR")
        self.assertFalse(ns["rd_guard"](None, Msg(1, "جوكر")))
        self.assertTrue(ns["rd_guard"](None, Msg(2, "جوكر")))

    def test_cancel_passes_through_and_releases(self):
        ns, r = make(); start(r, 1, "addFilter"); ns["rd_guard"](None, Msg(1, "جوكر"))
        r.delete(f"-100:addFilter:1{H}"); r.kv[f"-100:addFilter2:1{H}"] = "جوكر"
        self.assertFalse(ns["rd_guard"](None, Msg(1, "الغاء")))
        self.assertIsNone(r.get(f"جوكر:replyOwner:-100{H}"))

    def test_no_pending_state_is_ignored(self):
        ns, r = make(); r.kv[f"جوكر:filterInfo:-100{H}"] = "x"
        self.assertFalse(ns["rd_guard"](None, Msg(1, "جوكر")))


if __name__ == "__main__":
    unittest.main()
