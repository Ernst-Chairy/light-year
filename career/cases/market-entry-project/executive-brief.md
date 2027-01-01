# 东南亚市场进入与海外项目管理 / Southeast Asia market entry & overseas project management
**Public-evidence independent study · AI-assisted · 2027-01-01 UTC**

## 01 · 决策备忘录 / 01 · Decision memorandum

研究问题：如果一家中国工业设备或标准零配件供应商希望在东南亚建立小规模区域备货和交付能力，应该首先在哪个市场完成商业尽调？以五国真实历史数据进行筛选，再用实际物流园区的披露证据检验候选位置。

Decision question: where should a Chinese industrial-equipment or standard spare-parts supplier first conduct commercial due diligence for a modest regional stock-and-delivery capability? Screen five markets using historical observations, then test location hypotheses against disclosed logistics projects.

建议：先做越南北部的第三方物流（3PL）服务商和客户需求尽调，暂不批准自建海外仓。印度尼西亚作为工业规模驱动的备选，马来西亚作为成熟多客户物流体系的对照；泰国保留第二线工业集群备选。菲律宾可作为后续需求验证市场，但目前不优先。

Recommendation: assess northern Vietnam customer demand and third-party logistics (3PL) providers first; do not approve an owned warehouse. Retain Indonesia as the industrial-scale alternative, Malaysia as a mature multi-client logistics benchmark, Thailand as a second-line industrial-cluster candidate, and the Philippines as a later demand-validation market.

这是独立的AI协作案头研究，不是任何企业委托、实际任职或现场项目经验。真实数据仅支持市场筛选，不能替代采购订单、租赁合同、税务意见或当地团队的验收记录。

This is independent, AI-assisted desk research, not a client engagement, employment or hands-on delivery. Real aggregate data supports screening, not purchase orders, leases, tax advice or local acceptance records.

## 02 · 数据工程及质量 / 02 · Data pipeline and quality

WDI API源2，版本日期2026-12-16；提取日期2027-01-01 UTC。五国、九指标、2010–2025的完整键网格共720行，713个有效观测、7个缺失；每行保留国家、指标代码、年份、单位、原始值、来源URL和数据版本。2010仅用于2011同比基数；长期图2011–2025，近期决策窗口2021–2025。

WDI API source 2, vintage 2026-12-16, retrieved 2027-01-01 UTC. Five markets × nine indicators × 2010–2025 yields 720 keyed rows, 713 nonmissing observations and seven missing cells. Each retains country, code, year, unit, original value, URL and vintage. 2010 exists only for the 2011 YoY base; chart context is 2011–25; decision window is 2021–25.

七项缺失为五国2025年集装箱港口吞吐量以及越南2024、2025年制造品进口占比，均保留空值，港口比较使用共同2024年口径。前七项指标2021–2025均完整。不能把缺失当0，或混合实际、预测和不同基价。

Missing cells are 2025 container port traffic for all five countries and Vietnam 2024–25 manufactured-import share; preserve blanks. Port comparison uses the common 2024 vintage. The first seven indicators are complete in 2021–25. Do not substitute zeros or mix forecasts or price bases.

宏观与产业指标：现价美元GDP衡量经济名义规模；制造业增加值采用2015年不变美元，用于跨期真实规模及增长比较；真实GDP增速为年增长率；贸易/GDP为进出口合计占GDP；FDI净流入/GDP是国际收支口径，与越南国家统计局注册或实际到资不同。

Nominal GDP measures current-dollar economic size; real manufacturing VA uses constant 2015 USD to compare production scale and growth over time. GDP growth is annual real growth; trade/GDP includes imports and exports; FDI net inflows/GDP is a balance-of-payments concept, distinct from Vietnam registration or disbursement series.

## 03 · 长周期：制造业增长格局发生了什么变化？ / 03 · Long-run context: manufacturing scale has shifted

将2011年制造业实际增加值设为100（各国各自基准），2025年越南达到307.44，马来西亚182.76，菲律宾174.99，印度尼西亚171.55，泰国117.15。越南实际制造业规模约为2011年3.07倍，而泰国仅为1.17倍。越南2011–2025 CAGR为8.35%，泰国1.14%。

Indexing each country’s real manufacturing VA to 2011 = 100 gives Vietnam 307.44 in 2025, Malaysia 182.76, Philippines 174.99, Indonesia 171.55 and Thailand 117.15. Vietnam was about 3.07× its 2011 level; Thailand 1.17×. The 14-interval CAGR is 8.35% versus 1.14%, respectively.

归一化只回答自身规模变化，不能直接比较各国实际产值。越南高速追赶不意味着已超过泰国工业总量，更不代表未来增速确定；需检查各国基期差异和产业结构。

