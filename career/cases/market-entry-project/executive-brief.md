# Southeast Asia market entry / 东南亚市场进入与海外项目管理
Independent AI-assisted public-evidence study, not employment or actual corporate project participation. Evidence extracted 2027-01-01 UTC.
## Decision / 决策
Prioritize Vietnam for further due diligence; retain Thailand as the industrial-scale comparator. No investment approval without verified customer, regulatory and cost evidence.
优先开展越南尽调，保留泰国规模对照；客户、合规与成本证据未完成前不得批准投资。
## Market evidence / 市场证据
World Bank WDI 2024, current USD billions unless indicated:
| Country | GDP | Mfg/GDP | Derived mfg VA | Real growth | Trade/GDP |
|---|---:|---:|---:|---:|---:|
| Malaysia |422.43|22.49%|95.02|5.16%|137.75%|
| Thailand |529.39|24.24%|128.32|2.95%|135.72%|
| Vietnam |476.32|24.33%|115.90|7.04%|174.23%|
Derived manufacturing VA = GDP × manufacturing share / 100. Thailand leads scale; Vietnam leads growth and trade intensity. Trade includes imports and exports, and can exceed GDP. No weighted score, no spare-parts TAM. 2023 LPI API returned missing observations and is excluded.
制造业增加值=GDP乘制造业占比/100；泰国规模领先、越南增长和贸易比率领先。贸易包含进出口，不代表货运量或客户需求。本研究未进行主观加权，不虚构市场规模。2023 LPI API缺失值，不纳入。
## Real project / 真实项目
JD Property reported Long An (Tan Duc) groundbreaking on 31 Dec 2021; announced total area 100,000 m² and target Q3 2022 completion. Hai Phong’s 30 Jan 2022 disclosure targeted start Q3 2022 and completion Q2 2023; the 12 May 2022 reported ceremony stated revised Q4 2022 completion target, approximate 97,000 m² land and 5,000–50,000 m² leasing options. Targets are not actual performance; completion and capex not established by reviewed releases.
京东产发披露2021-12-31隆安开工仪式，规划面积10万平方米、预计2022年第三季度完工。海防2022-01-30公告预计2022第三季度开建、2023第二季度完工；2022-05-12披露开工仪式，并改为2022第四季度预计完工、约9.7万平方米土地及0.5万至5万平方米租赁面积。预计时间不等于实际绩效；所引资料未证实竣工与资本开支。
Vietnam Government Portal reported Viettel Post Lang Son phase one opening 11 Dec 2024, total investment nearly VND 3.3 trillion, whole park >143 ha, phase one ~58 ha. Its 16 Sep 2026 report described clearance capacity 1,500 vehicles/day. Capacity is not actual throughput. Whole-project investment cannot be divided by phase-one area or used to estimate JD expenditure.
越南政府门户披露Viettel Post谅山园区一期于2024-12-11启用，总投资近3.3万亿越南盾，全园超过143公顷，一期约58公顷；2026-09-16报道通关能力每天1500辆。容量非实际吞吐量，全园投资不能除以一期面积或用作京东支出。
## Proposed controls / 建议流程
Demand study A → parallel compliance B and tender C → investment gate D → facility/stock E → pilot F → handover G. Analyst proposal, not actual JD records. No invented durations; critical path cannot be calculated without duration evidence. Actual rent, payroll, freight, order volume, pricing, working capital, taxes, ROI and payback not disclosed. No synthetic forecasts. The workbook documents gaps, risk owners and required approvals. 
需求A→并行合规B和询价C→投资审批D→设施库存E→试运行F→移交G。此为建议流程，并非京东内部记录。无工期证据不能确定关键路径。实际租金、人工、运费、订单量、价格、营运资金、税务、ROI及回收期未披露。无模拟财务数据；工作簿列明缺口、风险及必要审批。
## Reproduce / 复现
Save both CSVs and reproduce.py in a shared folder. Install openpyxl using pip; run python reproduce.py. Optional --check-api compares current WDI revisions. Recalculate all derived values, inspect the dated baseline changes, identify budget evidence, and explain why a numeric ROI cannot be established. Personally complete and validate before résumé use.
## Sources / 来源
World Bank WDI [GDP](https://data.worldbank.org/indicator/NY.GDP.MKTP.CD), [growth](https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG), [manufacturing share](https://data.worldbank.org/indicator/NV.IND.MANF.ZS), [trade](https://data.worldbank.org/indicator/NE.TRD.GNFS.ZS); CC BY 4.0, [terms](https://data.worldbank.org/summary-terms-of-use), transformed/rounded. Exact project source URLs and labels in project-evidence.csv.
