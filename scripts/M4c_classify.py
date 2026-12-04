
import pandas as pd, numpy as np
root = r"I:\Deepseek\生信纯AI分析\_内部过程/02_图表与结果\02_图谱构建"
m = pd.read_csv(root + r"\M4c_cluster_profile.csv")
m["cluster"] = m["cluster"].astype(str)
top = pd.read_csv(root + r"\M3b_cluster_top_genes.csv")
tg = top.groupby("cluster")["gene"].apply(lambda s: ",".join(s[:5])).to_dict()

def lineage(r):
    if r.sc_TNK1 > 0.5: return "T/NK"
    if r.sc_Myeloid1 > 0.5: return "Myeloid"
    if r.sc_Endothelial1 > 0.5: return "Endothelial"
    if r.sc_Oligodendrocyte1 > 0.8: return "Oligodendrocyte"
    if r.sc_Astrocyte1 > 0.8: return "Astrocyte"
    if r.sc_OPC1 > 0.5: return "OPC-like"
    if r.sc_Proliferating1 > 0.7: return "Cycling"
    if r.sc_Malignant1 > 0.15: return "Tumor-like"
    return "Unassigned"

def call(r):
    cnv, pt = r.chr7_minus_chr10, r.pt_frac
    if cnv >= 0.45 and pt < 0.20: return "malignant"
    if cnv >= 0.35 and pt < 0.15: return "malignant_lowconf"
    if r.sc_TNK1 > 0.5 or r.sc_Myeloid1 > 0.5 or r.sc_Endothelial1 > 0.5 or r.sc_Oligodendrocyte1 > 0.8 or r.sc_Astrocyte1 > 1.0:
        return "normal"
    if cnv < 0.30: return "normal_or_unassigned"
    return "ambiguous"

m["lineage"] = m.apply(lineage, axis=1)
m["malignant_call"] = m.apply(call, axis=1)
m["top_genes"] = m["cluster"].map(tg).fillna("")
def reason(r):
    return f"CNV {r.chr7_minus_chr10:+.2f}; PT {r.pt_frac:.0%}; {r.lineage}; top: {r.top_genes[:40]}"
m["rationale"] = m.apply(reason, axis=1)
out = m[["cluster","n","chr7","chr10","chr7_minus_chr10","pt_frac","top_sample","top_frac",
         "sc_Malignant1","sc_Astrocyte1","sc_Oligodendrocyte1","sc_OPC1","sc_TNK1","sc_Myeloid1",
         "sc_Endothelial1","sc_Proliferating1","lineage","malignant_call","top_genes","rationale"]]
out = out.sort_values("chr7_minus_chr10", ascending=False)
out.to_csv(root + r"\M4c_cluster_malignancy.csv", index=False)
print(out[["cluster","n","chr7_minus_chr10","pt_frac","lineage","malignant_call"]].to_string(index=False))
print("\nmalignant cells (malignant + lowconf):",
      int(out[out.malignant_call.str.startswith("malignant")]["n"].sum()), "of", int(out["n"].sum()))
print(out[out.malignant_call.str.startswith("malignant")][["cluster","n","malignant_call"]].to_string(index=False))