Normalization describes change from each market’s own base, not absolute levels. Vietnam’s catch-up neither proves that its total industrial output exceeds Thailand nor guarantees continued growth; base size and sector composition matter.

![Real manufacturing VA index (2011=100); shaded band is the decision window.](manufacturing-trend.png)

实际制造业增加值指数：2011年=100；阴影为近期决策窗口。 / Real manufacturing VA index (2011=100); shaded band is the decision window.

## 04 · 五年决策窗口：规模、成长与外部依赖 / 04 · Recent five-year decision window: scale, growth and external exposure

下表采用2021–2025五年观察窗口，GDP增长率等采用五个年度的平均值；制造业CAGR按2021到2025四个年度间隔计算；样本标准差用n−1分母，反映观察期波动而不是未来风险概率。港口吞吐量使用共同2024年。

The five-year window uses five annual observations for means and sample standard deviations (n−1), whereas 2021–25 manufacturing CAGR spans four year-to-year intervals. Sample volatility describes history, not future risk probabilities. Container traffic uses common 2024.

越南制造业实际增加值114.87bn，和泰国116.34bn仅差1.47bn（越南约为泰国98.73%）。但是越南近期实际制造业CAGR 7.99%，泰国为−0.26%。印度尼西亚实际制造业规模257.52bn，为越南2.24倍，增速4.81%；若客户集中当地内需，印度尼西亚同样值得优先验证。

Vietnam’s 114.87bn real manufacturing VA is only 1.47bn below Thailand’s 116.34bn (about 98.73% of Thailand), but Vietnam’s recent real manufacturing CAGR is 7.99% versus −0.26%. Indonesia is 2.24× Vietnam’s scale at 257.52bn, growing 4.81%; a customer portfolio concentrated in Indonesian domestic demand could reverse the priority.

越南五年贸易/GDP均值179.88%，是印度尼西亚42.67%的4.22倍，显示不同的跨境业务暴露；不是货物流量或可服务市场倍数。FDI/GDP均值越南4.27%、马来西亚4.06%。越南FDI/GDP样本标准差仅0.03pp，马来西亚1.12pp，而越南GDP增速波动2.46pp高于印度尼西亚0.64pp和泰国0.52pp。资本流入比率稳定不代表经济增长稳定，也不代表单个项目风险低。

Vietnam’s mean trade/GDP of 179.88% is 4.22× Indonesia’s 42.67%, signaling different cross-border exposure, not 4.22× physical volume or serviceable market. Vietnam mean FDI/GDP was 4.27%, Malaysia 4.06%. Vietnamese FDI/GDP sample SD was 0.03pp versus Malaysian 1.12pp, while Vietnamese GDP-growth SD was 2.46pp versus Indonesia 0.64pp and Thailand 0.52pp. Stable inflow ratio is not stable real growth or low project risk.

![Actual annual real GDP growth; Vietnam and Malaysia saw sizable rebound variation, not a forecast.](growth-volatility.png)

真实GDP年度增速：越南、马来西亚的复苏波动明显；不能外推出预测。 / Actual annual real GDP growth; Vietnam and Malaysia saw sizable rebound variation, not a forecast.

| Country | 2025 GDP (current US$bn) | 2025 mfg VA (constant 2015 US$bn) | Mfg CAGR % | Mean real GDP growth % | GDP growth sample SD pp | Mean trade/GDP % | Mean FDI/GDP % | 2024 port traffic m TEU |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | 1,445.64 | 257.52 | 4.81 | 4.84 | 0.64 | 42.67 | 1.71 | 14.71 |
| Malaysia | 472.73 | 102.26 | 4.36 | 5.25 | 2.28 | 137.94 | 4.06 | 30.66 |
| Philippines | 487.09 | 85.41 | 3.11 | 5.79 | 1.14 | 67.20 | 2.23 | 9.22 |
| Thailand | 576.95 | 116.34 | -0.26 | 2.37 | 0.52 | 130.60 | 2.48 | 11.43 |
| Vietnam | 514.70 | 114.87 | 7.99 | 6.23 | 2.46 | 179.88 | 4.27 | 24.42 |

## 05 · 筛选决策：不使用人为权重 / 05 · Decision frontier without subjective weights

以2025实际制造业增加值为规模轴、2021–2025制造业CAGR为成长轴，若另一国家两项均不低且至少一项更高，则被支配。五国的帕累托前沿只有印度尼西亚与越南：前者规模最大，后者增长最快。该前沿只针对这两项指标，未对物流能力、成本、合规或客户做总评分。

Use 2025 real manufacturing VA as the scale axis and 2021–25 manufacturing CAGR as the growth axis. A country is dominated when another is at least as strong in both measures and stronger in one. Indonesia and Vietnam form the two-dimensional Pareto frontier: largest scale and fastest growth, respectively. This does not score logistics, cost, compliance or actual customers.

