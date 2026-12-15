"""Interactive Streamlit analytics dashboard for the DSA performance study."""
from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

from algorithms.searching import SEARCHES
from algorithms.sorting import SORTS
from analysis.performance_analysis import SORT_COMPLEXITY
from benchmarking.benchmark import run_searching_benchmarks, run_sorting_benchmarks

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
GRAPHS = ROOT / "visualization" / "graphs"
COLORS = {
    "background": "#0B1120",
    "sidebar": "#111827",
    "card": "#1E293B",
    "text": "#F8FAFC",
    "secondary": "#CBD5E1",
    "accent": "#22D3EE",
    "success": "#34D399",
    "border": "#334155",
}
SEARCH_COMPLEXITY = {
    "Linear Search": ("O(1)", "O(n)", "O(n)"),
    "Binary Search": ("O(1)", "O(log n)", "O(log n)"),
}
THEME = ["#22D3EE", "#34D399", "#A78BFA", "#FBBF24", "#F472B6", "#60A5FA", "#FB923C"]


@st.cache_data(show_spinner=False)
def _read_csv_cached(path_string: str, modified_ns: int) -> pd.DataFrame:
    """Cache a CSV against its mtime so benchmark updates invalidate it."""
    del modified_ns
    path = Path(path_string)
    if not path.is_file():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError):
        return pd.DataFrame()


def read_results(name: str) -> pd.DataFrame:
    path = RESULTS / name
    stamp = path.stat().st_mtime_ns if path.exists() else 0
    return _read_csv_cached(str(path), stamp).copy()


@st.cache_data(show_spinner=False)
def read_analysis(path_string: str, modified_ns: int) -> str:
    del modified_ns
    try:
        return Path(path_string).read_text(encoding="utf-8")
    except OSError:
        return ""


