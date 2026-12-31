# -*- coding: utf-8 -*-
"""生成岗位画像静态图表（PNG），输出到 charts/ 目录，供 README 与报告引用。"""
import json
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from rule_baseline import rule_extract

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

SKILL_GROUPS = {
    "系统与语言": ["Linux", "Windows Server", "Python", "Shell", "Ansible", "Netmiko", "Docker", "Kubernetes"],
    "网络技术": ["路由交换", "无线网络", "SDN", "SD-WAN", "网络自动化", "网络监控", "网络规划", "网络运维", "网络排障", "数据中心", "虚拟化", "云计算"],
    "安全技术": ["渗透测试", "漏洞扫描", "安全审计", "攻防", "等保", "应急响应", "安全运营", "Wireshark", "Nmap"],
    "网络协议": ["TCP/IP", "OSPF", "BGP", "VLAN", "VPN", "MPLS", "STP", "VRRP", "DNS", "DHCP", "IPv6", "NAT", "ACL", "QoS"],
    "网络设备": ["路由器", "交换机", "防火墙", "负载均衡", "WAF", "IDS/IPS"],
    "厂商设备": ["华为", "H3C", "思科", "锐捷", "深信服", "天融信", "奇安信"],
}

C_BLUE = "#3b82f6"
C_TEAL = "#14b8a6"
C_SERIES = ["#3b82f6", "#14b8a6", "#f97316", "#8b5cf6", "#ec4899", "#f59e0b"]


def main():
    core = json.load(open("data/clean_jobs_core.json", encoding="utf-8"))

    all_skills = Counter()
    for j in core:
        r = rule_extract(j["requirements"], j["infos"])
        all_skills.update(r["skills"])

    # 1) 技能聚类横向条形图
    groups = sorted(SKILL_GROUPS.items(), key=lambda kv: -sum(all_skills[s] for s in kv[1]))
    labels = [g for g, _ in groups]
    values = [sum(all_skills[s] for s in skills) for _, skills in groups]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(labels, values, color=C_SERIES[:len(labels)])
    ax.invert_yaxis()
    for i, v in enumerate(values):
        ax.text(v + 6, i, str(v), va="center", fontsize=10, color="#333")
    ax.set_xlabel("出现频次（次）")
    ax.set_title("网络工程师技能六大类出现频次（n=241 条核心岗）")
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig("charts/skill_cluster.png", dpi=150)
    plt.close()

    # 2) 学历 + 经验（1x2 子图）
    edu = Counter(j["edu_level"] for j in core)
    exp = Counter(j["work_year"] for j in core)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    edu_order = ["本科", "不限", "硕士", "大专", "博士"]
    edu_vals = [edu.get(k, 0) for k in edu_order]
    wedges, _, autotexts = axes[0].pie(
        edu_vals, autopct="%1.0f%%", colors=C_SERIES[:len(edu_order)],
        startangle=90, wedgeprops=dict(width=0.5, edgecolor="white"), pctdistance=0.78)
    for t in autotexts:
        t.set_color("#333")
        t.set_fontsize(9)
    axes[0].legend(wedges, [f"{k} ({v})" for k, v in zip(edu_order, edu_vals)],
                   loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=9, frameon=False)
    axes[0].set_title("学历要求分布")
    exp_order = ["经验不限", "1年以下", "1-3年", "3-5年", "5-10年"]
    exp_vals = [exp.get(k, 0) for k in exp_order]
    axes[1].bar(exp_order, exp_vals, color=C_BLUE)
    for i, v in enumerate(exp_vals):
        axes[1].text(i, v + 1, str(v), ha="center", fontsize=10, color="#333")
    axes[1].set_title("经验要求分布")
    axes[1].spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig("charts/edu_exp.png", dpi=150)
    plt.close()

    # 3) 城市分布
    city = Counter(j["city"] for j in core).most_common(8)
    cities = [c for c, _ in city][::-1]
    cv = [v for _, v in city][::-1]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.barh(cities, cv, color=C_TEAL)
    for i, v in enumerate(cv):
        ax.text(v + 0.5, i, str(v), va="center", fontsize=10, color="#333")
    ax.set_xlabel("岗位数")
    ax.set_title("网络工程师岗位城市分布 Top8")
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig("charts/city_dist.png", dpi=150)
    plt.close()

    print("已生成 charts/skill_cluster.png、edu_exp.png、city_dist.png")


if __name__ == "__main__":
    main()
