
import re, sys, os
from docx import Document
R = r"I:\Deepseek\生信纯AI分析"
DOC = R + r"\D+p53异常型胶质瘤的合成致死候选筛选\03_论文\p53异常型胶质瘤的合成致死候选筛选.docx"
FIGDIR = R + r"\D+p53异常型胶质瘤的合成致死候选筛选\02_图件"
doc = Document(DOC)
paras = [x.text.strip() for x in doc.paragraphs if x.text.strip()]
# body = before 图注
body = []
for t in paras:
    if t.startswith("图注"):
        break
    body.append(t)
issues = []
# 1 figure citation order
seq = []
for t in body:
    for m in re.finditer(r"图\s?(\d+)", t):
        seq.append(int(m.group(1)))
if seq != sorted(seq):
    issues.append(f"图引用顺序不升序: {seq}")
if sorted(set(seq)) != list(range(1, max(seq)+1)):
    issues.append(f"图引用有缺号: {sorted(set(seq))}")
# 2 figure files exist
for n in set(seq):
    if not os.path.exists(os.path.join(FIGDIR, f"Figure{n}.png")):
        issues.append(f"缺少图文件 Figure{n}.png")
# 3 duplicate sentences
sent = []
for t in body:
    for s in re.split(r"[。；]", t):
        s = s.strip()
        if len(s) >= 25:
            sent.append(s)
seen = {}
for s in sent:
    key = re.sub(r"\s+", "", s)
    seen.setdefault(key, []).append(s)
for k, v in seen.items():
    if len(v) > 1:
        issues.append("重复句子: " + v[0][:60])
# 4 terminology
txt = "\n".join(body)
if "治疗抵抗" in txt and "耐药" in txt:
    issues.append("术语混用: 治疗抵抗 / 耐药 同时出现")
# 5 section lengths
for t in body:
    if re.match(r"^3\.\d", t) and len(t) > 600:
        issues.append(f"节过长({len(t)}字): {t[:25]}")

# 7 centre check: synthetic lethality must stay in title/abstract/results core
title_p = next((x for x in body if x and not x.startswith(("背景","图","表")) and len(x) < 60), "")
abs_p = next((x for x in body if x.startswith("背景：")), "")
res33 = next((x for x in body if x.startswith("3.3")), "")
disc1 = next((x for x in body if x.startswith("本文以合成致死")), "")
for label, txt, need in [("题目", title_p, "合成致死"), ("摘要", abs_p, "合成致死"),
                          ("结果 3.3", res33, "合成致死"), ("讨论首段", disc1, "合成致死")]:
    if need not in txt:
        issues.append(f"中心词缺失（{label} 未出现“{need}”）")

# 6 abstract length
for t in body:
    if t.startswith("背景："):
        if len(t) > 700:
            issues.append(f"摘要过长({len(t)}字)")
print("citations:", seq)
print("issues:", len(issues))
for i in issues: print(" -", i)
sys.exit(1 if issues else 0)
