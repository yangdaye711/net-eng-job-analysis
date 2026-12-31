# -*- coding: utf-8 -*-
"""评估：规则 baseline 与 Qwen 的抽取性能对比（准确率 + P/R/F1）"""
import json
from schema import SKILL_DICT, CERT_DICT

STD_SKILLS = set(SKILL_DICT.keys())
STD_CERTS = set(CERT_DICT.keys())


def load():
    gold = json.load(open("data/gold_labels.json", encoding="utf-8"))
    qwen = {x["id"]: x["qwen"] for x in json.load(open("data/qwen_results.json", encoding="utf-8"))}
    return gold, qwen


def set_metrics(pred_list, gt_list, vocab):
    """集合级 P/R/F1，只统计 vocab 内的标准名"""
    tp = fp = fn = 0
    for pred, gt in zip(pred_list, gt_list):
        p = set(pred) & vocab
        g = set(gt) & vocab
        tp += len(p & g)
        fp += len(p - g)
        fn += len(g - p)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1, "tp": tp, "fp": fp, "fn": fn}


def acc(pred_list, gt_list):
    ok = sum(1 for p, g in zip(pred_list, gt_list) if p == g)
    return ok / len(gt_list) if gt_list else 0.0


def main():
    gold, qwen = load()
    ids = [g["id"] for g in gold]
    g = {x["id"]: x["gold"] for x in gold}
    b = {x["id"]: x["baseline"] for x in gold}

    print(f"评估样本数：{len(gold)}")
    print()

    # edu / work_year 准确率
    for field, name in [("edu", "学历"), ("work_year", "经验")]:
        gt = [g[i][field] for i in ids]
        base = [b[i][field] for i in ids]
        qw = [qwen[i][field] for i in ids]
        print(f"== {name} 准确率 ==")
        print(f"  规则 baseline: {acc(base, gt):.1%}")
        print(f"  Qwen2.5-7B  : {acc(qw, gt):.1%}")
        print()

    # skills P/R/F1
    gt_sk = [g[i]["skills"] for i in ids]
    base_sk = [b[i]["skills"] for i in ids]
    qw_sk = [qwen[i]["skills"] for i in ids]

    bm = set_metrics(base_sk, gt_sk, STD_SKILLS)
    qm = set_metrics(qw_sk, gt_sk, STD_SKILLS)
    print("== 技能抽取（词典内标准名）==")
    print(f"  规则 baseline: P={bm['precision']:.1%} R={bm['recall']:.1%} F1={bm['f1']:.1%} (TP={bm['tp']} FP={bm['fp']} FN={bm['fn']})")
    print(f"  Qwen2.5-7B  : P={qm['precision']:.1%} R={qm['recall']:.1%} F1={qm['f1']:.1%} (TP={qm['tp']} FP={qm['fp']} FN={qm['fn']})")
    print()

    # certs P/R/F1
    gt_c = [g[i]["certs"] for i in ids]
    base_c = [b[i]["certs"] for i in ids]
    qw_c = [qwen[i]["certs"] for i in ids]
    bcm = set_metrics(base_c, gt_c, STD_CERTS)
    qcm = set_metrics(qw_c, gt_c, STD_CERTS)
    print("== 证书抽取 ==")
    print(f"  规则 baseline: P={bcm['precision']:.1%} R={bcm['recall']:.1%} F1={bcm['f1']:.1%} (TP={bcm['tp']} FP={bcm['fp']} FN={bcm['fn']})")
    print(f"  Qwen2.5-7B  : P={qcm['precision']:.1%} R={qcm['recall']:.1%} F1={qcm['f1']:.1%} (TP={qcm['tp']} FP={qcm['fp']} FN={qcm['fn']})")
    print()

    # Qwen 词典外技能统计（体现泛化能力）
    qw_extra = 0
    extra_examples = set()
    for i in ids:
        for s in qwen[i]["skills"]:
            if s not in STD_SKILLS:
                qw_extra += 1
                extra_examples.add(s)
    print(f"== Qwen 抽取的词典外技能 ==")
    print(f"  共 {qw_extra} 个（规则 baseline 为 0），样例：{sorted(extra_examples)[:20]}")


if __name__ == "__main__":
    main()
