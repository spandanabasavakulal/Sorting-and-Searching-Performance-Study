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
    # Compare input patterns only within one dataset size. A separate image per
    # size prevents aggregation from mixing different amounts of work.
    path=src/"sorting_results.csv"
    if path.exists():
        df=pd.read_csv(path)
        required={"Status","Dataset Size","Input Pattern","Algorithm","Median Time (ms)"}
        if required.issubset(df.columns):
            df=df[df.Status.astype(str).str.strip().str.casefold()=="ok"].copy()
            df["Dataset Size"]=pd.to_numeric(df["Dataset Size"],errors="coerce")
            df["Median Time (ms)"]=pd.to_numeric(df["Median Time (ms)"],errors="coerce")
            df=df.dropna(subset=["Dataset Size","Median Time (ms)"])
            df=df[(df["Dataset Size"]>0)&(df["Median Time (ms)"]>=0)]
            df=df[df["Median Time (ms)"].map(__import__("math").isfinite)]
            patterns=["Random","Sorted","Reverse-sorted"]
            for size in sorted(df["Dataset Size"].unique()):
                same_size=df[df["Dataset Size"]==size]
                measured=same_size[same_size["Input Pattern"].isin(patterns)]
                if measured.empty:
                    continue
                table=measured.pivot_table(index="Input Pattern",columns="Algorithm",values="Median Time (ms)",aggfunc="median")
                table=table.reindex(patterns)
                values=measured["Median Time (ms)"]
                ax=table.plot(kind="bar",figsize=(11,6),logy=bool((values>0).all()))
                ax.set_xlabel("Input pattern")
                ax.set_ylabel("Median time (ms, log scale)" if (values>0).all() else "Median time (ms)")
                if (values==0).any() and (values>0).any():
                    ax.set_yscale("symlog",linthresh=float(values[values>0].min()))
                ax.set_title(f"Sorting time by input pattern (n = {int(size):,})")
                ax.text(0.01,-0.20,"Skipped or missing algorithm/pattern measurements have no bar.",transform=ax.transAxes,fontsize=9)
                ax.grid(axis="y",alpha=.3)
                ax.legend(title="Algorithm")
                plt.tight_layout()
                target=out/f"input_pattern_comparison_n_{int(size)}.png"
                plt.savefig(target,dpi=160,bbox_inches="tight"); plt.close(); created.append(target)
            # Remove the old cross-size aggregate so it cannot be mistaken for
            # a valid input-pattern comparison on the next visualization run.
            if output_dir is None:
                (out/"input_pattern_comparison.png").unlink(missing_ok=True)
    # Theoretical growth curves (normalized at n=1000, illustrative model only).
    n=[1000,5000,10000,50000,100000,500000,1000000]; base=1000
    plt.figure(figsize=(10,6))
    for label, fn in [("O(n)",lambda x:x),("O(n log n)",lambda x:x*__import__('math').log2(x)),("O(n²)",lambda x:x*x)]:
        y=[fn(x)/fn(base) for x in n]; plt.plot(n,y,marker="o",label=label)
    plt.xscale("log"); plt.yscale("log"); plt.xlabel("n"); plt.ylabel("Relative operation growth (normalized at n=1,000)"); plt.title("Theoretical Big-O growth (illustrative, not measured)"); plt.grid(True,which="both",alpha=.3); plt.legend(); plt.tight_layout()
    target=out/"theoretical_complexity.png"; plt.savefig(target,dpi=160); plt.close(); created.append(target)
    return created
