"""Generate a report grounded in successful measured benchmark rows."""
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]

def generate_analysis(results_dir: Path | None=None, output: Path | None=None) -> str:
    src=results_dir or ROOT/"results"; sections=["# Sorting and Searching Performance Analysis", "", "This report uses only successful measurements present in the result CSV files. Empty datasets are explicitly reported as unavailable.", ""]
    sorting=src/"sorting_results.csv"
    if sorting.exists():
        df=pd.read_csv(sorting); good=df[df.Status=="OK"]
        sections += ["## Sorting findings", ""]
        if good.empty: sections.append("No successful sorting measurements are available.")
        else:
            best=good.loc[good.groupby(["Dataset Size","Input Pattern"])["Median Time (ms)"].idxmin()]
            sections.append("Fastest measured sorter by size and pattern:")
            sections += [f"- {int(r['Dataset Size']):,} elements, {r['Input Pattern']}: **{r['Algorithm']}** ({r['Median Time (ms)']:.4f} ms median)." for _,r in best.iterrows()]
            growth=good.groupby(["Algorithm","Dataset Size"])["Median Time (ms)"].median().unstack()
            sections.append(""); sections.append("Larger datasets generally take longer; the exact measured trend by algorithm is:")
            for alg,row in growth.iterrows():
                vals=row.dropna()
                if len(vals)>1: sections.append(f"- {alg}: {vals.index[0]:,} elements → {vals.iloc[0]:.4f} ms; {vals.index[-1]:,} elements → {vals.iloc[-1]:.4f} ms.")
            sections += ["", "Quadratic algorithms are restricted by the configured size limit; skipped rows are not treated as measurements. Their expected O(n²) growth explains the limit. Merge Sort and Heap Sort have O(n log n) worst-case time, while randomized Quick Sort is typically O(n log n) but retains an O(n²) worst case."]
            if good["Input Pattern"].nunique()>1:
                order=good.groupby(["Algorithm","Input Pattern"])["Median Time (ms)"].median().unstack()
                sections += ["", "Input-order effects from measured medians:"]
                for alg,row in order.iterrows():
                    present=row.dropna()
                    if len(present)>1: sections.append(f"- {alg}: fastest pattern was {present.idxmin()} and slowest was {present.idxmax()}.")
    search=src/"searching_results.csv"
    if search.exists():
        df=pd.read_csv(search); good=df[df.Status=="OK"]
        sections += ["", "## Searching findings", ""]
        if good.empty: sections.append("No successful searching measurements are available.")
        else:
            for size,g in good.groupby("Dataset Size"):
                means=g.groupby("Algorithm")["Median Time (ms)"].median()
                sections.append(f"- At {int(size):,} elements, measured median by algorithm: " + ", ".join(f"{a} {v:.4f} ms" for a,v in means.items()) + ".")
            sections.append("Binary Search has O(log n) time on sorted input; Linear Search has O(n) average and worst-case time. The actual comparisons above are the experimental evidence for this run.")
    report="\n".join(sections)+"\n"; target=output or src/"performance_analysis.md"; target.parent.mkdir(parents=True,exist_ok=True); target.write_text(report,encoding="utf-8"); return report
