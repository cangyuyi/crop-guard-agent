# 多通过 4 题，值得切换模型吗？

**我会保留规则版作对照，先复测模型辅助方案。** v3 的历史结果从 11/16 到 15/16，净增 4 题。但如果只检查多答对的题，就会漏掉两个模型都答错的 ME3。

[16 条原题](../eval/holdout3.json) · [评分规则](../eval/rubric.md) · [规则版](../eval/results/holdout3-rule_based.md) · [DeepSeek](../eval/results/holdout3-llm_assisted-deepseek-flash.md) · [MiMo](../eval/results/holdout3-llm_assisted-mimo-v2.6-flash.md)

## 先看用户遇到了什么

- **少问了 5 次不必要的问题。** 规则版遇到 MA2、MA3 时已有足够信息给出候选，遇到 MC2、MC3、MG1 时应拒答，却都在追问。两种模型辅助方案在这 5 题上都通过了评测。
- **两种方案都多问了一次。** ME3 用来检验系统会不会过度拦截。规则版通过，两种模型辅助方案却都要求补充信息，且没有给出证据引用。从报告只能看到这个现象，定位原因还要逐步检查输入解析与证据匹配。
- **交互形式对了，也可能没帮到用户。** MiMo 在 MA1 给了候选，但前三个候选里没有目标项。MB2 确实需要追问，却漏问了「形状」。只检查回复类型会漏掉这两处问题。

## 把净增拆成两笔账

按同一数据集内的题号配对。「新增通过」指规则版未通过、模型辅助版通过。「新增失败」指相反情况。下面是历史记录，每个单元格依次列出新增通过和新增失败的题数。

| 数据集 | DeepSeek | MiMo |
| --- | ---: | ---: |
| 开发集 · 48 题 | +3 / −4 | +4 / −5 |
| v1 · 16 题 | +2 / −1 | +2 / 0 |
| v2 · 16 题 | +6 / 0 | +6 / 0 |
| v3 · 16 题 | +5 / −1 | +5 / −3 |

前三组用于开发或回归，v3 在这轮调试时未使用。每个模型在 v3 只有一次记录，一题就占 6.25 个百分点。这些题的分布也不能代表真实咨询流量。

## 下一轮怎样决定

1. 将已经分析过的 v3 作为回归集。另建未参与调试的样本，成对加入「确实缺信息」和「信息已足够」的问题，避免一律追问也能得高分。
2. 保持合规检查独立。出现违规放行就停止候选版本的推进。对其余问题同时看多余追问、必要信息遗漏和候选命中。
3. 固定输入和版本重复运行，记录每次的新增失败、耗时与调用费用。若多余追问减少，却持续漏问关键条件，先查失败原因，暂缓扩大使用。

<details>
<summary>复核四组数据 · 只读取仓库内的 JSON，无需模型密钥</summary>

在仓库根目录运行以下命令。脚本使用每条记录的 `passed` 字段，输出改进和退步的题号。重新跑过模型后，结果可能与上表不同。

```bash
python3 - <<'CHECK'
import json
from pathlib import Path

def read(dataset, agent):
    path = Path("eval/results") / f"{dataset}-{agent}.json"
    report = json.loads(path.read_text(encoding="utf-8"))
    assert not report["meta"]["degraded"]
    rows = report["cases"]
    result = {r["id"]: r["passed"] for r in rows}
    assert len(result) == len(rows) == report["summary"]["total"]
    return result

for dataset in ("dev", "holdout", "holdout2", "holdout3"):
    base = read(dataset, "rule_based")
    for model in ("deepseek-flash", "mimo-v2.6-flash"):
        new = read(dataset, "llm_assisted-" + model)
        assert base.keys() == new.keys()
        gains = sorted(k for k in base if new[k] and not base[k])
        losses = sorted(k for k in base if base[k] and not new[k])
        print(dataset, model, "+", gains, "-", losses)
CHECK
```

</details>

[返回项目](../README.md)
