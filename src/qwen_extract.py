# -*- coding: utf-8 -*-
"""Qwen2.5 批量信息抽取器（调用本地 Ollama）"""
import json
import time
import argparse
import requests
from schema import SKILL_DICT, CERT_DICT, EDU_LEVELS, WORK_YEARS

API = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:7b"

SYSTEM = (
    "你是一名招聘 JD 结构化信息抽取助手。请从给定 JD 文本中抽取以下字段，"
    "严格输出 JSON（不要输出任何多余文字）：\n"
    "{\n"
    '  "edu": "学历要求，从[不限,大专,本科,硕士,博士]中选一个",\n'
    '  "work_year": "经验要求，从[不限,应届,1年以下,1-3年,3-5年,5-10年,10年以上]中选一个",\n'
    '  "skills": ["技能列表，输出规范技能名，如 TCP/IP、OSPF、BGP、VLAN、VPN、Linux、Python、Shell、'
    '渗透测试、防火墙、路由器、交换机、网络运维、云计算 等"],\n'
    '  "certs": ["证书列表，如 HCIA、HCIP、HCIE、CCNA、CCNP、CISP、CISSP、CISA、OSCP、PMP 等"]\n'
    "}\n"
    "若某字段 JD 未提及，edu 与 work_year 填\"不限\"，skills 与 certs 填空数组。"
)


def qwen_extract(jd_text):
    resp = requests.post(
        API,
        json={
            "model": MODEL,
            "stream": False,
            "format": "json",
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"招聘 JD 如下：\n{jd_text}"},
            ],
        },
        timeout=300,
    )
    resp.raise_for_status()
    content = resp.json()["message"]["content"]
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"edu": "不限", "work_year": "不限", "skills": [], "certs": []}


def norm_edu(raw):
    r = (raw or "").lower()
    if "博士" in r:
        return "博士"
    if "硕士" in r:
        return "硕士"
    if "本科" in r:
        return "本科"
    if "大专" in r or "专科" in r:
        return "大专"
    return "不限"


def norm_workyear(raw):
    r = (raw or "").lower()
    if "应届" in r or "校招" in r or "毕业" in r or "实习" in r:
        return "应届"
    if "10" in r and "年" in r:
        return "10年以上"
    if any(k in r for k in ["5", "6", "7", "8", "9"]) and "年" in r:
        return "5-10年"
    if any(k in r for k in ["3", "4"]) and "年" in r:
        return "3-5年"
    if any(k in r for k in ["1", "2"]) and "年" in r:
        return "1-3年"
    if "一年" in r or "1年" in r:
        return "1年以下"
    return "不限"


def normalize(raw_list, dct):
    """把抽取出的技能/证书名归一化到词典标准名"""
    std = set()
    for s in (raw_list or []):
        low = str(s).lower()
        matched = False
        for name, aliases in dct.items():
            if name.lower() in low or any(a in low for a in aliases):
                std.add(name)
                matched = True
                break
        if not matched and low:
            std.add(low)
    return sorted(std)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="仅抽取前 N 条（测试用）")
    args = ap.parse_args()

    sample = json.load(open("data/eval_sample.json", encoding="utf-8"))
    if args.limit:
        sample = sample[: args.limit]

    results = []
    for i, e in enumerate(sample):
        text = (e["requirements"] or "") + "\n" + (e["infos"] or "")
        print(f"[{i + 1}/{len(sample)}] id={e['id']} {e['job_name'][:18]}", flush=True)
        try:
            raw = qwen_extract(text)
        except Exception as ex:
            print(f"    ERR {ex}")
            raw = {"edu": "不限", "work_year": "不限", "skills": [], "certs": []}
        results.append({
            "id": e["id"],
            "qwen": {
                "edu": norm_edu(raw.get("edu")),
                "work_year": norm_workyear(raw.get("work_year")),
                "skills": normalize(raw.get("skills"), SKILL_DICT),
                "certs": normalize(raw.get("certs"), CERT_DICT),
            },
        })
        time.sleep(0.4)

    json.dump(results, open("data/qwen_results.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"完成 {len(results)} 条，已保存 data/qwen_results.json")


if __name__ == "__main__":
    main()
