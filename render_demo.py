#!/usr/bin/env python3
"""Render saved TraceTutor observations as a self-contained review page."""

import argparse
from html import escape
import json
from pathlib import Path

from trace_tutor import CASES_PATH


STYLE = """
:root{color-scheme:light;font:16px/1.55 system-ui,sans-serif;color:#132923;background:#f4f6f1}
*{box-sizing:border-box}body{margin:0}main{max-width:64rem;margin:auto;padding:clamp(1rem,4vw,3rem)}
h1{font-size:clamp(2.4rem,6vw,4rem);line-height:1;margin:0 0 .65rem}h2{font-size:1.35rem}
.lede{max-width:52rem;color:#394f46}.grid,.compare{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,13rem),1fr));gap:.7rem}
.metric,details{background:#fff;border:1px solid #cad6ce;border-radius:.6rem}
.metric{padding:.75rem 1rem}.metric strong{display:block;font-size:1.7rem}.metric span{color:#364d43}
details{margin:.55rem 0}summary{padding:.8rem 1rem;cursor:pointer}summary:focus-visible{outline:2px solid #106f54;outline-offset:2px}
summary span{font-weight:700;margin-right:.35rem}.pass{color:#186044}.miss{color:#9b3a23}
.case{padding:0 1rem 1rem}.case ul{padding-left:1.15rem}.case h3{font-size:1rem;margin:.75rem 0 .3rem}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2ee;padding:.65rem;border-radius:.35rem;margin:.2rem 0}
"""


def render_case(case, result):
    passed = result["exact_match"]
    status = '<span class="pass">Match</span>' if passed else '<span class="miss">Mismatch</span>'
    sources = "".join(
        f'<li><code>{escape(source["id"])}</code> {escape(source["text"])}</li>'
        for source in case["sources"]
    )
    evidence = f"<ul>{sources}</ul>" if sources else "<p>No excerpts were supplied.</p>"
    expected = escape(json.dumps(result["expected"], ensure_ascii=False, indent=2))
    observed = escape(result["raw_content"])
    question = escape(case["question"])
    return f"""<details{' open' if not passed else ''}>
  <summary>{status} {question}</summary>
  <div class="case">
    <h3>Evidence supplied to the model</h3>{evidence}
    <div class="compare">
      <section><h3>Model output</h3><pre>{observed}</pre></section>
      <section><h3>Expected output</h3><pre>{expected}</pre></section>
    </div>
  </div>
</details>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    cases = {case["id"]: case for case in json.loads(CASES_PATH.read_text(encoding="utf-8"))}
    labels = {
        "exact_match": "Fully correct",
        "citations_correct": "Exact citations",
        "answered_on_abstain": "Answered despite insufficient evidence",
    }
    metrics = ""
    for key, label in labels.items():
        summary = report["summary"][key]
        metrics += f'<div class="metric"><strong>{summary["count"]}/{summary["denominator"]}</strong><span>{label}</span></div>'

    model = escape(report["model"])
    count = len(report["cases"])
    records = "\n".join(render_case(cases[result["id"]], result) for result in report["cases"])
    document = f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>TraceTutor · Support answer review</title><style>{STYLE}</style></head>
<body><main>
<h1>TraceTutor</h1>
<p class="lede">Review evidence-grounded technical support answers. These are recorded responses from {model} on {count} fictional tickets. The local report shows the pre-competition evaluation workflow.</p>
<div class="grid" aria-label="Evaluation results">{metrics}</div>
<h2>Support tickets</h2>
{records}
</main></body></html>"""
    args.output.write_text(document, encoding="utf-8")


if __name__ == "__main__":
    main()
