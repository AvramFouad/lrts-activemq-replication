import io
import subprocess
import pandas as pd

# compare my results with the authors' original results (commit d1310e7) for activemq

DATASETS = ["d_nofilter", "d_jira_stageunique_freqfail", "d_first_jira_stageunique"]
TCPS = ["QTF", "QTF(Avg)", "LastFail_Asc", "FailCount_Desc", "cbt_LastFail_Asc", "Random"]


def mean_apfdc(df):
    # mean over runs for each seed, then mean over the 10 seeds
    return df.groupby("seed")["APFDc_uniqueBug"].mean().mean()


rows = []
for dataset in DATASETS:
    for tcp in TCPS:
        path = f"artifact/evaluation/eval_outcome/{dataset}/activemq/{tcp}.csv.zip"

        # authors' file, read from git history
        original = subprocess.run(["git", "show", f"d1310e7:{path}"], capture_output=True).stdout
        authors = mean_apfdc(pd.read_csv(io.BytesIO(original), compression="zip"))

        # my file, produced by eval_main.py
        mine = mean_apfdc(pd.read_csv(path))

        rows.append([dataset, tcp, authors, mine])

df = pd.DataFrame(rows, columns=["dataset", "tcp", "authors", "mine"])
df["diff"] = df["mine"] - df["authors"]
df["within_0.01"] = df["diff"].abs() <= 0.01
df["rank_authors"] = df.groupby("dataset")["authors"].rank(ascending=False).astype(int)
df["rank_mine"] = df.groupby("dataset")["mine"].rank(ascending=False).astype(int)

print(df.round(4).to_string(index=False))
print("within 0.01:", df["within_0.01"].sum(), "of", len(df))
print("same ranking:", (df["rank_authors"] == df["rank_mine"]).all())
df.round(4).to_csv("replication_results.csv", index=False)
