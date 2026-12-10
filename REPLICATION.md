# Replication of LRTS on ActiveMQ

My Software Engineering final project. This repository is the authors' LRTS artifact
(https://github.com/lrtsuser/LRTS) at the paper-era commit `d1310e7`, with their full history,
plus one commit of mine that reruns six techniques on ActiveMQ and compares my numbers with theirs.

Paper: Cheng, Wang, Jabbarvand, Marinov. *Revisiting Test-Case Prioritization on Long-Running Test Suites.* ISSTA 2024.

## What I ran

- Project: ActiveMQ, the 207 test-suite runs listed in the authors' `artifact/metadata/dataset.csv`
- Techniques: QTF, QTF(Avg), LastFail_Asc (LatestFail), FailCount_Desc (MostFail), cbt_LastFail_Asc (LatestFail + CC), Random
- Dataset versions: `d_nofilter` (LRTS-All), `d_jira_stageunique_freqfail` (LRTS-DeConf), `d_first_jira_stageunique` (LRTS-FirstFail)
- Metric: `APFDc_uniqueBug`, 10 seeds, mean over runs per seed, then over seeds

## What I changed

All ordering, scoring and preprocessing is the authors' code. My changes (see `git show` on my commit):

1. `artifact/const.py`: only ACTIVEMQ in `PROJECTS`, as the authors' README asks.
2. `artifact/evaluation/eval_const.py`: `EVAL_TCPS` set to the six techniques.
3. `artifact/metadata/dataset.csv`: only the 207 ActiveMQ rows (the preprocessing otherwise needs all ten projects' data).
4. `artifact/evaluation/eval_main.py`: pass the filtered failures to `compute_metrics`. As shipped, `eval_main.py` scores all failures unless `use_ordered_tests=True`, and then LRTS-DeConf and LRTS-FirstFail do not match the authors' results (for example LatestFail on LRTS-FirstFail gives 0.707 instead of 0.589).
5. `artifact/processed_test_result/activemq/`: the 207 input files from the authors' dataset (https://drive.google.com/file/d/13vnCA0tY2BMY9irfn0nV01bJnST6z4kx/view).
6. `compare.py`: reads the authors' original results from git history and mine from disk, and writes `replication_results.csv`.

## How to run

Python 3.9 with the authors' `requirements.txt` (I used numpy 1.26.4, pandas 1.4.4, scipy 1.10.1).

```bash
cd artifact && python extract_filtered_test_result.py
cd evaluation && python extract_hist_features.py && python eval_main.py
cd ../.. && python compare.py
```

## Results

Mean APFDc, authors / mine, and rank within each dataset version (authors / mine). Run on a 16-CPU laptop.

| Technique | LRTS-All | LRTS-DeConf | LRTS-FirstFail |
|---|---|---|---|
| QTF | 0.6443 / 0.6440 (4/4) | 0.7498 / 0.7496 (3/4) | 0.7480 / 0.7472 (2/3) |
| QTF(Avg) | 0.6421 / 0.6421 (5/5) | 0.7495 / 0.7495 (4/5) | 0.7479 / 0.7479 (3/2) |
| LatestFail | 0.8222 / 0.8180 (2/2) | 0.7904 / 0.7919 (2/2) | 0.5888 / 0.5886 (4/4) |
| MostFail | 0.7826 / 0.7807 (3/3) | 0.7442 / 0.7520 (5/3) | **0.4474 / 0.4612** (6/6) |
| LatestFail + CC | 0.8232 / 0.8229 (1/1) | 0.8355 / 0.8353 (1/1) | 0.7614 / 0.7606 (1/1) |
| Random | 0.5019 / 0.5068 (6/6) | **0.5010 / 0.4877** (6/6) | **0.5155 / 0.4812** (5/5) |

- **15 of 18** means are within 0.01 of the authors' (bold = not within 0.01).
- **Ranking:** identical on LRTS-All. On LRTS-DeConf and LRTS-FirstFail it differs only between techniques the authors had within 0.006 of each other (QTF, QTF(Avg), MostFail).
- QTF(Avg), which has no random ties, matches exactly on all three versions.

## Why the other numbers move

`eval_tcp.py` creates one `random.Random(10)` and `eval_main.py` splits the runs over one worker per CPU (`mp.Pool(mp.cpu_count())`). Every worker starts from the same random state, so the random tie-breaks each run gets depend on the number of CPUs. On a 4-CPU machine the same steps gave 16 of 18 within 0.01 and the same ranking on all three versions. The authors' numbers come from their own machine, so random tie-breaks cannot be reproduced exactly.
## Which experiments were reproduced

| Dataset version | Reproduced (within 0.01) | Not reproduced |
|---|---|---|
| LRTS-All | all 6, same ranking | none |
| LRTS-DeConf | 5 of 6 | Random |
| LRTS-FirstFail | 4 of 6 | Random, MostFail |

The misses come from random tie-breaks, which depend on the CPU count (see above).
The ranking differs only where the authors' own values were within 0.006 of each other.
