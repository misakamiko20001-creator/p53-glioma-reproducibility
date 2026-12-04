
import os
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn

D = r"I:\Deepseek\生信纯AI分析\D+p53异常型胶质瘤的合成致死候选筛选"
src = os.path.join(D, "03_论文", "p53异常型胶质瘤的合成致死候选筛选.docx")
dst = os.path.join(D, "03_论文", "p53异常型胶质瘤的合成致死候选筛选（阅读版·含图）.docx")
caps = {f"Figure{i}.png": f"图 {i}" + ["", " 单细胞图谱", " 恶性细胞判定", " 恶性细胞状态", " 程序评分",
        " IDH 特异性", " 病理验证", " 耐药相关程序", " 差异表达", " 选择性依赖候选",
        " 泛癌依赖性与药理敏感性", " 细胞系桥接", " CNS 药敏选择性"][i] for i in range(1, 13)}
doc = Document(src)
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
hp = doc.add_paragraph(); r0 = hp.add_run("附图（阅读版；投稿时以单独文件提交）"); r0.bold = True; r0.font.size = Pt(12)
r0._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "黑体")
items = list(caps.items())
for i, (f, cap) in enumerate(items):
    p = os.path.join(D, "02_图件", f)
    if not os.path.exists(p): print("MISSING", f); continue
    pic = doc.add_paragraph(); pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic.add_run().add_picture(p, width=Cm(15.5))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = c.add_run(cap); rr.font.size = Pt(9); rr.italic = True
    rr._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "宋体")
    if i < len(items) - 1: doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
doc.save(dst)
print("saved reading copy v2")