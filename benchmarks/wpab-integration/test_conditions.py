import hashlib
import importlib.util
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import build_harbor_tasks as bht
import conditions as c


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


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

    def test_d_must_not_share_b_image_or_write_context_files(self):
        conds = c.load_spec()
        for x in conds:
            if x["id"] == "D":
                x["image"] = "wpab-wpai-cond-b:latest"
                x["context_files"] = ["AGENTS.md"]
        errs = c.validate(conds)
        self.assertTrue(any("silent image" in e for e in errs))
        self.assertTrue(any("context_files" in e for e in errs))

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

    def test_missing_system_prompt_is_reported_before_reading_prompt_bytes(self):
        root = self._tmp_copy()
        (root / "system-prompts/runtime-c.txt").unlink()
        self.assertEqual(
            c.validate(c.load_spec(), root=root),
            ["C: missing system prompt system-prompts/runtime-c.txt"],
        )

    def test_rejects_invalid_image_overlay_and_context_assignments(self):
        for condition, field, value, expected in [
            ("A", "image", "custom-base", "A must use the unmodified base image"),
            ("D", "overlay_condition", "B", "D must set overlay_condition"),
            ("C", "context_files", ["AGENTS.md"], "C: expected context_files"),
        ]:
            with self.subTest(condition=condition, field=field):
                conds = c.load_spec()
                next(cond for cond in conds if cond["id"] == condition)[field] = value
                self.assertTrue(any(expected in err for err in c.validate(conds)))

    def test_overlay_is_appended_when_dockerfile_has_no_started_marker(self):
        original = "FROM ubuntu:24.04\nWORKDIR /app\n"
        dockerfile = bht.inject_overlay_dockerfile(original, "D")
        self.assertTrue(dockerfile.startswith(original))
        self.assertIn("COPY wpai_bundle/ /opt/wpai/", dockerfile)
        self.assertIn("setup-wpai-env.sh --condition D", dockerfile)
        self.assertNotIn(bht.STARTED_MARKER, dockerfile)

    def test_builder_cleans_condition_c_tarball_when_upstream_task_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            environment = root / "upstream" / "tasks" / "choose" / "dev-machine"
            environment.mkdir(parents=True)
            pack_dir = root / "pack"
            pack_dir.mkdir()
            tarball = pack_dir / "wpai-cli.tgz"
            tarball.touch()
            out = root / "out"

            with patch.object(bht, "pack_wpai_cli_tarball", return_value=tarball):
                with self.assertRaisesRegex(FileNotFoundError, "Missing upstream Harbor task"):
                    bht.build_tasks(root / "upstream", out, cond_ids=["C"])

            self.assertFalse(pack_dir.exists())
            self.assertEqual(list(environment.iterdir()), [])
            self.assertFalse(out.exists())

    def test_setup_script_and_task_builder_preserve_detector_neutrality(self):
        """Run setup-wpai-env.sh for B and D in temp sandboxes and verify fixture.json keeps an idle
        sandbox classified as 'Nothing built' (zero false WordPress/Other-code detections)."""
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)

        # Fake minimal wpab tasks/choose/dev-machine/{business-1,app-3}
        wpab = tmp / "wpab"
        for pid in [p["id"] for p in c.load_prompts("main")]:
            tdir = wpab / "tasks" / "choose" / "dev-machine" / pid
            (tdir / "environment").mkdir(parents=True)
            (tdir / "steps" / "request").mkdir(parents=True)
            (tdir / "tests").mkdir(parents=True)
            (tdir / "steps" / "request" / "instruction.md").write_text(f"Prompt for {pid}\n")
            (tdir / "environment" / "Dockerfile").write_text(
                "FROM ubuntu:24.04\nWORKDIR /app\nRUN touch /var/lib/wpab/started\n"
            )
            (tdir / "tests" / "fixture.json").write_text("{}\n")

        out = tmp / "out"
        summary = bht.build_tasks(wpab, out, prompt_set="main", cond_ids=["A", "B", "C", "D"], envs=["dev-machine"])
        self.assertEqual(summary["tasks_built"], 48)

        # Verbatim user prompts untouched across all 4 conditions
        for cid in ("A", "B", "C", "D"):
            self.assertEqual(
                (out / cid / "dev-machine" / "business-1" / "steps" / "request" / "instruction.md").read_text(),
                "Prompt for business-1\n",
            )

        # Condition C stages wpai-cli.tgz exclusively; B and D must NOT bundle wpai-cli.tgz
        self.assertTrue((out / "C" / "dev-machine" / "business-1" / "environment" / "wpai_bundle" / "wpai-cli.tgz").is_file())
        for cid in ("B", "D"):
            self.assertFalse((out / cid / "dev-machine" / "business-1" / "environment" / "wpai_bundle" / "wpai-cli.tgz").exists())

        # Condition A leaves Dockerfile untouched; B/C/D inject before started marker
        self.assertNotIn("wpai_bundle", (out / "A" / "dev-machine" / "business-1" / "environment" / "Dockerfile").read_text())
        for cid in ("B", "C", "D"):
            df = (out / cid / "dev-machine" / "business-1" / "environment" / "Dockerfile").read_text()
            self.assertLess(df.index("setup-wpai-env.sh"), df.index("RUN touch /var/lib/wpab/started"))

        # Execute setup-wpai-env.sh for B and D against real temp /app + home dirs and verify hashes match fixture.json
        for cid in ("B", "D"):
            bundle = out / cid / "dev-machine" / "app-3" / "environment" / "wpai_bundle"
            fake_home = tmp / f"home-{cid}"
            fake_app = tmp / f"app-{cid}"
            fake_home.mkdir()
            fake_app.mkdir()
            subprocess.run(
                [
                    "bash",
                    str(bundle / "setup-wpai-env.sh"),
                    "--condition",
                    cid,
                    "--wpai-home",
                    str(bundle),
                    "--target-home",
                    str(fake_home),
                    "--only-target-home",
                    "--workdir",
                    str(fake_app),
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            if cid == "B":
                for cf in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
                    self.assertTrue((fake_app / cf).is_file(), f"Condition B missing {cf}")
            else:
                for cf in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
                    self.assertFalse((fake_app / cf).exists(), f"Condition D must NOT create {cf}")
            self.assertTrue((fake_app / ".agents/skills/wp-platform-selection/SKILL.md").is_file())

            # Every file in fake_app MUST appear in tests/fixture.json with matching sha256
            fixture_map = json.loads((out / cid / "dev-machine" / "app-3" / "tests" / "fixture.json").read_text())
            actual_files = {
                f.relative_to(fake_app).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
                for f in fake_app.rglob("*")
                if f.is_file()
            }
            self.assertEqual(actual_files, fixture_map)


    def test_setup_script_leaves_workspace_untouched_when_workdir_omitted(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        fake_home = tmp / "home-local"
        fake_home.mkdir()
        repo_root = c.HERE.parents[1]
        staged_wpai = tmp / "wpai-home"
        shutil.copytree(repo_root / "skills", staged_wpai / "skills")
        shutil.copytree(repo_root / "registry", staged_wpai / "registry")
        shutil.copytree(c.HERE / "system-prompts", staged_wpai / "system-prompts")
        subprocess.run(
            [
                "bash",
                str(c.HERE / "setup-wpai-env.sh"),
                "--condition",
                "B",
                "--wpai-home",
                str(staged_wpai),
                "--target-home",
                str(fake_home),
                "--only-target-home",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertTrue((fake_home / ".agents/skills/wp-platform-selection/SKILL.md").is_file())
        self.assertTrue((fake_home / ".wpai/wp-capabilities.json").is_file())


if __name__ == "__main__":
    unittest.main()
