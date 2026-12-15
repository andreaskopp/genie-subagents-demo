"""Runs the README demo questions against the parent agent through the Agent mode API (beta) and records which
subagents were called and the final answer. Output: validation/agent_runs/<case>.md (ignored by Git)

Usage: uv run python -m validation.run_agent_demos [case_id ...]
Needs the agents deployed by scripts/deploy.sh and the workspace preview "Agent Mode APIs for Genie Agents".
"""

import functools
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

import config

OUT = Path(__file__).with_name("agent_runs")
w = config.workspace_client()
CASES = {
    "S1": ("Map our stores by 2026 year-to-date net sales", {"sales"}),
    "S2": ("Which suppliers had the worst on-time delivery in 2026? Show them on a world map", {"supply_chain"}),
    "S3": ("Are P1 support cases meeting the SLA target from our escalation playbook?", {"customer_experience"}),
    "S4": ("Does the holiday 2026 extended return window cover TrailPeak tents, and until when?", {"customer_experience"}),
    "S5": ("Which 10 stores had the highest employee turnover in 2026? Show them on a map", {"people"}),
    "S6": ("What was our marketing spend ROI last quarter?", set()),
    "M1": ("Why did Pacific Northwest sales drop in Q3 2026, and did the demand disappear or move online?",
           {"sales", "supply_chain", "customer_experience"}),
    "M2": ("How big is the TrailPeak tent problem, what caused it and what did it cost us?",
           {"customer_experience", "supply_chain", "sales"}),
    "M3": ("Do stores with high employee turnover have worse customer experience and sales performance?",
           {"people", "customer_experience", "sales"}),
    "M4": ("Where should we open our next store?", {"sales", "supply_chain"}),
    "M5": ("Are we ready for the holiday peak in the Mountain West?", {"supply_chain", "sales", "people"}),
    "M6": ("Give me an executive briefing for Q3 2026 with the top 3 issues and their root causes",
           {"sales", "supply_chain", "customer_experience", "people"}),
}


@functools.cache
def space_ids() -> dict:
    """IDs of the five deployed agents, read from the bundle with the settings of demo.env."""
    out = subprocess.run(["databricks", "bundle", "summary", "-t", "agents", "-o", "json"], cwd=OUT.parent.parent,
                         env=config.SETTINGS, capture_output=True, text=True, check=True).stdout
    return {key: r["id"] for key, r in json.loads(out)["resources"]["genie_spaces"].items()}


def ask(question: str) -> dict:
    ids = space_ids()
    names = {v: k for k, v in ids.items()}
    host = w.config.host.rstrip("/")
    headers = {**w.config.authenticate(), "Content-Type": "application/json"}
    body = {"model": "genie-agent", "stream": True,
            "input": [{"type": "message", "role": "user", "content": [{"type": "input_text", "text": question}]}]}
    t0 = time.time()
    r = requests.post(f"{host}/api/2.0/genie/agents/{ids['parent']}/responses", headers=headers, json=body,
                      stream=True, timeout=1500)
    r.raise_for_status()
    calls, answer = [], ""
    for line in r.iter_lines(decode_unicode=True):
        if not line or not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if data == "[DONE]":
            break
        try:
            ev = json.loads(data)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "response.output_item.done" and ev.get("item", {}).get("type") == "function_call":
            args = json.loads(ev["item"].get("arguments") or "{}")
            calls.append((names.get(args.get("agent_id"), args.get("agent_id") or ev["item"].get("name")),
                          args.get("question", "")))
        if ev.get("type") == "response.completed":
            for it in ev["response"].get("output", []):
                if it.get("type") == "message":
                    answer = "\n".join(c.get("text", "") for c in it.get("content", []))
    return {"seconds": round(time.time() - t0), "calls": calls, "answer": answer}


def run(case_id: str):
    q, expected = CASES[case_id]
    try:
        res = ask(q)
    except Exception as ex:  # noqa: BLE001
        return case_id, f"ERROR {ex}"
    called = {c[0] for c in res["calls"]}
    md = [f"# {case_id}: {q}", "", f"- Expected subagents: {sorted(expected) or 'none'}",
          f"- Called subagents: {sorted(called) or 'none'}", f"- Duration: {res['seconds']}s", "", "## Subagent questions"]
    md += [f"- **{a}**: {sq}" for a, sq in res["calls"]] or ["- (none)"]
    md += ["", "## Final answer", "", res["answer"]]
    OUT.mkdir(exist_ok=True)
    (OUT / f"{case_id}.md").write_text("\n".join(md))
    return case_id, f"{'OK  ' if expected <= called else 'DIFF'} called={sorted(called)} expected={sorted(expected)} {res['seconds']}s"


if __name__ == "__main__":
    ids = sys.argv[1:] or list(CASES)
    with ThreadPoolExecutor(4) as ex:
        for cid, status in ex.map(run, ids):
            print(cid, status)
