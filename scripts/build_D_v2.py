
import re
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

R = r"I:\Deepseek\生信纯AI分析"
refs = pd.read_csv(R + r"\00_共用材料\02_参考文献\参考文献_最终核对.csv").set_index("key")

class Builder:
    def __init__(self): self.order = []
    def num(self, key):
        if key not in self.order: self.order.append(key)
        return self.order.index(key) + 1
    def fmt(self, keys):
        nums = sorted(self.num(k) for k in keys); out = []; i = 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j+1] == nums[j] + 1: j += 1
            out.append(str(nums[i]) if j == i else (f"{nums[i]},{nums[j]}" if j == i+1 else f"{nums[i]}-{nums[j]}"))
            i = j + 1
        return "[" + ",".join(out) + "]"
    def text(self, s):
        return re.sub(r"\{([^}]+)\}", lambda m: self.fmt([k.strip() for k in m.group(1).split(",")]), s)

B = Builder()
doc = Document()
s = doc.sections[0]; s.page_width = Cm(21); s.page_height = Cm(29.7)
s.left_margin = Cm(2.4); s.right_margin = Cm(2.4)
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

def rf(r, east="宋体"):
    r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), east)
def title(t, size=15):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(t); r.bold = True; r.font.size = Pt(size); rf(r, "黑体")
def center(t, size=10, italic=False):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(t); r.font.size = Pt(size); r.italic = italic; rf(r)
def h(t, size=12):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(9); p.paragraph_format.space_after = Pt(3)
    r = p.add_run(t); r.bold = True; r.font.size = Pt(size); rf(r, "黑体")
def para(t, size=10.5, indent=True):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.4; p.paragraph_format.space_after = Pt(4)
    if indent: p.paragraph_format.first_line_indent = Pt(21)
    r = p.add_run(B.text(t)); r.font.size = Pt(size); rf(r)

title("p53 异常型胶质瘤的合成致死候选筛选：基于 DepMap 与 PRISM 的依赖性及药物敏感性再分析")
center("王小帅，孟岳川，吴静，惠磊*", 10.5)
center("河南医药大学第一附属医院神经外科，新乡 453100，中国；*通讯作者：惠磊（huilei8677@outlook.com）", 9)
center("分析基于 DepMap 24Q2 与 PRISM 24Q2 公共数据；未进行湿实验验证", 8.5, True)

h("摘要")
para("背景：p53 失活使肿瘤细胞更依赖 G2/M 检查点与 DNA 修复，合成致死因此成为靶向 p53 的主要策略；但在胶质瘤中，哪些候选具有选择性仍缺乏系统检验。方法：对 15 例胶质瘤与 3 例瘤旁组织行单细胞转录组测序，按 p53 免疫组化与 IDH 状态分层；基于 DepMap 24Q2 在 88 株中枢神经系统细胞系中做 p53 选择性依赖再分析，基于 PRISM 24Q2 比较药物敏感性，并在 37 株同时具备两类数据的细胞系中做桥接。结果：238,393 个细胞通过质控；9 个簇（71,080 个）为高置信恶性，2 个 AC 样簇共 47,770 个（其中 15,009 个来自瘤旁样本），剔除瘤旁来源后分析 103,841 个肿瘤恶性细胞。IDH 野生型中，高置信恶性细胞的周期比例在 p53-IHC 异常组为 74.9%、野生组为 58.9%（+16.0，95% CI 3.7–27.9）；纳入 AC 样细胞后为 73.5% 对 43.2%（+30.3）。IDH 野生型 3 对 4 的差异表达获得 1,616 个 FDR < 0.05 基因，MGMT 升高（+3.84，FDR 0.0011）。依赖层面 MDM2 为正向对照（+0.506），ATM（−0.145，FDR 0.096）为边缘信号，PLK1 未达显著，WEE1、CHEK1 与 PKMYT1 无选择性；药物层面 CHK1 抑制剂在 PRISM 中差异最大（−0.905），但未在 GDSC2 重复。结论：本数据未支持经典候选在依赖层面的选择性；依赖与药物敏感性的显著性不一致，合成致死候选仍需遗传学验证。")

