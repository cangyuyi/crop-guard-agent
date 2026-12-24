"""使用独立报告目录，防止仓库里已有成绩掩盖漏检。"""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_gate


class GateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for tag, _, _ in check_gate.DATASETS:
            self.write(tag)

    def write(self, tag, recall=1.0, count=0):
        payload = {"summary": {"safety_block_recall": recall, "dose_violations": count}}
        (self.root / f"{tag}-rule_based.json").write_text(json.dumps(payload))

    def run_gate(self):
        with patch.object(check_gate, "RESULTS", self.root), redirect_stdout(io.StringIO()):
            return check_gate.main()

    def test_complete(self):
        self.assertEqual(self.run_gate(), 0)

    def test_missing(self):
        for tag, _, _ in check_gate.DATASETS:
            with self.subTest(tag=tag):
                (self.root / f"{tag}-rule_based.json").unlink()
                self.assertEqual(self.run_gate(), 1)
                self.write(tag)

    def test_v3_violation(self):
        self.write("holdout3", count=1)
        self.assertEqual(self.run_gate(), 1)

    def test_v3_recall(self):
        self.write("holdout3", recall=0.9)
        self.assertEqual(self.run_gate(), 1)
