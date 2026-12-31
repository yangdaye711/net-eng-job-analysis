# -*- coding: utf-8 -*-
"""
规则 baseline 抽取器：基于正则 + 词典的 JD 信息抽取

与大模型抽取对比的 baseline，抽取字段：edu / work_year / skills / certs
"""
from schema import SKILL_DICT, CERT_DICT, extract_edu, extract_workyear, match_dict


def rule_extract(requirements, infos):
    """对一条 JD 的任职要求 + 岗位职责做规则抽取"""
    req = requirements or ""
    info = infos or ""
    full = req + "\n" + info

    skills = sorted(match_dict(full, SKILL_DICT))
    certs = sorted(match_dict(full, CERT_DICT))
    # 学历/经验优先从任职要求里抽，抽不到再从全文抽
    edu = extract_edu(req) if extract_edu(req) != "不限" else extract_edu(full)
    work_year = extract_workyear(req) if extract_workyear(req) != "不限" else extract_workyear(full)

    return {"edu": edu, "work_year": work_year, "skills": skills, "certs": certs}


if __name__ == "__main__":
    sample_req = ("1、本科及以上学历，网络工程、计算机相关专业；"
                  "2、3年以上网络运维经验，熟悉 TCP/IP、OSPF、BGP、VLAN、VPN；"
                  "3、熟悉华为、H3C 或思科设备，持有 HCIP/CCNP 及以上证书者优先；"
                  "4、熟悉 Linux、Python 脚本，有 Ansible/Netmiko 自动化经验优先。")
    sample_info = "1、负责公司网络规划、设计与实施；2、负责网络设备配置、维护与故障排查。"
    import json
    print(json.dumps(rule_extract(sample_req, sample_info), ensure_ascii=False, indent=2))
