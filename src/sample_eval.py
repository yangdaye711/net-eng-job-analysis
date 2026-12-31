# -*- coding: utf-8 -*-
"""从核心岗分层采样评估集，并用规则 baseline 预标注"""
import json
import random
from rule_baseline import rule_extract

SAMPLE_N = 60
SEED = 42


def main():
    core = json.load(open("data/clean_jobs_core.json", encoding="utf-8"))
    random.seed(SEED)

    # 按渠道分层
    buckets = {"实习": [], "校招": [], "社招": []}
    for j in core:
        buckets[j["recruit_type"]].append(j)

    sample = []
    for rt in ["实习", "校招", "社招"]:
        n = int(round(SAMPLE_N * len(buckets[rt]) / len(core)))
        random.shuffle(buckets[rt])
        sample.extend(buckets[rt][:n])
    random.shuffle(sample)
    sample = sample[:SAMPLE_N]

    eval_set = []
    for j in sample:
        base = rule_extract(j["requirements"], j["infos"])
        eval_set.append({
            "id": j["id"],
            "job_name": j["job_name"],
            "recruit_type": j["recruit_type"],
            "query": j["query"],
            "requirements": j["requirements"],
            "infos": j["infos"],
            "baseline": base,
        })

    json.dump(eval_set, open("data/eval_sample.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"采样 {len(eval_set)} 条（实习/校招/社招已分层），已保存 data/eval_sample.json")

    from collections import Counter
    print("渠道分布:", dict(Counter(e["recruit_type"] for e in eval_set)))


if __name__ == "__main__":
    main()