def successful_rows(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty or "Status" not in frame.columns:
        return pd.DataFrame(columns=frame.columns)
    return frame[frame["Status"].astype(str).str.strip().str.casefold() == "ok"].copy()


def _persist_selected_rows(path: Path, new_rows: list[dict[str, Any]], keys: list[str]) -> None:
    """Merge fresh experiment rows without discarding unrelated CSV results."""
    if not new_rows:
        return
    new_frame = pd.DataFrame(new_rows)
    if path.exists():
        try:
            old_frame = pd.read_csv(path)
        except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError):
            old_frame = pd.DataFrame(columns=new_frame.columns)
    else:
        old_frame = pd.DataFrame(columns=new_frame.columns)
    if not old_frame.empty and set(keys).issubset(old_frame.columns):
        replacement_keys = set(map(tuple, new_frame[keys].astype(str).to_numpy()))
        existing_keys = old_frame[keys].astype(str).apply(tuple, axis=1)
        old_frame = old_frame[~existing_keys.isin(replacement_keys)]
    merged = pd.concat([old_frame, new_frame], ignore_index=True, sort=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(path, index=False)
    _read_csv_cached.clear()


def _plot_layout(fig, height: int = 430):
    fig.update_layout(
        height=height,
        template="plotly_dark",
        paper_bgcolor=COLORS["card"],
        plot_bgcolor=COLORS["card"],
        font={"family": "Inter, Segoe UI, sans-serif", "color": COLORS["secondary"], "size": 13},
        title={"font": {"color": COLORS["text"], "size": 18}},
        margin={"l": 55, "r": 28, "t": 65, "b": 80},
        legend={"orientation": "h", "y": -0.24, "font": {"color": COLORS["secondary"]}},
        hoverlabel={"bgcolor": COLORS["sidebar"], "bordercolor": COLORS["border"],
                    "font": {"color": COLORS["text"], "size": 13}},
        xaxis={"gridcolor": COLORS["border"], "linecolor": COLORS["border"],
               "tickfont": {"color": COLORS["secondary"]}, "title": {"font": {"color": COLORS["text"]}}},
        yaxis={"gridcolor": COLORS["border"], "linecolor": COLORS["border"],
               "tickfont": {"color": COLORS["secondary"]}, "title": {"font": {"color": COLORS["text"]}}},
    )
    return fig


def _usable(frame: pd.DataFrame, required: list[str]) -> pd.DataFrame:
    good = successful_rows(frame)
    if good.empty or not set(required).issubset(good.columns):
        return pd.DataFrame(columns=required)
    for col in ("Dataset Size", "Median Time (ms)"):
        good[col] = pd.to_numeric(good[col], errors="coerce")
    good = good.dropna(subset=["Dataset Size", "Median Time (ms)"])
    return good[(good["Dataset Size"] > 0) & (good["Median Time (ms)"] >= 0)]


def _render_download(label: str, path: Path, frame: pd.DataFrame, key: str) -> None:
    if path.exists():
        payload = path.read_bytes()
    elif not frame.empty:
        payload = frame.to_csv(index=False).encode("utf-8")
    else:
        st.info(f"No {label.lower()} results are available to download yet.")
        return
    st.download_button(f"Download {label} CSV", payload, file_name=path.name, mime="text/csv", key=key)


def _sorting_chart(frame: pd.DataFrame, key: str = "sorting-chart") -> None:
    good = _usable(frame, ["Dataset Size", "Input Pattern", "Algorithm", "Median Time (ms)"])
    if good.empty:
        st.info("No successful sorting measurements are available yet. Run a benchmark or load a sorting CSV.")
        return
    sizes = sorted(good["Dataset Size"].unique())
    patterns = sorted(good["Input Pattern"].dropna().unique())
    algorithms = sorted(good["Algorithm"].dropna().unique())
    c1, c2, c3 = st.columns(3)
    selected_sizes = c1.multiselect("Dataset sizes", sizes, default=sizes, key=f"{key}-sizes")
    selected_patterns = c2.multiselect("Input patterns", patterns, default=patterns, key=f"{key}-patterns")
    selected_algorithms = c3.multiselect("Algorithms", algorithms, default=algorithms, key=f"{key}-algorithms")
    view = good[good["Dataset Size"].isin(selected_sizes) & good["Input Pattern"].isin(selected_patterns) & good["Algorithm"].isin(selected_algorithms)]
    if view.empty:
        st.warning("No successful results match those filters.")
        return
    fig = px.line(view, x="Dataset Size", y="Median Time (ms)", color="Algorithm", line_dash="Input Pattern",
                  markers=True, hover_data=["Input Pattern", "Algorithm"], color_discrete_sequence=THEME,
                  title="Sorting runtime by size and input pattern")
    fig.update_xaxes(type="log")
    if (view["Median Time (ms)"] > 0).all():
        fig.update_yaxes(type="log")
    _plot_layout(fig)
    st.plotly_chart(fig, width="stretch", key=f"{key}-plot")
    st.caption("Only successful CSV measurements are charted; skipped and failed rows are omitted.")


def _searching_chart(frame: pd.DataFrame, key: str = "search-chart") -> None:
    good = _usable(frame, ["Dataset Size", "Target Case", "Algorithm", "Median Time (ms)"])
    if good.empty:
        st.info("No successful searching measurements are available yet. Run a benchmark or load a searching CSV.")
        return
    c1, c2 = st.columns(2)
    cases = sorted(good["Target Case"].dropna().unique())
    selected_cases = c1.multiselect("Target cases", cases, default=cases, key=f"{key}-cases")
    algorithms = sorted(good["Algorithm"].dropna().unique())
    selected_algorithms = c2.multiselect("Algorithms", algorithms, default=algorithms, key=f"{key}-algorithms")
    view = good[good["Target Case"].isin(selected_cases) & good["Algorithm"].isin(selected_algorithms)]
    if view.empty:
        st.warning("No successful results match those filters.")
        return
    fig = px.line(view, x="Dataset Size", y="Median Time (ms)", color="Algorithm", line_dash="Target Case",
                  markers=True, hover_data=["Target Case", "Algorithm"], color_discrete_sequence=THEME,
                  title="Searching runtime by dataset size and target case")
    fig.update_xaxes(type="log")
    if (view["Median Time (ms)"] > 0).all():
        fig.update_yaxes(type="log")
    _plot_layout(fig)
    st.plotly_chart(fig, width="stretch", key=f"{key}-plot")
    st.caption("Binary Search measurements use sorted datasets. Only successful CSV measurements are charted.")


def _benchmark_controls(kind: str) -> None:
    sorting = kind == "sorting"
    title = "Sorting benchmark" if sorting else "Searching benchmark"
    st.subheader(title)
    st.write("Configure a measured run. Results are validated by the existing benchmarking engine and merged into its CSV output.")
    latest_rows = st.session_state.get(f"latest_{kind}_rows")
    if latest_rows:
        successful = sum(str(row.get("Status", "")).casefold() == "ok" for row in latest_rows)
        skipped = sum(str(row.get("Status", "")).startswith("Skipped") for row in latest_rows)
        st.success(f"Latest run saved: {successful} successful experiment(s); {skipped} skipped.")
        st.dataframe(pd.DataFrame(latest_rows), width="stretch", hide_index=True)
    with st.form(f"{kind}-runner-form"):
        size = st.number_input("Dataset size", min_value=1, max_value=1_000_000, value=1_000, step=1_000)
        repetitions = st.number_input("Repetitions", min_value=1, max_value=25, value=3 if sorting else 5, step=1)
        if sorting:
            pattern = st.selectbox("Input pattern", ["Random", "Sorted", "Reverse-sorted"])
            algorithms = st.multiselect("Sorting algorithms", list(SORTS), default=list(SORTS))
            quadratic_limit = st.number_input("Bubble/Insertion maximum size", min_value=0, max_value=5_000, value=1_000, step=100)
            st.caption("Bubble Sort and Insertion Sort above this limit are marked skipped by the benchmark engine.")
            submitted = st.form_submit_button("Run sorting benchmark", type="primary", disabled=not algorithms)
        else:
            algorithms = st.multiselect("Searching algorithms", list(SEARCHES), default=list(SEARCHES))
            st.caption("Searching experiments test beginning, middle, end, a reproducible random target, and a missing target. Binary Search input is sorted by the engine.")
            submitted = st.form_submit_button("Run searching benchmark", type="primary", disabled=not algorithms)

    if not submitted:
        return
    progress = st.progress(0, text="Preparing benchmark...")
    try:
        with st.status("Benchmark running", expanded=True) as status:
            if sorting:
                callback = lambda done, total, label: progress.progress(done / total if total else 1.0, text=label)
                with TemporaryDirectory(prefix="sorting-study-dashboard-") as temp:
                    rows = run_sorting_benchmarks(
                        sizes=[int(size)], repetitions=int(repetitions), quadratic_max_size=int(quadratic_limit),
                        output=Path(temp) / "sorting_results.csv", patterns=[pattern], algorithms=algorithms,
                        progress_callback=callback,
                    )
                target = RESULTS / "sorting_results.csv"
                _persist_selected_rows(target, rows, ["Algorithm", "Dataset Size", "Input Pattern"])
            else:
                callback = lambda done, total, label: progress.progress(done / total if total else 1.0, text=label)
                with TemporaryDirectory(prefix="searching-study-dashboard-") as temp:
                    rows = run_searching_benchmarks(
                        sizes=[int(size)], repetitions=int(repetitions), output=Path(temp) / "searching_results.csv",
                        algorithms=algorithms, progress_callback=callback,
                    )
                target = RESULTS / "searching_results.csv"
                _persist_selected_rows(target, rows, ["Algorithm", "Dataset Size", "Target Case"])
            progress.progress(1.0, text="Benchmark complete")
            status.update(label=f"Benchmark complete: {len(rows)} experiment rows", state="complete", expanded=False)
        st.session_state[f"latest_{kind}_rows"] = rows
        st.rerun()
    except Exception as exc:
        st.error(f"Benchmark failed: {type(exc).__name__}: {exc}")


def _show_overview(sorting: pd.DataFrame, searching: pd.DataFrame) -> None:
    st.title("Sorting & Searching Analytics")
    st.markdown("Explore benchmark measurements, compare algorithms, and run validated experiments.")
    all_rows = pd.concat([sorting, searching], ignore_index=True, sort=False)
    successful = pd.concat([successful_rows(sorting), successful_rows(searching)], ignore_index=True, sort=False)
    sizes = set()
    if "Dataset Size" in all_rows:
        sizes = set(pd.to_numeric(all_rows["Dataset Size"], errors="coerce").dropna().astype(int))
    fastest = "—"
    if not successful.empty and {"Algorithm", "Median Time (ms)"}.issubset(successful.columns):
        successful["Median Time (ms)"] = pd.to_numeric(successful["Median Time (ms)"], errors="coerce")
        by_algo = successful.dropna(subset=["Median Time (ms)"]).groupby("Algorithm")["Median Time (ms)"].median()
        if not by_algo.empty:
            fastest = str(by_algo.idxmin())
    cards = st.columns(4)
    cards[0].metric("Total algorithms", len(SORTS) + len(SEARCHES))
    cards[1].metric("Successful experiments", len(successful))
    cards[2].metric("Dataset sizes", len(sizes))
    cards[3].metric("Fastest measured algorithm", fastest)
    st.caption("Fastest median is a compact overview across recorded operations; sorting and searching are different tasks, so compare them within their dedicated pages.")
    left, right = st.columns(2)
    with left:
        st.subheader("Sorting at a glance")
        _sorting_chart(sorting, "overview-sort")
    with right:
        st.subheader("Searching at a glance")
        _searching_chart(searching, "overview-search")


def _show_visualizations() -> None:
    st.title("Performance Visualizations")
    st.markdown("Generated charts are read from `visualization/graphs/`. Regenerate them from the CLI or refresh this page after updating results.")
    if not GRAPHS.exists():
        st.info("The visualization/graphs directory has not been created yet.")
        return
    paths = sorted(GRAPHS.glob("*.png"))
    if not paths:
        st.info("No graph images are available yet. Generate benchmark results and graphs first.")
        return
    for path in paths:
        st.subheader(path.stem.replace("_", " ").title())
        st.image(str(path), width="stretch")


def _show_complexity() -> None:
    st.title("Complexity Analysis")
    st.markdown("### Theoretical time complexity")
    rows = [{"Algorithm": name, "Best": values[0], "Average": values[1], "Worst": values[2]}
            for name, values in SORT_COMPLEXITY.items()]
    rows.extend({"Algorithm": name, "Best": values[0], "Average": values[1], "Worst": values[2]}
                for name, values in SEARCH_COMPLEXITY.items())
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    st.info("Big-O describes expected growth in theory; it is not a measured result. See the comparison pages for actual CSV timings.")
    path = RESULTS / "performance_analysis.md"
    if path.exists():
        report = read_analysis(str(path), path.stat().st_mtime_ns)
        st.markdown("### Evidence-based report")
        st.markdown(report if report else "The analysis report is empty or could not be read.")
    else:
        st.warning("No analysis report found. Generate one from menu option 6 in the CLI, or run the analysis module.")


def _show_results_explorer(sorting: pd.DataFrame, searching: pd.DataFrame) -> None:
    st.title("Results Explorer")
    tab_sort, tab_search = st.tabs(["Sorting results", "Searching results"])
    with tab_sort:
        _explore_table(sorting, "sorting_results.csv", "sorting-download")
    with tab_search:
        _explore_table(searching, "searching_results.csv", "searching-download")


def _explore_table(frame: pd.DataFrame, filename: str, key: str) -> None:
    path = RESULTS / filename
    if frame.empty:
        st.info(f"{filename} is not available or contains no readable rows.")
        return
    options = sorted(frame["Status"].dropna().astype(str).unique()) if "Status" in frame else []
    selected = st.multiselect("Filter status", options, default=options, key=f"{key}-status")
    view = frame[frame["Status"].astype(str).isin(selected)] if "Status" in frame else frame
    st.dataframe(view, width="stretch", hide_index=True)
    _render_download("Sorting" if "sorting" in filename else "Searching", path, frame, key)


def main() -> None:
    st.set_page_config(page_title="Sorting & Searching Study", page_icon="📊", layout="wide", initial_sidebar_state="expanded")
    st.markdown("""
    <style>
    :root { color-scheme: dark; }
    html, body, [data-testid="stAppViewContainer"], .stApp {
        background: #0B1120 !important; color: #F8FAFC !important;
    }
    [data-testid="stHeader"] { background: rgba(11,17,32,.88); }
    [data-testid="stMain"] { color: #F8FAFC; }
    .block-container { max-width: 1500px; padding-top: 2.15rem; padding-bottom: 3rem; }
    [data-testid="stSidebar"] {
        background: #111827 !important; border-right: 1px solid #334155;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span { color: #CBD5E1 !important; }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 { color: #F8FAFC !important; }
    [data-testid="stSidebar"] [role="radio"] { color: #CBD5E1 !important; }
    [data-testid="stSidebar"] [role="radio"] p { color: #CBD5E1 !important; }
    [data-testid="stSidebar"] [role="radio"][aria-checked="true"] p { color: #F8FAFC !important; }
    h1, h2, h3, h4, h5, h6 { color: #F8FAFC !important; letter-spacing: -.025em; }
    p, li, [data-testid="stCaptionContainer"], [data-testid="stMarkdownContainer"] { color: #CBD5E1; }
    label, [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label,
    [data-testid="stMarkdownContainer"] strong { color: #F8FAFC !important; }
    small, .stCaption, [data-testid="stCaptionContainer"] p { color: #CBD5E1 !important; }
    [data-testid="stMetric"] {
        background: #1E293B; border: 1px solid #334155; padding: 1.05rem 1.2rem;
        border-radius: 16px; box-shadow: 0 10px 28px rgba(0,0,0,.16); min-height: 118px;
    }
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p,
    [data-testid="stMetricLabel"] label { color: #CBD5E1 !important; font-size: .88rem; }
    [data-testid="stMetricValue"], [data-testid="stMetricValue"] div { color: #F8FAFC !important; font-weight: 700; }
    [data-testid="stMetricDelta"] { color: #34D399 !important; }
    div[data-testid="stForm"], [data-testid="stExpander"] {
        background: #111827; border: 1px solid #334155; border-radius: 16px;
    }
    [data-testid="stTabs"] [role="tab"] { color: #CBD5E1 !important; }
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] { color: #22D3EE !important; }
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] { background: #22D3EE !important; }
    [data-baseweb="input"] input, [data-baseweb="textarea"] textarea,
    [data-testid="stNumberInput"] input, [data-testid="stTextInput"] input,
    [data-testid="stDateInput"] input {
        background: #111827 !important; color: #F8FAFC !important;
        border-color: #334155 !important; caret-color: #22D3EE !important;
    }
    [data-baseweb="select"] > div, [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
        background: #111827 !important; color: #F8FAFC !important; border-color: #334155 !important;
    }
    [data-baseweb="select"] *, [data-testid="stMultiSelect"] *,
    [data-testid="stSelectbox"] * { color: #F8FAFC; }
    [data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"],
    ul[role="listbox"] { background: #1E293B !important; color: #F8FAFC !important; }
    [role="option"] { color: #F8FAFC !important; }
    [role="option"]:hover, [role="option"][aria-selected="true"] {
        background: #334155 !important; color: #F8FAFC !important;
    }
    [data-baseweb="tag"] { background: #164E63 !important; color: #CFFAFE !important; border: 1px solid #22D3EE; }
    [data-baseweb="tag"] span { color: #CFFAFE !important; }
    input, textarea, [contenteditable="true"] { color: #F8FAFC !important; }
    input::placeholder, textarea::placeholder { color: #94A3B8 !important; opacity: 1; }
    input:focus, textarea:focus, [data-baseweb="select"] > div:focus-within {
        border-color: #22D3EE !important; box-shadow: 0 0 0 1px #22D3EE !important;
    }
    [data-testid="stButton"] button, [data-testid="stDownloadButton"] button {
        background: #1E293B; color: #F8FAFC !important; border: 1px solid #334155;
        border-radius: 10px; min-height: 2.65rem; font-weight: 600;
    }
    [data-testid="stButton"] button:hover, [data-testid="stDownloadButton"] button:hover {
        background: #26364A; border-color: #22D3EE; color: #F8FAFC !important;
    }
    [data-testid="stFormSubmitButton"] button[kind="primary"],
    [data-testid="stButton"] button[kind="primary"] {
        background: #22D3EE !important; border-color: #22D3EE !important;
        color: #0B1120 !important; font-weight: 700;
    }
    [data-testid="stFormSubmitButton"] button[kind="primary"] *,
    [data-testid="stButton"] button[kind="primary"] * { color: #0B1120 !important; }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        background: #1E293B; border: 1px solid #334155; border-radius: 12px; overflow: hidden;
    }
    [data-testid="stDataFrame"] *, [data-testid="stTable"] * { color: #F8FAFC; }
    [data-testid="stDataFrame"] th, [data-testid="stTable"] th {
        background: #111827 !important; color: #F8FAFC !important; font-weight: 700;
    }
    [data-testid="stDataFrame"] td, [data-testid="stTable"] td {
        background: #1E293B !important; color: #CBD5E1 !important; border-color: #334155 !important;
    }
    [data-testid="stAlert"] { background: #1E293B; color: #F8FAFC; border: 1px solid #334155; }
    [data-testid="stProgress"] > div > div { background: #22D3EE !important; }
    [data-testid="stStatusWidget"] { background: #1E293B; border: 1px solid #334155; border-radius: 12px; }
    hr { border-color: #334155 !important; }
    a { color: #22D3EE !important; }
    :focus-visible { outline: 2px solid #22D3EE !important; outline-offset: 2px; }
    @media (max-width: 760px) {
        .block-container { padding: 1.2rem 1rem 2rem; }
        [data-testid="stMetric"] { min-height: 100px; padding: .9rem; }
        [data-testid="stPlotlyChart"] { max-width: 100%; overflow-x: auto; }
    }
    </style>
    """, unsafe_allow_html=True)
    st.sidebar.markdown("## 📊 Algorithm Lab")
    st.sidebar.caption("Sorting & Searching Performance Study")
    page = st.sidebar.radio("Navigate", ["Overview", "Sorting Comparison", "Searching Comparison", "Benchmark Runner", "Performance Visualizations", "Complexity Analysis", "Results Explorer"])
    st.sidebar.divider()
    st.sidebar.caption("Measurements come from validated CSV benchmark runs. No results are simulated.")

    sorting = read_results("sorting_results.csv")
    searching = read_results("searching_results.csv")
    if page == "Overview":
        _show_overview(sorting, searching)
    elif page == "Sorting Comparison":
        st.title("Sorting Comparison")
        _sorting_chart(sorting, "sorting-page")
        _render_download("Sorting", RESULTS / "sorting_results.csv", sorting, "sorting-page-download")
    elif page == "Searching Comparison":
        st.title("Searching Comparison")
        _searching_chart(searching, "searching-page")
        _render_download("Searching", RESULTS / "searching_results.csv", searching, "search-page-download")
    elif page == "Benchmark Runner":
        st.title("Benchmark Runner")
        tab_sort, tab_search = st.tabs(["Sorting", "Searching"])
        with tab_sort:
            _benchmark_controls("sorting")
        with tab_search:
            _benchmark_controls("searching")
    elif page == "Performance Visualizations":
        _show_visualizations()
    elif page == "Complexity Analysis":
        _show_complexity()
    else:
        _show_results_explorer(sorting, searching)


if __name__ == "__main__":
    main()
