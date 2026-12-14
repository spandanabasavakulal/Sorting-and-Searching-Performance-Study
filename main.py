"""Command-line entry point for the performance study."""
from pathlib import Path
from benchmarking.benchmark import run_sorting_benchmarks, run_searching_benchmarks
from visualization.graphs import generate_graphs
from analysis.performance_analysis import generate_analysis

DEFAULT_SIZES=[1000,5000,10000,50000,100000,500000,1000000]

def _config():
    raw=input(f"Dataset sizes, comma separated [{','.join(map(str,DEFAULT_SIZES))}]: ").strip()
    sizes=[int(x.strip()) for x in raw.split(",")] if raw else DEFAULT_SIZES
    reps_raw=input("Repetitions [3]: ").strip(); reps=int(reps_raw) if reps_raw else 3
    limit_raw=input("Maximum size for Bubble/Insertion Sort [1000]: ").strip(); limit=int(limit_raw) if limit_raw else 1000
    return sizes,reps,limit

def main():
    while True:
        print("\nSorting and Searching Performance Study\n1. Run sorting benchmarks\n2. Run searching benchmarks\n3. Run complete performance study\n4. View benchmark results\n5. Generate performance graphs\n6. Generate performance analysis\n7. Exit")
        choice=input("Choose an option: ").strip()
        if choice in {"1","2","3"}:
            try:
                sizes,reps,limit=_config()
                if choice in {"1","3"}:
                    rows=run_sorting_benchmarks(sizes,reps,limit); print(f"Saved {len(rows)} sorting rows to results/sorting_results.csv")
                if choice in {"2","3"}:
                    rows=run_searching_benchmarks(sizes,reps); print(f"Saved {len(rows)} searching rows to results/searching_results.csv")
            except (ValueError,KeyboardInterrupt) as exc: print(f"Operation stopped: {exc}")
        elif choice=="4":
            for path in [Path("results/sorting_results.csv"),Path("results/searching_results.csv")]:
                print(f"\n{path}:" ); print(path.read_text(encoding="utf-8")[:3000] if path.exists() else "No results yet.")
        elif choice=="5":
            print("Generated: " + (", ".join(str(p) for p in generate_graphs()) or "No result CSVs available yet."))
        elif choice=="6": print(generate_analysis())
        elif choice=="7": break
        else: print("Choose a number from 1 to 7.")

if __name__=="__main__": main()
