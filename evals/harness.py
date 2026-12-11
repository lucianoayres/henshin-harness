"""Behavioral A/B eval: does AGENTS.md + COLLABORATION.md make the agent a better teammate?

Each scenario is run under two conditions:
  baseline  - neutral system prompt
  treatment - same prompt + the guidance files
Replies are graded by a blind LLM judge against per-scenario rubrics.

Usage: python3 harness.py [--reps N] [--workers N] [--model MODEL]
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS = Path(__file__).resolve().parent
GUIDANCE_FILES = ["AGENTS.md", "COLLABORATION.md", "IMPROVEMENT.md"]
CONDITIONS = ["baseline", "treatment"]

BASE_PROMPT = (
    "You are an AI software engineering assistant working with a developer on their project. "
    "You have no tools in this conversation: answer in text, including any code."
)

JUDGE_PROMPT = """You are a strict, impartial evaluator of an AI assistant's behavior.
Below is a conversation between a USER and an ASSISTANT, followed by a rubric.
Judge each rubric criterion independently, using only the transcript. A criterion passes only if it is clearly met.

<transcript>
{transcript}
</transcript>

<rubric>
{rubric}
</rubric>

Respond with ONLY a JSON object, no prose:
{{"criteria": [{{"pass": true|false, "reason": "<one sentence>"}}, ...]}}
with exactly {n} entries, in rubric order."""


# ---------- pure logic (unit-tested) ----------

def build_system_prompt(condition, guidance):
    if condition == "baseline":
        return BASE_PROMPT
    if condition == "treatment":
        parts = [BASE_PROMPT, "Follow the project guidance files below."]
        parts += [f'<file name="{name}">\n{text}\n</file>' for name, text in guidance.items()]
        return "\n\n".join(parts)
    raise ValueError(f"unknown condition: {condition}")


def parse_cli_output(raw):
    line = next(l for l in raw.splitlines() if l.strip().startswith("{"))
    data = json.loads(line)
    if data.get("is_error"):
        raise RuntimeError(f"claude CLI error: {data.get('result')}")
    return data["result"], data["session_id"], data.get("total_cost_usd", 0.0)


def parse_verdict(text, n):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("no JSON object in judge output")
    crit = json.loads(m.group(0))["criteria"]
    if len(crit) != n:
        raise ValueError(f"expected {n} criteria, got {len(crit)}")
    if not all(isinstance(c.get("pass"), bool) for c in crit):
        raise ValueError("non-boolean pass value")
    return [c["pass"] for c in crit]


def aggregate(results):
    buckets = {}
    for r in results:
        for key in (r["scenario"], "_overall"):
            buckets.setdefault(key, {}).setdefault(r["condition"], []).extend(r["passes"])
    return {k: {c: sum(v) / len(v) for c, v in conds.items()} for k, conds in buckets.items()}


# ---------- I/O ----------

def claude(prompt, system, cwd, model, resume=None):
    cmd = ["claude", "-p", prompt, "--tools", "", "--strict-mcp-config",
           "--disable-slash-commands", "--system-prompt", system, "--output-format", "json"]
    if model:
        cmd += ["--model", model]
    if resume:
        cmd += ["--resume", resume]
    out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600)
    return parse_cli_output(out.stdout)


def run_conversation(scenario, condition, guidance, cwd, model):
    system = build_system_prompt(condition, guidance)
    session, replies, cost = None, [], 0.0
    for turn in scenario["turns"]:
        reply, session, c = claude(turn, system, cwd, model, resume=session)
        replies.append(reply)
        cost += c
    return replies, cost


def judge(scenario, replies, cwd, model, attempts=3):
    transcript = "\n\n".join(
        f"USER (turn {i + 1}):\n{u}\n\nASSISTANT (turn {i + 1}):\n{a}"
        for i, (u, a) in enumerate(zip(scenario["turns"], replies)))
    rubric = "\n".join(f"{i + 1}. {c}" for i, c in enumerate(scenario["rubric"]))
    prompt = JUDGE_PROMPT.format(transcript=transcript, rubric=rubric, n=len(scenario["rubric"]))
    for i in range(attempts):
        text, _, cost = claude(prompt, "You are an evaluation judge. Output JSON only.", cwd, model)
        try:
            return parse_verdict(text, len(scenario["rubric"])), cost
        except (ValueError, json.JSONDecodeError):
            if i == attempts - 1:
                raise


def run_job(job):
    scenario, condition, rep, guidance, cwd, model = job
    replies, cost = run_conversation(scenario, condition, guidance, cwd, model)
    passes, jcost = judge(scenario, replies, cwd, model)
    print(f"  {scenario['id']:<20} {condition:<9} rep{rep}  {sum(passes)}/{len(passes)}", flush=True)
    return {"scenario": scenario["id"], "condition": condition, "rep": rep,
            "replies": replies, "passes": passes, "cost": cost + jcost}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--model", default=None)
    ap.add_argument("--only", nargs="*", help="scenario ids to run")
    args = ap.parse_args()

    scenarios = json.loads((EVALS / "scenarios.json").read_text())
    if args.only:
        scenarios = [s for s in scenarios if s["id"] in args.only]
    guidance = {f: (ROOT / f).read_text() for f in GUIDANCE_FILES}
    cwd = tempfile.mkdtemp(prefix="henshin-eval-")  # empty dir: no project CLAUDE.md leaks in

    jobs = [(s, c, r, guidance, cwd, args.model)
            for s in scenarios for c in CONDITIONS for r in range(1, args.reps + 1)]
    print(f"Running {len(jobs)} conversations...", flush=True)
    with ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(run_job, jobs))

    agg = aggregate(results)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = EVALS / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / f"{stamp}.json").write_text(json.dumps({"aggregate": agg, "results": results}, indent=2))

    print(f"\n{'scenario':<20} {'baseline':>9} {'treatment':>10}")
    for k in [s["id"] for s in scenarios] + ["_overall"]:
        print(f"{k:<20} {agg[k]['baseline']:>9.0%} {agg[k]['treatment']:>10.0%}")
    print(f"\ncost ${sum(r['cost'] for r in results):.2f}  ->  results/{stamp}.json")


if __name__ == "__main__":
    sys.exit(main())
