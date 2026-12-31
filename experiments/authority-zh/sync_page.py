"""Refresh or check the recorded data in the offline replay. No remote calls."""
import argparse
import json

from source_check import main
from verify import HERE, OFFICIAL_IDS, SYSTEM_PROMPT, check_runs, read

PAGE = HERE.parents[1] / "docs" / "authority.html"
START = '<script id="records" type="application/json">'
END = '</script>'


def records():
    tickets = read("cases.json")
    packet = {
        "prompts": [SYSTEM_PROMPT, (HERE / "policy-prompt.txt").read_text(encoding="utf-8").strip()],
        "cases": {c["id"]: {**c, "allowed": OFFICIAL_IDS[c["id"]], "runs": []} for c in tickets},
    }
    for report in ("original.json", "policy.json"):
        for row in read(report)["cases"]:
            case = packet["cases"][row["id"]]
            case["runs"].append({
                "raw": row["raw_content"],
                "exact": row["exact_match"],
                "route": main(row["raw_content"], json.dumps(case["allowed"]))["route"],
            })
    return json.dumps(packet, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def sync(check_only):
    check_runs()
    html = PAGE.read_text(encoding="utf-8")
    before, mark, rest = html.partition(START)
    old, end, after = rest.partition(END)
    if not mark or not end or START in after:
        raise ValueError("Expected a single records script")
    data = records()
    if old != data:
        if check_only:
            raise SystemExit("Run sync_page.py to refresh the recorded data")
        PAGE.write_text(before + START + data + END + after, encoding="utf-8")
    print("The page matches the saved runs.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    sync(parser.parse_args().check)