对以跨境工业交付为主题的研究，越南的增长、贸易开放度与FDI证据一致，进入下一轮尽调。不能淘汰印度尼西亚（其实际规模更大）；应以真实客户分布决定。马来西亚、泰国虽在二维分析中不属于前沿，但拥有更强的物流项证据；不能由二维模型否认其可行性。

For cross-border industrial delivery, Vietnam’s growth, trade intensity and FDI evidence support the next diligence round. Indonesia is not eliminated; it is much larger, and actual customer concentration should decide. Malaysia and Thailand fall outside the two-dimensional frontier but have stronger logistics-component evidence. Two variables cannot dismiss their feasibility.

![Scale-growth frontier; no combined score. Absolute levels and growth rates convey different information.](market-frontier.png)

规模-增长前沿：不作加权总分；绝对水平和增长率有不同含义。 / Scale-growth frontier; no combined score. Absolute levels and growth rates convey different information.

## 06 · 物流可行性：港口容量与物流服务不是同一概念 / 06 · Logistics feasibility: container traffic is not service quality

2024马来西亚港口吞吐量30.66百万TEU，越南24.42，印度尼西亚14.71，泰国11.43，菲律宾9.22。2021–2024越南港口交通CAGR为7.21%，印度尼西亚4.46%，泰国3.08%，马来西亚2.75%，菲律宾2.04%。马来西亚当前体量领先，越南增长领先；过境、转运、空箱与重复装卸影响港口统计，不应把TEU换算成零配件销量。

In 2024, Malaysia recorded 30.66m TEU, Vietnam 24.42m, Indonesia 14.71m, Thailand 11.43m and Philippines 9.22m. The 2021–24 port traffic CAGR was 7.21% Vietnam, 4.46% Indonesia, 3.08% Thailand, 2.75% Malaysia and 2.04% Philippines. Malaysia leads current volume, Vietnam growth. Transshipment, empty containers and repeated handling affect port aggregates; TEU is not spare-part sales.

世界银行2023年物流表现调查的六个维度显示马来西亚国际运输与物流服务能力分别3.7、3.7，高于越南3.3、3.2；泰国基础设施3.7也高于越南3.2。菲律宾时效3.9，但海关仅2.8；印度尼西亚基础设施2.9。旧LPI是全球物流服务商主观调查，非2025实际运输时长；LPI 2.0改用跟踪数据且无单一国家排名，不能直接拼接。

World Bank 2023 LPI survey components show Malaysia at 3.7 for international shipments and logistics competence versus Vietnam 3.3 and 3.2; Thai infrastructure 3.7 versus Vietnam 3.2. Philippines scored 3.9 in timeliness but 2.8 in customs; Indonesia infrastructure 2.9. The historical LPI was a logistics-operator survey, not 2025 realized transit time. LPI 2.0 uses tracking data and has no single country ranking; do not splice them.

决策含义：越南不是物流最便利的市场，要优先查验实际零配件订单的跨境路线、清关时效分布、在库服务水平与3PL条款；马来西亚成熟路线可作服务对照但不能直接替代。

Implication: Vietnam is not necessarily the easiest logistics market. Verify actual spare-parts routes, customs lead-time distribution, in-stock service performance and 3PL terms; use mature Malaysia facilities as benchmarks, not direct substitutes.

![2021–24 container traffic; 2025 missing, not zero or interpolated.](port-traffic.png)

2021–2024集装箱港口吞吐量，2025缺失不作零值或插值。 / 2021–24 container traffic; 2025 missing, not zero or interpolated.

| Country | Customs | Infrastructure | Intl shipments | Competence | Timeliness | Tracking |
| --- | --- | --- | --- | --- | --- | --- |
| Malaysia | 3.3 | 3.6 | 3.7 | 3.7 | 3.7 | 3.7 |
| Thailand | 3.3 | 3.7 | 3.5 | 3.5 | 3.5 | 3.6 |
| Philippines | 2.8 | 3.2 | 3.1 | 3.3 | 3.9 | 3.3 |
| Vietnam | 3.1 | 3.2 | 3.3 | 3.2 | 3.3 | 3.4 |
| Indonesia | 2.8 | 2.9 | 3.0 | 2.9 | 3.3 | 3.0 |

## 07 · 越南行业需求证据：从宏观到客户类别 / 07 · Vietnam sector evidence: from macro signals to customer segments

越南国家统计局2026年1月发布的2025统计（初步/估计）：货物进口455.01bn美元、出口475.04bn；来自中国进口186.0bn，除以同期总进口得40.88%；外资部门进口317.63bn，占69.81%；外资部门出口367.09bn，占77.28%。生产性物资进口426.11bn，占93.65%；越南语专题统计的机械设备工具零部件广义类别占全部进口52.7%，不是零配件的细分市场。

