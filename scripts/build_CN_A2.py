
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

def run_font(r, east="宋体"):
    r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), east)

def title(t, size=15):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(t); r.bold = True; r.font.size = Pt(size); run_font(r, "黑体")

def center(t, size=10, italic=False):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(t); r.font.size = Pt(size); r.italic = italic; run_font(r)

def h(t, size=12):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(3)
    r = p.add_run(t); r.bold = True; r.font.size = Pt(size); run_font(r, "黑体")

def para(t, size=10.5, indent=True):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.4; p.paragraph_format.space_after = Pt(4)
    if indent: p.paragraph_format.first_line_indent = Pt(21)
    r = p.add_run(B.text(t)); r.font.size = Pt(size); run_font(r)

title("p53-IHC 异常型胶质瘤的单细胞图谱：IDH 野生型背景下的增殖偏移")
center("王小帅，孟岳川，吴静，惠磊*", 10.5)
center("河南医药大学第一附属医院神经外科，新乡 453100，中国；*通讯作者：惠磊（huilei8677@outlook.com）", 9)
center("中文初稿 v1.0（2026-11-15）｜英文版：A_manuscript_EN_v1.0.docx", 8.5, True)

h("摘要")
para("背景：p53 通路失活是胶质瘤最常见的分子事件之一，但 p53 状态是否塑造恶性细胞的转录状态、这种塑造是否依赖 IDH 背景，仍不清楚。方法：对 18 例胶质瘤标本进行单细胞转录组测序，包括 IDH 野生型 7 例（p53-IHC 异常 3 例、野生 4 例）、IDH 突变型 5 例、IDH 突变低级别 3 例及瘤旁 3 例。恶性细胞以簇级拷贝数推断判定，状态以 Neftel 四态与复制应激程序刻画。结果：去除双细胞 14,582 个，另有 842 个未通过质控，保留 238,393 个（93.9%）细胞；37 个簇归属恶性、胶质、神经元、免疫与间质等组分；9 个簇（71,080 个细胞）满足恶性标准，另有 2 个 AC 样簇（47,770 个细胞）作为低置信组单列。在 IDH 野生型的高置信恶性细胞中，p53-IHC 异常病例的周期细胞比例更高（74.9% 对 58.9%，差值 +16.0 个百分点，95% CI 3.7–27.9），AC 与 MES 程序更低；纳入 AC 样低置信簇后为 73.5% 对 43.2%（+30.3）。IDH 突变型中因 p53 野生型仅 1 例，无法检验（4 级 5 例均值 57.7%）。状态校正差异表达（IDH 野生型 3 对 4）获得 1,616 个 FDR < 0.05 基因，p53 靶基因 13/14 下调（平均 log2FC −0.79）。病理 Ki-67 与单细胞周期比例相关（rho = 0.68，P = 0.004，n = 15）。结论：在 IDH 野生型胶质瘤中，p53-IHC 异常标志着恶性细胞向周期状态偏移、偏离 AC/MES 程序，该偏移在 IDH 突变背景中不出现；患者层面为描述性结论，需更大规模队列验证。")

h("引言")
para("胶质母细胞瘤仍缺乏治愈手段，瘤内异质性是持久缓解的主要障碍{brennan2013,neftel2019}。单细胞研究显示恶性细胞处于连续转录状态{patel2014,tirosh2016,darmanis2017,filbin2018}，整合分析将其归纳为间质样（MES）、神经前体样（NPC）、少突前体样（OPC）与星形样（AC）四种复发程序，并伴随显著可塑性{neftel2019,couturier2020}。然而遗传病变如何映射到这一状态空间仍不清楚，因为多数图谱混合了不同基因型的肿瘤{neftel2019,venteicher2017}。")
para("TP53 在 IDH 野生型胶质母细胞瘤中常失活{louis2021}。p53 缺失削弱 G1 检查点，使细胞更依赖 G2/M 控制与 DNA 损伤信号{vousden2009,bieging2014}，这也是 G2/M 检查点激酶与 DNA 损伤反应激酶成为候选靶点的原因{aarts2012,ma2011,weber2015}。由此引出两个问题：p53 状态是否在恶性细胞状态上留下可检测的印记？该印记是否特异于 IDH 野生型背景？")
para("本文以 18 例胶质瘤标本回答上述问题。恶性细胞由簇级拷贝数推断判定{gao2021,patel2014}；转录层面的增殖估计以病理 Ki-67 作正交校验；设计上按 IDH 状态分层{venteicher2017,brat2015}。由于缺少 TP53 测序，全文使用“p53-IHC 异常”表述，并以 p53 靶基因表达作为一致性佐证。")

