"""
HCI Assignment 3 - Task 1.2: PVT-B data analysis
================================================

Reads a PsyToolkit PVT-B raw data file and computes
  1. Basic trial statistics (total, valid, error trials)
  2. The 7 standard PVT metrics defined in Lecture Topic 6 (slides 10-11)

Input (either format works):
  * pvtb.data.2026-xxxx.txt  - raw PsyToolkit export, whitespace separated, no header
  * pvtb.data.2026-xxxx.xlsx - the same columns pasted into Excel with a header row

PsyToolkit PVT-B columns (in order):
  1 trial count
  2 outcome            1 = response, 2 = false start (pressed too early), 3 = too slow (> 500 ms)
  3 random delay chosen (ms)
  4 total time so far (ms)
  5 RT from trial start (ms)
  6 RT from onset of the yellow counter (ms)   <-- the reaction time used here
  7 running average RT
  8 total number of trials
  9 number of failures to respond
  10 number of wrong responses

Definitions (handout Task 1.2 and Lecture Topic 6):
  * False start / anticipation : outcome == 2, or RT < 100 ms
  * Lapse                       : RT >= 500 ms
  * Valid trial                 : RT >= 100 ms (lapses included), as used by the
                                  lecture's "1/RT of all valid trials"
  * Error trial                 : false start or lapse
  * Reciprocal RT (1/RT)        : 1000 / RT[ms], in 1/s

Usage:
  python pvt_analysis.py                      # finds pvtb.data*.txt / .xlsx next to this script
  python pvt_analysis.py path/to/pvtb.data.2026-xxxx.txt

Outputs (written next to the input file):
  pvt_summary.csv            summary table
  pvt_summary.png            summary table as an image for the report (needs matplotlib)
  pvt_trials_classified.csv  every trial with its classification and 1/RT

Requires: pandas, numpy (openpyxl for .xlsx input, matplotlib for the PNG)
"""

import argparse
import glob
import os
import sys

import numpy as np
import pandas as pd

FALSE_START_MS = 100
LAPSE_MS = 500

COLUMNS = [
    "trial", "outcome", "random_delay_ms", "total_time_ms", "rt_from_trial_start_ms",
    "rt_ms", "running_avg_rt_ms", "total_trials", "failures_to_respond", "wrong_responses",
]


def find_input():
    """Return the first pvtb.data* file (.txt preferred) in the script's folder or its parent."""
    here = os.path.dirname(os.path.abspath(__file__))
    for folder in (here, os.path.dirname(here)):
        for ext in ("txt", "xlsx", "csv"):
            hits = sorted(glob.glob(os.path.join(folder, f"pvtb.data*.{ext}")))
            if hits:
                return hits[0]
    sys.exit("No pvtb.data*.txt / .xlsx found. Pass the file path as an argument.")


def load(path):
    """Load the raw PsyToolkit file into a DataFrame with named columns."""
    ext = os.path.splitext(path)[1].lower()
    if ext in (".xlsx", ".xls"):
        df = pd.read_excel(path)                       # header row present
    elif ext == ".csv":
        df = pd.read_csv(path)
    else:
        df = pd.read_csv(path, sep=r"\s+", header=None)  # raw PsyToolkit .txt
    df = df.iloc[:, :len(COLUMNS)]
    df.columns = COLUMNS[:df.shape[1]]
    df = df.dropna(subset=["rt_ms"])
    df["outcome"] = df["outcome"].astype(int)
    df["rt_ms"] = df["rt_ms"].astype(float)
    return df.reset_index(drop=True)


def classify(df):
    """Label every trial as false_start, lapse or response."""
    false_start = (df["outcome"] == 2) | (df["rt_ms"] < FALSE_START_MS)
    lapse = ~false_start & (df["rt_ms"] >= LAPSE_MS)
    df["class"] = np.select([false_start, lapse], ["false_start", "lapse"], default="response")
    df["valid"] = ~false_start                         # RT >= 100 ms, lapses included
    df["reciprocal_rt_per_s"] = np.where(df["valid"], 1000.0 / df["rt_ms"], np.nan)
    return df


