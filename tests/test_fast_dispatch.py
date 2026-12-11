import asyncio, inspect, os, re, sys, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def stub_pyrogram():
    """نسخة مصغرة من pyrogram 2.0.x: نفس شكل Handler.check والفلاتر المركّبة (كل فلتر sync = hop في الـexecutor)."""
    for n in [k for k in sys.modules if k == "pyrogram" or k.startswith("pyrogram.")]:
        del sys.modules[n]
    hops = {"n": 0}

    class Filter:
        async def __call__(self, client, update): raise NotImplementedError
        def __invert__(self): return InvertFilter(self)
        def __and__(self, other): return AndFilter(self, other)
        def __or__(self, other): return OrFilter(self, other)

    async def run(f, client, update):
        if inspect.iscoroutinefunction(f.__call__):
            return await f(client, update)
        hops["n"] += 1
        return await asyncio.get_running_loop().run_in_executor(None, f, client, update)

    class InvertFilter(Filter):
        def __init__(self, base): self.base = base
        async def __call__(self, client, update): return not await run(self.base, client, update)

    class AndFilter(Filter):
        def __init__(self, base, other): self.base, self.other = base, other
        async def __call__(self, client, update):
            x = await run(self.base, client, update)
            if not x: return False
            return x and await run(self.other, client, update)

    class OrFilter(Filter):
        def __init__(self, base, other): self.base, self.other = base, other
        async def __call__(self, client, update):
            x = await run(self.base, client, update)
            if x: return True
            return x or await run(self.other, client, update)

    def create(func):
        return type("F", (Filter,), {"__call__": func})()

    f = types.ModuleType("pyrogram.filters")
    f.Filter, f.AndFilter, f.OrFilter, f.InvertFilter = Filter, AndFilter, OrFilter, InvertFilter
    f.text = create(lambda _, __, m: bool(m.text))
    f.group = create(lambda _, __, m: m.chat.type == "group")
    f.regex = lambda pat: create(lambda _, __, m: bool(m.text and re.search(pat, m.text)))

    class Handler:
        def __init__(self, callback, filters=None): self.callback, self.filters = callback, filters
        async def check(self, client, update):
            if callable(self.filters):
                return await run(self.filters, client, update)
            return True

    hm = types.ModuleType("pyrogram.handlers"); hm.__path__ = []
    hh = types.ModuleType("pyrogram.handlers.handler"); hh.Handler = Handler
    p = types.ModuleType("pyrogram"); p.__path__ = []; p.filters = f
    sys.modules.update({"pyrogram": p, "pyrogram.filters": f, "pyrogram.handlers": hm, "pyrogram.handlers.handler": hh})
    return f, Handler, hops


def install():
    f, H, hops = stub_pyrogram()
    g = {}
    src = open(os.path.join(ROOT, "bot/parts/77_fast_dispatch.py"), encoding="utf-8").read()
    exec(compile(src, "77_fast_dispatch.py", "exec"), g)
    return f, H, hops, g


def check(H, flt, text, ctype="group"):
    m = types.SimpleNamespace(text=text, chat=types.SimpleNamespace(type=ctype))
    return asyncio.new_event_loop().run_until_complete(H(lambda *a: None, flt).check(types.SimpleNamespace(), m))


class FastDispatch(unittest.TestCase):
    def test_installs_and_removes_thread_hops(self):
        f, H, hops, g = install()
        self.assertTrue(g["JK77_STATE"]["on"], g["JK77_STATE"])
        hops["n"] = 0
        flt = (f.group & f.text) | (f.regex("^x") & ~f.text)
        self.assertTrue(check(H, flt, "hello"))
        self.assertEqual(hops["n"], 0)

    def test_same_results_as_original(self):
        f, H, hops, g = install()
        cases = [("hello", "group"), ("", "group"), ("hello", "private"), ("xyz", "private")]
        flts = [f.group & f.text, f.group | f.regex("^x"), ~f.group & f.text, f.regex("^h") & f.group]
        got = [[check(H, fl, t, c) for fl in flts] for t, c in cases]
        want = [[(t and c == "group") and True or False, c == "group" or t.startswith("x"),
                 (c != "group") and bool(t), t.startswith("h") and c == "group"] for t, c in cases]
        want = [[bool(x) for x in row] for row in want]
        self.assertEqual(got, want)

    def test_async_filter_is_awaited(self):
        f, H, hops, g = install()
        async def af(_, __, m): return m.text == "ok"
        flt = f.group & f.create(af) if hasattr(f, "create") else f.group & type("A", (f.Filter,), {"__call__": af})()
        self.assertTrue(check(H, flt, "ok")); self.assertFalse(check(H, flt, "no"))

    def test_kill_switch(self):
        os.environ["JK_FAST_DISPATCH"] = "0"
        try:
            f, H, hops, g = install()
            self.assertFalse(g["JK77_STATE"]["on"])
        finally:
            os.environ.pop("JK_FAST_DISPATCH")

    def test_missing_pyrogram_pieces_do_not_crash(self):
        f, H, hops = stub_pyrogram()
        del f.OrFilter
        g = {}
        exec(compile(open(os.path.join(ROOT, "bot/parts/77_fast_dispatch.py"), encoding="utf-8").read(), "p", "exec"), g)
        self.assertFalse(g["JK77_STATE"]["on"])


if __name__ == "__main__":
    unittest.main()
