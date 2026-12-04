
import json, os as _os, pandas as pd
R = r"I:\Deepseek\生信纯AI分析"
RES = R + r"\_内部过程\02_图表与结果"
facts = {}

# ---------- 细胞计数 ----------
qc = pd.read_csv(RES + r"\01_数据核对\sample_qc_raw.csv")
dbl = pd.read_csv(RES + r"\01_数据核对\doublet\doublet_summary.csv")
ms = pd.read_csv(RES + r"\02_图谱构建\M2_merge_stats.csv")
facts["cells_raw"] = int(qc.n_cells.sum())
facts["cells_final"] = int(ms.after_doublet.sum())
facts["doublets"] = int(dbl.n_doublet.sum())
facts["qc_fail"] = facts["cells_raw"] - facts["cells_final"] - facts["doublets"]
facts["n_clusters"] = 37
facts["malignant_high_cells"] = 71080
facts["aclike_lowconf_cells"] = 47770
facts["malignant_tumour_cells"] = 103841
facts["pt_cells_in_malignant"] = 15009

# ---------- 差异表达：主分析（IDH 野生型 7 例、高置信恶性细胞） ----------
de_p = pd.read_csv(RES + r"\02_图谱构建\M7d_IDHwt_DE_highconf.csv")
facts["genes_tested"] = int(len(de_p))
facts["de_fdr05"] = int((de_p["adj.P.Val"] < 0.05).sum())
facts["de_fdr05_lfc1"] = int(((de_p["adj.P.Val"] < 0.05) & (de_p.logFC.abs() > 1)).sum())
TARGETS = ["CDKN1A","MDM2","BBC3","ZMAT3","BAX","GADD45A","TP53I3","FAS","DDB2",
           "RRM2B","SESN1","BTG2","PHLDA3","TNFRSF10B"]
tp = de_p[de_p.gene.isin(TARGETS)]
facts["p53_targets_down"] = int((tp.logFC < 0).sum())
facts["p53_targets_total"] = int(len(tp))
facts["p53_targets_meanfc"] = round(float(tp.logFC.mean()), 2)
for g in ["MGMT","SLC7A11","RAD51","BRCA2","CDKN1A","GPX4","ZMAT3","PHLDA3","FAS","RRM2B"]:
    r = de_p[de_p.gene == g]
    if len(r):
        facts[f"de_{g}_fc"] = round(float(r.iloc[0].logFC), 2)
        facts[f"de_{g}_fdr"] = round(float(r.iloc[0]["adj.P.Val"]), 4)

# ---------- 差异表达：敏感性分析（12 例、IDH 作协变量） ----------
de_s = pd.read_csv(RES + r"\02_图谱构建\M7_DE_state_adjusted.csv")
facts["genes_tested_sens"] = int(len(de_s))
facts["de_fdr05_sens"] = int((de_s["adj.P.Val"] < 0.05).sum())
t = pd.read_csv(RES + r"\02_图谱构建\M7b_p53target_sensitivity.csv")
for _, r in t.iterrows():
    key = "all" if "all" in r["set"] else "idhwt"
    facts[f"p53_targets_down_{key}"] = int(r.targets_down)
    facts[f"p53_targets_total_{key}"] = int(r.n_targets)
    facts[f"p53_targets_meanfc_{key}"] = round(float(r.mean_fc), 2)

# ---------- 依赖扫描 ----------
scan = pd.read_csv(R + r"\C+p53状态与G2M检查点依赖的整合研究\01_数据\C_glioma_p53_dependency_scan.csv")
facts["scan_genes"] = int(len(scan))
facts["scan_fdr01"] = int((scan.fdr < 0.1).sum())
for g in ["MDM2","TP53","ATM","PLK1","WEE1","CHEK1","PKMYT1","USP1","LONP1",
          "U2AF1","USP28","DDX39B","MLST8","TP53BP1","DNAH14"]:
    r = scan[scan.gene == g]
    if len(r):
        facts[f"scan_{g}_delta"] = round(float(r.iloc[0].delta), 3)
        facts[f"scan_{g}_fdr"] = round(float(r.iloc[0].fdr), 4)

# ---------- 周期比例：高置信口径为主，含 AC 样为敏感性 ----------
md = pd.read_csv(RES + r"\02_图谱构建\M5_malignant_metadata.csv.gz",
                 usecols=["cell","sample","phase"])
cc = pd.read_csv(RES + r"\02_图谱构建\M4c_cell_malignancy.csv.gz",
                 usecols=["cell","final_call","is_PT"])
md = md.merge(cc, on="cell", how="left")
md["cycling"] = md.phase.isin(["S","G2M"])
AB = ["PGT_01","PGT_02","PGT_03"]
WT = ["GT_01","GT_04","GT_05","GT_06"]
MUT4 = ["PGT_04","PGT_05","PGT_06","PGT_07","GT_03"]

def _per(sub):
    return sub.groupby("sample").cycling.mean().mul(100)

per_hc = _per(md[(md.final_call == "malignant_high") & (~md.is_PT.fillna(False))])
per_all = _per(md[~md.is_PT.fillna(False)])

_ab, _wt = float(per_hc[AB].mean()), float(per_hc[WT].mean())
_ab2, _wt2 = float(per_all[AB].mean()), float(per_all[WT].mean())
facts["cyc_ab"] = round(_ab, 2)
facts["cyc_wt"] = round(_wt, 2)
facts["cyc_diff"] = round(_ab - _wt, 2)
facts["cyc_ab_incAC"] = round(_ab2, 2)
facts["cyc_wt_incAC"] = round(_wt2, 2)
facts["cyc_diff_incAC"] = round(_ab2 - _wt2, 2)
facts["idhmut4_mean"] = round(float(per_hc[MUT4].mean()), 2)
facts["idhmut4_mean_incAC"] = round(float(per_all[MUT4].mean()), 2)

# CNS-only PRISM drug selectivity
_cns = R + r"\C+p53状态与G2M检查点依赖的整合研究\01_数据\D_prism_cns_only.csv"
if _os.path.exists(_cns):
    _d = pd.read_csv(_cns)
    for _, _r in _d.iterrows():
        facts[f"cns_{_r.drug_class}_delta"] = round(float(_r.delta), 3)
        facts[f"cns_{_r.drug_class}_p"] = round(float(_r.p), 4)
    facts["cns_n_mut"] = int(_d.n_mut.max()); facts["cns_n_wt"] = int(_d.n_wt.max())

json.dump(facts, open(R + r"\00_共用材料\03_作者与声明\facts.json", "w"), ensure_ascii=False, indent=1)
for k, v in facts.items(): print(f"{k:26s} {v}")
