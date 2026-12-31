# -*- coding: utf-8 -*-
"""
清洗与脱敏：处理牛客原始 JD 数据

- 过滤：保留有 JD 正文（任职要求/岗位职责）的记录
- 清洗：文本归一化、字段映射、薪资标准化
- 脱敏：公司名匿名化（company_hash），JD 正文已无联系方式（采集阶段已验证）

输出：data/clean_jobs.json、data/clean_jobs.csv
"""
import json
import csv
import hashlib
import re

EDU_MAP = {0: "不限", 4000: "大专", 5000: "本科", 6000: "硕士", 7000: "博士"}
WORKYEAR_MAP = {0: "经验不限", 1: "1年以下", 2: "1-3年", 3: "3-5年", 4: "5-10年", 5: "10年以上"}
RT_MAP = {1: "实习", 2: "校招", 3: "社招"}

# 网工/网安及关联方向核心词
CORE_RE = re.compile(
    r"网络|运维|安全|渗透|攻防|数通|路由|交换|通信|云计算|云平台|云网络|"
    r"数据中心|售前|售后|技术支持|弱电|集成|网管|IT|系统|应急|等保|合规"
)


def clean_text(t):
    if not t:
        return ""
    t = t.replace("\r", "\n")
    t = "\n".join(line.strip() for line in t.split("\n") if line.strip())
    return t.strip()


def mask_company(name):
    if not name:
        return ""
    return "公司#" + hashlib.sha1(name.encode("utf-8")).hexdigest()[:8]


def salary_text(j):
    mn, mx, month = j.get("salaryMin"), j.get("salaryMax"), j.get("salaryMonth")
    if mn is None and mx is None:
        return "面议"
    if (mn or 0) == 0 and (mx or 0) >= 9999990:
        return "面议"
    mn = mn or 0
    mx = mx or 0
    month = month or 12
    if mn == 0 and mx == 0:
        return "面议"
    if mn == mx:
        base = f"{mn}K"
    else:
        base = f"{mn}-{mx}K"
    if month and month != 12:
        base += f"·{month}薪"
    return base


def direction(job_name):
    if not job_name:
        return "关联"
    return "核心" if CORE_RE.search(job_name) else "关联"


def clean(j):
    return {
        "id": j.get("id"),
        "direction": direction(j.get("jobName")),
        "job_name": clean_text(j.get("jobName")),
        "company": j.get("company") or "",
        "company_hash": mask_company(j.get("company")),
        "city": j.get("jobCity") or "",
        "edu_level": EDU_MAP.get(j.get("eduLevel"), "未知"),
        "work_year": WORKYEAR_MAP.get(j.get("workYearType"), "未知"),
        "salary_min_k": j.get("salaryMin"),
        "salary_max_k": j.get("salaryMax"),
        "salary_month": j.get("salaryMonth") or 12,
        "salary_text": salary_text(j),
        "recruit_type": RT_MAP.get(j.get("recruitType"), "未知"),
        "career_job_id": j.get("careerJobId"),
        "job_keys": clean_text(j.get("jobKeys")) if j.get("jobKeys") else "",
        "requirements": clean_text(j.get("requirements")),
        "infos": clean_text(j.get("infos")),
        "query": j.get("query"),
    }


def main():
    raw = json.load(open("data/raw_jobs.json", encoding="utf-8"))
    print(f"原始 {len(raw)} 条")

    cleaned = []
    for j in raw:
        if not (j.get("requirements") or j.get("infos")):
            continue
        cleaned.append(clean(j))

    print(f"清洗后 {len(cleaned)} 条（过滤掉 {len(raw) - len(cleaned)} 条无正文）")

    # 去重（按 id 二次确认）
    seen = set()
    dedup = []
    for c in cleaned:
        if c["id"] in seen:
            continue
        seen.add(c["id"])
        dedup.append(c)
    print(f"去重后 {len(dedup)} 条")

    json.dump(dedup, open("data/clean_jobs.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    fields = list(dedup[0].keys())
    with open("data/clean_jobs.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for c in dedup:
            w.writerow(c)

    print("已保存 data/clean_jobs.json 和 data/clean_jobs.csv")

    # 核心岗（网工/网安及关联方向）
    core = [c for c in dedup if c["direction"] == "核心"]
    print(f"核心岗 {len(core)} 条，关联岗 {len(dedup) - len(core)} 条")
    json.dump(core, open("data/clean_jobs_core.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    with open("data/clean_jobs_core.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dedup[0].keys()))
        w.writeheader()
        for c in core:
            w.writerow(c)
    print("已保存 data/clean_jobs_core.json 和 data/clean_jobs_core.csv")


if __name__ == "__main__":
    main()
