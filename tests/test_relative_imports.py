import os, re, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class RelativeImports(unittest.TestCase):
    def test_every_relative_import_points_to_a_real_module(self):
        bad = []
        for pkgname in ("factory", "bot"):
            for root, _, files in os.walk(os.path.join(ROOT, pkgname)):
                if "__pycache__" in root:
                    continue
                rel = os.path.relpath(root, ROOT).split(os.sep)
                for f in files:
                    if not f.endswith(".py"):
                        continue
                    path = os.path.join(root, f)
                    for i, line in enumerate(open(path, encoding="utf-8"), 1):
                        m = re.match(r"\s*from (\.+) import (.+)", line)
                        if not m:
                            continue
                        base = rel[:len(rel) - (len(m.group(1)) - 1)]
                        names = re.split(r",", re.sub(r"#.*", "", m.group(2)))
                        for n in names:
                            n = n.strip().split(" as ")[0].strip()
                            if not n:
                                continue
                            p = os.path.join(ROOT, *base, n)
                            init = os.path.join(ROOT, *base, "__init__.py")
                            ok = os.path.isfile(p + ".py") or os.path.isdir(p)
                            if not ok and os.path.isfile(init):
                                ok = re.search(r"\b" + re.escape(n) + r"\b", open(init, encoding="utf-8").read()) is not None
                            if not ok:
                                bad.append(f"{os.path.relpath(path, ROOT)}:{i}: {line.strip()}")
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