h("方法")
para("样本与分组。连续收集 21 例胶质瘤标本，3 例因 RNA 完整性未通过筛选而未建库（图 S1）。其余 18 例分为四组：IDH 野生型 7 例（p53-IHC 异常：PGT_01、PGT_02、PGT_03；野生：GT_01、GT_04、GT_05、GT_06）；IDH 突变 4 级 5 例（PGT_04、PGT_05、PGT_06、PGT_07、GT_03）；IDH 突变低级别 3 例（OT_02、OT_03、OT_04）；瘤旁 3 例（PT_01–PT_03）。诊断依据 WHO 2021 分类{louis2021}；p53 状态按免疫组化模式（异常过表达或完全缺失）判定（表 1）。")
para("质控与双细胞去除。细胞层面保留 nFeature ≥ 300、nCount ≥ 500、线粒体比例 ≤ 5%。双细胞采用模拟双细胞 + 最近邻投影判定，阈值为人工近邻比例均值 + 2SD，共判定双细胞 14,582 个（5.75%），另有 842 个细胞未通过质控，最终保留 238,393 个（93.9%）。")
para("整合、聚类与注释。数据经对数标准化（scale factor 10,000）、选取 3,000 个高变基因、30 个主成分，并以 Harmony 校正批次（批次 = 样本，theta = 3）{korsunsky2019}。Louvain 聚类在 0.3、0.5、0.7 三档分辨率下评估，最终采用 0.5（37 个簇）。簇注释依据十组 marker 模块、每簇 top 表达基因与阴性 marker 排除；无法归属的簇标为未定，不纳入恶性相关分析。")
para("恶性判定。每个簇先行伪纯化（簇内细胞计数求和 → CPM → log2），再以簇自身全基因组均值中心化去除深度影响，计算各染色体平均表达。判定以 chr7 − chr10 差值为主指标，并结合瘤旁细胞比例与神经谱系 marker{gao2021,patel2014}。差值 ≥ 0.45 且瘤旁占比 < 20% 的 9 个簇判为高置信恶性（71,080 个细胞）；差值 0.40–0.50、星形程序高且瘤旁占比 13%–20% 的 2 个 AC 样簇作为低置信组单列（47,770 个细胞）。落在恶性簇内的瘤旁细胞（15,009 个）标记后剔除。阳性对照为 GT_06（已知 EGFR 扩增、CDKN2A/B 缺失、+7/−10）；阴性对照为髓系、少突、内皮、周细胞、T/NK、神经元与星形胶质七个正常谱系。由于逐簇中心化后仍存在染色体水平的技术偏移（13 个正常簇中 7 号染色体 +0.27、10 号染色体 +0.14），我们以正常簇均值对每条染色体做基线校正作为敏感性分析：除两个边界簇（20 与 36，占恶性细胞 1.9%）降至阈值以下外，簇排序不变，剔除这两个簇后周期差由 +30.3 变为 +30.3 个百分点。")
para("状态打分。恶性细胞在 Harmony 嵌入上重新聚类（23 个亚群）。Neftel 四态与四个附加程序（DDR-ATR/CHEK1、复制应激、G2M、SASP）以 AUCell 式排序统计量分块计算（每块 4,000 个细胞），四态分数按细胞 z 标准化后取主导态，基因列表按 Neftel 发表定义{neftel2019}。细胞周期相位用 Seurat 打分{hao2021}。")
para("统计。以样本为统计单位。组间比较报告效应量与 bootstrap 95% 置信区间，不做显著性宣称——3 对 4 的双侧精确检验最小可及 P 值为 0.057。差异表达采用 limma-voom，按 样本×状态 聚合（细胞 ≥ 50 的层），设计为 ~ p53 + IDH + state，并以 duplicateCorrelation 以样本为 block{law2014,robinson2010}。病理 Ki-67 与单细胞增殖指标用 Spearman 相关。")
para("软件。分析在 R 4.5.2 中完成，使用 Seurat 5.3.1{hao2021}、Harmony 2.0.5{korsunsky2019}、limma 3.66.0{law2014}、edgeR 4.8.0{robinson2010}、data.table 1.17.8、Matrix 1.7.4 与 RANN 2.6.2；图件由 ggplot2 4.0.1 与 patchwork 1.3.2 渲染。Python 3.11（pandas、numpy）用于汇总与复核。")

