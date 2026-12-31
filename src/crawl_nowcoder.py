# -*- coding: utf-8 -*-
"""
牛客网招聘 JD 采集脚本（网络工程/网络安全方向）

数据源：牛客网社招/校招/实习广场搜索接口
合规：限速、真实 UA、仅课程研究使用，后续脱敏

用法：python crawl_nowcoder.py
输出：data/raw_jobs.json（原始）、data/raw_jobs.csv
"""
import time
import json
import csv
import requests

API = "https://www.nowcoder.com/np-api/u/job/square-search"
BASE = "https://www.nowcoder.com/jobs/fulltime/center"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")

# 网络工程 + 网络安全 相关关键词
KEYWORDS = [
    "网络工程师", "网络运维", "网络运维工程师", "数通工程师",
    "网络实施", "网络规划", "网络设计", "通信工程师",
    "网络安全", "安全工程师", "信息安全", "渗透测试", "安全运维",
    "运维工程师", "IT运维", "系统运维", "云计算工程师",
]

# 1=实习 2=校招 3=社招
RECRUIT_TYPES = [1, 2, 3]

PAGE_SIZE = 20
SLEEP = 1.2  # 限速，遵守爬虫规范


def build_session():
    s = requests.Session()
    s.trust_env = False  # 直连
    s.headers["User-Agent"] = UA
    s.get(BASE, timeout=20)
    csrf = s.cookies.get("csrfToken")
    return s, csrf


def search(session, csrf, keyword, recruit_type, page):
    headers = {
        "User-Agent": UA,
        "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
        "Referer": BASE,
        "X-CSRF-TOKEN": csrf,
    }
    data = (f"requestFrom=1&page={page}&pageSize={PAGE_SIZE}"
            f"&recruitType={recruit_type}&pageSource=5001&query={keyword}")
    r = session.post(API, headers=headers, data=data, timeout=20)
    r.raise_for_status()
    return r.json()


def parse_job(item, keyword, recruit_type):
    d = item.get("data") or {}
    ext_raw = d.get("ext") or "{}"
    try:
        ext = json.loads(ext_raw)
    except Exception:
        ext = {}
    # 公司名
    company = ""
    user = d.get("user") or {}
    identities = user.get("identity") or []
    if identities:
        company = identities[0].get("companyName", "")
    return {
        "id": d.get("id"),
        "jobName": d.get("jobName"),
        "company": company,
        "jobCity": d.get("jobCity"),
        "eduLevel": d.get("eduLevel"),
        "salaryMin": d.get("salaryMin"),
        "salaryMax": d.get("salaryMax"),
        "salaryMonth": d.get("salaryMonth"),
        "workYearType": d.get("workYearType"),
        "careerJobId": d.get("careerJobId"),
        "jobKeys": d.get("jobKeys"),
        "requirements": (ext.get("requirements") or "").strip(),
        "jobStrength": (ext.get("jobStrength") or "").strip(),
        "infos": (ext.get("infos") or "").strip(),
        "recruitType": recruit_type,
        "query": keyword,
    }


def main():
    session, csrf = build_session()
    print(f"csrf token 获取: {'OK' if csrf else 'FAIL'}")

    seen = {}
    fetched = 0
    total_pages = 0

    for rt in RECRUIT_TYPES:
        rt_name = {1: "实习", 2: "校招", 3: "社招"}[rt]
        for kw in KEYWORDS:
            try:
                first = search(session, csrf, kw, rt, 1)
                data = first.get("data") or {}
                total = data.get("totalCount", 0)
                total_page = data.get("totalPage", 0)
                if total == 0:
                    continue
                total_pages += total_page
                for page in range(1, total_page + 1):
                    if page > 1:
                        res = search(session, csrf, kw, rt, page)
                        datas = (res.get("data") or {}).get("datas", [])
                    else:
                        datas = data.get("datas", [])
                    for item in datas:
                        rec = parse_job(item, kw, rt)
                        if rec["id"] and rec["id"] not in seen:
                            seen[rec["id"]] = rec
                            fetched += 1
                    time.sleep(SLEEP)
                print(f"[{rt_name}] {kw}: {total} 条 -> 累计去重 {len(seen)}")
            except Exception as e:
                print(f"[{rt_name}] {kw}: ERR {e}")
                time.sleep(2)

    jobs = list(seen.values())
    print(f"\n采集完成：共抓取 {fetched} 条，去重后 {len(jobs)} 条，翻页 {total_pages} 次")

    # 保存 JSON
    with open("data/raw_jobs.json", "w", encoding="utf-8") as f:
        json.dump(jobs, f, ensure_ascii=False, indent=2)

    # 保存 CSV
    fields = ["id", "jobName", "company", "jobCity", "eduLevel", "salaryMin",
              "salaryMax", "salaryMonth", "workYearType", "careerJobId",
              "jobKeys", "requirements", "jobStrength", "infos",
              "recruitType", "query"]
    with open("data/raw_jobs.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for j in jobs:
            w.writerow({k: j.get(k, "") for k in fields})

    print(f"已保存 data/raw_jobs.json 和 data/raw_jobs.csv")


if __name__ == "__main__":
    main()
