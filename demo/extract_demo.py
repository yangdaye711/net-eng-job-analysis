# -*- coding: utf-8 -*-
"""
网络工程师 JD 信息抽取 demo

用途：验证本地 Ollama + Qwen2.5 是否可用，跑通一条招聘 JD 的结构化抽取。

前置：
  1. 已安装 Ollama（Windows）
  2. 已拉取模型：ollama pull qwen2.5:7b
  3. 依赖：pip install -r requirements.txt

用法：
  python extract_demo.py                # 抽取内置示例 JD
  python extract_demo.py --list         # 查看已安装模型
  python extract_demo.py --model qwen2.5:3b   # 换模型
"""
import json
import argparse
import requests

SAMPLE_JD = """【网络工程师】12-20K·14薪
岗位职责：
1. 负责公司骨干网、园区网及数据中心网络的规划、设计与实施；
2. 负责路由器、交换机、防火墙等网络设备的配置、维护与故障排查；
3. 参与 SDN、网络自动化运维平台的建设；
4. 编写网络运维文档与应急预案。
任职要求：
1. 本科及以上学历，计算机、网络工程相关专业；
2. 3年以上网络运维经验，熟悉 TCP/IP、OSPF、BGP、VLAN、VPN；
3. 熟悉华为、H3C 或思科设备，持有 HCIP/CCNP 及以上证书者优先；
4. 熟悉 Linux、Python 脚本，有 Ansible/Netmiko 自动化经验优先。
"""

SYSTEM_PROMPT = (
    "你是一名招聘信息结构化抽取助手。请从给定招聘 JD 文本中抽取以下字段，"
    "以严格的 JSON 格式输出（不要输出任何多余文字）：\n"
    "{\n"
    '  "岗位名称": "",\n'
    '  "薪资范围": "",\n'
    '  "学历要求": "",\n'
    '  "经验要求": "",\n'
    '  "技能要求": [""],\n'
    '  "证书要求": [""],\n'
    '  "工作城市": "",\n'
    '  "加分项": [""]\n'
    "}\n"
    "若某字段 JD 未提及，则填空字符串或空数组。"
)


def extract(api_url: str, model: str, jd_text: str) -> dict:
    resp = requests.post(
        f"{api_url}/api/chat",
        json={
            "model": model,
            "stream": False,
            "format": "json",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"招聘 JD 如下：\n{jd_text}"},
            ],
        },
        timeout=300,
    )
    resp.raise_for_status()
    content = resp.json()["message"]["content"]
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"raw": content}


def main() -> None:
    ap = argparse.ArgumentParser(description="网络工程师 JD 抽取 demo")
    ap.add_argument("--model", default="qwen2.5:7b")
    ap.add_argument("--url", default="http://localhost:11434")
    ap.add_argument("--list", action="store_true", help="仅列出已安装模型")
    args = ap.parse_args()

    if args.list:
        r = requests.get(f"{args.url}/api/tags", timeout=10)
        r.raise_for_status()
        print(json.dumps(r.json(), ensure_ascii=False, indent=2))
        return

    print(f"[*] 调用模型: {args.model}")
    result = extract(args.url, args.model, SAMPLE_JD)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
