"""Refresh the README using measured run artifacts."""
import json
import re
from pathlib import Path

def make_chart(m, target):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    labels, values, ylabel = (["Gate 30", "Gate 40"], [m["retention_7"]["p_a"]*100,m["retention_7"]["p_b"]*100], "Day-seven retention (%)")
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.bar(labels, values, color="#256c90")
    ax.set_ylabel(ylabel)
    ax.tick_params(axis="x", labelrotation=15)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(target, dpi=140)
    plt.close(fig)



def update_section(text, marker, body):
    start, end = (f"<!-- {marker}:{edge} -->" for edge in ("START", "END"))
    if start not in text or end not in text:
        return text
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{start}\n{body.strip()}\n{end}{tail}"


def put_results(markdown, readme=Path("README.md")):
    if not readme.exists():
        return
    metrics = readme.parent / "results" / "metrics.json"
    s = readme.read_text(encoding="utf-8")
    detail = re.sub(r"^### (Results[^\n]*|Decision memo:[^\n]*)\n+", "", markdown.strip())
    detail = re.sub(r"^!\[[^\n]*\]\(results/[^\n]+\)\s*$", "", detail, flags=re.MULTILINE)
    if metrics.exists():
        m = json.loads(metrics.read_text(encoding="utf-8"))
        rows = [("Players", f"{sum(m['users'].values()):,}"), ("Sample-ratio p-value", f"{m['srm_p']:.4f}"), ("Gate 40 minus gate 30, day-seven retention", f"{100*m['retention_7']['diff']:+.2f} pp")]
        table = "| Metric | Value |\n|---|---:|\n" + "\n".join(f"| {key} | {value} |" for key, value in rows)
        s = update_section(s, "KEY", table)
        make_chart(m, metrics.parent / "retention.png")
    readme.write_text(update_section(s, "RESULTS", detail), encoding="utf-8")