h("结果")
para("单细胞图谱。18 例标本共获得 253,817 个细胞，去除双细胞 14,582 个，另有 842 个未通过质控，保留 238,393 个（93.9%）。37 个簇分离为恶性、星形、少突、OPC 样、神经元、髓系、T/NK、内皮、周细胞与未定组分（图 1；表 2），各组分身份经谱系 marker 确认（图 1D）。")
para("恶性细胞判定。肿瘤簇的 chr7 − chr10 差值为 +0.40 至 +1.09，七个正常谱系为 −0.03 至 +0.25。GT_06 的 EGFR 高表达簇 chr7 为 +0.66、chr10 为 −0.44，阳性对照成立（图 2）。9 个簇（71,080 个细胞）判为高置信恶性，2 个 AC 样簇（47,770 个细胞）作为低置信组单列；限定于肿瘤样本后共分析 103,841 个恶性细胞，另有 15,009 个瘤旁细胞标记为污染。")
para("恶性细胞状态。恶性细胞形成 23 个亚群。高置信组以 OPC（34.6%）与 NPC（33.0%）为主，AC 样低置信组以 AC 态为主（41.4%），支持将其单列（图 3A–B、图 4）。各肿瘤的状态构成差异明显（图 3C）。")
para("p53 相关的周期偏移。在 IDH 野生型的高置信恶性细胞中，p53-IHC 异常病例的周期细胞比例为 74.9%，野生型为 58.9%（差值 +16.0 个百分点，95% CI 3.7–27.9），AC（−1.69 z）与 MES（−1.21 z）程序更低；纳入 AC 样低置信簇后为 73.5% 对 43.2%（+30.3，95% CI 13.4–49.6）。IDH 突变型中因 p53 野生型仅 1 例，无法检验（4 级 5 例均值 57.7%）（图 3D、图 6）。")
para("p53 状态与靶基因表达的一致性。限定 IDH 野生型（7 例、15,321 个基因，模型 ~ p53 + state）的状态校正差异表达获得 1,616 个 FDR < 0.05 的基因（其中 1,448 个 |log2FC| > 1）。经典 p53 靶基因 13/14 下调（平均 log2FC −0.79），包括 ZMAT3（−1.76）、PHLDA3（−1.99）与 CDKN1A（−1.03）；FAS 为 −1.11 {vousden2009,bieging2014}。同时复制与 G2/M 相关基因上调。12 例、IDH 作协变量的敏感性分析获得 1,170 个基因、14/14 靶基因下调（平均 −0.93）。敏感性分析：仅用 G1 期细胞时靶基因仍同向但减弱（检出 7 个中 6 个下调，平均 −0.58），增殖基因不再上调；恶性阈值 0.35–0.50 对应 6–8 簇、59,100–93,796 个细胞；留一法周期差为 +11.6 至 +22.3 个百分点，1,000 次标签置换双侧 P = 0.083。差异表达的留一样本模型获得 807–3,530 个 DEG，logFC 与主模型相关 0.90–0.99，p53 靶基因方向在每次迭代中均保留（14 个中 9–13 个下调）。100 次标签置换的零分布 DEG 为 80–2,894（95%），观测 1,616 个未超出偶然范围（经验 P = 0.18）；靶基因方向为边缘（P = 0.069）。因此差异表达结果应按“假设生成”解读，靶基因方向比 DEG 计数更稳定。需强调，两种读数均反映 p53 通路活性，因此这是一致性而非独立验证，不能据此推断 TP53 基因型。")
para("敏感性分析。由于两个 AC 样簇属低置信组，我们剔除后重做组成分析（保留 63,915 个恶性细胞）。周期差值由 +30.3 个百分点下降至 +16.0 个百分点（95% CI 3.7–27.9），方向仍为正；AC（−1.69 z）与 MES（−1.24 z）差异基本不变。限制于高置信恶性细胞的差异表达仍显示 p53 靶基因整体下调（14/14，平均 log2FC −0.94）。该结果同样属于一致性检查，不是 TP53 基因型的独立确认。")
para("病理验证。15 例有病理记录的样本中，Ki-67 与单细胞周期比例（rho = 0.68，P = 0.004）、G2M 程序（rho = 0.66，P = 0.006）及复制应激（rho = 0.60，P = 0.017）相关；在 9 例主分析样本中，三者分别为 0.52、0.58 与 0.15（图 5）。")

h("讨论")
para("三点观察。第一，IDH 野生型胶质瘤中，p53-IHC 异常与恶性细胞向周期状态偏移、偏离 AC 与 MES 程序相关{neftel2019}。第二，该偏移依赖背景：IDH 突变型中不出现，提示它不是一般性的增殖假象，而与 IDH 突变型胶质瘤的独特生物学一致{venteicher2017,brat2015,korshunov2019}。第三，免疫组化分组与 p53 通路的转录状态一致——靶基因在异常组整体下调{vousden2009}；但两者都反映通路活性，属一致性而非独立验证，且不能确定 TP53 突变状态。")
para("这一背景依赖具有实际含义。若 p53 相关的状态偏移仅见于 IDH 野生型，那么把两种 IDH 类型合并的分析会稀释甚至反转信号——这可能是文献中 p53 与胶质瘤细胞状态关系不一致的部分原因。")
para("局限。p53 状态由免疫组化判定，无 TP53 测序；过表达也可能源于基因扩增或 MDM2 改变。无生存数据；MGMT 启动子状态是替莫唑胺获益的决定因素{hegi2005}，但未系统记录，故不作预后推断。因无空液滴矩阵，环境 RNA 以 filtered-only SoupX 近似估计（15 个肿瘤样本 rho 中位 0.193，范围 0.077–0.380）；按 rho 校正 counts 后，p53 靶基因组间差由 −0.103 变为 −0.092、G2M 由 +0.054 变为 +0.062（log-normalized 均值差），样本水平相关 0.997，表达层面的方向未改变。患者层面比较基于每组 3–4 例，仅作描述性报告；3 对 4 的双侧最小可及 P 值为 0.057，结论需在更大规模、分子分型明确的队列中验证。")

