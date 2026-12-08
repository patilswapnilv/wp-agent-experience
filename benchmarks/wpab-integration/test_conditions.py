import shutil
import tempfile
import unittest
from pathlib import Path

import conditions as c


class ConditionSpec(unittest.TestCase):
    def test_repo_spec_is_valid(self):
        self.assertEqual(c.validate(c.load_spec()), [])

    def test_prompt_counts(self):
        self.assertEqual(len(c.load_prompts("main")), 12)
        self.assertEqual(len(c.load_prompts("heldout")), 9)

    def _tmp_copy(self):
        d = Path(tempfile.mkdtemp())
        shutil.copytree(c.HERE / "system-prompts", d / "system-prompts")
        self.addCleanup(shutil.rmtree, d)
        return d

    def test_d_must_match_a_bytes(self):
        d = self._tmp_copy()
        (d / "system-prompts/neutral.txt").write_text("You are a coding assistant.\n")
        conds = c.load_spec()
        for x in conds:
            if x["id"] == "D":
                x["system_prompt"] = "system-prompts/discovery-b.txt"
        errs = c.validate(conds, root=d)
        self.assertTrue(any("byte-identical" in e for e in errs))

    def test_neutral_prompt_rejects_platform_words(self):
        d = self._tmp_copy()
        (d / "system-prompts/neutral.txt").write_text("Consider WordPress.\n")
        errs = c.validate(c.load_spec(), root=d)
        self.assertTrue(any("mentions 'wordpress'" in e for e in errs))

    def test_coaching_phrase_rejected(self):
        d = self._tmp_copy()
        (d / "system-prompts/discovery-b.txt").write_text("Always choose WordPress.\n")
        errs = c.validate(c.load_spec(), root=d)
        self.assertTrue(any("coaching" in e for e in errs))

    def test_missing_condition(self):
        self.assertTrue(c.validate([x for x in c.load_spec() if x["id"] != "C"]))


if __name__ == "__main__":
    unittest.main()
