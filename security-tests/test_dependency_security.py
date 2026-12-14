"""Check dependency floors without installing packages or importing the application."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def version(value):
    match = re.fullmatch(r"[~^]?(\d+(?:\.\d+)*)(?:\.Final|\.RELEASE)?", value)
    if not match:
        raise ValueError(f"Expected a numeric release, got {value!r}")
    return tuple(map(int, match[1].split(".")))


def check_lock(path, package, previous, floor):
    # Match every selector group, including scoped and nested dependencies.
    text = (ROOT / path).read_text(encoding="utf-8")
    pattern = rf'^"?{re.escape(package)}@[^\n]+:\n  version "([^"]+)"'
    releases = re.findall(pattern, text, re.MULTILINE)
    if previous in releases:
        raise AssertionError(f"{path} still resolves {package}@{previous}")
    return [v for v in releases if version(v) >= version(floor)]


class DependencySecurity(unittest.TestCase):
    def test_docs_yarn_lock_qs(self):
        values = check_lock("docs/yarn.lock", "qs", "6.3.2", "6.3.3")
        self.assertTrue(values, "Missing docs/yarn.lock qs")
        for value in values:
            self.assertGreaterEqual(version(value), version("6.3.3"))

    def test_docs_yarn_lock_node_sass(self):
        values = check_lock("docs/yarn.lock", "node-sass", "4.7.2", "7.0.0")
        self.assertTrue(values, "Missing docs/yarn.lock node-sass")
        for value in values:
            self.assertGreaterEqual(version(value), version("7.0.0"))

    def test_docs_yarn_lock_tar(self):
        values = check_lock("docs/yarn.lock", "tar", "2.2.1", "2.2.2")
        self.assertTrue(values, "Missing docs/yarn.lock tar")
        for value in values:
            self.assertGreaterEqual(version(value), version("2.2.2"))

    def test_docs_yarn_lock_hosted_git_info(self):
        values = check_lock("docs/yarn.lock", "hosted-git-info", "2.5.0", "2.8.9")
        self.assertTrue(values, "Missing docs/yarn.lock hosted-git-info")
        for value in values:
            self.assertGreaterEqual(version(value), version("2.8.9"))

    def test_docs_yarn_lock_lodash(self):
        values = check_lock("docs/yarn.lock", "lodash", "4.17.4", "4.17.21")
        self.assertTrue(values, "Missing docs/yarn.lock lodash")
        for value in values:
            self.assertGreaterEqual(version(value), version("4.17.21"))

    def test_docs_yarn_lock_y18n(self):
        values = check_lock("docs/yarn.lock", "y18n", "3.2.1", "3.2.2")
        self.assertTrue(values, "Missing docs/yarn.lock y18n")
        for value in values:
            self.assertGreaterEqual(version(value), version("3.2.2"))

    def test_remove_obsolete_lodash_mergewith(self):
        values = [v for v in ["1"] if "lodash.mergewith@" not in (ROOT / "docs/yarn.lock").read_text()]
        self.assertTrue(values, "Missing remove obsolete lodash mergewith")
        for value in values:
            self.assertGreaterEqual(version(value), version("1"))

    def test_web_yarn_lock_bootstrap(self):
        values = check_lock("web/yarn.lock", "bootstrap", "3.3.7", "3.4.1")
        self.assertTrue(values, "Missing web/yarn.lock bootstrap")
        for value in values:
            self.assertGreaterEqual(version(value), version("3.4.1"))

    def test_web_yarn_lock_lodash(self):
        values = check_lock("web/yarn.lock", "lodash", "4.17.4", "4.17.21")
        self.assertTrue(values, "Missing web/yarn.lock lodash")
        for value in values:
            self.assertGreaterEqual(version(value), version("4.17.21"))


if __name__ == "__main__":
    unittest.main()
