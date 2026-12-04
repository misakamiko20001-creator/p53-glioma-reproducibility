suppressPackageStartupMessages({library(data.table); library(ggplot2); library(patchwork)})
d <- "I:/Deepseek/生信纯AI分析/B+表达优先靶点排序的依赖性校正框架/03_表格"
o <- "I:/Deepseek/生信纯AI分析/B+表达优先靶点排序的依赖性校正框架/02_图件"
pl <- fread(file.path(d, "B_pancancer_tp53_by_lineage.csv"))
pm <- fread(file.path(d, "B_pancancer_tp53_meta.csv"))
pd <- fread(file.path(d, "B_prism_class_by_lineage.csv"))
pmd <- fread(file.path(d, "B_prism_class_meta.csv"))
genes <- c("MDM2","ATM","CHEK1","WEE1","PLK1")
f1 <- pl[gene %in% genes]
f1[, gene := factor(gene, levels = genes)]
p1 <- ggplot(f1, aes(delta, gene, colour = delta > 0)) +
  geom_vline(xintercept = 0, linetype = 2, colour = "grey50") +
  geom_point(size = 1.2, alpha = 0.7) +
  scale_colour_manual(values = c("TRUE" = "#C44E52", "FALSE" = "#4C72B0"), guide = "none") +
  labs(x = "CRISPR gene effect difference (mutant - wild-type)", y = NULL,
       title = "Pan-cancer CRISPR dependency by TP53 status") +
  theme_bw(base_size = 9)
f2 <- pd[class %in% c("MDM2","CHEK1","WEE1","PLK1","ATM")]
f2[, class := factor(class, levels = c("MDM2","ATM","WEE1","PLK1","CHEK1"))]
p2 <- ggplot(f2, aes(delta, class, colour = delta > 0)) +
  geom_vline(xintercept = 0, linetype = 2, colour = "grey50") +
  geom_point(size = 1.2, alpha = 0.7) +
  scale_colour_manual(values = c("TRUE" = "#C44E52", "FALSE" = "#4C72B0"), guide = "none") +
  labs(x = "Drug sensitivity difference (mutant - wild-type, z)", y = NULL,
       title = "Pan-cancer drug class sensitivity by TP53 status") +
  theme_bw(base_size = 9)
forest <- function(dt, label, xlab, title) {
  dt[, ci_lo := beta - 1.96 * se][, ci_hi := beta + 1.96 * se]
  dt[, label := factor(label, levels = rev(label))]
  ggplot(dt, aes(beta, label)) +
    geom_vline(xintercept = 0, linetype = 2, colour = "grey50") +
    geom_errorbarh(aes(xmin = ci_lo, xmax = ci_hi), height = 0.2, colour = "grey30") +
    geom_point(aes(colour = beta < 0), size = 2.2) +
    scale_colour_manual(values = c("TRUE" = "#4C72B0", "FALSE" = "#C44E52"), guide = "none") +
    labs(x = xlab, y = NULL, title = title) + theme_bw(base_size = 9)
}
fg <- pm[gene %in% c("MDM2","ATM","CHEK1","WEE1","PLK1")][order(beta)]
fg[, lab := paste0(gene, " (k=", k_lineages, ")")]
p3 <- forest(fg, fg$lab, "Meta-analysed CRISPR effect (mutant - wild-type)", "CRISPR meta-analysis (19 lineages)")
fd <- pmd[class %in% c("MDM2","ATM","WEE1","PLK1","CHEK1")][order(beta)]
fd[, lab := paste0(class, " inhibitor (k=", k_lineages, ")")]
p4 <- forest(fd, fd$lab, "Meta-analysed drug sensitivity (mutant - wild-type)", "PRISM meta-analysis (14-18 lineages)")
fig <- (p1 | p2) / (p3 | p4)
ggsave(file.path(o, "FB1_dependency_vs_drug.png"), fig, width = 11, height = 8, dpi = 300)
ggsave(file.path(o, "FB1_dependency_vs_drug.pdf"), fig, width = 11, height = 8)
cat("B figures saved\n")