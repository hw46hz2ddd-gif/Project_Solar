#!/usr/bin/env python3
"""Build a self-contained, offline-ready HTML navigation portal from docs/*.md."""

import html
import json
import os
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "docs"
OUT_HTML = BASE_DIR / "index.html"

DOC_CATALOG = [
    {
        "group": "决策与备课总览",
        "items": [
            {
                "id": "master-report",
                "file": "MASTER-REPORT-shanghai-minhang-pv-prep-guide.md",
                "short": "深度备课总报告",
                "title": "个人深度学习与汇报备课总报告",
                "badge": "必读总纲",
                "summary": "政策电价、绿证碳核算、技术拆解、财税折旧、10问Q&A与投委会7大红队雷区",
            },
            {
                "id": "proposal-roi",
                "file": "02-management-proposal-and-roi-model.md",
                "short": "汇报提纲与财务模型",
                "title": "管理层立项汇报提纲与零补贴财务测算",
                "badge": "汇报模板",
                "summary": "6页PPT提纲 + 保守/基准/乐观三情景零补贴测算（纯光伏3.8年 / 含防水5.5年）",
            },
            {
                "id": "cashflow-irr",
                "file": "09-25year-cashflow-irr-and-lcoe-model.md",
                "short": "25年现金流与IRR模型",
                "title": "25 年全生命周期现金流、IRR、NPV 与 LCOE 精算",
                "badge": "CFO精算",
                "summary": "25年逐年现金流表、IRR 17.4%/25.8%、度电成本0.18–0.24元与3大极端压力测试",
            },
            {
                "id": "prelim-plan",
                "file": "00-preliminary-implementation-plan-v0.1.md",
                "short": "初步实施计划 v0.1",
                "title": "一期初步实施计划（可迭代活文档）",
                "badge": "活文档",
                "summary": "D1–D6待调研索引、2027春/秋双气候窗口排期与If-Then修订触发规则",
            },
            {
                "id": "pm-checklist",
                "file": "16-project-manager-control-checklist.md",
                "short": "项目经理（PM）管控总清单",
                "title": "项目经理全周期 8 大维度实战管控总清单",
                "badge": "PM总控",
                "summary": "范围边界、干系人RACI、关键路径与气候红绿灯、防签证、三张移交单与现场EHS",
            },
            {
                "id": "exec-qa-emails",
                "file": "18-executive-qa-script-and-kickoff-emails.md",
                "short": "高管 12 问脚本与派单邮件",
                "title": "管理层过会 Q&A 逐字应答脚本与 4 部门派单邮件包",
                "badge": "过会利器",
                "summary": "总经理/CFO/厂长/EHS 12大尖锐问题30秒逐字答复 + 阶段0四部门一键复制启动邮件",
            },
            {
                "id": "policy-dept-collab",
                "file": "21-policy-verification-and-dept-collab-pack.md",
                "short": "2026 政策核验与三部门协同包",
                "title": "2026 政策文号实查核验台账 & 厂务/财务/采购三部门协同实操包",
                "badge": "2026最新",
                "summary": "8项国家与上海文号实查台账（补入沪发改价管〔2026〕42号）+ 厂务/财务/采购一页纸填报与实操手册",
            },
        ],
    },
    {
        "group": "调研与商务合约",
        "items": [
            {
                "id": "survey-checklist",
                "file": "01-phase0-survey-checklist.md",
                "short": "阶段 0 调研踏勘清单",
                "title": "阶段 0 内部资料收集与现场踏勘清单",
                "badge": "可派发",
                "summary": "按厂务/电气/财务/结构检测/西卡5大角色拆分的必查清单与判定门槛",
            },
            {
                "id": "rfp-tripartite",
                "file": "03-rfp-tech-spec-and-tripartite-interface.md",
                "short": "招标规范与三方协议",
                "title": "光伏 EPC 招标技术规范与三方界面协议草案",
                "badge": "防扯皮",
                "summary": "西卡干式机械固定、15年质保、AFCI/MLPE分级、付款里程碑与渗漏责任矩阵",
            },
            {
                "id": "bidding-boq-qa",
                "file": "17-bidding-boq-and-vendor-qa-pack.md",
                "short": "西卡 BOQ、EPC 清册与述标 15 问",
                "title": "一期招投标实战包：西卡 BOQ、EPC 统一清册、评标卡与述标 15 问",
                "badge": "即发即用",
                "summary": "A栋丙类/B栋丁类防签证BOQ、602.6kWp统一报价清册、技术75/商务25打分卡与灵魂15问",
            },
            {
                "id": "pitfalls-rubric",
                "file": "10-industry-pitfalls-and-bidding-rubric.md",
                "short": "十大避坑与评标打分",
                "title": "工商业光伏十大真实事故避坑库 & EPC 评标打分表",
                "badge": "采购利器",
                "summary": "华东10类典型惨痛事故复盘 + 技术75分/商务25分评标表与废标红线",
            },
            {
                "id": "permitting-gec",
                "file": "08-shanghai-permitting-grid-and-gec-guide.md",
                "short": "上海报建并网与绿证",
                "title": "上海闵行备案、国网并网与国家绿证建档实战指南",
                "badge": "政务通关",
                "summary": "一网通办3–10工作日备案、国网验收严查项与djfj平台建档核销绿证SOP",
            },
            {
                "id": "formal-letters-legal",
                "file": "19-formal-letters-insurance-and-legal-clauses.md",
                "short": "企财险公文、报建与法务罚则",
                "title": "对外正式公文、国网核对表与三方合同法务强约束细则包",
                "badge": "盖章即发",
                "summary": "丙类厂房企财险零加费告知函、一网通办备案文案、国网10项核对表与拆板/违约法务条款",
            },
        ],
    },
    {
        "group": "工程技术与屋面专题",
        "items": [
            {
                "id": "tech-bom",
                "file": "04-preliminary-technical-design-and-bom.md",
                "short": "600 kWp 技术与 BOM",
                "title": "一期初步技术实施规划书与 BOM 概算",
                "badge": "硬件清册",
                "summary": "620W双玻组件、18块/串校核、华为/阳光110kW对标、电缆并网柜与分项概算",
            },
            {
                "id": "sld-qaqc",
                "file": "05-engineering-deep-dive-sld-roof-qaqc.md",
                "short": "主接线、构造与 QA/QC",
                "title": "深化技术附件：电气主接线、7层屋面与逐月收益",
                "badge": "深化设计",
                "summary": "400V双配电室拓扑、GB/T 29319防孤岛、12个月分时收益与4道验收硬指标",
            },
            {
                "id": "electrical-deep-dive",
                "file": "11-electrical-and-protection-engineering-deep-dive.md",
                "short": "电气压降、并网柜与防雷",
                "title": "电气系统深度设计手册（线损/元器件/无功/防雷）",
                "badge": "电气专篇",
                "summary": "交直流电缆压降精算、400V并网柜元器件表、四象限无功防罚款与4G内网隔离",
            },
            {
                "id": "layout-wind-thermal",
                "file": "12-pv-array-layout-wind-load-and-thermal-guide.md",
                "short": "排布力学、组件防治与PR",
                "title": "屋面排布几何、台风三分区、热斑/PID 防治与 PR 考核",
                "badge": "结构组件",
                "summary": "冬至日排距与空调阴影公式、台风三分区加密、EL隐裂/PID防治与PR验收标尺",
            },
            {
                "id": "plant-wide-tech",
                "file": "13-plant-wide-grid-safety-commissioning-and-future-tech.md",
                "short": "全厂协同、调试与光储预留",
                "title": "全厂级并网协同、电能质量、消防联动与 12 项调试大纲",
                "badge": "系统全局",
                "summary": "母联自投/柴油发电机硬联锁、谐波与FAS联动、逆变器散热、冷热态调试与光储充预留",
            },
            {
                "id": "mounting-compare",
                "file": "07-roof-mounting-forms-comparison.md",
                "short": "四种安装形式对比",
                "title": "混凝土平屋顶四种光伏安装形式全景对比",
                "badge": "专题对比",
                "summary": "西卡热焊 vs 水泥墩配重 vs 架空钢棚/BIPV（上海违建红线）vs 轻质柔性板",
            },
            {
                "id": "roof-craftsmanship",
                "file": "14-roof-waterproofing-and-pv-mounting-craftsmanship.md",
                "short": "防水8大节点与安装细化",
                "title": "屋面防水施工细部节点与光伏安装形式进阶专篇",
                "badge": "工艺细节",
                "summary": "横/竖装板对比、可调热焊支座、8大漏水节点收口、日落后红外查水与10点验收清单",
            },
            {
                "id": "elec-4ke-interlock",
                "file": "22-electrical-protection-4ke-and-interlock-matrix.md",
                "short": "保护级差、四可点表与联锁矩阵",
                "title": "电气保护级差精算、国网“四可”点表与全厂硬联锁因果矩阵",
                "badge": "施工图级",
                "summary": "2500kVA×2短路精算、三级防越级定值、7号文四可点表、防逆流vsAGC仲裁与6大硬联锁真值表",
            },
            {
                "id": "wind-thermal-review",
                "file": "23-wind-uplift-thermal-mechanics-and-drawing-review.md",
                "short": "风吸力计算、热膨胀与审图30条",
                "title": "上海台风风吸力定量校核、导轨热膨胀力学与 EPC 施工图审查 30 条红线",
                "badge": "审图红线",
                "summary": "GB55001风荷载γw=1.5三分区精算、锚栓密度、6063导轨75℃热伸长、1.1t吊装分散与30条审图清单",
            },
        ],
    },
    {
        "group": "25 年运行与运维",
        "items": [
            {
                "id": "om-manual",
                "file": "06-operations-and-maintenance-manual.md",
                "short": "运维与定期清洁手册",
                "title": "运行、维护与定期清洁标准作业手册（O&M SOP）",
                "badge": "25年手册",
                "summary": "日常自动运行、周末停电LOTO、分级维护日历、PVC屋面5条铁律与一年3次清洗SOP",
            },
            {
                "id": "field-inspection-cards",
                "file": "20-field-hold-point-inspection-cards.md",
                "short": "屋面 4 大举牌旁站检查卡",
                "title": "屋面现场「4 大举牌停工待检点」傻瓜式旁站检查卡",
                "badge": "现场必带",
                "summary": "千分尺验1.8mm/A级岩棉、探针闭水、1.1t主梁落位、EL抽检与MLPE 30秒万用表实测卡",
            },
            {
                "id": "delivery-stability",
                "file": "15-delivery-maintainability-and-25year-stability-guide.md",
                "short": "交付、易维护与25年稳定",
                "title": "项目高质量交付、易维护性设计（DFO）与 25 年稳定性体系",
                "badge": "核心保障",
                "summary": "4个隐蔽验收点、竣工交付包、预留备品组件、6道稳定性防线与25年换新路线图",
            },
            {
                "id": "fat-sat-anti-fake",
                "file": "24-equipment-fat-sat-and-anti-counterfeit-manual.md",
                "short": "到货 FAT/SAT 验货与防造假",
                "title": "核心设备到场 FAT / SAT 验货与防以次充好造假实操手册",
                "badge": "到货把关",
                "summary": "6大主材防造假招数（A级片扫码/EL抽检/1.8mm千分尺/140kg岩棉/65kA铭牌/同牌MC4）与SAT放行单",
            },
            {
                "id": "om-fault-arc-sop",
                "file": "25-om-fault-diagnosis-tree-and-arc-hotspot-sop.md",
                "short": "25年故障树与拉弧/热斑SOP",
                "title": "25 年运维故障诊断树与直流拉弧（AFCI）/ 热斑 / 渗漏应急排查 SOP",
                "badge": "一线排障",
                "summary": "6大高频告警决策树、AFCI直流拉弧7步排查法、热斑ΔT分级处置标准、西卡质保防破环红线与第12年换新规划",
            },
            {
                "id": "commissioning-pr-acceptance",
                "file": "26-commissioning-test-protocol-and-performance-pr-acceptance.md",
                "short": "并网调试作业书与PR验收协议",
                "title": "并网前冷热态调试作业书、72 小时试运行与首年 PR 性能验收协议",
                "badge": "合同附件",
                "summary": "7项冷态+8项热态/四可实测签字表、72h无故障考核、IEC 61724-1温度修正PR公式与未达标质保金扣罚条款",
            },
        ],
    },
    {
        "group": "早期立项底稿",
        "items": [
            {
                "id": "design-doc",
                "file": "2026-12-23-shanghai-minhang-rooftop-pv-design.md",
                "short": "总体设计方案",
                "title": "一期总体设计方案（审批基线）",
                "badge": "立项底稿",
                "summary": "项目意图、目标红线、方案A/B/C路线比选与核心设计决策留痕",
            },
            {
                "id": "detailed-plan",
                "file": "2026-12-23-shanghai-minhang-rooftop-pv-plan.md",
                "short": "12 项细化实施清单",
                "title": "分阶段 12 项可验收实施计划",
                "badge": "任务清单",
                "summary": "覆盖4个阶段、12项里程碑任务与24周全周期验收标准",
            },
        ],
    },
]

