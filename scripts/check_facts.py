
import json, sys
from docx import Document
R = r"I:\Deepseek\生信纯AI分析"
docs = {
 "A_CN": (R + r"\A+p53-IHC异常型胶质瘤单细胞图谱\02_评阅材料\p53-IHC异常型胶质瘤的单细胞图谱-IDH野生型背景下的增殖偏移.docx",
          ["73.5", "43.2", "30.3", "74.9", "58.9", "16.0", "1,616", "13/14"],
          ["45.4", "78.3", "50.6", "21/26"]),
 "A_EN": (R + r"\A+p53-IHC异常型胶质瘤单细胞图谱\01_投稿材料\Single-cell landscape of p53-IHC aberrant gliomas reveals a proliferation shift observed in the IDH-wild-type context.docx",
           ["73.5", "43.2", "30.3", "74.9", "58.9", "16.0", "1,616", "13 of 14"],
          ["45.4", "78.3", "50.6", "21 of 26"]),
 "C_CN": (R + r"\C+p53状态与G2M检查点依赖的整合研究\03_论文\胶质瘤p53状态与G2M检查点依赖的整合研究-从单细胞状态到靶点选择.docx",
           ["73.5", "43.2", "30.3", "238,393", "71,080", "14"],
          ["45.4", "78.3", "50.6", "21/26"]),
 "C_EN": (R + r"\C+p53状态与G2M检查点依赖的整合研究\03_论文\Integrated analysis of p53 status and G2M checkpoint dependency in glioma-from single-cell states to target selection.docx",
          ["73.5", "43.2", "44.9", "30.3", "238,393", "71,080", "14 of 14", "12 of 14"],
          ["45.4", "78.3", "50.6", "21 of 26"]),
 "D_CN": (R + r"\D+p53异常型胶质瘤的合成致死候选筛选\03_论文\p53异常型胶质瘤的合成致死候选筛选.docx",
          ["73.5", "43.2", "57.7", "30.3", "238,393", "71,080", "17,931", "14/14", "13/14", "0.506", "0.0002", "0.905", "0.665", "0.143", "0.385", "3.84", "1,616"],
          ["45.4", "21/26", "78.3", "50.6", "0.345", "唯一在两层均表现为突变型选择性的候选"]),
}
fail = 0
for name, (p, req, forb) in docs.items():
    txt = " ".join(x.text for x in Document(p).paragraphs)
    missing = [s for s in req if s not in txt]
    bad = [s for s in forb if s in txt]
    ok = not missing and not bad
    if not ok: fail += 1
    print(("PASS " if ok else "FAIL ") + name + " | missing: " + str(missing) + " | forbidden: " + str(bad))
print("\nfailed:", fail)
sys.exit(1 if fail else 0)
