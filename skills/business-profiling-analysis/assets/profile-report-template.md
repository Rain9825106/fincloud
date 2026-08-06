# 企业经营画像报告

> 生成时间：{execution_time}
> Skill 版本：business-profiling-analysis v2.0.0
> 上游 Skill：{upstream_skills}

---

## 一、报告基本信息

| 项目 | 内容 |
|------|------|
| 企业名称 | {company_name} |
| 信用代码 | {credit_code} |
| 所属行业 | {industry_code} — {industry_name} |
| 评估时间 | {execution_time} |
| 输入数据清单 | {input_files_list} |
| 上游疑点注入 | {vlm_verifier_anomalies_count} 项（来源：vlm-verifier） |

---

## 二、材料分类与数据质量

| 数据项 | 来源 | 时间范围 | 完整性 | 降级标注 |
|--------|------|---------|--------|---------|
| 银行流水 | IDP 解析 | {flow_period} | {flow_completeness} | {flow_downgrade} |
| 工商证照 | 数据平台 MCP | {license_date} | {license_completeness} | — |
| 税务评级 | 数据平台 MCP | {tax_period} | {tax_completeness} | — |
| 合同/发票 | IDP 解析 | {contract_period} | {contract_completeness} | {contract_downgrade} |
| 实控人征信 | 征信系统 | {credit_date} | {credit_completeness} | {credit_downgrade} |

---

## 三、五大维度画像

### 维度一 · 流水健康度

- **数据来源**：{flow_data_sources}
- **核心指标**：

| 指标 | 数值 | 信号灯 |
|------|------|--------|
| 月均流入 | ¥{monthly_avg} | — |
| 波动系数 | {volatility} | {volatility_signal} |
| DSCR | {dscr} | {dscr_signal} |
| 覆盖倍数 | {coverage} | {coverage_signal} |
| TOP1 集中度 | {concentration} | {concentration_signal} |

- **大额异动**：{abnormal_transactions}
- **一句话总结**：{cashflow_summary}
- **上游疑点关联**：{vlm_anomaly_refs}

### 维度二 · 经营稳定性

- **数据来源**：{stability_data_sources}
- **核心指标**：

| 指标 | 数值 | 信号灯 |
|------|------|--------|
| 季节性比值 | {seasonality} | {seasonality_signal} |
| 近 3 月趋势 | {trend_direction} | {trend_signal} |
| 纳税等级 | {tax_level} | {tax_signal} |

- **一句话总结**：{stability_summary}
- **上游疑点关联**：{vlm_anomaly_refs}

### 维度三 · 上下游真实性

- **数据来源**：{supply_chain_data_sources}
- **核心指标**：

| 指标 | 数值 | 信号灯 |
|------|------|--------|
| 主要对手方工商匹配度 | {match_rate} | {match_signal} |
| 合同 vs 流水一致性 | {consistency} | {consistency_signal} |
| TOP5 客户稳定性 | {customer_stability} | {stability_signal} |

- **一句话总结**：{supply_chain_summary}
- **上游疑点关联**：{vlm_anomaly_refs}

### 维度四 · 实控人画像

- **数据来源**：{owner_data_sources}
- **核心指标**：

| 指标 | 数值 | 信号灯 |
|------|------|--------|
| 个人信用状况 | {credit_status} | {credit_signal} |
| 对外担保数量 | {guarantee_count} | {guarantee_signal} |
| 关联企业数量 | {related_companies} | {related_signal} |

- **一句话总结**：{owner_summary}
- **上游疑点关联**：{vlm_anomaly_refs}

### 维度五 · 首贷户专项

- **数据来源**：{first_loan_data_sources}
- **核心指标**：

| 指标 | 数值 | 信号灯 |
|------|------|--------|
| 纳税等级 | {tax_level} | {tax_signal} |
| 行业景气方向 | {industry_trend} | {industry_signal} |
| 区域不良率 | {regional_npl} | {regional_signal} |

- **一句话总结**：{first_loan_summary}
- **上游疑点关联**：—

---

## 四、交叉验证结果

| 验证项 | 数据源 A | 数据源 B | 差异 | 结论 |
|--------|---------|---------|------|------|
| {check_name_1} | {source_a} | {source_b} | {diff} | {conclusion} |
| {check_name_2} | {source_a} | {source_b} | {diff} | {conclusion} |

---

## 五、异常信号汇总

### 已确认异常（红灯）
{confirmed_anomalies}

### 疑似异常（黄灯）
{suspected_anomalies}

### 待核实（灰灯）
{pending_items}

---

## 六、指标计算明细

| 指标 | 公式 | 输入值 | 计算过程 | 结果 |
|------|------|--------|---------|------|
| 月均流入 | Σ月度流入 / n | {monthly_values} | {calculation} | {result} |
| 波动系数 | σ / μ | {标准差} / {月均} | {calculation} | {result} |
| DSCR | (月均流入 − 必要支出) / 月还款额 | {inflow} − {expenses} / {payment} | {calculation} | {result} |
| 集中度 TOP1 | max(对手方金额) / Σ对手方金额 | {top1} / {total} | {calculation} | {result} |
| 覆盖倍数 | 月均流入 / 申报月营收 | {avg} / {declared} | {calculation} | {result} |
| 季节性 | max月 / min月 | {max} / {min} | {calculation} | {result} |

> 所有计算由 `scripts/profile_calculator.py` 执行，以上为结果摘录。

---

## 七、降级说明 + 免责声明

### 降级说明
{downgrade_details}

### 免责声明

> ⚠️ **免责声明**：本报告由 AI 辅助生成，仅作为经营画像分析的参考材料。报告中的信号灯仅为数据层面的预警提示，不构成任何形式的授信审批建议、风险定论或决策依据。最终判断应由信贷审批专业人员结合现场尽调结果做出。报告中的行业基准数据来自公开信息，可能存在时效性差异。本 Skill 及报告输出不代表任何金融机构的审批意见。

---

*报告结束 · business-profiling-analysis v1.0.0*
