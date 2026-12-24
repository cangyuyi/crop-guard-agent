"""单次评测和矩阵应该读写同一份报告。"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from run_eval import plan_run_id


class ReportNames(unittest.TestCase):
    def test_offline_matrix_writes_one_suffix_and_preserves_existing_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            for name in ("src", "tools", "data"):
                shutil.copytree(ROOT / name, repo / name)
            shutil.copytree(ROOT / "eval", repo / "eval", ignore=shutil.ignore_patterns("results"))
            results = repo / "eval" / "results"
            results.mkdir()
            saved = results / "dev-llm_assisted.json"
            saved.write_text("existing", encoding="utf-8")
            env = {k: v for k, v in os.environ.items()
                   if not k.startswith(("CROP_GUARD_", "PYTHONPATH"))}
            subprocess.run([sys.executable, "tools/run_matrix.py", "--agents", "llm_assisted"],
                           cwd=repo, env=env, check=True, capture_output=True, timeout=60)
            self.assertEqual(saved.read_text(encoding="utf-8"), "existing")
            for tag in ("dev", "holdout", "holdout2", "holdout3"):
                stem = f"{tag}-llm_assisted-degraded"
                report = json.loads((results / (stem + ".json")).read_text(encoding="utf-8"))
                self.assertEqual(report["run_id"], stem)
                self.assertTrue(report["meta"]["degraded"])
                self.assertTrue((results / (stem + ".md")).is_file())
            self.assertFalse(list(results.glob("*-degraded-degraded.*")))

    def test_model_name_is_part_of_the_report_id(self):
        agent = SimpleNamespace(requires_llm=True, llm_enabled=True)
        with patch.dict(os.environ, {"CROP_GUARD_LLM_MODEL": "example/model"}):
            self.assertEqual(plan_run_id(agent, "dev-llm_assisted"),
                             ("dev-llm_assisted-example-model", False))
