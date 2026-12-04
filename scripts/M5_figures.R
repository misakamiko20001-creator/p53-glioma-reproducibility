.libPaths(c("I:/Deepseek/生信纯AI分析/_内部过程/Rlibs", .libPaths()))
suppressPackageStartupMessages({library(data.table); library(ggplot2); library(patchwork)})
ind <- "I:/Deepseek/生信纯AI分析/_内部过程/02_图表与结果/02_图谱构建"
out <- "I:/Deepseek/生信纯AI分析/_内部过程/02_图表与结果/03_恶性状态"
md <- fread(file.path(ind, "M5_malignant_metadata.csv.gz"))
sc <- fread(file.path(ind, "M5_state_scores.csv.gz"))
cc <- fread(file.path(ind, "M4c_cell_malignancy.csv.gz"))
d <- merge(md, sc, by = "cell"); d <- merge(d, cc[, .(cell, final_call)], by = "cell")
states <- c("MES","NPC","OPC","AC")
for (s in states) d[[paste0(s,"_z")]] <- (d[[s]] - mean(d[[s]])) / sd(d[[s]])
zcols <- paste0(states, "_z")
d[, dominant := sub("_z$", "", zcols[max.col(.SD)]), .SDcols = zcols]
samples_meta <- fread("I:/Deepseek/生信纯AI分析/_内部过程/02_图表与结果/01_数据核对/sample_groups_v2.csv")
sm <- samples_meta[, .(sample, role, group_2x2, group_idh)]
d <- merge(d, sm, by = "sample", all.x = TRUE)
ord <- c("GT_01","GT_04","GT_05","GT_06","PGT_01","PGT_02","PGT_03","PGT_04","PGT_07","PGT_05","PGT_06","GT_03","OT_02","OT_03","OT_04")
d[, sample := factor(sample, levels = intersect(ord, unique(sample)))]
d[, dominant := factor(dominant, levels = states)]
p1 <- ggplot(d[sample(seq_len(nrow(d)), 40000)], aes(umap1, umap2, colour = sample)) +
  geom_point(size = 0.2, alpha = 0.6) + guides(colour = guide_legend(override.aes = list(size = 2))) +
  labs(title = "Malignant cells by sample", x = "UMAP1", y = "UMAP2") + theme_bw(base_size = 9)
p2 <- ggplot(d[sample(seq_len(nrow(d)), 40000)], aes(umap1, umap2, colour = dominant)) +
  geom_point(size = 0.2, alpha = 0.6) + guides(colour = guide_legend(override.aes = list(size = 2))) +
  labs(title = "Dominant Neftel state", x = "UMAP1", y = "UMAP2", colour = "state") + theme_bw(base_size = 9)
comp <- d[, .N, by = .(sample, dominant)]
comp[, frac := N / sum(N) * 100, by = sample]
p3 <- ggplot(comp, aes(sample, frac, fill = dominant)) + geom_col(width = 0.75) +
  labs(title = "State composition per sample", x = NULL, y = "% of malignant cells", fill = "state") +
  theme_bw(base_size = 9) + theme(axis.text.x = element_text(angle = 55, hjust = 1, size = 7))
prog <- d[, .(MES = mean(MES), NPC = mean(NPC), OPC = mean(OPC), AC = mean(AC),
              DDR = mean(DDR_ATR_CHEK1), ReplicationStress = mean(RepStress),
              G2M = mean(G2M), SASP = mean(SASP)), by = sample]
pm <- melt(prog, id.vars = "sample")
pm[, z := (value - mean(value)) / sd(value), by = variable]
p4 <- ggplot(pm, aes(variable, sample, fill = z)) + geom_tile() +
  scale_fill_gradient2(low = "#4575B4", mid = "white", high = "#D73027", midpoint = 0) +
  labs(title = "Programme scores (row z)", x = NULL, y = NULL) + theme_bw(base_size = 8) +
  theme(axis.text.x = element_text(angle = 45, hjust = 1, size = 7))
d[, cycling := phase %in% c("S","G2M")]
cyc <- d[, .(cycling = mean(cycling) * 100), by = .(sample, group_idh, group_2x2)]
cyc7 <- cyc[group_2x2 %in% c("IDHwt_p53ab","IDHwt_p53WT")]
cyc7[, grp := factor(group_2x2, levels = c("IDHwt_p53WT","IDHwt_p53ab"), labels = c("p53-IHC wild-type","p53-IHC aberrant"))]
p5 <- ggplot(cyc7, aes(grp, cycling, fill = grp)) +
  geom_boxplot(width = 0.45, outlier.shape = NA, alpha = 0.35) +
  geom_jitter(width = 0.08, size = 2, height = 0) +
  scale_fill_manual(values = c("#4C72B0","#C44E52"), guide = "none") +
  labs(title = "Cycling fraction, IDH-wild-type (n = 7)", x = NULL, y = "% of malignant cells") +
  theme_bw(base_size = 9) + theme(axis.text.x = element_text(angle = 20, hjust = 1, size = 8))
f <- (p1 | p2) / (p3 | p5)
ggsave(file.path(out, "F3_malignant_states.png"), f, width = 12, height = 9, dpi = 300)
ggsave(file.path(out, "F3_malignant_states.pdf"), f, width = 12, height = 9)
ggsave(file.path(out, "F4_programmes.png"), p4, width = 6.5, height = 4.5, dpi = 300)
ggsave(file.path(out, "F4_programmes.pdf"), p4, width = 6.5, height = 4.5)
fwrite(comp, file.path(out, "state_composition_per_sample.csv"))
fwrite(prog, file.path(out, "programme_scores_per_sample.csv"))
cat("figures saved\n")