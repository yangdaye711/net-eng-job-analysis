# -*- coding: utf-8 -*-
"""捕获牛客 square-search 搜索接口的完整请求与响应"""
import json
from playwright.sync_api import sync_playwright

KEYWORD = "网络工程师"

def main():
    hits = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36")
        page = ctx.new_page()

        def on_request(req):
            if "square-search" in req.url:
                try:
                    hits.append({"method": req.method, "url": req.url, "post_data": req.post_data})
                except Exception as e:
                    hits.append({"method": req.method, "url": req.url, "post_data": str(e)})

        def on_response(resp):
            if "square-search" in resp.url:
                try:
                    body = resp.text()
                    open("src/_square_search.json", "w", encoding="utf-8").write(body)
                    hits.append({"status": resp.status, "resp_len": len(body)})
                except Exception as e:
                    hits.append({"status": resp.status, "err": str(e)})

        page.on("request", on_request)
        page.on("response", on_response)
        page.goto(f"https://www.nowcoder.com/jobs/fulltime/center?query={KEYWORD}", timeout=40000)
        page.wait_for_timeout(6000)
        browser.close()

    print("=== square-search 请求信息 ===")
    for h in hits:
        print(json.dumps(h, ensure_ascii=False)[:500])

    # 分析响应结构
    try:
        data = json.load(open("src/_square_search.json", encoding="utf-8"))
        print("\n=== 响应结构 ===")
        print("顶层 keys:", list(data.keys()) if isinstance(data, dict) else type(data))
        s = json.dumps(data, ensure_ascii=False)
        print("含 网络工程师:", "网络工程师" in s)
        print("含 jobName:", "jobName" in s)
        print("含 jobList:", "jobList" in s)
        print("含 total:", "total" in s or "totalCount" in s)
    except Exception as e:
        print("响应解析失败:", e)

if __name__ == "__main__":
    main()
