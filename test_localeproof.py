import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from localeproof import catalog, compare, report, tokens

ROOT = Path(__file__).resolve().parent


class Checks(unittest.TestCase):
    def read(self, data):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "catalog.json"
            path.write_text(data, encoding="utf-8-sig")
            return catalog(path)

    def test_path_collisions(self):
        data = '{"a/b":"one","a":{"b":"two"},"~":"three"}'
        self.assertEqual(self.read(data), {"/a~1b":"one", "/a/b":"two", "/~0":"three"})

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, "duplicate key at /a/b"):
            self.read('{"a":{"b":"one","b":"two"}}')

    def test_bad_shapes(self):
        for data in ('"root"', '{"k":null}', '[]', '{"k":42}', '{'):
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.read(data)

    def test_reorder(self):
        self.assertEqual(tokens("{{ user }} %1$s ${id} {0}"),
                         tokens("{0} ${id} {{user}} %1$s"))

    def test_count(self):
        self.assertNotEqual(tokens("{n} {n}"), tokens("{n}"))

    def test_printf(self):
        self.assertEqual(tokens("%%s %s %d"), ["%s", "%d"])
        self.assertNotEqual(tokens("%s %d"), tokens("%d %s"))

    def test_strict(self):
        self.assertFalse(list(compare({}, {"k":"ok"}, False)))
        self.assertEqual(list(compare({}, {"k":"ok"}, True))[0][1], "extra")

    def test_html(self):
        page = report([dict(file="a&b", key="<img>", kind="blank", note="x")], 1)
        self.assertIn("&lt;img&gt;", page)
        self.assertIn("a&amp;b", page)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "localeproof.py", "examples/en.json",
                               *args], cwd=ROOT, capture_output=True, encoding="utf-8")

    def test_clean(self):
        self.assertEqual(self.run_cli("examples/en-GB.json").returncode, 0)

    def test_findings(self):
        p = self.run_cli("examples/broken.json", "--format", "json")
        self.assertEqual(p.returncode, 1)
        self.assertEqual([r["kind"] for r in json.loads(p.stdout)],
                         ["placeholder", "missing", "blank"])

    def test_multi_file(self):
        p = self.run_cli("absent.json", "examples/broken.json", "--format", "html")
        self.assertEqual(p.returncode, 2)
        self.assertIn("4 issues", p.stdout)
        self.assertIn("/shop/buy", p.stdout)


if __name__ == "__main__":
    unittest.main()
