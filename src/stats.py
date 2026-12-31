# -*- coding: utf-8 -*-
"""岗位画像数据统计：全量核心岗的技能聚类、薪资、学历、经验、证书分布"""
import json
from collections import Counter
from rule_baseline import rule_extract

# 技能聚类（类别 -> 技能名列表）
SKILL_GROUPS = {
    "网络协议": ["TCP/IP", "OSPF", "BGP", "VLAN", "VPN", "MPLS", "STP", "VRRP", "DNS", "DHCP", "IPv6", "NAT", "ACL", "QoS"],
    "网络技术": ["路由交换", "无线网络", "SDN", "SD-WAN", "网络自动化", "网络监控", "网络规划", "网络运维", "网络排障", "数据中心", "虚拟化", "云计算"],
    "网络设备": ["路由器", "交换机", "防火墙", "负载均衡", "WAF", "IDS/IPS"],
    "厂商设备": ["华为", "H3C", "思科", "锐捷", "深信服", "天融信", "奇安信"],
    "系统与语言": ["Linux", "Windows Server", "Python", "Shell", "Ansible", "Netmiko", "Docker", "Kubernetes"],
    "安全技术": ["渗透测试", "漏洞扫描", "安全审计", "攻防", "等保", "应急响应", "安全运营", "Wireshark", "Nmap"],
}


def main():
    core = json.load(open("data/clean_jobs_core.json", encoding="utf-8"))
    print(f"核心岗 {len(core)} 条")

    # 全量技能抽取
    all_skills = Counter()
    all_certs = Counter()
    for j in core:
        r = rule_extract(j["requirements"], j["infos"])
        all_skills.update(r["skills"])
        all_certs.update(r["certs"])

    print("\n=== 技能频率 Top 25 ===")
    for k, v in all_skills.most_common(25):
        print(f"  {k}: {v}")

    print("\n=== 技能聚类统计 ===")
    group_totals = {}
    for g, skills in SKILL_GROUPS.items():
        total = sum(all_skills[s] for s in skills)
        group_totals[g] = total
        top = sorted(((s, all_skills[s]) for s in skills if all_skills[s]), key=lambda x: -x[1])[:5]
        print(f"  {g}（合计 {total} 次）: {top}")

    print("\n=== 证书频率 ===")
    for k, v in all_certs.most_common(10):
        print(f"  {k}: {v}")

    # 薪资分布
    sal = [j for j in core if j["salary_text"] != "面议"]
    mins = [j["salary_min_k"] for j in sal if j.get("salary_min_k")]
    maxs = [j["salary_max_k"] for j in sal if j.get("salary_max_k")]
    print(f"\n=== 薪资 ===")
    print(f"  明确薪资 {len(sal)}/{len(core)} 条")
    if mins:
        print(f"  月薪下限中位数 {sorted(mins)[len(mins)//2]}K，上限中位数 {sorted(maxs)[len(maxs)//2]}K")

    # 学历/经验/城市（复用 clean 字段）
    print("\n=== 学历分布 ===")
    print(dict(Counter(j["edu_level"] for j in core)))
    print("=== 经验分布 ===")
    print(dict(Counter(j["work_year"] for j in core)))
    print("=== 城市 Top8 ===")
    print(dict(Counter(j["city"] for j in core).most_common(8)))


if __name__ == "__main__":
    main()