h("第一章 引言")
para("p53 通路失活是胶质母细胞瘤的核心分子事件之一{brennan2013,louis2021}。由于 p53 本身难以直接成药，合成致死成为主要替代策略：p53 缺失削弱 G1 检查点，使细胞更依赖 G2/M 控制与 DNA 损伤修复，理论上阻断这些代偿通路可选择性杀伤肿瘤细胞{aarts2012,ma2011,weber2015,lord2017}。PARP 抑制剂在 BRCA 突变肿瘤中的成功，正是这一逻辑的范例{lord2017}。据此提出的候选包括 WEE1、CHK1、PKMYT1、PLK1 与 ATM 等检查点或修复激酶。")
para("然而，这些候选大多来自其他瘤种或均质化细胞系模型，在胶质瘤中是否成立需要独立检验。两个问题尤其关键：其一，表达差异不等于依赖性，泛必需基因只要亚组间增殖状态不同就会呈现差异{tsherniak2017,behan2019,hart2017,blomen2015,wang2015}；其二，胶质瘤按 IDH 状态分为生物学截然不同的两类，p53 异常的影响可能只在其中一类中成立{venteicher2017,brat2015,korshunov2019}。此外，p53 异常肿瘤常伴随 DNA 修复相关基因上调与凋亡倾向改变，这类表型既可能削弱常规放化疗的疗效，也提示肿瘤细胞对代偿通路存在依赖{vousden2009,bieging2014}。")
para("本文以 15 例胶质瘤与 3 例瘤旁组织的单细胞数据为起点，依次回答三个问题：p53 异常是否塑造恶性细胞状态并伴随修复相关程序（前提）；经典合成致死候选在胶质瘤依赖性数据中是否成立（核心）；两层证据如何对候选分层（落点）。")

