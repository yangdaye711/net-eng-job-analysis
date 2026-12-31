# 网络工程师就业分析（大模型时代）

> 《开源人工智能》课程作业：大模型时代网络工程 / 网络安全就业分析、岗位画像与学习路径设计。

基于牛客网 **241 条**网络工程核心岗位 JD，完成「数据采集清洗 → 本地开源大模型信息抽取与评估 → 岗位画像 → 学习路径设计」全流程，全程可复现。

## 评分模块对照

| 评分模块 | 分值 | 对应产出 |
| --- | --- | --- |
| 数据采集与清洗 | 20 | `src/crawl_nowcoder.py`、`src/clean_jobs.py`、`data/` |
| 开源大模型文本分析评估 | 30 | `src/rule_baseline.py`、`src/qwen_extract.py`、`src/evaluate.py` |
| 目标岗位画像与任职要求 | 25 | `docs/岗位画像与学习路径.md`、`charts/` |
| 学习路径设计与阶段性产出 | 25 | 同上，阶段产出见文档 |
| 拓展 | +10 | Qwen 泛化出 482 个词典外新技能、LLM 智能告警分析 PoC 方向 |

## 核心结论速览

- **技能结构剧变**：`Python`(123) + `网络自动化`(102) 成为最高频技能，传统"路由交换"降为默认门槛；技能聚类中"系统与语言"类(419 次) 远超"网络协议"类(87 次)。
- **评估结果**：学历准确率 baseline 95% / Qwen 100%，经验 88.3% / 60%，技能 F1 87.3% / 67.6%，证书 100% / 100%。**规则 baseline 在已知词典上更准，但 Qwen 泛化出 482 个词典外新技能**，体现大模型对开放域抽取的价值。
- **岗位定位**：传统路由交换是入场券，Python/自动化是及格线，安全与云原生是晋升通道，大模型能力是差异化竞争力。

## 环境搭建

1. 安装 [Ollama](https://ollama.com)（Windows 安装包或 `winget install Ollama.Ollama`）
2. 拉取本地模型：

   ```bash
   ollama pull qwen2.5:7b
   ```

3. 安装 Python 依赖（Python 3.10+）：

   ```bash
   pip install -r requirements.txt
   ```

4. 跑通抽取 demo：

   ```bash
   python demo/extract_demo.py --list    # 查看已装模型
   python demo/extract_demo.py           # 抽取内置示例 JD
   ```

## 复现步骤

```bash
# 1. 采集牛客网网络工程 JD（17 关键词 × 实习/校招/社招）
python src/crawl_nowcoder.py

# 2. 清洗脱敏（公司名 sha1 匿名化、字段映射、核心岗筛选）
python src/clean_jobs.py

# 3. 分层采样 60 条评估集
python src/sample_eval.py

# 4. 生成人工 gold 标注
python src/gold_labels.py

# 5. 规则 baseline 与 Qwen 批量抽取
python src/qwen_extract.py

# 6. 计算精确率/召回率/F1、误差归因
python src/evaluate.py
python src/analyze_errors.py

# 7. 岗位画像统计 + 生成图表
python src/stats.py
python src/make_charts.py
```

> 注：`crawl_nowcoder.py` 依赖牛客网接口的 `csrfToken`（从 cookie 提取），网络受限时可直连（脚本内已设置 `session.trust_env = False`）。数据已随仓库提供（`data/`），可直接从第 3 步开始复现评估。

## 项目结构

```
net-eng-job-analysis/
├── demo/            # 抽取 demo（环境验证）
├── src/             # 采集、清洗、抽取、评估、画像统计、图表源码
├── data/            # 数据集（原始 + 脱敏 + gold 标注 + 抽取结果）
├── charts/          # 岗位画像静态图表（PNG）
├── docs/            # 岗位画像与学习路径报告
├── requirements.txt
└── README.md
```

## 岗位画像（图表）

### 技能聚类

![技能聚类](charts/skill_cluster.png)

### 学历与经验

![学历经验](charts/edu_exp.png)

### 城市分布

![城市分布](charts/city_dist.png)

完整画像与学习路径见 [`docs/岗位画像与学习路径.md`](docs/岗位画像与学习路径.md)。

## 方法与框架对齐

- **信息抽取**：规则 baseline（正则 + 词典）与本地 Qwen2.5-7B（`format: json` 结构化输出）双路对比，集合级 P/R/F1 + 分类准确率评估。
- **岗位画像**：对齐 NIST NICE（NIST SP 800-181）Work Role / TKS 框架。
- **大模型安全**：对齐 OWASP Top 10 for LLM Applications 2025（LLM01 Prompt Injection、LLM06 Excessive Agency 等）。

## 参考文献

- NIST SP 800-181 Rev.1, *Workforce Framework for Cybersecurity (NICE Framework)*.
- OWASP, *Top 10 for Large Language Model Applications* (2025).
- Ollama / Qwen2.5 官方文档.
