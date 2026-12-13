"""研究交付物完整性与公开来源 HTTP 200 校验脚本。"""

from __future__ import annotations

import argparse
import csv
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
SOURCES_CSV = ROOT / "sources.csv"

PRICE_PATTERN = re.compile(
    r"(?:¥|\$|USD|RMB|\d+(?:\.\d+)?\s*(?:元|块|美元|人民币|折))"
)


def check_memo(memo_path: Path) -> list[str]:
    """校验研究备忘录字数、五段结构、研究问题覆盖及模块映射。"""
    errors: list[str] = []
    text = memo_path.read_text(encoding="utf-8")
    cjk_count = len(re.findall(r"[\u4e00-\u9fff]", text))
    non_ws_len = len(re.sub(r"\s+", "", text))
    total_len = len(text)

    if not (3000 <= total_len <= 5000):
        errors.append(f"memo.md 总字符数 {total_len} 不在 3000–5000 范围内")
    if not (3000 <= non_ws_len <= 5000):
        errors.append(f"memo.md 非空白字符数 {non_ws_len} 不在 3000–5000 范围内")
    if not (3000 <= cjk_count <= 5000):
        errors.append(f"memo.md 中文汉字数 {cjk_count} 不在 3000–5000 范围内")

    for section in ("## 一、对象", "## 二、做法", "## 三、可借鉴点", "## 四、不适用点", "## 五、公开来源链接"):
        if section not in text:
            errors.append(f"memo.md 缺少分段：{section}")

    for marker in ("①", "②", "③", "④", "⑤", "⑥"):
        if marker not in text:
            errors.append(f"memo.md 缺少研究问题 {marker}")

    for target in ("知识星球", "得到"):
        if target not in text:
            errors.append(f"memo.md 缺少研究对象：{target}")

    for module in ("知识库与 SOP 工作台", "微信小程序会员端", "管理驾驶舱"):
        if module not in text:
            errors.append(f"memo.md 可借鉴点缺少平台模块映射：{module}")

    takeaways_section = text.split("## 三、可借鉴点", 1)[-1].split("## 四、不适用点", 1)[0]
    takeaway_items = re.findall(r"^\d+\.\s+\*\*", takeaways_section, flags=re.M)
    if len(takeaway_items) < 5:
        errors.append(f"memo.md 可借鉴点仅 {len(takeaway_items)} 条，需不少于 5 条")

    non_app_section = text.split("## 四、不适用点", 1)[-1].split("## 五、公开来源链接", 1)[0]
    non_app_items = re.findall(r"^\d+\.\s+\*\*", non_app_section, flags=re.M)
    if len(non_app_items) < 3:
        errors.append(f"memo.md 不适用点仅 {len(non_app_items)} 条，需不少于 3 条")

    return errors


def check_matrix(csv_path: Path, md_path: Path) -> list[str]:
    """校验内容单元 × 组织方式表（CSV 与 Markdown）。"""
    errors: list[str] = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    if len(rows) < 6:
        errors.append(f"content_organization_matrix.csv 仅 {len(rows)} 种内容单元，需至少 6 种")

    for idx, row in enumerate(rows, start=1):
        if not row.get("内容单元", "").strip():
            errors.append(f"矩阵第 {idx} 行缺少内容单元")
        if not row.get("检索方式", "").strip():
            errors.append(f"矩阵第 {idx} 行缺少检索方式")
        if not re.search(r"S\d{2}", row.get("来源编号", "")):
            errors.append(f"矩阵第 {idx} 行缺少有效来源编号")

    md_text = md_path.read_text(encoding="utf-8")
    for row in rows:
        unit = row["内容单元"].strip()
        if unit and unit not in md_text:
            errors.append(f"content_organization_matrix.md 缺少内容单元：{unit}")

    return errors


def check_renewal_flow(flow_path: Path) -> list[str]:
    """校验续费流程描述不少于 5 步且每步含触发时间点与触达渠道。"""
    errors: list[str] = []
    text = flow_path.read_text(encoding="utf-8")
    steps = re.split(r"^###\s+第\s*\d+\s*步：", text, flags=re.M)[1:]
    if len(steps) < 5:
        errors.append(f"renewal_flow.md 仅 {len(steps)} 步，需不少于 5 步")

    for idx, block in enumerate(steps, start=1):
        if "触发时间点" not in block:
            errors.append(f"renewal_flow.md 第 {idx} 步缺少触发时间点")
        if "触达渠道" not in block:
            errors.append(f"renewal_flow.md 第 {idx} 步缺少触达渠道")

    return errors


def check_no_prices(paths: list[Path]) -> list[str]:
    """校验所有交付物中不出现任何价格数值。"""
    errors: list[str] = []
    for p in paths:
        content = p.read_text(encoding="utf-8")
        matches = PRICE_PATTERN.findall(content)
        if matches:
            errors.append(f"{p.name} 检测到疑似价格数值：{matches}")
    return errors


def check_sources(sources_path: Path, verify_http: bool = True) -> list[str]:
    """校验来源登记表数量、字段完整性及 HTTP 200 可达性。"""
    errors: list[str] = []
    with sources_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    if len(rows) < 8:
        errors.append(f"sources.csv 仅 {len(rows)} 条来源，需不少于 8 条")

    for idx, row in enumerate(rows, start=1):
        sid = row.get("id", "").strip()
        url = row.get("url", "").strip()
        access_date = row.get("access_date", "").strip()
        if not sid or not url:
            errors.append(f"sources.csv 第 {idx} 行缺少 id 或 url")
            continue
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", access_date):
            errors.append(f"{sid} access_date 格式非法：{access_date}")
            continue
        if verify_http:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    if resp.status != 200:
                        errors.append(f"{sid} {url} 返回状态码 {resp.status}")
                    else:
                        print(f"[OK 200] {sid} {url}")
            except urllib.error.URLError as exc:
                errors.append(f"{sid} {url} 请求失败：{exc}")

    return errors


def run_all_checks(verify_http: bool = True) -> list[str]:
    """执行全部交付物检查并返回错误列表。"""
    errors: list[str] = []
    errors.extend(check_memo(DOCS_DIR / "memo.md"))
    errors.extend(
        check_matrix(
            DOCS_DIR / "content_organization_matrix.csv",
            DOCS_DIR / "content_organization_matrix.md",
        )
    )
    errors.extend(check_renewal_flow(DOCS_DIR / "renewal_flow.md"))
    errors.extend(check_sources(SOURCES_CSV, verify_http=verify_http))
    errors.extend(
        check_no_prices(
            [
                DOCS_DIR / "memo.md",
                DOCS_DIR / "content_organization_matrix.md",
                DOCS_DIR / "content_organization_matrix.csv",
                DOCS_DIR / "renewal_flow.md",
                SOURCES_CSV,
                ROOT / "README.md",
            ]
        )
    )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="校验研究交付物与公开来源 HTTP 200 状态")
    parser.add_argument("--offline", action="store_true", help="跳过在线 HTTP 200 请求检查")
    args = parser.parse_args()

    errors = run_all_checks(verify_http=not args.offline)
    if errors:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