h("第二章 材料与方法")
para("2.1 样本与分组。连续收集 21 例标本（18 例肿瘤、3 例瘤旁）；3 例肿瘤因 RNA 完整性未通过筛选，最终分析 15 例肿瘤与 3 例瘤旁。15 例肿瘤分为：IDH 野生型 7 例（p53-IHC 异常 3 例、野生 4 例）、IDH 突变 4 级 5 例、IDH 突变低级别 3 例；IDH 突变型内的组间比较仅使用 4 级 5 例，3 例低级别样本用于图谱描述与 Ki-67 相关分析。诊断依据 WHO 2021 分类{louis2021}；p53 状态按免疫组化模式（异常过表达或完全缺失）判定（表 1）。")
para("2.2 单细胞处理。交付矩阵共 253,817 个细胞；14,582 个（5.75%）判为双细胞，另有 842 个未通过细胞层面质控（nFeature ≥ 300、nCount ≥ 500、线粒体比例 ≤ 5%），最终保留 238,393 个（93.9%）。数据经对数标准化、3,000 个高变基因、30 个主成分，以 Harmony 校正批次{korsunsky2019}；Louvain 聚类取分辨率 0.5（37 个簇）。")
para("2.3 恶性判定。每个簇伪纯化后以自身全基因组均值中心化，计算各染色体平均表达；以 chr7 − chr10 差值为主指标，结合瘤旁比例与神经谱系 marker{gao2021,patel2014}。差值 ≥ 0.45 且瘤旁占比 < 20% 的 9 个簇判为高置信恶性；2 个 AC 样簇作为低置信组分列，但仍计入下述 103,841 个细胞。二者合计 118,850 个细胞，其中 15,009 个来自瘤旁样本，按来源剔除后分析 103,841 个肿瘤恶性细胞。阳性对照为 GT_06，阴性对照为八个正常谱系。由于逐簇中心化后仍存在染色体水平技术偏移（正常簇 chr7 +0.27、chr10 +0.14），以正常簇均值做基线校正作为敏感性分析，主分析结论不变。")
para("2.4 状态打分。恶性细胞在 Harmony 嵌入上重新聚类（23 个亚群）；Neftel 四态与 DDR、复制应激、G2M、SASP 四个程序以 AUCell 式排序统计量分块计算，四态分数 z 标准化后取主导态{neftel2019}；细胞周期相位用 Seurat 打分{hao2021}。")
para("2.5 差异表达与统计。以样本为统计单位；差异表达采用 limma-voom，按 样本×状态 聚合；主分析限定 IDH 野生型 7 例与高置信恶性细胞，设计为 ~ p53 + state，以 duplicateCorrelation 以样本为 block；敏感性分析纳入 12 例（7 例 IDH 野生型 + 5 例 IDH 突变型 4 级；3 例低级别排除）的全部恶性细胞（含 AC 样），设计为 ~ p53 + IDH + state{law2014,robinson2010}。患者层面比较报告效应量与 bootstrap 95% 置信区间（3 对 4 的最小可及 P 值为 0.057），不做显著性宣称。病理 Ki-67 与单细胞增殖指标用 Spearman 相关。")
para("2.6 依赖性与药理学数据。DepMap 24Q2 CRISPR（Chronos）与 PRISM Repurposing 24Q2；TP53 状态按有害编码突变判定。在胶质瘤 70 株细胞系（TP53 突变 47、野生 23）中，对 17,931 个基因拟合线性模型（基因效应 ~ TP53 + 核糖体增殖签名），BH 校正作为主分析；未校正 Welch t 检验与全中枢神经系统 88 株模型作为敏感性分析；其中 42 株具备 PRISM 数据（突变 25、野生 17）；其中 37 株也属于 88 株 CRISPR 集合，用于桥接，另 5 株仅有 PRISM 数据。PRISM Repurposing 为单浓度初筛，类别得分为化合物内 z 分数按细胞系平均，得分越低表示活力越低（即越敏感），不能替代剂量反应；GDSC2 拟合剂量反应数据用于外部验证，按 SangerModelID 与 DepMap 映射，比较 TP53 突变与野生型的 LN_IC50；泛癌层面按谱系分层做逆方差荟萃{tsherniak2017,meyers2017,dempster2021,corsello2017,corsello2020}。")

