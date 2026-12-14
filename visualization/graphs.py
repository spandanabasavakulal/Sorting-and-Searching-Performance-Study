"""Generate plots from actual CSV benchmark records."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"visualization"/"graphs"

def generate_graphs(results_dir: Path | None=None, output_dir: Path | None=None) -> list[Path]:
    src=results_dir or ROOT/"results"; out=output_dir or OUT; out.mkdir(parents=True,exist_ok=True); created=[]
    for file, groupcol, ylabel, stem in [("sorting_results.csv","Algorithm","Median time (ms)","sorting_comparison"),("searching_results.csv","Algorithm","Median time (ms)","searching_comparison")]:
        path=src/file
        if not path.exists(): continue
        df=pd.read_csv(path); df=df[df.Status=="OK"]
        if df.empty: continue
        xcol="Dataset Size"; plt.figure(figsize=(10,6))
        for label, group in df.groupby(groupcol):
            grouped=group.groupby(xcol)["Median Time (ms)"].median()
            plt.plot(grouped.index,grouped.values,marker="o",label=label)
        plt.xscale("log"); plt.yscale("log"); plt.xlabel("Dataset size (elements)"); plt.ylabel(ylabel)
        plt.title(f"{stem.replace('_',' ').title()} by dataset size"); plt.grid(True,which="both",alpha=.3); plt.legend(); plt.tight_layout()
        target=out/f"{stem}.png"; plt.savefig(target,dpi=160); plt.close(); created.append(target)
    # Ordering comparison, using real successful sorting rows.
    path=src/"sorting_results.csv"
    if path.exists():
        df=pd.read_csv(path); df=df[df.Status=="OK"]
        if not df.empty:
            subset=df.groupby(["Input Pattern","Algorithm"])["Median Time (ms)"].median().unstack()
            ax=subset.plot(kind="bar",figsize=(11,6),logy=True); ax.set_ylabel("Median time (ms, log scale)"); ax.set_title("Input ordering comparison"); ax.grid(axis="y",which="both",alpha=.3); plt.tight_layout()
            target=out/"input_pattern_comparison.png"; plt.savefig(target,dpi=160); plt.close(); created.append(target)
    # Theoretical growth curves (normalized at n=1000, illustrative model only).
    n=[1000,5000,10000,50000,100000,500000,1000000]; base=1000
    plt.figure(figsize=(10,6))
    for label, fn in [("O(n)",lambda x:x),("O(n log n)",lambda x:x*__import__('math').log2(x)),("O(n²)",lambda x:x*x)]:
        y=[fn(x)/fn(base) for x in n]; plt.plot(n,y,marker="o",label=label)
    plt.xscale("log"); plt.yscale("log"); plt.xlabel("n"); plt.ylabel("Relative operation growth (normalized at n=1,000)"); plt.title("Theoretical Big-O growth (illustrative, not measured)"); plt.grid(True,which="both",alpha=.3); plt.legend(); plt.tight_layout()
    target=out/"theoretical_complexity.png"; plt.savefig(target,dpi=160); plt.close(); created.append(target)
    return created
