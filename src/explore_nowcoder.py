# -*- coding: utf-8 -*-
"""Playwright 探索脚本：打开牛客社招广场搜索页，监听前端调用的 API"""
import json
from playwright.sync_api import sync_playwright

KEYWORD = "网络工程师"

def main():
    captured = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # 不设 proxy => 直连（nowcoder 需直连）
        ctx = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36")
        page = ctx.new_page()

        def on_response(resp):
            url = resp.url
            if any(k in url.lower() for k in ["api", "search", "job", "sparta", "fulltime"]):
                try:
                    ct = resp.headers.get("content-type", "")
                    body = resp.text()
                except Exception:
                    body = ""
                captured.append({"url": url, "status": resp.status, "ct": ct, "len": len(body), "body_head": body[:200]})

        page.on("response", on_response)
        page.goto(f"https://www.nowcoder.com/jobs/fulltime/center?query={KEYWORD}", timeout=40000)
        page.wait_for_timeout(8000)

        print("=== 捕获的请求 ===")
        for c in captured:
            print(f"[{c['status']}] {c['ct'][:30]} len={c['len']} {c['url'][:100]}")

        # 检查页面当前是否有搜索结果
        content = page.content()
        print("\n页面含 '网络工程师':", "网络工程师" in content)
        print("页面含 INITIAL_STATE:", "__INITIAL_STATE__" in content)

        # 截图留档
        page.screenshot(path="src/_explore.png", full_page=False)
        browser.close()

if __name__ == "__main__":
    main()