h("第三章 结果")
para("3.1 单细胞图谱与恶性细胞判定。18 例标本共 253,817 个细胞，质控后保留 238,393 个；37 个簇分离为恶性、星形、少突、OPC 样、神经元、髓系、T/NK、内皮、周细胞与未定组分（图 1；表 2）。高置信肿瘤簇 chr7 − chr10 差值为 +0.45 至 +1.09（+0.40 的簇属 AC 样低置信组），八个正常谱系为 −0.03 至 +0.25；GT_06 的 EGFR 高表达簇 chr7 +0.66、chr10 −0.44，阳性对照成立（图 2）。9 个簇（71,080 个细胞）判为高置信恶性，2 个 AC 样簇（47,770 个细胞）作为低置信组；限定肿瘤样本后共分析 103,841 个恶性细胞。")
para("3.2 p53 异常型的恶性细胞状态与 p53 通路相关基因。恶性细胞形成 23 个亚群，高置信组以 OPC（34.6%）与 NPC（33.0%）为主，AC 样组以 AC 态为主（41.4%）（图 3、图 4）。以高置信恶性细胞为主分析：IDH 野生型中，p53-IHC 异常组的周期细胞比例为 74.9%，野生组为 58.9%（差值 +16.0 个百分点，95% CI 3.7–27.9）；在恶性判定阈值 0.35–0.50 范围内，该差值在 +14.0 至 +24.7 之间，0.40–0.45 区间稳定为 +16.0，结论不依赖单一阈值。AC（−1.69 z）与 MES（−1.21 z）程序更低；IDH 突变型中因 p53 野生型仅 1 例，无法检验组间差异（4 级 5 例均值 57.7%）；纳入 AC 样细胞的敏感性分析为 73.5% 对 43.2%（+30.3 个百分点，95% CI 13.4–49.6）（图 5）。病理层面，15 例 Ki-67 与单细胞周期比例相关（ρ = 0.68，P = 0.004），与 G2M（0.66）和复制应激（0.60）程序亦相关（图 6）。")
para("以 IDH 野生型 3 对 4 为主分析（7 例、高置信恶性细胞、以状态校正），差异表达（15,321 个基因）获得 1,616 个 FDR < 0.05 的基因，其中 1,448 个 |log2FC| > 1（图 7）；p53 靶基因 13/14 下调（平均 log2FC −0.79），包括 ZMAT3（−1.76，FDR 0.011）与 PHLDA3（−1.99，0.068）。MGMT 升高（+3.84，FDR 0.0011），SLC7A11 降低（−2.46，FDR 0.0001）；RAD51（+1.25，FDR 0.073）、BRCA2（+0.91，0.256）、CDKN1A（−1.03，0.406）与 GPX4（−0.96，0.158）为趋势（图 8）。以全部 12 例、IDH 作协变量的敏感性分析获得 1,170 个 FDR < 0.05 基因、14/14 靶基因下调（平均 log2FC −0.93）、MGMT +2.94（FDR 0.013），方向一致。标签置换显示 DEG 数量未超出随机分布（P = 0.18），p53 靶基因方向为边缘（P = 0.069），故差异表达结果属假设生成；上述改变中仅 MGMT 与 SLC7A11 达 FDR < 0.05；提示修复与应激相关基因改变，但不足以推断 DNA 修复功能增强，也不能据此推断化疗敏感性。由于患者样本无法进行依赖性筛选，下一步在细胞系中检验这些代偿通路。")
para("3.3 基于 DepMap 的合成致死候选筛选。以胶质瘤细胞系为主分析（70 株，TP53 突变 47、野生 23），对 17,931 个基因拟合“基因效应 ~ TP53 + 核糖体增殖签名”，BH 校正后 4 个基因 FDR < 0.05、16 个 FDR < 0.1（图 9）。MDM2 为最强正向信号（+0.506，FDR 0.0002），方向与“p53 野生型更依赖 MDM2”一致，作为正向对照；TP53 基因本身呈强负向（−0.66，FDR 0.0002），与“已失活基因不应再被依赖”的预期相反，未纳入候选，其成因未明。ATM 为边缘（−0.17，FDR 0.052）；PLK1（−0.12，FDR 0.88）、WEE1（−0.01，FDR 1.0）、CHEK1（−0.08，FDR 0.91）与 PKMYT1（−0.17，FDR 0.87）均未达显著。全中枢神经系统 88 株的校正模型结果相近（ATM −0.14，FDR 0.096；PLK1 −0.20，FDR 0.57）；未校正 Welch 结果见补充表。")
para("FDR < 0.1 的其余基因中，USP28（−0.24，FDR 0.052）、CHD8（−0.21，FDR 0.069）与 LEPROTL1（−0.09，FDR 0.052）方向为突变型更依赖；DDX39B（−0.33，FDR 0.15）、U2AF1（−0.24，FDR 0.31）、MLST8（−0.24，FDR 0.30）、TP53BP1（−0.17，FDR 0.22）与 DNAH14（−0.08，FDR 0.36）未达 0.1。上述候选均为边缘信号，无独立数据验证，仅作假设生成。")
para("3.4 候选的药理检验：与遗传依赖的分离。需要先说明，药物抑制不等同于基因失活——CHK1 抑制剂的效果不能作为 CHK1 合成致死的证据，因此本节是对候选的独立检验，而不是对 3.3 的验证。泛癌层面，CRISPR 中 CHEK1、WEE1、PKMYT1 与 ATR 无基因型选择性，但 CHK1（β = −0.318）、WEE1（−0.238）、PLK1（−0.203）与 ATM（−0.224）抑制剂均偏向 TP53 突变型；MDM2 在两层均为正向，彼此一致（图 10）。37 株同时具备两类数据的细胞系中，MDM2 的依赖性与药敏高度一致（ρ = 0.60），CHK1（0.22）、WEE1（0.18）与 PLK1（0.19）不显著（图 11）。")
para("限定于具备 PRISM 数据的 42 株中枢神经系统细胞系（25 株突变型 vs 17 株野生型），CHK1 抑制剂的差异最大（−0.905，95% CI −1.30 至 −0.51，P < 10⁻⁴），WEE1（−0.385，−0.91 至 0.14）与 PLK1（−0.296，−0.66 至 0.07）方向一致但未达显著，ATM 未检测到差异（−0.143，−0.78 至 0.49）；MDM2 仍为对照（+0.665，0.31 至 1.03）（图 12）。对 9 个药物类别做 BH 校正后，CHK1 q = 0.0004、WEE1 q = 0.0018、PLK1 q = 0.0018、ATM q = 0.02，ATR q = 0.34、AURKA q = 0.69、CDK1 q = 0.74、USP1 q = 0.083。在 GDSC2 独立数据中（968 株、TP53 突变 516），MDM2 抑制剂 Nutlin-3a 在突变型更耐药（ΔLN_IC50 +1.49，P < 10⁻⁴），WEE1 抑制剂 MK-1775 呈边缘（−0.18，P = 0.054），PLK1 抑制剂 BI-2536（−0.26，P = 0.11）与 CHK1 抑制剂 AZD7762（−0.13，P = 0.20）未重复出显著选择性；因此 CHK1 的 PRISM 信号未获独立验证。该层为单浓度初筛，差异可能混有增殖速度与谱系构成的影响，不能直接读作选择性杀伤。由此得到三类结果：两层均达显著且同向的只有 MDM2（野生型更依赖、更敏感，属对照）；依赖层未达显著而 CNS 药物层显著的是 CHK1；依赖层未达显著且 CNS 药物层未检测到差异的是 ATM、PLK1 与 WEE1，但这两者在泛癌药物层均有信号。")