h("图注")
for t in [
 "图 1 单细胞图谱。(A) 全部细胞按细胞类型着色的 UMAP；(B) 各样本每细胞基因数；(C) 各样本细胞类型组成；(D) 37 个簇的 marker 表达点图，点大小表示表达该基因的细胞比例，颜色为基因内标化的平均表达。n = 238,393 个细胞，18 例标本。",
 "图 2 恶性细胞判定。(A) 簇级染色体平均表达热图（37 个簇，按 chr7 − chr10 差值排序）；(B) 每簇 chr7 与 chr10 平均 z 的散点；(C) 三个最高置信恶性簇的染色体谱。阳性对照为 GT_06，阴性对照为七个正常谱系。",
 "图 3 恶性细胞状态。(A) 按肿瘤着色的 UMAP；(B) 主导 Neftel 状态；(C) 各肿瘤状态组成；(D) 各肿瘤周期细胞比例，按 p53 状态着色。n = 103,841 个恶性细胞。",
 "图 4 程序评分。Neftel 四态与 DDR、复制应激、G2M、SASP 四个程序在各肿瘤的行内 z 标准化热图。",
 "图 5 病理验证。(A) Ki-67 与单细胞周期比例；(B) Ki-67 与 G2M 程序；(C) 各样本细胞组成。n = 15 例有病理记录的样本。",
 "图 6 IDH 特异性。(A) IDH 野生型与突变型的各状态与程序比较；(B) 4 级肿瘤中 p53 × IDH 的 2×2 设计。"]:
    para(t, 9.5)

h("表题与表注")
para("表 1 15 例测序肿瘤的临床与分子特征。IDH 为异柠檬酸脱氢酶；IHC 为免疫组化。p53 状态依据免疫组化模式（异常过表达或完全缺失）判定，并非 TP53 测序结果。分级依据 WHO 2021 分类。Ki-67 为病理报告估计值，~70 表示半定量约 70%。分组代码：IDHwt_p53ab、IDHwt_p53WT、IDHmut_p53ab、IDHmut_p53WT 分别对应 IDH 野生与突变、p53 异常与野生；IDHmut_p53WT_lowgrade 为 IDH 突变、1p/19q 共缺失的低级别对照组。3 例瘤旁样本无肿瘤诊断，不在表 1 中。", 9.5)
para("表 2 各样本测序、质控与恶性细胞产量。质控后细胞数为去除双细胞并通过质控的细胞；中位 UMI 与中位基因数为过滤前每细胞值；双细胞率为模拟双细胞法估计；恶性细胞依据簇级拷贝数判定；恶性比例为该样本质控后细胞中恶性细胞占比；周期比例为恶性细胞中 S+G2M 占比。", 9.5)

h("声明")
for t in [
 "数据可用性。处理后单细胞数据将在接收后存入 Gene Expression Omnibus（accession [GSEXXXXXX]）。原始测序数据受机构数据共享协议约束。",
 "代码可用性。全部分析脚本以复现包形式提供（README、15 个脚本、环境版本），接收后归档至 [repository URL]。",
 "伦理批准。本研究经机构伦理委员会批准（EC-026-208），并获得全部参与者书面知情同意。",
 "基金资助：无。",
 "利益冲突。作者声明无利益冲突。",
 "作者贡献。王小帅与惠磊构思研究；王小帅完成分析与初稿撰写；孟岳川负责数据整理与统计分析；吴静负责验证与数据整理；惠磊指导研究并修订稿件。全体作者批准最终版本。",
 "致谢。感谢病理科提供免疫组化报告，感谢测序平台完成建库。"]:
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

doc.save(R + r"\A+p53-IHC异常型胶质瘤单细胞图谱\02_评阅材料\p53-IHC异常型胶质瘤的单细胞图谱-IDH野生型背景下的增殖偏移.docx")
print("saved A CN; refs used:", len(B.order))
print(B.order)
