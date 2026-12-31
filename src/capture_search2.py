# -*- coding: utf-8 -*-
"""模拟牛客社招广场搜索，捕获带关键词的 square-search 请求参数"""
import json
from playwright.sync_api import sync_playwright

KEYWORD = "网络工程师"

def main():
    hits = []
    inputs = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36")
        page = ctx.new_page()

        def on_request(req):
            if "square-search" in req.url:
                hits.append({"method": req.method, "post_data": req.post_data})

        page.on("request", on_request)
        page.goto("https://www.nowcoder.com/jobs/fulltime/center", timeout=40000)
        page.wait_for_timeout(4000)

        # 找搜索框
        inputs = page.evaluate("""() => Array.from(document.querySelectorAll('input')).map(i => ({
            type: i.type, placeholder: i.placeholder, id: i.id, cls: i.className.slice(0,60)
        }))""")
        print("=== 页面 input 元素 ===")
        for i in inputs:
            print(json.dumps(i, ensure_ascii=False))

        # 尝试定位搜索框并输入
        try:
            sel = 'input[placeholder*="搜索"], input[placeholder*="职位"], input[type="search"]'
            box = page.query_selector(sel)
            if box:
                print("\n找到搜索框:", sel)
                box.fill(KEYWORD)
                box.press("Enter")
                page.wait_for_timeout(5000)
            else:
                print("\n未匹配到搜索框，尝试第一个 text input")
                box = page.query_selector('input[type="text"]')
                if box:
                    box.fill(KEYWORD)
                    box.press("Enter")
                    page.wait_for_timeout(5000)
        except Exception as e:
            print("搜索操作异常:", e)

        browser.close()

    print("\n=== square-search 请求 ===")
    for h in hits:
        print(json.dumps(h, ensure_ascii=False)[:400])

if __name__ == "__main__":
    main()