QUICK_JUMPS = [
    {
        "icon": "📋",
        "tag": "招投标防签证",
        "title": "西卡 BOQ + EPC 统一清册 & 述标 15 问",
        "desc": "防漏项报价模板、技术75/商务25打分卡与开标识破低价陷阱灵魂15问",
        "docId": "bidding-boq-qa",
        "headingMatch": "西卡（Sika）屋面防水翻新统一工程量报价表",
    },
    {
        "icon": "🎤",
        "tag": "过会与派单",
        "title": "高管 12 问逐字脚本 & 4 部门启动邮件",
        "desc": "总经理/CFO/厂长/EHS 30秒标准应答 + 阶段0一键复制跨部门派单邮件",
        "docId": "exec-qa-emails",
        "headingMatch": "第一部分",
    },
    {
        "icon": "📜",
        "tag": "公文与法务",
        "title": "企财险告知函、报建文案 & 违约拆板条款",
        "desc": "丙类厂房零加费报备公文、国网10项资料自检表与180-250元/块拆板补偿法务细则",
        "docId": "formal-letters-legal",
        "headingMatch": "正式公文模板",
    },
    {
        "icon": "🦺",
        "tag": "现场旁站卡",
        "title": "屋面 4 大举牌停工待检点（带去现场查）",
        "desc": "非专业PM也能一眼识破偷工减料：千分尺、拉拔仪、探针闭水、EL与MLPE实测红线",
        "docId": "field-inspection-cards",
        "headingMatch": "检查卡 1",
    },
    {
        "icon": "🛡️",
        "tag": "投委会防否决",
        "title": "7 大高危否决雷区与破局策略",
        "desc": "EMC对比、买绿证质疑、午间电价下跌、外迁风险与防水预算失控应对",
        "docId": "master-report",
        "headingMatch": "第七章",
    },
    {
        "icon": "💬",
        "tag": "汇报演练",
        "title": "管理层最可能问的 10 个 Q&A",
        "desc": "覆盖总经理、CFO、EHS消防、厂务生产四大视角的标准应答思路",
        "docId": "master-report",
        "headingMatch": "第六章",
    },
    {
        "icon": "💰",
        "tag": "财务算账",
        "title": "零补贴财务测算 & 进项税折旧",
        "desc": "纯光伏3.8年 / 含防水5.5年回本、13%/9%抵扣与7–9月41%夏季收益",
        "docId": "proposal-roi",
        "headingMatch": "零补贴财务测算模型",
    },
    {
        "icon": "💧",
        "tag": "防水排雷",
        "title": "满粘/机械固定差异化翻新 & 积水 6 红线",
        "desc": "针对现场已发现卷材下明水的干式机械固定、拉拔测试与排气管方案",
        "docId": "master-report",
        "headingMatch": "3.3",
    },
    {
        "icon": "🏗️",
        "tag": "安装选型",
        "title": "热焊 vs 水泥墩 vs 钢棚 BIPV vs 柔性板",
        "desc": "拆解上海平屋顶架空钢棚违建红线、BIPV补贴真相与5步选型决策树",
        "docId": "mounting-compare",
        "headingMatch": "全景对比矩阵",
    },
    {
        "icon": "🧱",
        "tag": "结构安全",
        "title": "20 年老厂房三大微创加固工艺",
        "desc": "碳纤维布CFRP、粘贴钢板、H型钢托梁适用场景与150–200元/㎡熔断线",
        "docId": "master-report",
        "headingMatch": "3.5",
    },
    {
        "icon": "⚡",
        "tag": "硬件与 BOM",
        "title": "620W 双玻 / 110kW 逆变器 & BOM 概算",
        "desc": "18块/串电压校核、华为vs阳光对标、400V双并网柜与277万分项清册",
        "docId": "tech-bom",
        "headingMatch": "核心主设备选型",
    },
    {
        "icon": "📐",
        "tag": "电气与验收",
        "title": "400V 主接线拓扑、12 月收益 & QA/QC",
        "desc": "双配电室防逆流拓扑、GB/T 29319防孤岛≤2s与4道现场验收硬指标",
        "docId": "sld-qaqc",
        "headingMatch": "电气一次主接线",
    },
    {
        "icon": "🧹",
        "tag": "25 年运维",
        "title": "系统运行、定期清洁 SOP & 屋面保护",
        "desc": "周末LOTO停电顺序、分级维护日历、西卡PVC 5条铁律与一年3次清洗",
        "docId": "om-manual",
        "headingMatch": "定期清洁标准作业手册",
    },
    {
        "icon": "📋",
        "tag": "立即行动",
        "title": "阶段 0 分部门调研填报表",
        "desc": "直接派发厂务、电气、财务、结构检测与西卡的必查项（含无功/财产险）",
        "docId": "survey-checklist",
        "headingMatch": "厂务",
    },
    {
        "icon": "📜",
        "tag": "招标防扯皮",
        "title": "三方界面协议 & 商务付款里程碑",
        "desc": "15年质保、先止漏后定责矩阵、原厂质保直开业主与质保金付款节点",
        "docId": "rfp-tripartite",
        "headingMatch": "三方施工与质保界面协议",
    },
    {
        "icon": "🗓️",
        "tag": "进度把控",
        "title": "2027 春/秋双气候窗口排期 & 修订规则",
        "desc": "避开上海6–7月梅雨季的双路线排期，以及调研后D1–D6触发修订指南",
        "docId": "prelim-plan",
        "headingMatch": "初步实施排期",
    },
    {
        "icon": "📊",
        "tag": "25年精算",
        "title": "25 年逐年现金流、IRR & 度电成本 LCOE",
        "desc": "度电成本0.18–0.24元对比0.92元网电，三大极端压力测试全守7年红线",
        "docId": "cashflow-irr",
        "headingMatch": "核心财务指标全景汇总",
    },
    {
        "icon": "🏛️",
        "tag": "审批与绿证",
        "title": "上海一网通办备案、国网验收 & 绿证建档",
        "desc": "闵行发改委备案材料、国网设备发票严查项及国家平台月度绿证核销流程",
        "docId": "permitting-gec",
        "headingMatch": "行政审批与并网全流程",
    },
    {
        "icon": "⚠️",
        "tag": "避坑与评标",
        "title": "华东十大事故复盘 & EPC 100 分评标表",
        "desc": "MC4拉弧/力调罚款/财产险拒赔等10大真实踩坑 + 采购废标红线打分表",
        "docId": "pitfalls-rubric",
        "headingMatch": "十大真实事故",
    },
    {
        "icon": "🔌",
        "tag": "电气精算",
        "title": "交直流压降、400V 并网柜 & 四象限无功防罚款",
        "desc": "4mm²/70mm²电缆精算、630A/400A元器件清单、三级防雷与4G生产内网隔离",
        "docId": "electrical-deep-dive",
        "headingMatch": "交直流电缆截面精算",
    },
    {
        "icon": "🌪️",
        "tag": "排布与组件",
        "title": "空调阴影公式、台风三分区、EL 抽检 & PR 考核",
        "desc": "冬至日排距、0.55 kN/m²角部加密、热斑/PID/隐裂防治与80% PR验收标尺",
        "docId": "layout-wind-thermal",
        "headingMatch": "阵列排布几何",
    },
    {
        "icon": "🏭",
        "tag": "全厂协同",
        "title": "母联/柴发联锁、消防 FAS、12 项调试 & 光储预留",
        "desc": "防柴发反送烧机、精密车间谐波保护、冷热态调试清单与未来工商业储能接口",
        "docId": "plant-wide-tech",
        "headingMatch": "既有 10kV / 400V 配电系统深度协同",
    },
    {
        "icon": "🔧",
        "tag": "防水与安装",
        "title": "西卡防水 8 大漏水节点、横/竖排布 & 10 点实查",
        "desc": "T形焊缝/雨水斗/伸缩缝Ω收口、可调热焊支座、日落后红外查水与上屋面验收表",
        "docId": "roof-craftsmanship",
        "headingMatch": "8 大“魔鬼细部节点”",
    },
    {
        "icon": "🏆",
        "tag": "交付与稳定",
        "title": "高质量交付、易维护设计 & 25 年稳定性 6 防线",
        "desc": "隐蔽工程举牌验收、同批次备品组件、一串一码定位与25年易耗件换新路线图",
        "docId": "delivery-stability",
        "headingMatch": "保障“项目完成程度”",
    },
    {
        "icon": "🧭",
        "tag": "PM 视角",
        "title": "项目经理全周期 8 大维度管控总清单",
        "desc": "三方范围切分、内部6部门协同、防6大签证漏洞、三张书面移交单与每日Night Seal",
        "docId": "pm-checklist",
        "headingMatch": "范围与界面边界管控",
    },
]