Vietnam NSO January 2026 release, 2025 preliminary/estimated: goods imports $455.01bn, exports $475.04bn; imports from China $186.0bn, 40.88% of same-year total; FDI-sector imports $317.63bn, 69.81%; FDI-sector exports $367.09bn, 77.28%. Production inputs imports $426.11bn, 93.65%. The Vietnamese-language trade release identifies the broad machinery/equipment/tools/parts category at 52.7% of goods imports; it is not a spare-parts market estimate.

2025制造业增加值增长9.97%，制造业IIP增长10.5%，运输仓储增加值增长10.99%；但制造业出货指数全年增长9.9%，期末库存指数同比增加13.1%。时点库存与期间出货指数不同，不能据此算存货周转或推断过剩，却足以提示需求验证必须关注库存积压和复购。

2025 manufacturing VA grew 9.97%, manufacturing IIP 10.5% and transportation/storage VA 10.99%. Annual manufacturing shipment index grew 9.9%, but year-end inventory index rose 13.1% YoY. Flow and end-period stock indexes differ, so they cannot calculate inventory turnover or establish oversupply; they do flag the need to validate stock aging and repeat orders.

统计局估计实际到资FDI 27.62bn美元，同比增长9%；注册/增资/股权购买合计38.42bn美元，两者比值71.89%，并非同一项目批次、不得解释为项目落地率或与WDI净流入/GDP直接比较。越南货物贸易顺差20.03bn美元。

NSO estimates disbursed FDI at $27.62bn, +9% YoY; registration/amendment/equity purchases at $38.42bn. The 71.89% ratio uses different project cohorts, not an implementation/conversion rate and not directly comparable with WDI FDI/GDP. Preliminary goods trade surplus was $20.03bn.

客户优先级（研究建议）：电子装配与工业设备售后服务商、跨境B2B分销商、工业园内维修及配套企业。首先获得真实SKU频率、供应链提前期、客户停工损失、订单集中度、原产地/HS编码，再确定哪些标准非危险零件适合区域备货。因全国进口数据太宽泛，不能计算TAM/SAM/SOM。

Proposed customer-validation priorities: electronics assembly and industrial after-sales service providers, cross-border B2B distributors, maintenance and supplier firms in industrial parks. Obtain real SKU frequency, replenishment lead time, downtime cost, order concentration and origin/HS codes before choosing standard non-hazardous parts for regional stocking. National imports are too broad for a defensible TAM/SAM/SOM.

![Vietnam preliminary 2025 goods-trade structure (derived shares, not actual warehouse customers).](vietnam-sector.png)

越南2025年官方初步货物贸易结构（派生占比；非实际仓储客户份额）。 / Vietnam preliminary 2025 goods-trade structure (derived shares, not actual warehouse customers).

## 08 · 区位假设：海防—北宁—兴安走廊 vs 南部与边境 / 08 · Location hypotheses: Hai Phong–Bac Ninh–Hung Yen corridor versus South and border

北部的三类证据相互补充：京东海防园区披露位于Nam Dinh Vu工业园；马士基2019北宁仓披露到河内约25km、海防港约120km，并于2024-11-04在海防开设自持牌保税仓；DHL 2026兴安园披露靠近河内—海防高速、连接内排机场及海港，服务电子、工业、汽车及零售。说明区域存在真实仓储投资和多式联运通道，但不保证具体租金/仓容或我们的客户需求。

Three northern evidence streams converge: JD’s Hai Phong park was announced in Nam Dinh Vu Industrial Park; Maersk reported its 2019 Bac Ninh site around 25 km from Hanoi and 120 km from Hai Phong port and opened its own-licensed bonded warehouse in Hai Phong on 4 Nov 2024; DHL’s 2026 Hung Yen campus announcement describes expressway access to Hanoi, Noi Bai airport and Hai Phong port, serving technology, industrial, automotive and retail sectors. These establish disclosed capacity investment and network access, not our rent, available space or demand.

南部独立验证：京东隆安Tan Duc 2021开工，规划10万m²；马士基2021公开南部Song Than、Di An两处运营设施约10,000与9,700m²，服务多行业。若实际客户集中胡志明市/湄公河流域，应重新评估南部位置；不能把北部结论机械复制。

Southern hypothesis: JD Tan Duc, Long An broke ground in 2021 with planned 100,000 m²; Maersk reported 2021 operations at Song Than and Di An sites of 10,000 and 9,700 m². If actual customers cluster in Ho Chi Minh City/Mekong Delta, re-open the southern location decision rather than mechanically applying the northern result.

