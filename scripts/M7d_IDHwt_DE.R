
.libPaths(c("I:/Deepseek/生信纯AI分析/_内部过程/Rlibs", .libPaths()))
suppressPackageStartupMessages({library(Seurat); library(data.table); library(Matrix); library(limma); library(edgeR)})
ind <- "I:/Deepseek/生信纯AI分析/_内部过程/02_图表与结果/02_图谱构建"
obj <- readRDS(file.path(ind, "M5_malignant.rds"))
cc <- fread(file.path(ind, "M4c_cell_malignancy.csv.gz"))
obj <- subset(obj, cells = cc[final_call == "malignant_high", cell])
cnt <- LayerData(obj, assay = "RNA", layer = "counts")
meta <- as.data.table(obj@meta.data); meta[, cell := colnames(obj)]
sc <- fread(file.path(ind, "M5_state_scores.csv.gz"))
sc[, dominant := c("MES","NPC","OPC","AC")[max.col(.SD)], .SDcols = c("MES","NPC","OPC","AC")]
meta <- merge(meta, sc[, .(cell, dominant)], by = "cell", all.x = TRUE)
sm <- fread("I:/Deepseek/生信纯AI分析/_内部过程/02_图表与结果/01_数据核对/sample_groups_v2.csv")
sm <- sm[role == "main"]
m <- merge(meta, sm[, .(sample, p53 = fifelse(group_2x2 %like% "p53ab", "aberrant", "WT"), idh = group_idh)], by = "sample")
m <- m[idh == "IDH-wt"]
m[, stratum := paste(sample, dominant, sep = "__")]
ok <- m[, .N, by = stratum][N >= 50, stratum]
m <- m[stratum %in% ok]
mm <- model.matrix(~ 0 + factor(m$stratum))
pb <- as.matrix(cnt[, m$cell, drop = FALSE] %*% mm)
colnames(pb) <- levels(factor(m$stratum))
pb <- pb[rowSums(pb) >= 10, , drop = FALSE]
info <- unique(m[, .(stratum, sample, p53, dominant)])[match(colnames(pb), stratum)]
info[, p53 := factor(p53, levels = c("WT","aberrant"))]
info[, dominant := factor(dominant)]
cat("strata:", nrow(info), "| samples:", length(unique(info$sample)), "\n")
print(table(info$p53, info$dominant))
dge <- DGEList(counts = pb)
dge <- dge[filterByExpr(dge, group = info$p53), , keep.lib.sizes = FALSE]
dge <- calcNormFactors(dge)
design <- model.matrix(~ p53 + dominant, data = info)
v <- voom(dge, design)
cf <- duplicateCorrelation(v, design, block = info$sample)
fit <- eBayes(lmFit(v, design, block = info$sample, correlation = cf$consensus))
res <- as.data.table(topTable(fit, coef = "p53aberrant", number = Inf, sort.by = "t"), keep.rownames = "gene")
fwrite(res, file.path(ind, "M7d_IDHwt_DE_highconf.csv"))
targets <- c("CDKN1A","MDM2","BBC3","ZMAT3","BAX","GADD45A","TP53I3","FAS","DDB2","RRM2B","SESN1","BTG2","PHLDA3","TNFRSF10B")
t <- res[gene %in% targets]
cat("genes:", nrow(res), "| FDR<0.05:", sum(res$adj.P.Val<0.05,na.rm=TRUE), "| FDR<0.05 & |FC|>1:", sum(res$adj.P.Val<0.05 & abs(res$logFC)>1, na.rm=TRUE), "\n")
cat("targets:", nrow(t), "| down:", sum(t$logFC<0), "| meanFC:", round(mean(t$logFC),2), "\n")
for (g in c("MGMT","RAD51","BRCA2","CDKN1A","GPX4","SLC7A11","ZMAT3","FAS","PHLDA3","ATM","CHEK1","WEE1","PLK1")) {
  r <- res[gene==g]; if(nrow(r)) cat(g, sprintf("logFC=%.2f FDR=%.4g", r$logFC, r$adj.P.Val), "\n")
}