# Build filename -> docId map for rewriting internal markdown links
FILE_TO_DOC_ID = {}
for grp in DOC_CATALOG:
    for item in grp["items"]:
        FILE_TO_DOC_ID[item["file"]] = item["id"]


def render_inline(text: str) -> str:
    """Convert inline markdown (links, bold, italic, code, math-ish) to safe HTML."""
    # Protect inline code first
    code_tokens = []

    def stash_code(m):
        code_tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(code_tokens)-1}\x00"

    text = re.sub(r"`([^`]+)`", stash_code, text)

    # Convert markdown links before escaping
    link_tokens = []

    def stash_link(m):
        label = m.group(1)
        href = m.group(2)
        # Check if internal doc link
        matched_doc = None
        for fname, did in FILE_TO_DOC_ID.items():
            if fname in href:
                matched_doc = did
                break
        safe_label = html.escape(label)
        if matched_doc:
            token = f'<a href="#{matched_doc}" class="doc-link" data-doc="{matched_doc}">{safe_label}</a>'
        else:
            safe_href = html.escape(href, quote=True)
            token = f'<a href="{safe_href}" target="_blank" rel="noopener">{safe_label}</a>'
        link_tokens.append(token)
        return f"\x00LINK{len(link_tokens)-1}\x00"

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", stash_link, text)

    # Allow <br> tags used inside markdown tables
    text = text.replace("<br>", "\x00BR\x00").replace("<br/>", "\x00BR\x00")
    text = html.escape(text)
    text = text.replace("\x00BR\x00", "<br>")

    # Clean LaTeX inline formulas like $...$ into neat styled spans
    def clean_math(m):
        expr = m.group(1)
        replacements = [
            (r"\times", "×"),
            (r"\approx", "≈"),
            (r"\le", "≤"),
            (r"\ge", "≥"),
            (r"\sim", "～"),
            (r"\varphi", "φ"),
            (r"\cos", "cos"),
            (r"\frac{1}{8}", "1/8 "),
            (r"\text{", ""),
            (r"\mathbf{", ""),
            (r"^\circ", "°"),
            (r"_2", "₂"),
            (r"^2", "²"),
            (r"_{oc}", "oc"),
            (r"_{mp}", "mp"),
            (r"_{sc}", "sc"),
            (r"_n", "n"),
            ("}", ""),
            ("{", ""),
        ]
        for a, b in replacements:
            expr = expr.replace(a, b)
        return f'<span class="math">{expr}</span>'

    text = re.sub(r"\$([^$]+)\$", clean_math, text)

    # Bold + Italic
    text = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)

    # Restore links and code
    for i, tok in enumerate(link_tokens):
        text = text.replace(f"\x00LINK{i}\x00", tok)
    for i, tok in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{i}\x00", tok)
    return text


def render_sld_visual() -> str:
    """Offline-ready crisp visual diagram for the 400V dual-room single-line topology."""
    return """
<div class="sld-box" role="region" aria-label="400V 双配电室独立并网电气主接线示意图">
  <div class="sld-title">⚡ 一期 602.64 kWp 双配电室 400V 独立并网主接线拓扑（不跨电表户号）</div>
  <div class="sld-grid">
    <div class="sld-lane">
      <div class="sld-lane-head">一期 1# 栋（无新增空调｜357.12 kWp） → 1# 配电室（2500 kVA × 2 两组｜户号 A）</div>
      <div class="sld-flow">
        <div class="sld-node pv"><strong>32 串 × 18 块 620W 双玻</strong><span>PV1-F 4mm² + 热镀锌桥架<br>可选一拖二 MLPE 快速关断</span></div>
        <div class="sld-arrow">→</div>
        <div class="sld-node inv"><strong>3 × 110kW 逆变器</strong><span>1100V DC / IP66<br>内置 AFCI 2.0</span></div>
        <div class="sld-arrow">→</div>
        <div class="sld-node cab"><strong>400V 并网柜（630A）</strong><span>Icu ≥ 65kA（防 2500kVA 短路）<br>独立防孤岛 ≤2.0s + 浪涌</span></div>
        <div class="sld-arrow">→</div>
        <div class="sld-node bus"><strong>1# 400V 分段母线</strong><span>按母联工况分接 I/II 段<br>总进线 CT 防逆流 &lt;2s</span></div>
      </div>
    </div>
    <div class="sld-lane">
      <div class="sld-lane-head">一期 2# 栋（拟换中央空调｜245.52 kWp） → 2# 配电室（1250 kVA × 2 两组｜户号 B）</div>
      <div class="sld-flow">
        <div class="sld-node pv"><strong>22 串 × 18 块 620W 双玻</strong><span>避让新空调 2m 检修与阴影区<br>可选一拖二 MLPE 快速关断</span></div>
        <div class="sld-arrow">→</div>
        <div class="sld-node inv"><strong>2 × 110kW 逆变器</strong><span>1100V DC / IP66<br>内置 AFCI 2.0</span></div>
        <div class="sld-arrow">→</div>
        <div class="sld-node cab"><strong>400V 并网柜（400A）</strong><span>Icu ≥ 50kA + 计量表位<br>独立防孤岛 ≤2.0s + 浪涌</span></div>
        <div class="sld-arrow">→</div>
        <div class="sld-node bus"><strong>2# 400V 分段母线</strong><span>按母联工况分接 I/II 段<br>总进线 CT 防逆流 &lt;2s</span></div>
      </div>
    </div>
  </div>
</div>
"""


