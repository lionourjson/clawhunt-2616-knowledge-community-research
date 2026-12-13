"""研究交付物自动化验收测试。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_sources  # noqa: E402


def test_memo_structure_and_length() -> None:
    """备忘录字数在 3000–5000 之间，且覆盖五段结构、①–⑥问题及模块映射。"""
    errors = check_sources.check_memo(ROOT / "docs" / "memo.md")
    assert errors == [], f"memo.md 校验失败: {errors}"


def test_content_organization_matrix() -> None:
    """内容单元 × 组织方式表不少于 6 种，且每行注明检索方式与来源编号。"""
    errors = check_sources.check_matrix(
        ROOT / "docs" / "content_organization_matrix.csv",
        ROOT / "docs" / "content_organization_matrix.md",
    )
    assert errors == [], f"内容组织矩阵校验失败: {errors}"


def test_renewal_flow_steps() -> None:
    """续费流程不少于 5 步，且每步包含触发时间点与触达渠道。"""
    errors = check_sources.check_renewal_flow(ROOT / "docs" / "renewal_flow.md")
    assert errors == [], f"续费流程校验失败: {errors}"


def test_sources_offline_integrity() -> None:
    """来源登记表不少于 8 条且均包含有效访问日期与 URL。"""
    errors = check_sources.check_sources(ROOT / "sources.csv", verify_http=False)
    assert errors == [], f"sources.csv 校验失败: {errors}"


def test_no_price_numbers_anywhere() -> None:
    """全部交付物与文档中不出现任何价格数值。"""
    files = [
        ROOT / "docs" / "memo.md",
        ROOT / "docs" / "content_organization_matrix.md",
        ROOT / "docs" / "content_organization_matrix.csv",
        ROOT / "docs" / "renewal_flow.md",
        ROOT / "sources.csv",
        ROOT / "README.md",
    ]
    errors = check_sources.check_no_prices(files)
    assert errors == [], f"检测到价格数值: {errors}"