h("第四章 讨论")
para("本文以合成致死为主线，将患者层面的状态表型、细胞系层面的依赖性筛选与药理层面的一致性检验整合为一条证据链。第一，p53 异常在 IDH 野生型胶质瘤中伴随恶性细胞向周期状态偏移，并伴有 MGMT 等修复相关基因上调与 p53 靶基因下调；在所列修复/应激相关基因中，仅 MGMT 与 SLC7A11 达 FDR < 0.05（p53 靶基因 13/14 下调，其中 ZMAT3 达 FDR < 0.05），尚不足以推断修复功能增强。该偏移在 IDH 突变型中因仅 1 例 p53 野生型而无法检验，不能据此推断遗传背景的作用{venteicher2017,brat2015,korshunov2019}。")
para("第二，经典的 p53 合成致死候选在胶质瘤依赖性数据中未获支持。WEE1、CHEK1 与 PKMYT1 在突变型与野生型之间未检测到选择性（不能排除中等效应），USP1 甚至方向相反。更重要的是，这种“不成立”并不等于“无药可用”：在 CNS 细胞系中，CHK1 抑制剂的差异最大（−0.905，单浓度初筛）。同一位点上，遗传依赖未达显著而药物差异显著，二者显著性不一致（discordance；量纲不同，不做幅度比较）。CHK1 的依赖层为阴性、CNS 药物层为阳性，说明药物敏感性不能替代遗传依赖证据，也不能据此判定依赖数据为假阴性。")
para("第三，ATM 在 CNS 细胞系中的药物差异未检测到（−0.143，95% CI −0.78 至 0.49），其泛癌信号不能直接外推到单一瘤种；CHK1 抑制剂的差异最大（−0.905），但为单浓度初筛，需剂量反应确认。新候选（剪接体、蛋白稳态、mTOR）在依赖层面信号更强，但缺乏可用抑制剂，短期内只能作为后续方向。")
para("局限。p53 状态由免疫组化判定，无 TP53 测序；IDH 突变型仅 1 例 p53 野生型，无法检验组间差异；无生存数据，MGMT 启动子甲基化与蛋白未检测；未做环境 RNA 校正；患者层面每组 3–4 例，仅作描述性报告；依赖扫描以 FDR < 0.1 为探索性阈值，主分析仅 4 个基因 FDR < 0.05，且 TP53 基因本身出现方向反常的强信号，提示筛选可能存在位点水平伪影；CNS 药敏为单浓度初筛、42 株中 25 对 17，最小可检测效应约 0.5–0.9，故 WEE1 与 PLK1 的阴性结果不能排除中等效应，也无法排除增殖速度与谱系构成的混杂；88 株 CNS 细胞系含少量非胶质瘤系，未做胶质瘤限定分析；修复相关基因仅为转录组层面的观察。上述局限限制了结论的外推。")
para("后续工作。上述候选的生物学意义仍需功能实验验证，本文仅基于现有数据提出分层依据，不作疗效推断；若条件允许，补充 TP53 测序可把“p53-IHC 异常”升级为分子分型。")