边境验证：Viettel谅山物流园一期真实启用，政府确认跨境清关配置；更适合评估中国—越南陆路通道，不代表靠近南部或沿海全部客户。建议初期以第三方物流为入口，待通关时效、实际库位、报价和服务合格后再考虑更重资本布局。

Border hypothesis: Viettel Lang Son phase one opened and government evidence confirms cross-border clearance capability. It warrants testing for China–Vietnam land routes, not necessarily southern or maritime customer access. Start with 3PL service rather than capital-heavy construction; verify customs lead times, actual capacity, pricing and service quality first.

## 09 · 多个真实项目：时间、范围与资本承诺 / 09 · Actual project evidence: timing, scope and capital commitment

京东产发（中国企业）：2021-12-31隆安开工仪式，预计2022Q3完工，规划10万m²。2022-01-30海防公告预计2022Q3开工、2023Q2完工；2022-05-12开工仪式公告预计2022Q4完工，规划土地约9.7万m²，租赁面积0.5万至5万m²。公告完成目标从2023Q2改为2022Q4，即提前两个季度标签；这不是工期实际缩短。两个园实际竣工和成本未证实。

JD Property (Chinese investor): Long An groundbreaking on 31 Dec 2021, announced 100,000 m² and Q3 2022 completion target. The 30 Jan 2022 Hai Phong announcement targeted Q3 2022 construction start/Q2 2023 completion; actual ceremony 12 May 2022 announced Q4 2022 completion, approximately 97,000 m² land and 5,000–50,000 m² leasing options. Target quarter moved two quarter labels earlier, not realized acceleration. Actual completion and cost are unconfirmed.

马士基越南：2019-12-11北宁10,848m²仓开园，Vietbeko约占40%（该公司披露的首期客户占用比例，不是长期出租率）。2021年披露三处仓面积10,000+9,700+18,000=37,700m²，公司概述约38,000m²，300m²为四舍五入差异。2024-11-04海防自持牌保税仓开园，不能把未知的仓面积、总投资补为虚拟值。

Maersk Vietnam: 10,848 m² Bac Ninh facility opened 11 Dec 2019, with approximately 40% occupied by Vietbeko at launch (not long-term occupancy). Its 2021 disclosure: 10,000+9,700+18,000=37,700 m²; company headline ~38,000 m², a rounding difference of 300 m². Own-licensed bonded Hai Phong warehouse opened 4 Nov 2024; do not invent area or total investment.

Viettel Post谅山：一期于2024-12-11启用，政府报道总投资近3.3万亿越南盾、全园超过143公顷、一期约58公顷；二期仍处土地清理办理阶段（2024-12-18）。2026-09-16政府考察报道通关能力1,500辆/日，不等于已经实现每天1,500辆。分期交付、政策协调和验收不能由一个总进度百分比代替。

Viettel Post Lang Son: phase one opened 11 Dec 2024; government reported nearly VND 3.3 trillion total investment, whole park over 143 hectares, phase one ~58 hectares; phase two was still in land-clearance procedures on 18 Dec 2024. Government inspection 16 Sep 2026 described 1,500 vehicles/day clearance capacity, not achieved daily throughput. Phase approvals and acceptance cannot be replaced by a single progress percentage.

DHL兴安：2026-07-24实际开工，企业公告拟投资1.9万亿越南盾（约6300万欧元），越南政府物流门户亦报告约7100万美元；三币种同一项目，禁止相加。规划全园超过82,500m²，一期约41,180m²仓库空间，预计2027H1完成，二期预计2028H2开工。目标为时间窗，实际竣工尚未确认。

DHL Hung Yen: actual groundbreaking 24 Jul 2026; corporate announcement VND 1.9 trillion (€63m); government logistics portal reports about USD 71m. Three currency expressions refer to the same project; never add them. Planned campus >82,500 m²; phase one ~41,180 m² warehouse space with H1 2027 target; phase two construction targeted H2 2028. Targets are date windows, not verified completion.

马士基马来西亚Shah Alam：2025-11-05实际开园，近18万m²总楼面面积、10万个托盘位置，增加马来西亚仓储布局超过30%；实际多客户设施，可用作第三方服务与自动化方案基准。配置托盘位置/总楼面面积约0.56个/平方米，仅为两项披露量的比值，不代表有效储存密度或周转率。DHL 2026-06-09公布马来西亚与泰国合计13万m²数据中心物流扩建承诺，不应拆给单一国家，更非已运营产能。

Maersk Shah Alam Malaysia: actual opening 5 Nov 2025, nearly 180,000 m² floor area, 100,000 pallet positions, expanding Malaysian footprint over 30%; a real multi-client facility and automation/service benchmark. About 0.56 pallet positions per m² gross floor area is only a ratio of disclosed quantities, not usable storage density or turnover. DHL announced 130,000 m² committed data-center logistics expansion across Malaysia and Thailand on 9 Jun 2026; do not allocate to either country or count as operational capacity.

