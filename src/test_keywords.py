# -*- coding: utf-8 -*-
"""批量测试网工/网安关键词在牛客社招广场的结果数"""
import time
import requests
import json

KEYWORDS = [
    "网络工程师", "网络运维", "网络运维工程师", "网络管理员",
    "网络技术支持", "数通工程师", "网络集成", "网络实施",
    "网络规划", "网络架构", "数据中心", "路由交换",
    "网络安全", "安全工程师", "信息安全", "渗透测试",
    "安全运维", "运维工程师", "IT运维", "系统运维",
    "网络设计", "通信工程师", "云计算工程师",
]

def search(session, headers, keyword, page=1, page_size=20):
    url = "https://www.nowcoder.com/np-api/u/job/square-search"
    data = (f"requestFrom=1&page={page}&pageSize={page_size}"
            f"&recruitType=3&pageSource=5001&query={keyword}")
    r = session.post(url, headers=headers, data=data, timeout=20)
    return r.json()

def main():
    s = requests.Session()
    s.trust_env = False
    UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
    s.get("https://www.nowcoder.com/jobs/fulltime/center", headers=UA, timeout=20)
    csrf = s.cookies.get("csrfToken")
    h = dict(UA)
    h["Content-Type"] = "application/x-www-form-urlencoded;charset=UTF-8"
    h["Referer"] = "https://www.nowcoder.com/jobs/fulltime/center"
    h["X-CSRF-TOKEN"] = csrf

    print(f"{'关键词':<16}{'结果数':>6}")
    print("-" * 26)
    total = 0
    results = {}
    for kw in KEYWORDS:
        try:
            d = search(s, h, kw)
            cnt = d.get("data", {}).get("totalCount", 0)
            results[kw] = cnt
            print(f"{kw:<16}{cnt:>6}")
            total += cnt
            time.sleep(0.8)  # 限速
        except Exception as e:
            print(f"{kw:<16}  ERR {e}")
    print("-" * 26)
    print(f"{'合计(未去重)':<16}{total:>6}")

if __name__ == "__main__":
    main()
