import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DATA_PATH = "data/Data_Set_7.xlsx"   # поклади файл сюди
PLOTS_DIR = "plots_l8"
RESULTS_DIR = "results_l8"

def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)

def main():
    ensure_dir(PLOTS_DIR)
    ensure_dir(RESULTS_DIR)

    # ---- 1) Read raw (dataset може мати службові рядки зверху)
    raw = pd.read_excel(DATA_PATH, header=None)

    # Очікуємо: у рядках є назва + число
    # Відкинемо перші 4 рядки (як у типових Data_Set) і почистимо
    df = raw.iloc[4:].copy()
    df.columns = ["name", "value"]
    df = df.dropna()

    df["name"] = df["name"].astype(str)
    df = df[~df["name"].str.contains("Grand Total", case=False, na=False)]

    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna().reset_index(drop=True)

    # ---- 2) Base stats
    n = int(df.shape[0])
    total = float(df["value"].sum())
    mean = float(df["value"].mean())
    median = float(df["value"].median())
    std = float(df["value"].std(ddof=1))

    # ---- 3) Ranking + shares
    df_sorted = df.sort_values("value", ascending=False).reset_index(drop=True)
    top10 = df_sorted.head(10).copy()

    share_top3 = float(top10.head(3)["value"].sum() / total) if total else 0.0
    share_top5 = float(top10.head(5)["value"].sum() / total) if total else 0.0

    # ---- 4) Save tables
    summary = pd.DataFrame([{
        "n": n,
        "sum": total,
        "mean": mean,
        "median": median,
        "std": std,
        "share_top3": share_top3,
        "share_top5": share_top5,
    }])

    summary.to_excel(os.path.join(RESULTS_DIR, "summary.xlsx"), index=False)
    top10.to_excel(os.path.join(RESULTS_DIR, "top10.xlsx"), index=False)
    df_sorted.to_excel(os.path.join(RESULTS_DIR, "ranked_all.xlsx"), index=False)

    # ---- 5) Plots
    # (1) Top-10 bar
    plt.figure(figsize=(10, 5))
    plt.bar(top10["name"], top10["value"])
    plt.xticks(rotation=45, ha="right")
    plt.title("Top-10 objects by value")
    plt.xlabel("Object")
    plt.ylabel("Value")
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "01_top10.png"), dpi=160)
    plt.close()

    # (2) Histogram
    plt.figure(figsize=(8, 5))
    plt.hist(df["value"], bins=20)
    plt.title("Distribution of values (histogram)")
    plt.xlabel("Value")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "02_hist.png"), dpi=160)
    plt.close()

    # (3) Pareto / cumulative share
    cum = df_sorted["value"].cumsum()
    cum_share = cum / total if total else cum * 0.0

    plt.figure(figsize=(8, 5))
    plt.plot(np.arange(1, n + 1), cum_share)
    plt.title("Cumulative share (Pareto curve)")
    plt.xlabel("Number of top objects")
    plt.ylabel("Cumulative share")
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "03_pareto.png"), dpi=160)
    plt.close()

    print("DONE")
    print(summary.to_string(index=False))
    print("Plots:", os.path.abspath(PLOTS_DIR))
    print("Results:", os.path.abspath(RESULTS_DIR))

if __name__ == "__main__":
    main()