## 10 · 里程碑分析：以原始窗口而非虚构甘特图 / 10 · Milestone analysis: disclosed date windows, not invented schedules

以季度、半年期原公告界定上下界。海防目标第三季度开工，但5月开工仪式发生在该计划窗口之前；不能确认施工全面开始，只确认披露仪式。DHL兴安从2026-07-24开工，到2027H1结束的公开目标上界是2027-06-30；不是保证完成日。数据表和工作簿用“A”表示已报告事件、“AW”表示历史运营窗口、“P”表示公告目标区间；甘特式布局只定位日期，不虚构持续工时。

Quarter or half-year disclosures define bounds. Hai Phong Q3 planned construction start was preceded by the May groundbreaking ceremony; that is evidence of the ceremony, not full construction commencement. DHL’s 24 Jul 2026 groundbreaking to the end of its H1 2027 announced completion window ends 30 Jun 2027, not a guaranteed delivery date. The workbook uses A = reported event, AW = historical operating window and P = announced target; Gantt-style placement shows dates, not fabricated task durations.

真正计算关键路径、SPI（挣值/计划值）、CPI（挣值/实际成本）需要获批基线、工作包实际进度、预算和实际成本；本研究没有企业内部数据，不提供伪造的绩效指标。

Actual critical-path, SPI (earned value/planned value) and CPI (earned value/actual cost) require approved baselines, work-package progress, budgets and actual costs. This study lacks internal enterprise data and supplies no fabricated performance metrics.

| Project | Milestone | Evidence status | Date window | Source |
| --- | --- | --- | --- | --- |
| JD Long An | Groundbreaking | reported actual | 2021-12-31 | JD1 |
| JD Long An | Completion target | announced target | 2022-07-01 → 2022-09-30 | JD1 |
| JD Hai Phong | Original construction start target | announced prior target | 2022-07-01 → 2022-09-30 | JD2 |
| JD Hai Phong | Original completion target | announced prior target | 2023-04-01 → 2023-06-30 | JD2 |
| JD Hai Phong | Groundbreaking | reported actual | 2022-05-12 | JD3 |
| JD Hai Phong | Updated completion target | announced revised target | 2022-10-01 → 2022-12-31 | JD3 |
| Maersk Bac Ninh | Opening | reported actual | 2019-12-11 | M1 |
| Maersk VN three warehouses | Operating window | reported actual window | 2020-10-01 → 2021-03-31 | M2 |
| Maersk Hai Phong | Bonded warehouse opening | reported actual | 2024-11-04 | M3 |
| Viettel Lang Son | Phase 1 opening | reported actual | 2024-12-11 | VG1 |
| Viettel Lang Son | Government inspection | reported actual | 2026-09-16 | VG2 |
| Maersk Shah Alam | Mega DC opening | reported actual | 2025-11-05 | M4 |
| DHL Hung Yen | Groundbreaking | reported actual | 2026-07-24 | DHL1 |
| DHL Hung Yen | Phase 1 completion target | future announced target | 2027-01-01 → 2027-06-30 | DHL1 |
| DHL Hung Yen | Phase 2 construction start target | future announced target | 2028-07-01 → 2028-12-31 | DHL1 |

## 11 · 海外交付决策框架：管理流程与执行门槛 / 11 · Overseas delivery decision framework: acceptance gates

建议按真实可接受证据推进，而不是人为设定工期。A客户订单、SKU、合规货类需求确认；B当地法人/海关/税务及产品HS确认，C第三方物流、库存、费用和服务条款报价并行；B+C完成后D财务审批；E合同、设施/WMS及保险确认；F入库试点、员工流程、安全与账务核对；G签署移交。实际负责人、计划时间、资源和成本须由项目团队确认。

Advance on evidence rather than invented durations. A validates customer orders, SKU and eligible goods; B legal/entity/customs/tax and HS-code diligence runs parallel to C third-party logistics, inventory, written fees and terms. D finance approval requires B+C; E contract, facility, WMS and insurance; F inbound pilot, staff processes, safety and reconciliation; G signed handover. Real owners, schedule, resources and costs require project-team approval.

八项风险及触发条件写入工作簿；特别是需求不足、清关/资质不明、汇率与营运资金、基线变更、设施许可分期、库存差异、贸易集中和竞品产能。风险严重性和概率在真实资料不足时不做虚假数字打分。

Eight risk/trigger pairs are in the workbook: demand shortfall, customs/licensing uncertainty, FX and liquidity, baseline changes, phase acceptance, inventory discrepancy, trade concentration and competing capacity. Do not fabricate probability or numerical severity ratings without evidence.

