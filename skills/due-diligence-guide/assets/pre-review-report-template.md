# 小微企业首贷户预审报告

> 生成时间：{execution_time}
> Skill 版本：due-diligence-guide v1.0.0
> 上游 Skill：vlm-verifier + business-profiling-analysis

---

## 一、报告基本信息

| 项目 | 内容 |
|------|------|
| 企业名称 | {company_name} |
| 信用代码 | {credit_code} |
| 所属行业 | {industry_code} — {industry_name} |
| 评估时间 | {execution_time} |
| vlm-verifier 结果 | {s1_anomalies_count} 项偏差（{s1_priority}） |
| 经营画像结果 | {s2_green}/{s2_yellow}/{s2_red}（绿/黄/红灯） |

---

## 二、材料核查摘要

> 来源：Skill 1 · vlm-verifier

{anomaly_summary_table}

---

## 三、经营画像摘要

> 来源：Skill 2 · business-profiling-analysis

### 信号灯一览

| 维度 | 信号灯 | 关键指标 | 一句话总结 |
|------|--------|---------|-----------|
| 流水健康度 | {flow_signal} | 月均 ¥{flow_avg} / DSCR {dscr} | {flow_summary} |
| 经营稳定性 | {stability_signal} | 季节性 {seasonality} / 纳税 {tax_level} | {stability_summary} |
| 上下游真实性 | {supply_signal} | 匹配度 {match_rate} | {supply_summary} |
| 实控人画像 | {owner_signal} | 担保覆盖 {guarantee_coverage}× | {owner_summary} |
| 首贷户专项 | {first_signal} | {other_bank_status} | {first_summary} |
| 贷款用途 | {purpose_signal} | 金额/营收 {ratio}× | {purpose_summary} |

---

## 四、尽调指引

> 以下为 AI 生成的现场核查动作清单。按优先级排序，仅含黄灯和红灯维度。绿灯维度不做专项核查。

### 🔴 优先核查

{due_diligence_priority_high}

### 🟡 常规核查

{due_diligence_priority_medium}

### 🟢 参考核实

{due_diligence_priority_low}

---

## 五、预授信参考

> 来源：定价引擎（pricing_engine_query）
> ⚠️ 以下区间仅供参考，不构成授信承诺。最终额度由审批岗决定。

| 项目 | 内容 |
|------|------|
| 预授信参考区间 | ¥{min_amount} — ¥{max_amount} |
| 原申请金额 | ¥{applied_amount} |
| 核减原因 | {reduction_reason} |

---

## 六、免责声明

> ⚠️ **免责声明**：本报告由 AI 辅助生成，仅作为预审阶段的参考材料。报告中的信号灯、尽调指引和预授信区间均为数据层面的分析结果，不代表任何形式的授信审批建议、风险定论或信贷决策。最终判断应由信贷审批专业人员结合现场尽调结果做出。报告中的行业基准数据和市场参考信息来自公开渠道，可能存在时效性差异。本 Skill 及报告输出不代表任何金融机构的审批意见。

---

*报告结束 · due-diligence-guide v1.0.0 · 审批确认后由系统自动归档至 LMS*
