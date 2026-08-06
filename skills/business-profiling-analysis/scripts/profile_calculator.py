#!/usr/bin/env python3
"""
小微企业首贷户经营画像 — 确定性指标计算脚本

用途：接收结构化流水数据，计算六大关键指标。
      对应 SKILL.md 步骤 2（规则引擎确定性计算）。

输入：JSON — 流水明细 + 对手方 + 申报/贷款参数
输出：JSON — 六大指标 + 信号灯

作者：business-profiling-analysis Skill v1.0
"""

import json
import sys
from statistics import mean, stdev
from typing import Any


# ---------- 核心计算函数 ----------

def calc_monthly_avg(records: list[dict]) -> float:
    """月均流入"""
    inflows = [r["inflow"] for r in records]
    return round(mean(inflows), 2)


def calc_volatility(records: list[dict]) -> float | None:
    """波动系数 = 标准差 / 月均"""
    inflows = [r["inflow"] for r in records]
    if len(inflows) < 3:
        return None
    avg = mean(inflows)
    return round(stdev(inflows) / avg, 4) if avg > 0 else None


def calc_dscr(
    records: list[dict],
    necessary_expenses: dict[str, float],
    monthly_payment: float,
) -> float | None:
    """DSCR = (月均流入 − 月必要支出) / 月还款额"""
    avg_inflow = mean(r["inflow"] for r in records)
    total_expense = sum(necessary_expenses.values())
    if monthly_payment <= 0:
        return None
    return round((avg_inflow - total_expense) / monthly_payment, 4)


def calc_concentration(counterparties: list[dict]) -> float | None:
    """TOP1 对手方集中度"""
    total = sum(c["amount"] for c in counterparties)
    if total <= 0:
        return None
    top1 = max(c["amount"] for c in counterparties)
    return round(top1 / total, 4)


def calc_coverage(records: list[dict], declared_monthly: float) -> float | None:
    """覆盖倍数 = 月均流水 / 申报月营收"""
    avg_inflow = mean(r["inflow"] for r in records)
    if declared_monthly <= 0:
        return None
    return round(avg_inflow / declared_monthly, 4)


def calc_seasonality(records: list[dict]) -> float | None:
    """季节性 = max月 / min月，<1.5 平稳，1.5-2.5 中等，>2.5 强季节性"""
    inflows = [r["inflow"] for r in records]
    min_val = min(inflows)
    if min_val <= 0:
        return None
    return round(max(inflows) / min_val, 4)


# ---------- 信号灯判断 ----------

def signal_dscr(value: float | None) -> str:
    if value is None:
        return "grey"
    if value >= 1.5:
        return "green"
    if value >= 1.0:
        return "yellow"
    return "red"


def signal_volatility(value: float | None) -> str:
    if value is None:
        return "grey"
    if value <= 0.3:
        return "green"
    if value <= 0.5:
        return "yellow"
    return "red"


def signal_concentration(value: float | None) -> str:
    if value is None:
        return "grey"
    if value <= 0.5:
        return "green"
    if value <= 0.8:
        return "yellow"
    return "red"


def signal_seasonality(value: float | None) -> str:
    if value is None:
        return "grey"
    if value < 1.5:
        return "green"
    if value <= 2.5:
        return "yellow"
    return "red"


def signal_coverage(value: float | None) -> str:
    if value is None:
        return "grey"
    if value >= 0.8:
        return "green"
    if value >= 0.5:
        return "yellow"
    return "red"


# ---------- 主函数 ----------

def compute_profile(input_data: dict[str, Any]) -> dict[str, Any]:
    records = input_data.get("flow_records", [])
    if not records:
        return {"error": "empty flow_records"}

    counterparties = input_data.get("counterparties", [])
    declared_monthly = input_data.get("declared_monthly_revenue", 0)
    monthly_payment = input_data.get("monthly_payment", 0)
    necessary_expenses = input_data.get("necessary_expenses", {})

    monthly_avg = calc_monthly_avg(records)
    volatility = calc_volatility(records)
    dscr = calc_dscr(records, necessary_expenses, monthly_payment)
    concentration = calc_concentration(counterparties)
    coverage = calc_coverage(records, declared_monthly)
    seasonality = calc_seasonality(records)

    return {
        "company_name": input_data.get("company_name", "unknown"),
        "period": f"{records[0]['month']} - {records[-1]['month']}",
        "months_count": len(records),
        "indicators": {
            "monthly_avg_inflow": {"value": monthly_avg, "unit": "CNY", "signal": signal_coverage(coverage)},
            "volatility_coefficient": {"value": volatility, "signal": signal_volatility(volatility)},
            "dscr": {"value": dscr, "signal": signal_dscr(dscr)},
            "concentration_top1": {"value": concentration, "signal": signal_concentration(concentration)},
            "coverage_multiple": {"value": coverage, "signal": signal_coverage(coverage)},
            "seasonality_ratio": {"value": seasonality, "signal": signal_seasonality(seasonality)},
        },
        "summary": {
            "red_count": [
                signal_dscr(dscr),
                signal_volatility(volatility),
                signal_concentration(concentration),
                signal_coverage(coverage),
                signal_seasonality(seasonality),
            ].count("red"),
            "yellow_count": [
                signal_dscr(dscr),
                signal_volatility(volatility),
                signal_concentration(concentration),
                signal_coverage(coverage),
                signal_seasonality(seasonality),
            ].count("yellow"),
        },
    }


# ---------- CLI ----------

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Usage: profile_calculator.py <input.json>"}, ensure_ascii=False))
        sys.exit(1)

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        data = json.load(f)

    result = compute_profile(data)
    print(json.dumps(result, ensure_ascii=False, indent=2))