建议业务KPI口径：OTIF=完整并按承诺时间交付的合格订单/合格已交付订单；库存准确率=正确SKU货位/盘点货位；首单满足率=首次请求即履行的单位数/请求单位数。项目实际和目标值均未知，需客户合同与验收确认。

Proposed KPI definitions: OTIF = eligible orders delivered complete and by promised time / eligible delivered orders; inventory accuracy = correct counted SKU locations / counted locations; fill rate = units fulfilled on first request / requested units. Project actuals and targets are unknown; agree through customer contracts and acceptance.

## 12 · 财务分析：真实投资额、数据缺口与下一步 / 12 · Financial discipline: real announced capex, data gaps and next steps

DHL与Viettel报告了投资规模，但前者为兴安现代化仓储园区，后者涵盖跨境通关与更大综合园区，土地、楼面、一期范围、建设阶段和融资方式不一致，不能以“每平方米成本”简单比较，更不能把综合园投资除以一期面积作为案例预算。京东和马士基未披露项目特定实际成本。

DHL and Viettel disclosed investment amounts, but DHL’s modern warehousing campus and Viettel’s broader cross-border clearance park differ in land, floor area, phase scope, stage and financing. Do not calculate simplistic comparable construction cost per m², divide whole-project investment by phase-one area, or assign benchmarks to our case. JD and Maersk did not disclose actual project-specific costs examined here.

投资会议需要的真实底表：客户订单量、合同定价、实际物流仓配报价、占用费、工资、保险、库存资金、应收应付、外币风险、HS税费。可先在工作簿填入真实来源和批准状态；没有真实数据，不计算虚构毛利、盈亏平衡、IRR和NPV。决定“暂缓重资产承诺”本身就是有价值的项目管理输出。

Investment committee evidence required: customer orders, contracted prices, written warehouse/transport rates, occupancy, labor, insurance, inventory funding, receivables/payables, currency risk and HS-related duties. Populate the workbook with real source evidence and approval status as it becomes available; no fictional margins, break-even, IRR or NPV. A disciplined hold on capital commitment is a valid project-management result.

## 13 · 面试讲解与个人复现 / 13 · Interview defense and personal reproducibility

先说明选择五国的共同时间口径，再用制造业规模—增长前沿解释为什么关注越南而非仅看GDP；解释印度尼西亚规模优势、马来西亚成熟物流体系、越南库存与贸易集中风险。回答“为什么不计算ROI”：缺少可证实的项目专属价格和成本，真实公告投资不能用于虚构企业的盈利模型。

Start with comparable periods for five markets, then the manufacturing scale-growth frontier rather than GDP alone; explain Indonesia’s scale advantage, Malaysia’s mature logistics network and Vietnam inventory/concentration risks. Explain why ROI is withheld: project-specific prices and costs are unverified; real announced competitor investment does not justify a fictional company earnings model.

亲自完成以下任务后再把项目写入简历：下载九指标数据，检查主键及缺失；执行SQL四条查询；运行Python复现图与汇总；在Excel重新算CAGR、平均值、样本标准差与贸易占比；核对JD两次公告与DHL实际/计划时间；用英文PPT做5分钟陈述并准备说明个人贡献。

Before listing on a résumé, personally download the nine-indicator dataset, check keys and missing cells; execute four SQL queries; reproduce charts and summaries in Python; independently recalculate CAGR, mean, sample SD and trade shares in Excel; check JD announcements and DHL actual/target windows; present the English slides for five minutes and document your own contribution.

## Sources / 来源
World Bank WDI, CC BY 4.0; values transformed. https://data.worldbank.org/summary-terms-of-use