def analyse(df):
    """Compute basic trial statistics and the 7 lecture PVT metrics."""
    valid = df[df["valid"]]
    rt = np.sort(valid["rt_ms"].to_numpy())             # fastest -> slowest
    recip = 1000.0 / rt                                 # same order: largest 1/RT first
    n_valid = len(rt)
    n_fs = int((df["class"] == "false_start").sum())
    n_lapse = int((df["class"] == "lapse").sum())
    k = max(1, int(round(0.10 * n_valid)))              # size of the fastest / slowest 10 %

    basic = {
        "Total trials": len(df),
        "Valid trials (RT ≥ 100 ms, lapses included)": n_valid,
        "Error trials (false starts + lapses)": n_fs + n_lapse,
        "  False starts / anticipations (RT < 100 ms)": n_fs,
        "  Lapses (RT ≥ 500 ms)": n_lapse,
        "Error-free trials (100 ≤ RT < 500 ms)": n_valid - n_lapse,
    }

    metrics = {
        "1. 1/RT (mean reciprocal RT, all valid trials)": (recip.mean(), "1/s"),
        "2. 1/RT500 (mean 1/RT excluding lapses)": ((1000.0 / rt[rt < LAPSE_MS]).mean(), "1/s"),
        "3. 1/RT variability (90th - 10th percentile of 1/RT)":
            (np.percentile(recip, 90) - np.percentile(recip, 10), "1/s"),
        "4. False RT (false starts / valid stimuli)": (100.0 * n_fs / n_valid, "%"),
        "5. Lapses (RT ≥ 500 ms)": (f"{n_lapse} ({100.0 * n_lapse / n_valid:.1f}%)", "count (% of valid)"),
        f"6. Fastest 10% (mean 1/RT of fastest {k} RTs)": (recip[:k].mean(), "1/s"),
        f"7. Slowest 10% (mean 1/RT of slowest {k} RTs)": (recip[-k:].mean(), "1/s"),
    }

    extra = {
        "Mean RT": (rt.mean(), "ms"),
        "Median RT": (np.median(rt), "ms"),
        "SD of RT": (rt.std(ddof=1), "ms"),
        "Fastest / slowest RT": (f"{rt.min():.0f} / {rt.max():.0f}", "ms"),
    }
    return basic, metrics, extra


def fmt(v):
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, str):
        return v
    return f"{v:.2f}"


def save_table(basic, metrics, extra, out_dir, source_name):
    rows = [("Basic trial statistics", k, fmt(v), "trials") for k, v in basic.items()]
    rows += [("Performance summary (7 PVT metrics)", k, fmt(v), u) for k, (v, u) in metrics.items()]
    rows += [("Supplementary", k, fmt(v), u) for k, (v, u) in extra.items()]
    table = pd.DataFrame(rows, columns=["Section", "Measure", "Value", "Unit"])
    csv_path = os.path.join(out_dir, "pvt_summary.csv")
    table.to_csv(csv_path, index=False, encoding="utf-8-sig")

    png_path = None
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        cell_text, colours, last = [], [], None
        for sec, m, v, u in rows:
            if sec != last:                              # section header row
                cell_text.append([sec, "", ""])
                colours.append(["#dfe9ec"] * 3)
                last = sec
            cell_text.append([m.strip() if not m.startswith("  ") else "    " + m.strip(), v, u])
            colours.append(["white"] * 3)
        fig, ax = plt.subplots(figsize=(10, 0.3 * len(cell_text) + 0.4))
        ax.axis("off")
        tbl = ax.table(cellText=cell_text, cellColours=colours, colLabels=["Measure", "Value", "Unit"],
                       colWidths=[0.62, 0.16, 0.22], cellLoc="left", loc="upper center")
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(10)
        tbl.scale(1, 1.35)
        for (r, c), cell in tbl.get_celld().items():
            cell.set_edgecolor("#b8c7cc")
            if r == 0:
                cell.set_facecolor("#10424f")
                cell.get_text().set_color("white")
                cell.get_text().set_fontweight("bold")
            elif colours[r - 1][0] != "white":
                cell.get_text().set_fontweight("bold")
            if c == 1 and r > 0:
                cell.get_text().set_horizontalalignment("right")
        ax.set_title(f"PVT-B summary — {source_name}", fontsize=12, fontweight="bold", pad=6)
        png_path = os.path.join(out_dir, "pvt_summary.png")
        fig.savefig(png_path, dpi=200, bbox_inches="tight")
        plt.close(fig)
    except ImportError:
        print("(matplotlib not installed: skipped pvt_summary.png)")
    return csv_path, png_path, rows


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")   # Windows consoles default to a legacy code page
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Compute PVT-B trial statistics and the 7 lecture PVT metrics.")
    ap.add_argument("data", nargs="?", help="pvtb.data.2026-xxxx.txt or .xlsx (default: auto-detect)")
    ap.add_argument("--out", help="output folder (default: same folder as this script)")
    args = ap.parse_args()

    path = args.data or find_input()
    out_dir = args.out or os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)

    df = classify(load(path))
    basic, metrics, extra = analyse(df)
    df.to_csv(os.path.join(out_dir, "pvt_trials_classified.csv"), index=False, encoding="utf-8-sig")
    csv_path, png_path, rows = save_table(basic, metrics, extra, out_dir, os.path.basename(path))

    print(f"Input: {path}\n")
    width = max(len(r[1]) for r in rows)
    last = None
    for sec, m, v, u in rows:
        if sec != last:
            print(f"\n{sec}\n" + "-" * (width + 30))
            last = sec
        print(f"{m:<{width}}  {v:>8}  {u}")
    print(f"\nSaved: {csv_path}" + (f"\n       {png_path}" if png_path else ""))


if __name__ == "__main__":
    main()