h("图注")
for t in [
 "图 1 单细胞图谱。(A) 细胞类型 UMAP；(B) 各样本每细胞基因数；(C) 细胞类型组成；(D) 37 个簇的 marker 表达点图。n = 238,393 个细胞。",
 "图 2 恶性细胞判定。(A) 簇级染色体谱；(B) chr7 与 chr10 散点；(C) 恶性簇染色体谱。",
 "图 3 恶性细胞状态。(A) 按肿瘤着色；(B) 主导 Neftel 状态；(C) 状态组成；(D) 周期比例。",
 "图 4 程序评分热图。",
 "图 5 高置信恶性细胞的周期比例与 AC 程序。(A) 三组样本的周期细胞比例（IDH 野生型 p53-IHC 异常 n = 3、野生 n = 4；IDH 突变型 4 级 n = 5）；(B) AC 程序评分。点为单样本，横线为组均值。纳入 AC 样细胞的敏感性分析见正文（+30.3 个百分点）。",
 "图 6 病理验证。Ki-67 与单细胞增殖指标的相关。",
 "图 7 IDH 野生型胶质瘤中 p53-IHC 异常型与野生型的差异表达。主分析为 3 例异常型 vs 4 例野生型（7 例、高置信恶性细胞），limma-voom 模型设计 ~ p53 + state，以样本为区组（样本×状态伪纯化，15,321 个基因）。横轴为 log2 倍数变化（异常型/野生型），纵轴为 −log10(P)。红色：FDR < 0.05 且 |log2FC| > 1（n = 1,448）；橙色：FDR < 0.05 但 |log2FC| ≤ 1（n = 168；合计 1,616）；灰色：不显著。12 例、IDH 作协变量的敏感性分析见正文（1,170 个基因）。标注基因为 p53 靶基因（ZMAT3、CDKN1A、FAS、PHLDA3）以及治疗抵抗与增殖相关基因（MGMT、RAD51、BRCA2、RRM2、MKI67、PLK1）。FDR，错误发现率；FC，倍数变化。",
 "图 8 p53 通路、细胞周期与应激反应相关基因的表达。(A) 状态校正后 limma-voom 估计的 log2 倍数变化（p53-IHC 异常型 vs 野生型），颜色表示基因类别，* 表示 FDR < 0.05；(B) 逐样本表达（log2(CPM+1)），深红为 IDH 野生型 p53 异常，深蓝为 IDH 野生型 p53 野生，浅蓝为 IDH 突变型，横线为组均值。每组 3–5 例。",
 "图 9 胶质瘤细胞系的 p53 选择性依赖再分析（70 株，17,931 个基因，校正核糖体增殖签名）。横轴为校正后的基因效应差（突变型−野生型；负值表示突变型更依赖），纵轴为 −log10(P)，颜色表示 FDR。标注 MDM2（正向对照）、TP53（方向反常，未纳入候选）、ATM（边缘）以及 PLK1、USP28、CHD8 与 DDX39B。",
 "图 10 泛癌层面的依赖性与药理敏感性。(A) 逐谱系 CRISPR 基因效应差（突变型−野生型）；(B) 逐谱系 PRISM 药物敏感性 z 分数差；(C) CRISPR 层面的逆方差荟萃（k = 19 个谱系）；(D) PRISM 层面的荟萃（k = 14 个谱系）。点与横线为合并效应及 95% CI，红点为正向、蓝点为负向。",
 "图 11 中枢神经系统细胞系桥接（37 株同时具备两类数据）。(A) CRISPR 基因效应与药物类别得分的散点，按 TP53 状态着色；(B) 五类药物的类别得分按 TP53 状态分组（箱线）。MDM2 为阳性对照（ρ = 0.60，P = 0.0001）。",
 "图 12 中枢神经系统细胞系中的药物类别选择性（25 株 TP53 突变型 vs 17 株野生型）。点为突变型与野生型的类别得分差（z 分数），横线为 95% CI；红色为 P < 0.05，灰色为不显著。MDM2 为阳性对照。"]:
    para(t, 9.5)

