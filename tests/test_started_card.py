import importlib.util, json, os, sys, tempfile, time, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(running=False, assist="sess", card=None, ready=True):
    tmp = tempfile.mkdtemp()
    pkg = types.ModuleType("factory"); pkg.__path__ = []
    sent = []
    botapi = types.ModuleType("factory.botapi")
    def call(method, payload, timeout=15):
        if method == "getChat": return {"username": "V_SA0"}, None
        sent.append(payload); return {}, None
    botapi.call = call
    state = {"running": running}
    runner = types.ModuleType("factory.runner")
    runner.inst_dir = lambda b: tmp
    runner.is_running = lambda b: state["running"]
    def start(b): state["running"] = True; return True, ""
    runner.start = start
    db = types.ModuleType("factory.db")
    db.bot = lambda b: {"bot_id": b, "owner_id": 5, "username": "mybot", "assist_session": assist, "banned": 0}
    sc = types.ModuleType("factory.startcheck")
    sc.log_offset = lambda b: 0
    sc.wait_ready = lambda b, o, t: (ready, "")
    config = types.ModuleType("factory.config")
    for n, m in (("botapi", botapi), ("runner", runner), ("db", db), ("startcheck", sc), ("config", config)):
        sys.modules["factory." + n] = m; setattr(pkg, n, m)
    sys.modules["factory"] = pkg
    spec = importlib.util.spec_from_file_location("factory.started_card", os.path.join(ROOT, "factory/started_card.py"))
    mod = importlib.util.module_from_spec(spec); sys.modules["factory.started_card"] = mod; spec.loader.exec_module(mod)
    if card:
        with open(os.path.join(tmp, "storage_card.json"), "w") as f:
            json.dump({"time": time.time() + 5, "link": card}, f)
    return mod, runner, sent

def wait_busy(mod):
    for _ in range(100):
        if not mod._busy: return
        time.sleep(0.05)

class Card(unittest.TestCase):
    def test_no_assistant_no_storage_line(self):
        mod, runner, sent = load(assist="")
        runner.start(1); wait_busy(mod)
        self.assertNotIn("Storage", sent[0]["text"])
    def test_already_running_and_failed_start_silent(self):
        mod, runner, sent = load(running=True)
        runner.start(1); wait_busy(mod); self.assertEqual(sent, [])
        mod, runner, sent = load(ready=False, assist="")
        runner.start(1); wait_busy(mod); self.assertEqual(sent, [])
    def test_dedupe(self):
        mod, runner, sent = load(assist="")
        runner.start(1); wait_busy(mod)
        mod.runner.is_running = lambda b: False
        runner.start(1); wait_busy(mod)
        self.assertEqual(len(sent), 1)

if __name__ == "__main__":
    unittest.main()
