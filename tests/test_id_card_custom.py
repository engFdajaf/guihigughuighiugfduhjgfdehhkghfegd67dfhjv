import os, re, types, unittest, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    src = open(os.path.join(ROOT, "bot/parts/08_menus.py"), encoding="utf-8").read()
    a = src.index("def _jk_render_id_tpl")
    b = src.index("def jk_send_short_id")
    store = {}
    ns = {"_jk_html": html, "r": types.SimpleNamespace(get=lambda k: store.get(k)), "hmshelp": "H", "get_creation_date": lambda i: "2020/01/01"}
    exec(compile(src[a:b], "idtpl", "exec"), ns)
    return ns, store


class IdCard(unittest.TestCase):
    def test_template_and_copyable_ids(self):
        ns, store = load()
        store["5:customID:H"] = "id {الايدي}\nuser {اليوزر}\nmsgs {الرسائل}"
        store["H5:TotalMsgs:9"] = "60" if False else None
        u = types.SimpleNamespace(id=9, first_name="A<b>")
        m = types.SimpleNamespace(chat=types.SimpleNamespace(id=5))
        out = ns["_jk_render_id_tpl"](None, m, u, "@x", "عضو", "line", store["5:customID:H"])
        self.assertIn("<code>9</code>", out)
        self.assertIn("<code>5</code>", out)
        self.assertIn("@x", out)

    def test_default_card_uses_code(self):
        src = open(os.path.join(ROOT, "bot/parts/08_menus.py"), encoding="utf-8").read()
        self.assertIn("<code>{m .chat .id }</code>", src)
        self.assertIn("<code>{u .id }</code>", src)


if __name__ == "__main__":
    unittest.main()
