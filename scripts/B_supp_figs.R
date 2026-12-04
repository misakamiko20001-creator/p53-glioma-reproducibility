suppressPackageStartupMessages({library(data.table); library(ggplot2); library(patchwork)})
d <- "I:/Deepseek/生信纯AI分析/B+表达优先靶点排序的依赖性校正框架/03_表格"
o <- "I:/Deepseek/生信纯AI分析/B+表达优先靶点排序的依赖性校正框架/02_图件"
th <- theme_bw(base_size = 9) + theme(panel.grid.minor = element_blank(),
  panel.grid.major = element_line(colour = "grey92", linewidth = 0.25),
  plot.title = element_text(face = "bold", size = 9), plot.subtitle = element_text(size = 8, colour = "grey25"),
  legend.key.size = unit(0.35, "cm"))
save2 <- function(p, nm, w, h) { ggsave(file.path(o, paste0(nm, ".png")), p, width = w, height = h, dpi = 400);
  ggsave(file.path(o, paste0(nm, ".pdf")), p, width = w, height = h) }

## S1 pan-essential landscape
g <- fread(file.path(d, "B_pancancer_gene_table.csv"))
g[, essential := fifelse(as.character(common_essential) %in% c("True","TRUE","true"), "common essential", "not common essential")]
g[, gene := factor(gene, levels = g[order(pct_of_genome), gene])]
p1 <- ggplot(g, aes(pct_of_genome, gene, fill = essential)) +
  geom_col(width = 0.75) + scale_fill_manual(values = c("common essential" = "#C44E52", "not common essential" = "#8DA0CB")) +
  labs(subtitle = "Median CRISPR gene effect across 1,150 cell lines (percentile of genome-wide distribution)",
       x = "percentile of median gene effect", y = NULL, fill = NULL) + th
save2(p1, "FS1_panessential", 6.5, 5.2)

## S2 drug class by lineage heatmap
pd <- fread(file.path(d, "B_prism_class_by_lineage.csv"))
ord <- pd[, .(m = median(delta)), by = class][order(m), class]
pd[, class := factor(class, levels = ord)]
p2 <- ggplot(pd, aes(lineage, class, fill = delta)) + geom_tile() +
  scale_fill_gradient2(low = "#2166AC", mid = "white", high = "#B2182B", midpoint = 0) +
  labs(subtitle = "Drug-class sensitivity difference per lineage (mutant - wild-type, z)",
       x = NULL, y = NULL, fill = "delta") + th +
  theme(axis.text.x = element_text(angle = 45, hjust = 1, size = 7))
save2(p2, "FS2_drug_heatmap", 8.5, 4.2)

## S3 ATM forest by lineage
pl <- fread(file.path(d, "B_pancancer_tp53_by_lineage.csv"))
a <- pl[gene == "ATM"][order(delta)]
a[, lo := delta - 1.96 * se][, hi := delta + 1.96 * se][, lineage := factor(lineage, levels = lineage)]
p3 <- ggplot(a, aes(delta, lineage)) + geom_vline(xintercept = 0, linetype = 2, colour = "grey60") +
  geom_errorbarh(aes(xmin = lo, xmax = hi), height = 0.2, colour = "grey35", linewidth = 0.4) +
  geom_point(colour = "#4C72B0", size = 1.8) +
  labs(subtitle = "ATM dependency difference by lineage (mutant - wild-type)", x = "gene effect difference", y = NULL) + th
save2(p3, "FS3_ATM_forest", 6.5, 5.0)

## S4 dependency vs drug concordance
pm <- fread(file.path(d, "B_pancancer_tp53_meta.csv"))
pmd <- fread(file.path(d, "B_prism_class_meta.csv"))
m <- merge(pm[, .(gene, crispr = beta)], pmd[, .(gene = class, drug = beta)], by = "gene")
p4 <- ggplot(m, aes(crispr, drug, label = gene)) + geom_hline(yintercept = 0, linetype = 2, colour = "grey70") +
  geom_vline(xintercept = 0, linetype = 2, colour = "grey70") + geom_point(size = 2, colour = "#4C72B0") +
  geom_text(aes(vjust = fifelse(gene %in% c("ATM"), 1.6, -0.9)), size = 2.6) +
  labs(subtitle = "Concordance between genetic dependency and drug sensitivity",
       x = "CRISPR meta beta (mutant - wild-type)", y = "PRISM meta beta (mutant - wild-type)") + th
save2(p4, "FS4_concordance", 5.6, 4.6)
cat("supplementary figures saved\n")