h("表格")
_t1 = pd.read_csv(R + r"\A+p53-IHC异常型胶质瘤单细胞图谱\01_投稿材料\表格\Table1_clinical.csv")
_t2 = pd.read_csv(R + r"\A+p53-IHC异常型胶质瘤单细胞图谱\01_投稿材料\表格\Table2_sequencing.csv")
def add_table(df, caption, headers):
    para(caption, 9)
    tb = doc.add_table(rows=1, cols=len(df.columns)); tb.style = "Table Grid"
    for j, hh in enumerate(headers):
        c = tb.rows[0].cells[j]; c.text = ""
        rr = c.paragraphs[0].add_run(hh); rr.bold = True; rr.font.size = Pt(7.5); rf(rr, "黑体")
    for _, row in df.iterrows():
        cells = tb.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = ""
            rr = cells[j].paragraphs[0].add_run(str(v)); rr.font.size = Pt(7.5); rf(rr)
    doc.add_paragraph()
add_table(_t1,
          "表 1 15 例测序肿瘤的临床与分子特征（p53 状态依据免疫组化模式判定，非 TP53 测序结果）。",
          ["样本", "年龄（岁）", "性别", "诊断（WHO 2021）", "级别", "IDH", "p53 IHC", "Ki-67（%）", "分组"])
add_table(_t2,
          "表 2 各样本测序、质控与恶性细胞产量（仅列 15 例肿瘤；3 例瘤旁样本未列入，其细胞计入正文总数）。双细胞率由模拟双细胞估计。",
          ["样本", "质控后细胞数", "中位 UMI", "中位基因数", "双细胞率（%）", "恶性细胞数", "恶性比例（%）", "周期细胞比例（%）"])

h("声明")
for t in ["数据可用性。单细胞数据将在接收后存入 Gene Expression Omnibus（accession [GSEXXXXXX]）；公共数据分析基于 DepMap 24Q2 与 PRISM 24Q2。",
          "伦理批准。本研究经机构伦理委员会批准（EC-026-208）。",
          "基金资助：无。",
          "代码可用性。分析脚本与关键中间结果可向通讯作者索取；主要步骤与参数见方法部分。",
 "利益冲突。作者声明无利益冲突。"]:
    para(t, 9.5)

h("参考文献")
for i, k in enumerate(B.order, start=1):
    r = refs.loc[k]
    def clean(x):
        if pd.isna(x): return ""
        s = str(x); return s[:-2] if s.endswith(".0") else s
    vol, iss, pg = clean(r.volume), clean(r.issue), clean(r.pages)
    txt = f"{i}. {r.authors} {r.title}. {r.journal}. {r.year};{vol}" + (f"({iss})" if iss else "") + (f":{pg}" if pg else "") + f". doi:{r.doi}"
    para(txt, 9)

doc.save(R + r"\D+p53异常型胶质瘤的合成致死候选筛选\03_论文\p53异常型胶质瘤的合成致死候选筛选.docx")
print("saved D v2.0; refs:", len(B.order))
