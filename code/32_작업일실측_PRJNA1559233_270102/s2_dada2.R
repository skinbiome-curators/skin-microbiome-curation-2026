# 32 · s2 — PRJNA1559233 원자료에서 속 수준 표 만들기 (2027-01-02 · 작업일 실측 4단계)
#
# 입력: C:/Users/109so/micro3_raw/PRJNA1559233/fastq/<run>.fastq.gz — 공개본은 짝을 이미 합친 읽기(약 400–427bp · V3–V4 · 프라이머 없음으로 보임)
#       참조: SILVA 138.2 NR99 를 DADA2 함수 makeTaxonomyFasta_SilvaNR 로 직접 만든 학습 파일(Zenodo 판과 같은 방법 · Zenodo 가 막혀서)
# 방법(DADA2 표준 흐름 · 합친 읽기라 한 방향 읽기로 다룸):
#   filterAndTrim(maxN=0, maxEE=2, truncQ=2, minLen=380, maxLen=440) → learnErrors → dada → 키메라 제거(consensus) → assignTaxonomy(minBoot=50)
#   합친 읽기로 오류를 배우는 것은 표준 흐름과 다르다(한계로 적음).
# 출력(results/7_작업일실측_PRJNA1559233/): dada2_거르기.tsv · 속수준_리드수.tsv · asv_분류.tsv · s2_요약.txt
suppressMessages({ .libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths())); library(dada2) })
args <- commandArgs(trailingOnly = TRUE)
root <- args[1]; mode <- ifelse(length(args) > 1, args[2], "all")   # denoise · taxonomy · all
fq <- "C:/Users/109so/micro3_raw/PRJNA1559233/fastq"
flt <- "C:/Users/109so/micro3_raw/PRJNA1559233/filtered"
ref <- "C:/Users/109so/micro3_raw/ref/silva_nr99_v138.2_toGenus_trainset_self.fa.gz"
out <- file.path(root, "results", "7_작업일실측_PRJNA1559233")
dir.create(flt, showWarnings = FALSE)
set.seed(20270102)
t0 <- Sys.time(); stamp <- function(x) cat(format(Sys.time(), "%H:%M:%S"), x, "\n")

rds <- "C:/Users/109so/micro3_raw/PRJNA1559233/denoise.rds"
if (mode %in% c("denoise", "all")) {
files <- sort(list.files(fq, pattern = "\\.fastq\\.gz$", full.names = TRUE))
runs <- sub("\\.fastq\\.gz$", "", basename(files))
fout <- file.path(flt, paste0(runs, "_F.fastq.gz"))
stamp("거르기 시작")
ft <- filterAndTrim(files, fout, maxN = 0, maxEE = 2, truncQ = 2, minLen = 380, maxLen = 440,
                    rm.phix = TRUE, compress = TRUE, multithread = FALSE)
rownames(ft) <- runs
stamp("오류 학습")
err <- learnErrors(fout, multithread = TRUE, randomize = TRUE, nbases = 1e8)
stamp("ASV 추론")
dd <- dada(fout, err = err, multithread = TRUE, pool = FALSE)
seqtab <- makeSequenceTable(dd); rownames(seqtab) <- runs
stamp("키메라")
st <- removeBimeraDenovo(seqtab, method = "consensus", multithread = TRUE)
saveRDS(list(ft = ft, dd_n = sapply(dd, function(x) sum(getUniques(x))), seqtab = seqtab, st = st, runs = runs, err_done = TRUE), rds)
stamp("잡음 제거 끝 · 저장")
}
if (mode %in% c("taxonomy", "all")) {
z <- readRDS(rds); ft <- z$ft; seqtab <- z$seqtab; st <- z$st; runs <- z$runs
stamp("분류")
tax <- assignTaxonomy(st, ref, minBoot = 50, multithread = TRUE)

track <- data.frame(ENA_런 = runs, 입력 = ft[, 1], 거른뒤 = ft[, 2],
                    잡음제거뒤 = z$dd_n, 키메라뒤 = rowSums(st))
write.table(track, file.path(out, "dada2_거르기.tsv"), sep = "\t", quote = FALSE, row.names = FALSE, fileEncoding = "UTF-8")
asv <- data.frame(ASV = paste0("ASV", seq_len(ncol(st))), 서열 = colnames(st), tax, 총리드 = colSums(st), check.names = FALSE)
write.table(asv, file.path(out, "asv_분류.tsv"), sep = "\t", quote = FALSE, row.names = FALSE, fileEncoding = "UTF-8")
g <- ifelse(is.na(tax[, "Genus"]), paste0("(속 미분류)", ifelse(is.na(tax[, "Family"]), "", paste0(" ", tax[, "Family"]))), tax[, "Genus"])
gt <- t(rowsum(t(st), g))
write.table(data.frame(ENA_런 = rownames(gt), gt, check.names = FALSE), file.path(out, "속수준_리드수.tsv"),
            sep = "\t", quote = FALSE, row.names = FALSE, fileEncoding = "UTF-8")
sink(file.path(out, "s2_요약.txt"))
cat("dada2", as.character(packageVersion("dada2")), "\n")
cat("시료", nrow(st), "· ASV", ncol(st), "· 키메라 전 ASV", ncol(seqtab), "\n")
cat("키메라 리드 비율", round(1 - sum(st) / sum(seqtab), 4), "\n")
cat("속 분류된 리드 비율", round(sum(st[, !is.na(tax[, "Genus"])]) / sum(st), 4), "\n")
cat("거른 뒤 남은 비율 중앙값", round(median(ft[, 2] / ft[, 1]), 4), "\n")
cat("걸린 시간", format(Sys.time() - t0), "\n")
sink()
stamp("끝")
}
