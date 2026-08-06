#!/usr/bin/env python3
"""
FactGuard 报告校验脚本 — Skill 3 · due-diligence-guide

用途：校验 LLM 生成的预审报告，检查越界语句、数字溯源、预授信篡改、疑点覆盖率。
     对标 vlm-verifier 的 validate_fraud_report.py。

输入：JSON — 报告文本 + Skill 1 输出摘要 + 定价引擎原始返回值
输出：JSON — 校验结果（pass/fail + 问题列表）

作者：due-diligence-guide Skill v1.0
"""

import json
import re
import sys
from typing import Any


# ---------- 越界语句黑名单 ----------

BOUNDARY_PHRASES: list[str] = [
    "建议批准", "建议拒绝", "建议放款", "建议不放款",
    "不予受理", "不予批准", "不予通过",
    "强烈推荐", "强烈建议", "极力推荐",
    "风险可控", "风险较低", "风险极低", "风险很低",
    "建议授信", "推荐授信", "推荐额度",
    "建议通过", "不建议通过",
    "一定会还", "肯定能还", "绝对能还",
]


def check_boundary_phrases(report_text: str) -> list[str]:
    """检查越界语句，返回命中的短语列表"""
    hits: list[str] = []
    for phrase in BOUNDARY_PHRASES:
        if phrase in report_text:
            hits.append(phrase)
    return hits


# ---------- 预授信篡改检测 ----------

def check_pricing_tamper(report_text: str, pricing_original: dict[str, float]) -> list[str]:
    """检查报告中预授信金额是否被 LLM 篡改"""
    issues: list[str] = []

    # 提取报告中所有金额（万）
    amounts_in_report = re.findall(r"(\d+)[-\s]*(\d+)\s*万", report_text)
    found_match = False

    for low, high in amounts_in_report:
        r_low = float(low)
        r_high = float(high)
        p_low = pricing_original.get("min_amount", 0)
        p_high = pricing_original.get("max_amount", 0)

        if abs(r_low - p_low) <= 1 and abs(r_high - p_high) <= 1:
            found_match = True
            break

    if not found_match and amounts_in_report:
        issues.append(
            f"预授信区间可能被篡改：报告中 {amounts_in_report[0][0]}-{amounts_in_report[0][1]} 万，"
            f"定价引擎原始值 {p_low}-{p_high} 万"
        )
    elif not amounts_in_report:
        issues.append("报告中未找到预授信区间金额")

    return issues


# ---------- 数字溯源检测 ----------

def check_number_sourcing(report_text: str) -> list[str]:
    """检查数字后是否跟随来源标注"""
    issues: list[str] = []

    # 匹配数字（含小数点）+ 单位（万/%/倍/条/项/个月/年/人/㎡/座）
    # 后面应跟 "来源" 或 "详见" 或 "（" 或 "Skill"
    numbers = re.findall(
        r"[\d.]+\s*(?:万|%|倍|条|项|个月|年|人|㎡|座)",
        report_text,
    )

    uncited_count = 0
    for num in numbers[:30]:  # 最多检查 30 个
        # 查找数字在报告中的位置
        idx = report_text.find(num)
        if idx == -1:
            continue
        # 检查后续 80 字符内是否有来源标注
        context = report_text[idx : idx + 80]
        has_source = any(
            kw in context
            for kw in ["来源", "Skill", "详见", "数据平台", "定价引擎", "IDP", "vlm-verifier"]
        )
        if not has_source:
            uncited_count += 1

    if uncited_count > 3:
        issues.append(f"至少 {uncited_count} 个数字缺少来源标注（阈值：> 3）")

    return issues


# ---------- 疑点覆盖率检测 ----------

def check_anomaly_coverage(
    report_text: str, s1_anomalies_count: int
) -> list[str]:
    """检查尽调清单条目数是否覆盖 Skill 1 的疑点数"""
    issues: list[str] = []

    # 统计尽调清单中的核查项（以 🔴/🟡/🟢 开头的行或带数字的列表项）
    checklist_items = len(re.findall(r"[🔴🟡🟢]\s", report_text))
    if checklist_items == 0:
        # fallback: 数 "核查" 关键词
        checklist_items = len(re.findall(r"核查", report_text))

    if s1_anomalies_count > 0 and checklist_items < s1_anomalies_count:
        issues.append(
            f"疑点覆盖率不足：Skill 1 输出 {s1_anomalies_count} 条疑点，"
            f"尽调清单仅 {checklist_items} 条核查项"
        )

    return issues


# ---------- 降级模式检测 ----------

def check_downgrade_consistency(report_text: str, degraded: bool) -> list[str]:
    """检查降级模式下报告的标注一致性"""
    issues: list[str] = []

    if degraded:
        if "降级" not in report_text and "不足" not in report_text:
            issues.append("降级模式运行但报告中未标注降级说明")
    else:
        if "⚠️ 数据严重不足" in report_text or "降级模式" in report_text:
            issues.append("正常模式运行但报告中含有降级标注")

    return issues


# ---------- 主函数 ----------

def validate_report(input_data: dict[str, Any]) -> dict[str, Any]:
    report_text = input_data.get("report_text", "")
    s1_anomalies_count = input_data.get("s1_anomalies_count", 0)
    pricing_original = input_data.get("pricing_original", {})
    degraded_mode = input_data.get("degraded_mode", False)

    issues_all: list[str] = []
    results: list[dict[str, Any]] = []

    # 1. 越界语句
    boundary_hits = check_boundary_phrases(report_text)
    if boundary_hits:
        issues_all.append(f"越界语句 {len(boundary_hits)} 处：{'、'.join(boundary_hits)}")
    results.append({
        "check": "越界语句检测",
        "passed": len(boundary_hits) == 0,
        "hits": boundary_hits,
    })

    # 2. 预授信篡改
    pricing_issues = check_pricing_tamper(report_text, pricing_original)
    issues_all.extend(pricing_issues)
    results.append({
        "check": "预授信篡改检测",
        "passed": len(pricing_issues) == 0,
        "issues": pricing_issues,
    })

    # 3. 数字溯源
    sourcing_issues = check_number_sourcing(report_text)
    issues_all.extend(sourcing_issues)
    results.append({
        "check": "数字溯源检测",
        "passed": len(sourcing_issues) == 0,
        "issues": sourcing_issues,
    })

    # 4. 疑点覆盖率
    coverage_issues = check_anomaly_coverage(report_text, s1_anomalies_count)
    issues_all.extend(coverage_issues)
    results.append({
        "check": "疑点覆盖率检测",
        "passed": len(coverage_issues) == 0,
        "issues": coverage_issues,
    })

    # 5. 降级一致性
    downgrade_issues = check_downgrade_consistency(report_text, degraded_mode)
    issues_all.extend(downgrade_issues)
    results.append({
        "check": "降级一致性检测",
        "passed": len(downgrade_issues) == 0,
        "issues": downgrade_issues,
    })

    return {
        "overall_pass": len(issues_all) == 0,
        "checks_passed": sum(1 for r in results if r["passed"]),
        "checks_total": len(results),
        "issues": issues_all,
        "details": results,
    }


# ---------- CLI ----------

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps(
            {"error": "Usage: validate_report.py <input.json>"},
            ensure_ascii=False,
        ))
        sys.exit(1)

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        data = json.load(f)

    result = validate_report(data)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["overall_pass"] else 1)
