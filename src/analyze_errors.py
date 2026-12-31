# -*- coding: utf-8 -*-
"""误差分析：定位 baseline 与 Qwen 的漏抽/错抽案例，做归因"""
import json
from collections import Counter
from schema import SKILL_DICT

STD_SKILLS = set(SKILL_DICT.keys())


def main():
    gold = json.load(open("data/gold_labels.json", encoding="utf-8"))
    qwen = {x["id"]: x["qwen"] for x in json.load(open("data/qwen_results.json", encoding="utf-8"))}

    b_fp = Counter()   # baseline 错抽（词典内，gold 无）
    b_fn = Counter()   # baseline 漏抽（gold 有）
    q_fp = Counter()   # qwen 错抽
    q_fn = Counter()   # qwen 漏抽
    q_fn_expr = Counter()  # qwen 漏抽但 qwen 其实抽了相近表达（归一化差异）

    for g in gold:
        gid = g["id"]
        gs = set(g["gold"]["skills"]) & STD_SKILLS
        bs = set(g["baseline"]["skills"]) & STD_SKILLS
        qs = set(qwen[gid]["skills"]) & STD_SKILLS
        qall = [s.lower() for s in qwen[gid]["skills"]]

        for s in bs - gs:
            b_fp[s] += 1
        for s in gs - bs:
            b_fn[s] += 1
        for s in qs - gs:
            q_fp[s] += 1
        for s in gs - qs:
            q_fn[s] += 1
            # 判断 qwen 是否用了相近表达
            aliases = [a for a in SKILL_DICT.get(s, [])]
            if any(any(a in q for q in qall) for a in [s.lower()] + aliases):
                q_fn_expr[s] += 1

    print("=== baseline 错抽 FP（词典内，gold 无）Top10 ===")
    for k, v in b_fp.most_common(10):
        print(f"  {k}: {v}")
    print("\n=== baseline 漏抽 FN（gold 有，baseline 无）Top10 ===")
    for k, v in b_fn.most_common(10):
        print(f"  {k}: {v}")

    print("\n=== Qwen 漏抽 FN Top15 ===")
    for k, v in q_fn.most_common(15):
        note = " [表达差异]" if q_fn_expr[k] > 0 else ""
        print(f"  {k}: {v}{note}")
    print("\n=== Qwen 错抽 FP Top15 ===")
    for k, v in q_fp.most_common(15):
        print(f"  {k}: {v}")

    # 经验字段的 Qwen 误判案例
    print("\n=== Qwen 经验误判案例 ===")
    cnt = 0
    for g in gold:
        gid = g["id"]
        if qwen[gid]["work_year"] != g["gold"]["work_year"] and cnt < 12:
            print(f"  id={gid} {g['job_name'][:16]}: gold={g['gold']['work_year']} qwen={qwen[gid]['work_year']} base={g['baseline']['work_year']}")
            cnt += 1


if __name__ == "__main__":
    main()
