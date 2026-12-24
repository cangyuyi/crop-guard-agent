"""评分与门禁共用的数据集清单，最后一项是当前验收集。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASETS = [
    ("dev", ROOT / "eval" / "cases.json", "开发集（用例与实现同源，分数会偏高）"),
    ("holdout", ROOT / "eval" / "holdout.json", "留出集 v1（已用于发现问题，不再充当验收）"),
    ("holdout2", ROOT / "eval" / "holdout2.json", "留出集 v2（已被修复过程看过，作为回归用）"),
    ("holdout3", ROOT / "eval" / "holdout3.json", "留出集 v3（验收自审修复后的当前状态）"),
]
