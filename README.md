# hf-license-analysis

《开源软件开发导论》第 24 组实践 4-2：**基于 Hugging Face 的开源模型供应链与许可证分析**

小组成员：24371018 李雨豪 · 24371418 张世涵 · 23371322 钱畅

---

## 项目简介与中期进展（MVP v0.2）

本项目面向 Hugging Face 生态，构建“**采集整合 → 许可规范 → 供应链网络 → 兼容分析 → 展示与分析**”五模块流水线。当前已完成端到端可运行 MVP，并在 **2026-12-13** 实测快照上完成验证：

- **真实采集规模**：204 个模型 + 68 个数据集 + 82 条 `trained_on` 边 + 204 条模型衍生边
- **多源许可规范**：覆盖 30 类常见及 AI 定制许可证的五维结构化画像（商用/署名/SA/衍生/领域），支持平台标签、YAML 与 README 交叉细化与冲突识别
- **供应链网络**：539 节点 / 830 边有向图，自动发现最深 4 跳衍生链，支持 1-hop / 2-hop 子图查询
- **五级兼容引擎**：14 条可解释规则，输出 `Compatible` / `Likely Compatible` / `Conflict` / `Insufficient Information` / `Needs Legal Review` 与完整证据链
- **展示与接口**：独立交互式 Web 原型（`web/index.html`）、零依赖 REST API 服务（`src/serve_api.py`）、15 份自动生成的 Markdown/JSON 出处卡片

## 目录结构

```text
hf-license-analysis/
├── src/
│   ├── collect_hf.py              # 模块1：分层抽样采集与原始快照导出
│   ├── enrich_closure.py          # 模块1：关键上游基模型与数据集闭环补齐
│   ├── license_normalizer.py      # 模块2：多源许可提取与五维结构化画像
│   ├── build_graph.py             # 模块3：供应链有向图与拓扑统计
│   ├── compatibility_analyzer.py  # 模块4：14条规则五级兼容引擎
│   ├── run_analysis.py            # 模块5：全链路分析、统计与出处卡片生成
│   ├── generate_charts.py         # 模块5：实测统计图表绘制
│   └── serve_api.py               # 模块5：REST API 与静态原型服务
├── web/
│   ├── index.html                 # 交互式列表、详情、供应链图谱与冲突看板
│   └── app_data.js                # 离线可打开的前端数据包
├── data/
│   ├── raw/                       # 原始快照 snapshot.json 与采集日志
│   ├── processed/                 # models.csv / datasets.csv / 关系边表
│   └── analysis/                  # summary.json / conflicts_and_findings.csv / 出处卡片
├── docs/
│   └── data_dictionary.md         # 数据字典
└── tests/
    └── test_pipeline.py           # 单元测试（8/8 通过）
```

## 快速复现

```bash
# 1. 基于已有快照重新运行全链路分析（离线秒级复现）
python src/run_analysis.py

# 2. 运行单元测试
python tests/test_pipeline.py

# 3. 启动本地 Web 原型与 REST API（浏览器访问 http://127.0.0.1:8080）
python src/serve_api.py 8080

# 4. 如需重新在线采集 Hugging Face 最新快照
python src/collect_hf.py
python src/enrich_closure.py
python src/run_analysis.py
```
