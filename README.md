# 会员空间平台 · 知识社群的内容组织与付费续费机制研究

本项目为「会员空间平台」一期蓝图与命名阶段（Stage i）的行业标杆研究交付物，聚焦 **知识星球** 与 **得到** 两家公开运营的知识社群与知识服务平台，系统研究内容组织与检索方式、会员周期与续费退款规则结构、社群互动机制、创作者后台数据指标口径、内容审核合规流程及知识复用方式，并将可借鉴点映射至平台三大核心模块（知识库与 SOP 工作台、微信小程序会员端、管理驾驶舱），同时剖析 B2B 企业会员空间与 B2C 大众知识付费的适用边界。

## 交付物清单

- `docs/memo.md`：标杆研究备忘录（按「对象、做法、可借鉴点、不适用点、公开来源链接」五段结构撰写，3000–5000 字，不含价格数值）
- `docs/content_organization_matrix.md` 与 `docs/content_organization_matrix.csv`：`内容单元 × 组织方式` 矩阵（8 类内容单元，注明检索方式与来源编号）
- `docs/renewal_flow.md`：会员到期前提醒至续费或流失的 7 步闭环流程（明确每步触发时间点与触达渠道）
- `sources.csv`：12 条公开来源登记表（含访问日期与用途说明，均已实测 HTTP 200）
- `scripts/check_sources.py`：交付物完整性、无价格数值及公开来源 HTTP 200 在线核验脚本
- `tests/test_research_deliverables.py`：交付物自动化验收测试集

## 运行与测试方法

安装测试依赖（仅需 `pytest`）：

```bash
pip install pytest
```

执行公开来源 HTTP 200 核验与交付物全量检查：

```bash
python scripts/check_sources.py
```

执行自动化验收测试：

```bash
python -m pytest -v
```

## 测试结果

最近一次全量验收结果（5 项测试全部通过，12 条公开来源均实测返回 HTTP 200）：

```text
tests/test_research_deliverables.py::test_memo_structure_and_length PASSED [ 20%]
tests/test_research_deliverables.py::test_content_organization_matrix PASSED [ 40%]
tests/test_research_deliverables.py::test_renewal_flow_steps PASSED      [ 60%]
tests/test_research_deliverables.py::test_sources_offline_integrity PASSED [ 80%]
tests/test_research_deliverables.py::test_no_price_numbers_anywhere PASSED [100%]

============================== 5 passed in 0.08s ==============================
```
