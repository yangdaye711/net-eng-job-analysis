# -*- coding: utf-8 -*-
"""
信息抽取字段 schema 与技能/证书词典

抽取字段（统一标准，供 gold 标注、规则 baseline、大模型抽取共用）：
- edu       学历要求（单值）：不限 / 大专 / 本科 / 硕士 / 博士
- work_year 经验要求（单值）：不限 / 应届 / 1年以下 / 1-3年 / 3-5年 / 5-10年 / 10年以上
- skills    技能要求（多值，归一化标准名）
- certs     证书要求（多值，归一化标准名）

标注规范：
1. 技能只标注 JD 中「明确要求或涉及」的项，不推断；同义词归一化到标准名。
2. 证书只标注明确提到的证书名。
3. 学历/经验取 JD 中最高要求（如"本科及以上"->本科）。
"""

EDU_LEVELS = ["不限", "大专", "本科", "硕士", "博士"]
WORK_YEARS = ["不限", "应届", "1年以下", "1-3年", "3-5年", "5-10年", "10年以上"]

# 技能词典：标准名 -> 匹配子串列表（大小写不敏感匹配）
SKILL_DICT = {
    # 网络协议
    "TCP/IP": ["tcp/ip", "tcp ip", "tcp/ip协议"],
    "OSPF": ["ospf"],
    "BGP": ["bgp"],
    "VLAN": ["vlan"],
    "VPN": ["vpn"],
    "MPLS": ["mpls"],
    "STP": ["stp", "生成树"],
    "VRRP": ["vrrp", "虚拟路由冗余"],
    "DNS": ["dns"],
    "DHCP": ["dhcp"],
    "IPv6": ["ipv6"],
    "NAT": ["nat"],
    "ACL": ["acl"],
    "QoS": ["qos"],
    # 网络技术
    "路由交换": ["路由交换", "路由与交换", "数通"],
    "无线网络": ["无线", "wlan", "wifi", "wi-fi"],
    "SDN": ["sdn", "软件定义网络"],
    "SD-WAN": ["sd-wan", "sdwan"],
    "网络自动化": ["网络自动化", "自动化运维", "自动化"],
    "网络监控": ["网络监控", "监控", "zabbix", "prometheus"],
    "网络规划": ["网络规划", "网络设计", "组网"],
    "网络运维": ["网络运维", "网络维护", "网络运营"],
    "网络排障": ["排障", "故障排查", "故障处理", "troubleshoot"],
    "数据中心": ["数据中心", "idc"],
    "虚拟化": ["虚拟化", "vmware", "kvm"],
    "云计算": ["云计算", "云平台", "公有云", "私有云", "openstack"],
    # 网络设备
    "路由器": ["路由器"],
    "交换机": ["交换机"],
    "防火墙": ["防火墙", "firewall"],
    "负载均衡": ["负载均衡", "f5", "lvs", "nginx"],
    "WAF": ["waf"],
    "IDS/IPS": ["ids", "ips", "入侵检测", "入侵防御"],
    # 厂商设备
    "华为": ["华为", "huawei"],
    "H3C": ["h3c", "华三"],
    "思科": ["思科", "cisco"],
    "锐捷": ["锐捷", "ruijie"],
    "深信服": ["深信服", "sangfor"],
    "天融信": ["天融信"],
    "奇安信": ["奇安信"],
    # 系统与语言
    "Linux": ["linux"],
    "Windows Server": ["windows server", "windows"],
    "Python": ["python"],
    "Shell": ["shell", "脚本"],
    "Ansible": ["ansible"],
    "Netmiko": ["netmiko"],
    "Docker": ["docker", "容器"],
    "Kubernetes": ["kubernetes", "k8s"],
    # 安全技术
    "渗透测试": ["渗透", "渗透测试", "pentest"],
    "漏洞扫描": ["漏洞扫描", "漏扫", "nessus"],
    "安全审计": ["安全审计", "审计"],
    "攻防": ["攻防", "红蓝", "红队", "蓝队"],
    "等保": ["等保", "等级保护"],
    "应急响应": ["应急响应", "应急", "安全事件"],
    "安全运营": ["安全运营", "soc", "态势感知"],
    "Wireshark": ["wireshark", "抓包"],
    "Nmap": ["nmap"],
}

# 证书词典：标准名 -> 匹配子串列表
CERT_DICT = {
    "HCIA": ["hcia"],
    "HCIP": ["hcip"],
    "HCIE": ["hcie"],
    "CCNA": ["ccna"],
    "CCNP": ["ccnp"],
    "CCIE": ["ccie"],
    "CISP": ["cisp"],
    "CISP-PTE": ["cisp-pte", "cisp pte"],
    "CISSP": ["cissp"],
    "CISA": ["cisa"],
    "OSCP": ["oscp"],
    "Security+": ["security+"],
    "RHCE": ["rhce"],
    "RHCA": ["rhca"],
    "PMP": ["pmp"],
    "软考网络工程师": ["软考网络工程师", "网络工程师（软考"],
    "软考信息安全工程师": ["软考信息安全", "信息安全工程师（软考"],
}

# 学历正则（顺序很重要，从高到低）
EDU_PATTERNS = [
    ("博士", r"博士"),
    ("硕士", r"硕士"),
    ("本科", r"本科|学士"),
    ("大专", r"大专|专科"),
]

# 经验正则
WORKYEAR_PATTERNS = [
    ("10年以上", r"10\s*年|十年以上|10年以上"),
    ("5-10年", r"[5-9]\s*年|五到十年|5-10年|5~10年"),
    ("3-5年", r"[34]\s*年|3-5年|3~5年|3到5年"),
    ("1-3年", r"[12]\s*年|1-3年|1~3年|一到三年"),
    ("应届", r"应届|毕业生|校招|实习"),
    ("1年以下", r"一年以下|1年以下|无经验"),
]


def match_dict(text, dct):
    """在文本中匹配词典，返回命中的标准名集合"""
    if not text:
        return set()
    low = text.lower()
    hits = set()
    for std, aliases in dct.items():
        for a in aliases:
            if a in low:
                hits.add(std)
                break
    return hits


def extract_edu(text):
    if not text:
        return "不限"
    low = text.lower()
    if "学历不限" in low or "不限学历" in low:
        return "不限"
    for std, pat in EDU_PATTERNS:
        import re
        if re.search(pat, text):
            return std
    return "不限"


def extract_workyear(text):
    if not text:
        return "不限"
    if "经验不限" in text or "不限经验" in text:
        return "不限"
    import re
    for std, pat in WORKYEAR_PATTERNS:
        if re.search(pat, text):
            return std
    return "不限"
