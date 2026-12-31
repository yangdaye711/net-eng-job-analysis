# -*- coding: utf-8 -*-
"""临时探测：dump 第一条职位关键字段 + 分页信息"""
import json

path = r"C:\Users\l\AppData\Local\Temp\nc_search2.html"
html = open(path, encoding="utf-8").read()

idx = html.find("window.__INITIAL_STATE__=")
state, _ = json.JSONDecoder().raw_decode(html, html.find("{", idx))

center = state["store"]["fulltimeCenter"]
print("=== fulltimeCenter 顶层字段 ===")
for k, v in center.items():
    if not isinstance(v, list):
        print(f"  {k} = {json.dumps(v, ensure_ascii=False)[:120]}")

jl = center["jobList"]
print("\n=== 第一条职位关键字段 ===")
j = jl[0]
for k in ["id", "jobName", "companyNameText", "salaryText", "jobCity", "jobAddress",
          "eduLevel", "workYearType", "industryName", "companyFinancingText",
          "recruitType", "refreshTime"]:
    print(f"  {k} = {json.dumps(j.get(k), ensure_ascii=False)[:100]}")

print("\n=== ext 字段(JD正文) ===")
ext = j.get("ext", "")
print("ext 原始(前500):", ext[:500])
try:
    extj = json.loads(ext)
    print("\next 解析后 keys:", list(extj.keys()))
    for k, v in extj.items():
        print(f"  [{k}] = {json.dumps(v, ensure_ascii=False)[:300]}")
except Exception as e:
    print("ext 解析失败:", e)