def markdown_to_html(md_text: str, doc_id: str):
    """Parse markdown into clean semantic HTML and extract TOC headings."""
    lines = md_text.splitlines()
    out = []
    headings = []
    i = 0
    n = len(lines)
    h_idx = 0
    cb_idx = 0

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Blank line
        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^-{3,}$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip().lower()
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            if lang == "mermaid":
                out.append(render_sld_visual())
            else:
                out.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            level = len(hm.group(1))
            raw_title = hm.group(2).strip()
            h_idx += 1
            hid = f"{doc_id}-h{h_idx}"
            if level in (2, 3):
                headings.append({"id": hid, "level": level, "text": re.sub(r"[`*_]", "", raw_title)})
            out.append(f'<h{level} id="{hid}">{render_inline(raw_title)}</h{level}>')
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            out.append(f'<blockquote>{"<br>".join(render_inline(x) for x in bq_lines)}</blockquote>')
            continue

        # Markdown Table
        if "|" in stripped and i + 1 < n and re.match(r"^\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1].strip()):
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            align_cells = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
            aligns = []
            for a in align_cells:
                if a.startswith(":") and a.endswith(":"):
                    aligns.append("center")
                elif a.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            i += 2
            rows = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            t_html = ['<div class="table-wrap"><table><thead><tr>']
            for idx, hc in enumerate(header_cells):
                al = aligns[idx] if idx < len(aligns) else "left"
                t_html.append(f'<th style="text-align:{al}">{render_inline(hc)}</th>')
            t_html.append("</tr></thead><tbody>")
            for row in rows:
                t_html.append("<tr>")
                for idx in range(len(header_cells)):
                    val = row[idx] if idx < len(row) else ""
                    al = aligns[idx] if idx < len(aligns) else "left"
                    t_html.append(f'<td style="text-align:{al}">{render_inline(val)}</td>')
                t_html.append("</tr>")
            t_html.append("</tbody></table></div>")
            out.append("".join(t_html))
            continue

        # Unordered or Ordered List (including task checkboxes)
        if re.match(r"^(\s*)([-*]|\d+\.)\s+", line):
            is_ordered = bool(re.match(r"^\s*\d+\.\s+", line))
            tag = "ol" if is_ordered else "ul"
            list_items = []
            while i < n and re.match(r"^(\s*)([-*]|\d+\.)\s+", lines[i]):
                item_line = lines[i]
                indent = len(re.match(r"^(\s*)", item_line).group(1))
                content = re.sub(r"^\s*([-*]|\d+\.)\s+", "", item_line).strip()
                # Gather continuation indented lines
                while i + 1 < n and lines[i + 1].startswith("  ") and not re.match(r"^\s*([-*]|\d+\.)\s+", lines[i + 1]):
                    i += 1
                    content += " " + lines[i].strip()
                cb_match = re.match(r"^\[([ xX])\]\s+(.+)$", content)
                if cb_match:
                    cb_idx += 1
                    checked = "checked" if cb_match.group(1).lower() == "x" else ""
                    cb_key = f"{doc_id}-cb-{cb_idx}"
                    cls = "task-item sub-item" if indent >= 2 else "task-item"
                    list_items.append(
                        f'<li class="{cls}"><label><input type="checkbox" data-cb="{cb_key}" {checked}><span>{render_inline(cb_match.group(2))}</span></label></li>'
                    )
                else:
                    cls = ' class="sub-item"' if indent >= 2 else ""
                    list_items.append(f"<li{cls}>{render_inline(content)}</li>")
                i += 1
            out.append(f"<{tag}>{''.join(list_items)}</{tag}>")
            continue

        # Paragraph
        para_lines = [stripped]
        i += 1
        while (
            i < n
            and lines[i].strip()
            and not re.match(r"^(#{1,4}\s|```|>|-{3,}$|\s*[-*]\s|\s*\d+\.\s)", lines[i])
            and not ("|" in lines[i] and i + 1 < n and re.match(r"^\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1].strip()))
        ):
            para_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    return "\n".join(out), headings


def build():
    docs_data = {}
    search_index = []

    for grp in DOC_CATALOG:
        for item in grp["items"]:
            path = DOCS_DIR / item["file"]
            if not path.exists():
                continue
            md_text = path.read_text(encoding="utf-8")
            rendered_html, headings = markdown_to_html(md_text, item["id"])
            docs_data[item["id"]] = {
                "id": item["id"],
                "file": item["file"],
                "short": item["short"],
                "title": item["title"],
                "badge": item["badge"],
                "summary": item["summary"],
                "group": grp["group"],
                "html": rendered_html,
                "headings": headings,
            }
            plain_text = re.sub(r"[#*`|>\[\]()]", " ", md_text)
            plain_text = re.sub(r"\s+", " ", plain_text).strip()
            search_index.append(
                {
                    "docId": item["id"],
                    "short": item["short"],
                    "title": item["title"],
                    "group": grp["group"],
                    "headings": headings,
                    "text": plain_text,
                }
            )

    # Resolve headingMatch in QUICK_JUMPS to exact heading IDs
    resolved_jumps = []
    for jmp in QUICK_JUMPS:
        doc = docs_data.get(jmp["docId"])
        target_hid = ""
        if doc:
            for h in doc["headings"]:
                if jmp["headingMatch"] in h["text"]:
                    target_hid = h["id"]
                    break
        resolved_jumps.append({**jmp, "headingId": target_hid})

    payload = {
        "catalog": DOC_CATALOG,
        "docs": docs_data,
        "quickJumps": resolved_jumps,
        "searchIndex": search_index,
    }
    payload_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light dark">
<title>上海闵行工厂屋面光伏项目 · 资料导航中心</title>
<style>
  :root {{
    --bg: #f5f5f7;
    --surface: #ffffff;
    --surface-2: #f5f5f7;
    --border: rgba(0, 0, 0, 0.065);
    --border-strong: rgba(0, 0, 0, 0.13);
    --text: #1d1d1f;
    --muted: #6e6e73;
    --accent: #0071e3;
    --accent-soft: rgba(0, 113, 227, 0.09);
    --accent-text: #0066cc;
    --green: #1d9a4c;
    --green-soft: rgba(29, 154, 76, 0.10);
    --amber: #c96a00;
    --amber-soft: rgba(201, 106, 0, 0.10);
    --shadow: 0 4px 24px rgba(0, 0, 0, 0.04), 0 1px 2px rgba(0, 0, 0, 0.02);
    --radius: 22px;
    --sidebar-w: 286px;
    --toc-w: 236px;
  }}
  [data-theme="dark"] {{
    --bg: #000000;
    --surface: #141416;
    --surface-2: #1d1d1f;
    --border: rgba(255, 255, 255, 0.085);
    --border-strong: rgba(255, 255, 255, 0.16);
    --text: #f5f5f7;
    --muted: #86868b;
    --accent: #2997ff;
    --accent-soft: rgba(41, 151, 255, 0.15);
    --accent-text: #5eb0ff;
    --green: #30d158;
    --green-soft: rgba(48, 209, 88, 0.14);
    --amber: #ff9f0a;
    --amber-soft: rgba(255, 159, 10, 0.15);
    --shadow: 0 16px 44px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.07);
  }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    background: var(--bg);
    color: var(--text);
    line-height: 1.72;
    font-size: 15px;
    transition: background .25s ease, color .25s ease;
  }}
  a {{ color: var(--accent-text); text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}

  /* Layout — macOS Frosted Glass Sidebar */
  .app {{ display: flex; min-height: 100vh; }}
  .sidebar {{
    width: var(--sidebar-w);
    flex-shrink: 0;
    background: color-mix(in srgb, var(--surface) 80%, transparent);
    backdrop-filter: saturate(180%) blur(24px);
    -webkit-backdrop-filter: saturate(180%) blur(24px);
    border-right: 1px solid var(--border);
    position: sticky;
    top: 0;
    height: 100vh;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    z-index: 30;
  }}
  .brand {{
    padding: 22px 20px 16px;
    border-bottom: 1px solid var(--border);
  }}
  .brand-title {{
    font-size: 16px;
    font-weight: 700;
    letter-spacing: -0.02em;
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
  }}
  .brand-sub {{
    font-size: 12px;
    color: var(--muted);
    margin-top: 4px;
  }}
  .search-wrap {{
    padding: 12px 16px;
    border-bottom: 1px solid var(--border);
    position: relative;
  }}
  .search-input {{
    width: 100%;
    padding: 8px 14px 8px 34px;
    border-radius: 980px;
    border: 1px solid var(--border-strong);
    background: var(--surface-2);
    color: var(--text);
    font-size: 13px;
    outline: none;
    transition: border-color .18s ease, box-shadow .18s ease;
  }}
  .search-input:focus {{
    border-color: var(--accent);
    box-shadow: 0 0 0 3px var(--accent-soft);
  }}
  .search-icon {{
    position: absolute;
    left: 27px;
    top: 20px;
    font-size: 12.5px;
    color: var(--muted);
    pointer-events: none;
  }}
  .nav-list {{ padding: 12px 12px 24px; flex: 1; }}
  .nav-home-btn {{
    width: 100%;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 9px 12px;
    border-radius: 12px;
    border: none;
    background: transparent;
    color: var(--text);
    font-size: 13.5px;
    font-weight: 600;
    cursor: pointer;
    text-align: left;
    margin-bottom: 8px;
    transition: background .15s ease, color .15s ease;
  }}
  .nav-home-btn:hover, .nav-item:hover {{ background: var(--surface-2); }}
  .nav-home-btn.active, .nav-item.active {{
    background: var(--accent-soft);
    color: var(--accent-text);
    font-weight: 600;
  }}
  .nav-group-label {{
    font-size: 10.5px;
    font-weight: 600;
    color: var(--muted);
    letter-spacing: .06em;
    padding: 13px 12px 5px;
    text-transform: uppercase;
  }}
  .nav-item {{
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    padding: 8px 12px;
    border-radius: 11px;
    border: none;
    background: transparent;
    color: var(--text);
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    text-align: left;
    margin-bottom: 2px;
    transition: background .15s ease, color .15s ease;
  }}
  .nav-badge {{
    font-size: 10.5px;
    font-weight: 500;
    padding: 2px 8px;
    border-radius: 999px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    color: var(--muted);
    flex-shrink: 0;
  }}
  .nav-item.active .nav-badge {{
    background: var(--accent);
    border-color: var(--accent);
    color: #fff;
  }}

  /* Main Area & Frosted Topbar */
  .main-wrap {{
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
  }}
  .topbar {{
    position: sticky;
    top: 0;
    z-index: 20;
    background: color-mix(in srgb, var(--surface) 74%, transparent);
    backdrop-filter: saturate(180%) blur(24px);
    -webkit-backdrop-filter: saturate(180%) blur(24px);
    border-bottom: 1px solid var(--border);
    padding: 11px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }}
  .topbar-left {{
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }}
  .menu-btn {{
    display: none;
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--text);
    border-radius: 980px;
    padding: 6px 12px;
    cursor: pointer;
  }}
  .breadcrumb {{
    font-size: 13px;
    color: var(--muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .breadcrumb strong {{ color: var(--text); font-weight: 600; letter-spacing: -0.01em; }}
  .topbar-actions {{ display: flex; gap: 8px; flex-shrink: 0; }}
  .btn {{
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--text);
    padding: 6px 14px;
    border-radius: 980px;
    font-size: 12.5px;
    font-weight: 500;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    text-decoration: none;
    transition: all .18s cubic-bezier(0.22, 1, 0.36, 1);
  }}
  .btn:hover {{ background: var(--surface-2); border-color: var(--accent); text-decoration: none; transform: translateY(-1px); }}
  .btn.primary {{ background: var(--accent); color: #fff; border-color: var(--accent); box-shadow: 0 4px 14px rgba(0, 113, 227, 0.25); }}
  .btn.primary:hover {{ filter: brightness(1.06); color: #fff; }}

  /* Content Grid */
  .content-shell {{
    display: flex;
    align-items: flex-start;
    max-width: 1280px;
    width: 100%;
    margin: 0 auto;
    padding: 28px 32px 72px;
    gap: 30px;
  }}
  .main-content {{ flex: 1; min-width: 0; }}

  /* Apple Keynote Hero Bento */
  .hero {{
    background-color: #050507;
    background-image:
      radial-gradient(680px 300px at 15% 0%, rgba(41, 151, 255, 0.30), transparent 65%),
      radial-gradient(620px 280px at 88% 105%, rgba(48, 209, 88, 0.22), transparent 62%);
    color: #f5f5f7;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 26px;
    padding: 36px 40px;
    margin-bottom: 22px;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.10);
  }}
  .hero-kicker {{
    display: inline-block;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.09);
    border: 1px solid rgba(255, 255, 255, 0.16);
    color: #e5e5ea;
    margin-bottom: 12px;
  }}
  .hero h1 {{
    margin: 0 0 10px;
    font-size: 31px;
    font-weight: 700;
    letter-spacing: -0.028em;
    line-height: 1.2;
    background: linear-gradient(180deg, #ffffff 35%, #a1a1aa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
  .hero p {{ margin: 0; color: #a1a1a6; font-size: 14.5px; max-width: 820px; line-height: 1.62; }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(185px, 1fr));
    gap: 14px;
    margin-bottom: 24px;
  }}
  .kpi-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px 20px;
    box-shadow: var(--shadow);
  }}
  .kpi-label {{ font-size: 12px; color: var(--muted); font-weight: 500; }}
  .kpi-val {{
    font-size: 24px;
    font-weight: 700;
    letter-spacing: -0.03em;
    font-variant-numeric: tabular-nums;
    margin: 6px 0 3px;
    color: var(--text);
  }}
  .kpi-note {{ font-size: 11.5px; color: var(--green); font-weight: 500; }}
  .section-head {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin: 10px 0 16px;
  }}
  .section-head h2 {{ margin: 0; font-size: 20px; font-weight: 700; letter-spacing: -0.02em; }}
  .section-head span {{ font-size: 12.5px; color: var(--muted); }}
  .jump-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(270px, 1fr));
    gap: 15px;
    margin-bottom: 34px;
  }}
  .jump-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px;
    cursor: pointer;
    transition: transform .22s cubic-bezier(0.22, 1, 0.36, 1), border-color .2s ease, box-shadow .22s ease;
    box-shadow: var(--shadow);
    display: flex;
    flex-direction: column;
    gap: 8px;
    text-align: left;
  }}
  .jump-card:hover {{
    transform: translateY(-3px);
    border-color: var(--accent);
    box-shadow: 0 14px 34px rgba(0, 0, 0, 0.08);
  }}
  .jump-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .jump-icon {{ font-size: 21px; }}
  .jump-tag {{
    font-size: 11px;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 999px;
    background: var(--accent-soft);
    color: var(--accent-text);
  }}
  .jump-title {{ font-size: 15px; font-weight: 700; letter-spacing: -0.015em; color: var(--text); }}
  .jump-desc {{ font-size: 12.8px; color: var(--muted); line-height: 1.55; }}

  /* Four-Stage Apple Bento Guide */
  .guide-bento {{
    margin-bottom: 26px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 24px;
    padding: 20px 22px;
    box-shadow: var(--shadow);
  }}
  .guide-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 12px;
    margin-top: 12px;
  }}
  .guide-tile {{
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 13px 15px;
  }}
  .guide-step {{
    font-size: 12px;
    font-weight: 700;
    color: var(--accent-text);
    margin-bottom: 8px;
  }}
  .guide-chip {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 11.5px;
    font-weight: 500;
    padding: 4px 10px;
    border-radius: 980px;
    background: var(--surface);
    border: 1px solid var(--border-strong);
    color: var(--text);
    cursor: pointer;
    text-decoration: none;
    transition: all .15s ease;
  }}
  .guide-chip:hover {{
    border-color: var(--accent);
    color: var(--accent-text);
    text-decoration: none;
  }}

  /* Apple Newsroom Document Article */
  .doc-article {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 26px;
    padding: 36px 44px 48px;
    box-shadow: var(--shadow);
  }}
  .doc-meta {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-bottom: 18px;
    padding-bottom: 14px;
    border-bottom: 1px solid var(--border);
    font-size: 12.5px;
    color: var(--muted);
  }}
  .pill {{
    background: var(--accent-soft);
    color: var(--accent-text);
    padding: 3px 11px;
    border-radius: 999px;
    font-weight: 600;
  }}
  .doc-article h1 {{ font-size: 28px; font-weight: 700; letter-spacing: -0.025em; margin: 0 0 16px; line-height: 1.28; }}
  .doc-article h2 {{
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.018em;
    margin: 32px 0 14px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--border);
    scroll-margin-top: 76px;
  }}
  .doc-article h3 {{
    font-size: 16px;
    font-weight: 700;
    letter-spacing: -0.012em;
    margin: 22px 0 9px;
    color: var(--accent-text);
    scroll-margin-top: 76px;
  }}
  .doc-article h4 {{ font-size: 14.5px; font-weight: 700; margin: 16px 0 6px; }}
  .doc-article p {{ margin: 0 0 13px; }}
  .doc-article ul, .doc-article ol {{ margin: 0 0 15px; padding-left: 22px; }}
  .doc-article li {{ margin-bottom: 6px; }}
  .doc-article li.sub-item {{ margin-left: 18px; list-style-type: circle; }}
  .doc-article li.task-item {{ list-style: none; margin-left: -18px; }}
  .doc-article li.task-item label {{
    display: flex;
    align-items: flex-start;
    gap: 8px;
    cursor: pointer;
  }}
  .doc-article li.task-item input[type="checkbox"] {{
    margin-top: 4px;
    accent-color: var(--accent);
    width: 15px;
    height: 15px;
    flex-shrink: 0;
  }}
  .doc-article li.task-item input:checked + span {{
    text-decoration: line-through;
    color: var(--muted);
  }}
  .doc-article blockquote {{
    margin: 16px 0;
    padding: 14px 18px;
    border-left: 3px solid var(--accent);
    background: var(--surface-2);
    border-radius: 14px;
    font-size: 14px;
  }}
  .doc-article code {{
    font-family: ui-monospace, "SF Mono", SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 12.8px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    padding: 1px 6px;
    border-radius: 6px;
  }}
  .doc-article pre {{
    background: var(--surface-2);
    border: 1px solid var(--border);
    padding: 16px 18px;
    border-radius: 16px;
    overflow-x: auto;
  }}
  .doc-article pre code {{ border: none; padding: 0; background: transparent; }}
  .doc-article hr {{
    border: none;
    border-top: 1px solid var(--border);
    margin: 26px 0;
  }}
  .math {{
    font-family: ui-serif, Georgia, serif;
    font-weight: 600;
  }}

  /* Sleek Apple Tables */
  .table-wrap {{
    overflow-x: auto;
    margin: 16px 0 20px;
    border: 1px solid var(--border);
    border-radius: 16px;
    background: var(--surface);
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 13.5px;
  }}
  th, td {{
    padding: 11px 14px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
  }}
  thead th {{
    background: var(--surface-2);
    color: var(--muted);
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.02em;
    white-space: nowrap;
  }}
  tbody tr:last-child td {{ border-bottom: none; }}
  tbody tr:hover {{ background: color-mix(in srgb, var(--accent-soft) 35%, transparent); }}

  /* SLD Diagram */
  .sld-box {{
    margin: 18px 0;
    padding: 18px;
    border: 1px solid var(--border);
    border-radius: 18px;
    background: var(--surface-2);
  }}
  .sld-title {{
    font-weight: 700;
    font-size: 14px;
    margin-bottom: 12px;
    color: var(--accent-text);
  }}
  .sld-grid {{ display: flex; flex-direction: column; gap: 14px; }}
  .sld-lane {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 14px;
  }}
  .sld-lane-head {{
    font-size: 12.5px;
    font-weight: 600;
    color: var(--muted);
    margin-bottom: 10px;
  }}
  .sld-flow {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }}
  .sld-node {{
    flex: 1 1 155px;
    padding: 10px 12px;
    border-radius: 12px;
    border: 1px solid var(--border);
    font-size: 12px;
    line-height: 1.45;
  }}
  .sld-node strong {{ display: block; font-size: 12.5px; margin-bottom: 3px; }}
  .sld-node.pv {{ background: var(--amber-soft); border-color: color-mix(in srgb, var(--amber) 32%, var(--border)); }}
  .sld-node.inv {{ background: var(--accent-soft); border-color: color-mix(in srgb, var(--accent) 32%, var(--border)); }}
  .sld-node.cab {{ background: var(--surface-2); }}
  .sld-node.bus {{ background: var(--green-soft); border-color: color-mix(in srgb, var(--green) 32%, var(--border)); }}
  .sld-arrow {{ font-weight: 700; color: var(--muted); }}

  /* Right TOC */
  .toc {{
    width: var(--toc-w);
    flex-shrink: 0;
    position: sticky;
    top: 76px;
    max-height: calc(100vh - 96px);
    overflow-y: auto;
    padding-left: 16px;
    border-left: 1px solid var(--border);
  }}
  .toc-title {{
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 8px;
    letter-spacing: .06em;
  }}
  .toc a {{
    display: block;
    font-size: 12.5px;
    color: var(--muted);
    padding: 4px 0;
    line-height: 1.42;
    transition: color .15s ease;
  }}
  .toc a.lvl-3 {{ padding-left: 12px; font-size: 12px; }}
  .toc a:hover, .toc a.active {{ color: var(--accent-text); font-weight: 600; text-decoration: none; }}

  /* Dashboard Charts */
  .charts-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
    gap: 18px;
    margin-bottom: 30px;
  }}
  .chart-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px 22px;
    box-shadow: var(--shadow);
  }}
  .chart-head {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 12px;
  }}
  .chart-title {{ font-size: 15px; font-weight: 700; letter-spacing: -0.015em; color: var(--text); }}
  .chart-sub {{ font-size: 11.5px; color: var(--muted); }}
  .chart-svg {{ width: 100%; height: auto; display: block; }}
  .chart-legend {{
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    margin-top: 10px;
    font-size: 11.5px;
    color: var(--muted);
  }}
  .legend-dot {{
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 999px;
    margin-right: 5px;
    vertical-align: middle;
  }}

  /* Prev / Next & Back to Top */
  .doc-pager {{
    display: flex;
    justify-content: space-between;
    gap: 14px;
    margin-top: 32px;
    padding-top: 20px;
    border-top: 1px solid var(--border);
  }}
  .pager-btn {{
    flex: 1;
    max-width: 48%;
    padding: 14px 18px;
    border-radius: 16px;
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text);
    cursor: pointer;
    text-align: left;
    transition: border-color .18s ease, transform .18s ease;
  }}
  .pager-btn:hover {{ border-color: var(--accent); transform: translateY(-2px); }}
  .pager-btn.next {{ text-align: right; margin-left: auto; }}
  .pager-dir {{ font-size: 11.5px; color: var(--muted); display: block; }}
  .pager-name {{ font-size: 14px; font-weight: 700; color: var(--accent-text); }}
  .back-top {{
    position: fixed;
    right: 24px;
    bottom: 24px;
    width: 42px;
    height: 42px;
    border-radius: 999px;
    border: 1px solid var(--border-strong);
    background: color-mix(in srgb, var(--surface) 82%, transparent);
    backdrop-filter: saturate(180%) blur(20px);
    -webkit-backdrop-filter: saturate(180%) blur(20px);
    color: var(--text);
    box-shadow: var(--shadow);
    cursor: pointer;
    display: none;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    z-index: 40;
  }}
  .back-top.show {{ display: inline-flex; }}
  .back-top:hover {{ border-color: var(--accent); color: var(--accent); }}
  .sidebar-foot {{
    padding: 12px 16px;
    border-top: 1px solid var(--border);
    font-size: 11.5px;
    color: var(--muted);
  }}
  .prog-bar {{
    height: 5px;
    border-radius: 999px;
    background: var(--surface-2);
    overflow: hidden;
    margin-top: 6px;
  }}
  .prog-fill {{
    height: 100%;
    background: linear-gradient(90deg, var(--accent), var(--green));
    width: 0%;
    transition: width .28s cubic-bezier(0.22, 1, 0.36, 1);
  }}

  /* Search Results Panel */
  .search-results {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 24px;
    padding: 24px 28px;
    box-shadow: var(--shadow);
  }}
  .sr-item {{
    padding: 14px 16px;
    border-radius: 16px;
    border: 1px solid var(--border);
    margin-bottom: 10px;
    cursor: pointer;
    transition: border-color .15s ease, background .15s ease;
  }}
  .sr-item:hover {{ border-color: var(--accent); background: var(--surface-2); }}
  .sr-title {{ font-weight: 700; font-size: 14.5px; }}
  .sr-snippet {{ font-size: 12.5px; color: var(--muted); margin-top: 4px; }}
  mark {{ background: var(--amber-soft); color: var(--text); padding: 0 3px; border-radius: 4px; }}

  /* Responsive */
  .backdrop {{
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,.45);
    backdrop-filter: blur(4px);
    z-index: 25;
  }}
  @media (max-width: 1120px) {{
    .toc {{ display: none; }}
  }}
  @media (max-width: 860px) {{
    .sidebar {{
      position: fixed;
      left: -100%;
      transition: left .22s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .sidebar.open {{ left: 0; }}
    .backdrop.open {{ display: block; }}
    .menu-btn {{ display: inline-flex; }}
    .content-shell {{ padding: 16px; }}
    .doc-article {{ padding: 22px 20px; border-radius: 20px; }}
  }}
  @media print {{
    .sidebar, .topbar, .toc {{ display: none !important; }}
    .doc-article {{ border: none; box-shadow: none; padding: 0; }}
    body {{ background: #fff; color: #000; }}
  }}
</style>
</head>
<body>
<div class="backdrop" id="backdrop"></div>
<div class="app">
  <aside class="sidebar" id="sidebar" aria-label="项目文档导航">
    <div class="brand">
      <div class="brand-title" id="brandHome">☀️ 闵行屋面光伏项目</div>
      <div class="brand-sub">一期 600 kWp · 备课与工程资料中心</div>
    </div>
    <div class="search-wrap">
      <span class="search-icon">🔍</span>
      <input type="search" id="searchInput" class="search-input" placeholder="搜索关键词（如：西卡、防孤岛、加固）">
    </div>
    <nav class="nav-list" id="navList"></nav>
    <div class="sidebar-foot" id="sidebarFoot">
      <div>清单勾选进度：<strong id="progText">0 / 0</strong></div>
      <div class="prog-bar"><div class="prog-fill" id="progFill"></div></div>
    </div>
  </aside>

  <div class="main-wrap">
    <header class="topbar">
      <div class="topbar-left">
        <button class="menu-btn" id="menuBtn" aria-label="展开导航">☰ 目录</button>
        <div class="breadcrumb" id="breadcrumb"><strong>项目总览导航</strong></div>
      </div>
      <div class="topbar-actions">
        <a class="btn" href="pm-workbench.html" title="打开项目经理（PM）界定与管控工作台">🧭 PM 工作台</a>
        <a class="btn primary" href="presentation.html" title="打开管理层 8+4 页 Keynote 汇报演示">📽️ 汇报演示</a>
        <button class="btn" id="printBtn" title="打印当前页或导出 PDF">🖨️ 打印/PDF</button>
        <button class="btn" id="themeBtn" title="切换浅色/深色模式">🌓 主题</button>
      </div>
    </header>

    <div class="content-shell">
      <main class="main-content" id="mainContent"></main>
      <aside class="toc" id="toc" aria-label="本页目录" style="display:none"></aside>
    </div>
  </div>
</div>
<button class="back-top" id="backTop" title="返回顶部" aria-label="返回顶部">↑</button>

<script id="portal-data" type="application/json">{payload_json}</script>
<script>
(function() {{
  const DATA = JSON.parse(document.getElementById("portal-data").textContent);
  const navList = document.getElementById("navList");
  const mainContent = document.getElementById("mainContent");
  const tocEl = document.getElementById("toc");
  const breadcrumb = document.getElementById("breadcrumb");
  const searchInput = document.getElementById("searchInput");
  const sidebar = document.getElementById("sidebar");
  const backdrop = document.getElementById("backdrop");

  let currentDocId = null;
  let tocObserver = null;

  // Flat ordered doc list for Prev / Next navigation
  const ORDERED_DOCS = [];
  for (const grp of DATA.catalog) {{
    for (const item of grp.items) {{
      if (DATA.docs[item.id]) ORDERED_DOCS.push(item.id);
    }}
  }}

  // Count all checkboxes across all docs for live progress bar
  const ALL_CB_KEYS = [];
  for (const d of Object.values(DATA.docs)) {{
    const matches = d.html.match(/data-cb="([^"]+)"/g) || [];
    for (const m of matches) ALL_CB_KEYS.push(m.slice(9, -1));
  }}
  function updateProgress() {{
    const total = ALL_CB_KEYS.length;
    let done = 0;
    for (const k of ALL_CB_KEYS) {{
      if (localStorage.getItem("solar-cb-" + k) === "1") done++;
    }}
    const txt = document.getElementById("progText");
    const fill = document.getElementById("progFill");
    if (txt) txt.textContent = `${{done}} / ${{total}}`;
    if (fill) fill.style.width = total ? `${{Math.round((done / total) * 100)}}%` : "0%";
  }}
  updateProgress();

  // Back to top button
  const backTop = document.getElementById("backTop");
  window.addEventListener("scroll", () => {{
    backTop.classList.toggle("show", window.scrollY > 360);
  }}, {{ passive: true }});
  backTop.addEventListener("click", () => window.scrollTo({{ top: 0, behavior: "smooth" }}));

  // Build offline SVG charts for Dashboard
  function buildMonthlyChartSvg() {{
    const months = ["1月","2月","3月","4月","5月","6月","7月","8月","9月","10月","11月","12月"];
    const revs = [2.64, 2.49, 3.17, 3.63, 4.31, 4.08, 8.01, 8.01, 5.88, 4.08, 3.40, 3.13];
    const maxV = 9.0;
    const W = 440, H = 185, padL = 28, padR = 10, padT = 18, padB = 26;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const step = plotW / 12, barW = step * 0.58;
    let bars = "";
    revs.forEach((v, idx) => {{
      const isSummer = idx >= 6 && idx <= 8;
      const bh = (v / maxV) * plotH;
      const x = padL + idx * step + (step - barW) / 2;
      const y = padT + plotH - bh;
      const fill = isSummer ? "url(#pAmberGrad)" : "url(#pBlueGrad)";
      bars += `<rect x="${{x.toFixed(1)}}" y="${{y.toFixed(1)}}" width="${{barW.toFixed(1)}}" height="${{bh.toFixed(1)}}" rx="5" fill="${{fill}}"/>`;
      bars += `<text x="${{(x + barW/2).toFixed(1)}}" y="${{(y - 4).toFixed(1)}}" text-anchor="middle" font-size="9" font-weight="600" fill="currentColor" opacity="0.85">${{v.toFixed(1)}}</text>`;
      bars += `<text x="${{(x + barW/2).toFixed(1)}}" y="${{H - 8}}" text-anchor="middle" font-size="9.5" fill="currentColor" opacity="0.6">${{months[idx]}}</text>`;
    }});
    return `<svg class="chart-svg" viewBox="0 0 ${{W}} ${{H}}" aria-label="上海12个月电费收益柱状图">
      <defs>
        <linearGradient id="pBlueGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#2997ff"/><stop offset="100%" stop-color="#0071e3" stop-opacity="0.82"/></linearGradient>
        <linearGradient id="pAmberGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#ffd60a"/><stop offset="100%" stop-color="#ff9f0a" stop-opacity="0.88"/></linearGradient>
      </defs>
      <line x1="${{padL}}" y1="${{padT+plotH}}" x2="${{W-padR}}" y2="${{padT+plotH}}" stroke="currentColor" stroke-opacity="0.16"/>
      ${{bars}}
    </svg>`;
  }}

  function buildCashflowChartSvg() {{
    const W = 440, H = 185, padL = 40, padR = 14, padT = 16, padB = 26;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const minY = -330, maxY = 1050;
    const mapX = yr => padL + (yr / 25) * plotW;
    const mapY = val => padT + ((maxY - val) / (maxY - minY)) * plotH;
    const makeLine = capex => {{
      let pts = [];
      let cum = -capex;
      pts.push(`${{mapX(0).toFixed(1)}},${{mapY(cum).toFixed(1)}}`);
      for (let y = 1; y <= 25; y++) {{
        const deg = y === 1 ? 0.99 : 0.99 - 0.004 * (y - 1);
        const rev = 61.47 * (deg / 0.99) * 0.863;
        const cost = 2.4 + (y === 12 ? 12.0 : 0);
        cum += rev - cost;
        pts.push(`${{mapX(y).toFixed(1)}},${{mapY(cum).toFixed(1)}}`);
      }}
      return pts.join(" ");
    }};
    const zeroY = mapY(0).toFixed(1);
    const ticks = [0, 5, 10, 15, 20, 25].map(y =>
      `<text x="${{mapX(y).toFixed(1)}}" y="${{H-8}}" text-anchor="middle" font-size="9.5" fill="currentColor" opacity="0.65">第${{y}}年</text>`
    ).join("");
    const yTicks = [-300, 0, 300, 600, 900].map(v =>
      `<line x1="${{padL}}" y1="${{mapY(v).toFixed(1)}}" x2="${{W-padR}}" y2="${{mapY(v).toFixed(1)}}" stroke="currentColor" stroke-opacity="${{v===0?0.35:0.1}}" stroke-dasharray="${{v===0?'':'3,3'}}"/>
       <text x="${{padL-6}}" y="${{(mapY(v)+3).toFixed(1)}}" text-anchor="end" font-size="9" fill="currentColor" opacity="0.6">${{v}}万</text>`
    ).join("");
    return `<svg class="chart-svg" viewBox="0 0 ${{W}} ${{H}}" aria-label="25年累计净现金流回本曲线">
      ${{yTicks}}${{ticks}}
      <polyline fill="none" stroke="#30d158" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" points="${{makeLine(192)}}"/>
      <polyline fill="none" stroke="#2997ff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" points="${{makeLine(277)}}"/>
      <polyline fill="none" stroke="#ff9f0a" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="5,3" points="${{makeLine(310)}}"/>
    </svg>`;
  }}

  // Theme init
  const savedTheme = localStorage.getItem("solar-portal-theme");
  if (savedTheme) document.documentElement.setAttribute("data-theme", savedTheme);
  document.getElementById("themeBtn").addEventListener("click", () => {{
    const cur = document.documentElement.getAttribute("data-theme");
    const next = cur === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("solar-portal-theme", next);
  }});
  document.getElementById("printBtn").addEventListener("click", () => window.print());

  // Mobile sidebar toggle
  const closeSidebar = () => {{ sidebar.classList.remove("open"); backdrop.classList.remove("open"); }};
  document.getElementById("menuBtn").addEventListener("click", () => {{
    sidebar.classList.toggle("open");
    backdrop.classList.toggle("open");
  }});
  backdrop.addEventListener("click", closeSidebar);
  document.getElementById("brandHome").addEventListener("click", () => {{
    searchInput.value = "";
    renderHome();
    closeSidebar();
  }});

  // Build Sidebar Nav
  function renderNav() {{
    let html = `<button class="nav-home-btn ${{!currentDocId ? 'active' : ''}}" data-home="1">🏠 项目总览与快捷入口</button>`;
    for (const grp of DATA.catalog) {{
      html += `<div class="nav-group-label">${{grp.group}}</div>`;
      for (const item of grp.items) {{
        if (!DATA.docs[item.id]) continue;
        const active = currentDocId === item.id ? "active" : "";
        html += `<button class="nav-item ${{active}}" data-doc="${{item.id}}"><span>${{item.short}}</span><span class="nav-badge">${{item.badge}}</span></button>`;
      }}
    }}
    navList.innerHTML = html;
    navList.querySelectorAll("[data-home]").forEach(btn => btn.addEventListener("click", () => {{
      searchInput.value = "";
      renderHome();
      closeSidebar();
    }}));
    navList.querySelectorAll("[data-doc]").forEach(btn => btn.addEventListener("click", () => {{
      searchInput.value = "";
      openDoc(btn.dataset.doc);
      closeSidebar();
    }}));
  }}

  // Render Dashboard Home
  function renderHome() {{
    currentDocId = null;
    history.replaceState(null, "", "#home");
    breadcrumb.innerHTML = `<strong>项目总览导航</strong> · 共 ${{Object.keys(DATA.docs).length}} 份核心文档`;
    tocEl.style.display = "none";
    renderNav();

    const jumpsHtml = DATA.quickJumps.map(j => `
      <button class="jump-card" data-doc="${{j.docId}}" data-hid="${{j.headingId || ''}}">
        <div class="jump-top">
          <span class="jump-icon">${{j.icon}}</span>
          <span class="jump-tag">${{j.tag}}</span>
        </div>
        <div class="jump-title">${{j.title}}</div>
        <div class="jump-desc">${{j.desc}}</div>
      </button>
    `).join("");

    const docTotal = Object.keys(DATA.docs).length;
    mainContent.innerHTML = `
      <section class="hero">
        <span class="hero-kicker">SHANGHAI MINHANG · PHASE 1 SOLAR DOSSIER</span>
        <h1>上海闵行工厂屋面光伏项目（一期）导航中心</h1>
        <p>两栋西卡 PVC 混凝土平屋顶（A 栋原满粘=丙类 · B 栋原机械固定=丁类；实测允许恒载 30 kg/㎡）· 干式机械固定翻新与轻载热焊一体化光伏 · 全套 ${{docTotal}} 份汇报、2026 政策核验、招标、审图、到货防造假与 25 年排障资料一键直达。</p>
      </section>

      <section class="kpi-grid" aria-label="核心项目基线指标">
        <div class="kpi-card">
          <div class="kpi-label">一期装机基准</div>
          <div class="kpi-val">602.6 kWp</div>
          <div class="kpi-note">972块 620W双玻 · 5×110kW (550kW AC)</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">一期总投资（高可靠满配）</div>
          <div class="kpi-val">~310 万</div>
          <div class="kpi-note">含1.8mm西卡+A级岩棉+MLPE+10年延保</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">零补贴静态回收期</div>
          <div class="kpi-val">3.81 / 6.19 年</div>
          <div class="kpi-note">纯光伏 / 高可靠满配含防水（优于7–8年）</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">屋面荷载与年度减碳</div>
          <div class="kpi-val">15 vs 30 kg/㎡</div>
          <div class="kpi-note">2倍承重余量 · 年减碳 ~338 吨（华东0.55）</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">价值导向与评标权重</div>
          <div class="kpi-val">技术 75 / 商务 25</div>
          <div class="kpi-note">完备性·零渗漏·25年稳定性第一</div>
        </div>
      </section>

      <section class="guide-bento" aria-label="四步作战导览">
        <div style="font-size:14px;font-weight:700;letter-spacing:-0.015em;color:var(--text)">🗺️ 四步作战导览（${{docTotal}} 份文档不用全翻，按当前阶段直接点对应文件）</div>
        <div class="guide-grid">
          <div class="guide-tile">
            <div class="guide-step">① 上会立项前</div>
            <div style="display:flex;flex-wrap:wrap;gap:6px">
              <a class="guide-chip" href="presentation.html">📽️ Keynote 汇报</a>
              <button class="guide-chip" data-doc="exec-qa-emails">🎤 高管12问</button>
              <button class="guide-chip" data-doc="cashflow-irr">💰 25年IRR</button>
            </div>
          </div>
          <div class="guide-tile">
            <div class="guide-step">② 批复启动与跨部门派单</div>
            <div style="display:flex;flex-wrap:wrap;gap:6px">
              <button class="guide-chip" data-doc="policy-dept-collab">📑 2026政策与三部门包</button>
              <button class="guide-chip" data-doc="survey-checklist">📋 阶段0调研表</button>
            </div>
          </div>
          <div class="guide-tile">
            <div class="guide-step">③ 招标、签约与审图</div>
            <div style="display:flex;flex-wrap:wrap;gap:6px">
              <button class="guide-chip" data-doc="bidding-boq-qa">📦 BOQ与15问</button>
              <button class="guide-chip" data-doc="wind-thermal-review">📐 审图30条红线</button>
              <button class="guide-chip" data-doc="elec-4ke-interlock">⚡ 级差与四可矩阵</button>
            </div>
          </div>
          <div class="guide-tile">
            <div class="guide-step">④ 到货、旁站验收与运维</div>
            <div style="display:flex;flex-wrap:wrap;gap:6px">
              <button class="guide-chip" data-doc="fat-sat-anti-fake">🔍 到货防造假</button>
              <button class="guide-chip" data-doc="commissioning-pr-acceptance">✅ 调试与PR协议</button>
              <a class="guide-chip" href="pm-workbench.html">🧭 PM协同台</a>
            </div>
          </div>
        </div>
      </section>

      <div class="section-head">
        <h2>📈 核心收益与 25 年回本可视化</h2>
        <span>零政府补贴基准 · 602.64 kWp</span>
      </div>
      <section class="charts-grid">
        <div class="chart-card">
          <div class="chart-head">
            <span class="chart-title">上海 12 个月电费节约+余电收益（万元/月）</span>
            <span class="chart-sub">7–9月单季贡献 41%（21.9万）</span>
          </div>
          ${{buildMonthlyChartSvg()}}
          <div class="chart-legend">
            <span><i class="legend-dot" style="background:#f59e0b"></i>夏季高峰/尖峰季（7–9月）</span>
            <span><i class="legend-dot" style="background:#0f62fe"></i>其余月份</span>
          </div>
        </div>
        <div class="chart-card">
          <div class="chart-head">
            <span class="chart-title">25 年累计净现金流对比（含第12年12万大修）</span>
            <span class="chart-sub">均稳优于 7–8 年红线</span>
          </div>
          ${{buildCashflowChartSvg()}}
          <div class="chart-legend">
            <span><i class="legend-dot" style="background:#0e8a5f"></i>纯光伏192万（3.81年回本）</span>
            <span><i class="legend-dot" style="background:#0f62fe"></i>含防水277万（5.52年回本）</span>
            <span><i class="legend-dot" style="background:#d97706"></i>高可靠满配310万（6.19年回本）</span>
          </div>
        </div>
      </section>

      <div class="section-head">
        <h2>🎯 点击直达你关注的板块</h2>
        <span>点击卡片直接跳转至对应文档的精准章节</span>
      </div>
      <section class="jump-grid">${{jumpsHtml}}</section>
    `;

    mainContent.querySelectorAll(".jump-card").forEach(card => {{
      card.addEventListener("click", () => openDoc(card.dataset.doc, card.dataset.hid));
    }});
    mainContent.querySelectorAll("button[data-doc]").forEach(btn => {{
      btn.addEventListener("click", () => openDoc(btn.dataset.doc));
    }});
    window.scrollTo({{ top: 0, behavior: "instant" }});
  }}

  // Open a specific document and optionally scroll to headingId
  function openDoc(docId, headingId) {{
    const doc = DATA.docs[docId];
    if (!doc) return renderHome();
    currentDocId = docId;
    const hash = headingId ? `#${{docId}}/${{headingId}}` : `#${{docId}}`;
    history.replaceState(null, "", hash);
    breadcrumb.innerHTML = `<a href="#home" id="bcHome">总览</a> / ${{doc.group}} / <strong>${{doc.short}}</strong>`;
    document.getElementById("bcHome").addEventListener("click", (e) => {{
      e.preventDefault();
      renderHome();
    }});
    renderNav();

    const curIdx = ORDERED_DOCS.indexOf(docId);
    const prevId = curIdx > 0 ? ORDERED_DOCS[curIdx - 1] : null;
    const nextId = curIdx >= 0 && curIdx < ORDERED_DOCS.length - 1 ? ORDERED_DOCS[curIdx + 1] : null;
    const pagerHtml = `
      <nav class="doc-pager" aria-label="上下篇切换">
        ${{prevId ? `<button class="pager-btn prev" data-nav="${{prevId}}"><span class="pager-dir">← 上一篇</span><span class="pager-name">${{DATA.docs[prevId].short}}</span></button>` : '<div></div>'}}
        ${{nextId ? `<button class="pager-btn next" data-nav="${{nextId}}"><span class="pager-dir">下一篇 →</span><span class="pager-name">${{DATA.docs[nextId].short}}</span></button>` : ''}}
      </nav>
    `;

    mainContent.innerHTML = `
      <article class="doc-article">
        <div class="doc-meta">
          <span class="pill">${{doc.badge}}</span>
          <span>所属板块：${{doc.group}}</span>
          <span>源文件：<code>docs/${{doc.file}}</code></span>
        </div>
        ${{doc.html}}
        ${{pagerHtml}}
      </article>
    `;

    mainContent.querySelectorAll(".pager-btn[data-nav]").forEach(btn => {{
      btn.addEventListener("click", () => openDoc(btn.dataset.nav));
    }});

    // Wire internal doc links
    mainContent.querySelectorAll("a.doc-link").forEach(a => {{
      a.addEventListener("click", (e) => {{
        e.preventDefault();
        openDoc(a.dataset.doc);
      }});
    }});

    // Restore & persist interactive checkboxes
    mainContent.querySelectorAll('input[type="checkbox"][data-cb]').forEach(cb => {{
      const key = "solar-cb-" + cb.dataset.cb;
      const saved = localStorage.getItem(key);
      if (saved === "1") cb.checked = true;
      else if (saved === "0") cb.checked = false;
      cb.addEventListener("change", () => {{
        localStorage.setItem(key, cb.checked ? "1" : "0");
        updateProgress();
      }});
    }});

    // Render Right-hand TOC + Scroll-Spy
    if (tocObserver) {{ tocObserver.disconnect(); tocObserver = null; }}
    if (doc.headings && doc.headings.length > 0) {{
      tocEl.style.display = "block";
      tocEl.innerHTML = `<div class="toc-title">本页章节导航</div>` + doc.headings.map(h =>
        `<a href="#${{docId}}/${{h.id}}" class="lvl-${{h.level}}" data-target="${{h.id}}">${{h.text}}</a>`
      ).join("");
      tocEl.querySelectorAll("a").forEach(a => {{
        a.addEventListener("click", (e) => {{
          e.preventDefault();
          const target = document.getElementById(a.dataset.target);
          if (target) target.scrollIntoView({{ behavior: "smooth", block: "start" }});
        }});
      }});
      tocObserver = new IntersectionObserver((entries) => {{
        for (const entry of entries) {{
          if (entry.isIntersecting) {{
            tocEl.querySelectorAll("a").forEach(a => a.classList.toggle("active", a.dataset.target === entry.target.id));
            break;
          }}
        }}
      }}, {{ rootMargin: "-76px 0px -70% 0px", threshold: 0 }});
      doc.headings.forEach(h => {{
        const el = document.getElementById(h.id);
        if (el) tocObserver.observe(el);
      }});
    }} else {{
      tocEl.style.display = "none";
    }}

    if (headingId) {{
      const el = document.getElementById(headingId);
      if (el) {{
        setTimeout(() => el.scrollIntoView({{ behavior: "smooth", block: "start" }}), 40);
        return;
      }}
    }}
    window.scrollTo({{ top: 0, behavior: "instant" }});
  }}

  // Full-text Search
  searchInput.addEventListener("input", () => {{
    const q = searchInput.value.trim();
    if (!q) {{
      if (currentDocId) openDoc(currentDocId);
      else renderHome();
      return;
    }}
    const ql = q.toLowerCase();
    const hits = [];
    for (const entry of DATA.searchIndex) {{
      // Heading matches first
      for (const h of entry.headings) {{
        if (h.text.toLowerCase().includes(ql)) {{
          hits.push({{
            docId: entry.docId,
            headingId: h.id,
            title: `${{entry.short}} › ${{h.text}}`,
            snippet: `章节匹配 · ${{entry.group}}`,
          }});
        }}
      }}
      // Body match
      const idx = entry.text.toLowerCase().indexOf(ql);
      if (idx !== -1) {{
        const start = Math.max(0, idx - 45);
        const end = Math.min(entry.text.length, idx + q.length + 75);
        let snip = entry.text.slice(start, end);
        const re = new RegExp(q.replace(/[.*+?^${{}}()|[\\]\\\\]/g, "\\\\$&"), "ig");
        snip = snip.replace(re, m => `<mark>${{m}}</mark>`);
        hits.push({{
          docId: entry.docId,
          headingId: "",
          title: entry.title,
          snippet: (start > 0 ? "..." : "") + snip + (end < entry.text.length ? "..." : ""),
        }});
      }}
    }}

    tocEl.style.display = "none";
    breadcrumb.innerHTML = `搜索 “<strong>${{q}}</strong>” · 找到 ${{hits.length}} 条结果`;
    if (hits.length === 0) {{
      mainContent.innerHTML = `<div class="search-results"><p>未找到包含 “<strong>${{q}}</strong>” 的内容，请尝试更短的关键词（如：西卡、防孤岛、加固、绿证、清洗）。</p></div>`;
      return;
    }}
    mainContent.innerHTML = `<div class="search-results">` + hits.slice(0, 25).map(h => `
      <div class="sr-item" data-doc="${{h.docId}}" data-hid="${{h.headingId}}">
        <div class="sr-title">${{h.title}}</div>
        <div class="sr-snippet">${{h.snippet}}</div>
      </div>
    `).join("") + `</div>`;
    mainContent.querySelectorAll(".sr-item").forEach(el => {{
      el.addEventListener("click", () => {{
        searchInput.value = "";
        openDoc(el.dataset.doc, el.dataset.hid);
      }});
    }});
  }});

  // Initial route from URL hash
  function routeFromHash() {{
    const h = decodeURIComponent(location.hash.replace(/^#/, ""));
    if (!h || h === "home") return renderHome();
    const [docId, hid] = h.split("/");
    if (DATA.docs[docId]) openDoc(docId, hid);
    else renderHome();
  }}
  window.addEventListener("hashchange", routeFromHash);
  routeFromHash();
}})();
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html_doc, encoding="utf-8")
    print(f"Built {OUT_HTML} ({len(docs_data)} docs, {len(resolved_jumps)} quick jumps, {OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build()