- Foreign direct investment, net inflows (% of GDP): https://data.worldbank.org/indicator/BX.KLT.DINV.WD.GD.ZS · https://api.worldbank.org/v2/country/MYS;THA;VNM;IDN;PHL/indicator/BX.KLT.DINV.WD.GD.ZS?date=2010:2025&format=json&per_page=100
- Container port traffic (TEU: 20 foot equivalent units): https://data.worldbank.org/indicator/IS.SHP.GOOD.TU · https://api.worldbank.org/v2/country/MYS;THA;VNM;IDN;PHL/indicator/IS.SHP.GOOD.TU?date=2010:2025&format=json&per_page=100
- Exports of goods and services (constant 2015 US$): https://data.worldbank.org/indicator/NE.EXP.GNFS.KD · https://api.worldbank.org/v2/country/MYS;THA;VNM;IDN;PHL/indicator/NE.EXP.GNFS.KD?date=2010:2025&format=json&per_page=100
- Trade (% of GDP): https://data.worldbank.org/indicator/NE.TRD.GNFS.ZS · https://api.worldbank.org/v2/country/MYS;THA;VNM;IDN;PHL/indicator/NE.TRD.GNFS.ZS?date=2010:2025&format=json&per_page=100
- Manufacturing, value added (constant 2015 US$): https://data.worldbank.org/indicator/NV.IND.MANF.KD · https://api.worldbank.org/v2/country/MYS;THA;VNM;IDN;PHL/indicator/NV.IND.MANF.KD?date=2010:2025&format=json&per_page=100
- Manufacturing, value added (% of GDP): https://data.worldbank.org/indicator/NV.IND.MANF.ZS · https://api.worldbank.org/v2/country/MYS;THA;VNM;IDN;PHL/indicator/NV.IND.MANF.ZS?date=2010:2025&format=json&per_page=100
- GDP (current US$): https://data.worldbank.org/indicator/NY.GDP.MKTP.CD · https://api.worldbank.org/v2/country/MYS;THA;VNM;IDN;PHL/indicator/NY.GDP.MKTP.CD?date=2010:2025&format=json&per_page=100
- GDP growth (annual %): https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG · https://api.worldbank.org/v2/country/MYS;THA;VNM;IDN;PHL/indicator/NY.GDP.MKTP.KD.ZG?date=2010:2025&format=json&per_page=100
- Manufactures imports (% of merchandise imports): https://data.worldbank.org/indicator/TM.VAL.MANF.ZS.UN · https://api.worldbank.org/v2/country/MYS;THA;VNM;IDN;PHL/indicator/TM.VAL.MANF.ZS.UN?date=2010:2025&format=json&per_page=100
- DHL1 · DHL · 2026-07-24: https://www.dhl.com/vn-en/home/press/press-archive/2026/dhl-supply-chain-breaks-ground-on-dhl-north-logistics-campus-to-boost-connectivity-in-northern-vietnam.html
- DHL2 · DHL · 2026-07-24: https://logistics.gov.vn/dhl-begins-work-on-71-million-usd-logistics-campus-in-hung-yen
- DHL3 · DHL · 2026-06-09: https://group.dhl.com/en/media-relations/press-releases/2026/dhl-expands-asia-pacific-data-center-logistics-capabilities-to-support-growing-regional-demand.html
- JD1 · JD Property · 2022-01-04: https://jdcorporateblog.com/jd-property-to-launch-intelligent-logistics-park-in-vietnam/
- JD2 · JD Property · 2022-01-30: https://jdcorporateblog.com/jd-property-to-build-second-intelligent-logistics-park-in-vietnam/
- JD3 · JD Property · 2022-05-12: https://jdcorporateblog.com/jd-property-adds-intelligent-logistics-park-in-vietnams-hai-phong/
- M1 · Maersk · 2019-12-11: https://www.maersk.com/news/articles/2019/12/11/maersk-expands-in-north-vietnam-with-opening-of-new-logistics-centre
- M2 · Maersk · 2021-05-12: https://www.maersk.com/news/articles/2021/05/12/maersk-strengthens-contract-logistics-distribution-footprint-in-vietnam
- M3 · Maersk · 2024-11-04: https://www.maersk.com/news/articles/2024/11/04/maersk-opens-its-first-own-licensed-bonded-warehouse-in-north-vietnam
- M4 · Maersk · 2025-11-05: https://www.maersk.com/news/articles/2025/11/05/maersk-launches-its-latest-and-largest-warehouse-in-asia-pacific
- VG1 · Viettel Post · 2024-12-18: https://www2.en.baochinhphu.vn/cong-vien-logistics-viettel-o-lang-son-chuyen-noi-va-lam-cua-viettel-102241218112928352.htm
- VG2 · Viettel Post · 2026-09-16: https://www2.en.baochinhphu.vn/pho-thu-tuong-thuong-truc-pham-gia-tuc-khao-sat-mo-hinh-logistics-cua-khau-thong-minh-tai-lang-son-10226091608455228.htm
- VN1 · Vietnam NSO · 2025 data: https://www.nso.gov.vn/en/data-and-statistics/2026/01/socio-economic-situation-in-the-fourth-quarter-and-2025/
- VN2 · Vietnam NSO · 2025 data: https://www.nso.gov.vn/du-lieu-va-so-lieu-thong-ke/2026/01/ket-qua-hoat-dong-xuat-nhap-khau-hang-hoa-nam-2025-but-pha-ky-luc-va-chuyen-dich-manh-me-sang-cong-nghe-cao/
- World Bank 2023 historical LPI components: https://documents1.worldbank.org/curated/en/099062624102598736/pdf/P1772031a9d69b00181871a9ec0a868bc0.pdf#page=13
- LPI 2.0 methodology: https://lpi.worldbank.org/en/about

## Personal verification
Review the full source data and reproduce the calculations independently before describing personal experience.
