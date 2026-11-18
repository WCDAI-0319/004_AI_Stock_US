"""Resolve a published runtime snapshot and check the actual bound Desktop turn."""
import argparse
import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import subprocess
import uuid

from tools.governance import ROOT, fields

SESSION_ROOT = Path.home() / ".codex" / "sessions"


def resolve_pinned(mapping, binding):
    work_class = binding["work_class"]
    requested = binding["requested_main_profile"]
    active = mapping["work_classes"].get(work_class, {}).get("profile")
    proposal = mapping.get("proposed_work_classes", {}).get(work_class)
    if requested not in {active, proposal} or requested not in mapping["profiles"]:
        raise ValueError("requested profile is absent from its published work class")
    profile = mapping["profiles"][requested]
    if work_class == "L6" or profile.get("sealed"):
        raise ValueError("sealed profile requires separate authorized execution")
    wanted = (binding["requested_main_model"], binding["requested_main_effort"])
    if wanted != (profile["model"], profile["reasoning"]):
        raise ValueError("task configuration must be an exact match to the pinned profile")
    return {"profile": requested, "model": profile["model"], "effort": profile["reasoning"]}


def observed_run(entries, thread, turn, config):
    origins = []
    contexts = []
    started = []
    for entry in entries:
        payload = entry.get("payload", {})
        if entry.get("type") == "session_meta" and payload.get("id") == thread:
            origins.append(payload)
        if payload.get("turn_id") != turn:
            continue
        if entry.get("type") == "turn_context":
            contexts.append(entry)
        elif entry.get("type") == "event_msg" and payload.get("type") == "task_started":
            started.append(entry)
    if not origins or not any(p.get("originator") == "Codex Desktop" for p in origins):
        raise ValueError("native Desktop session thread was not established")
    if not started or not contexts:
        raise ValueError("native start and same-turn context are both required")
    for context in contexts:
        payload = context["payload"]
        if payload.get("model") != config["model"]:
            raise ValueError("reported model does not match the pinned request")
        if payload.get("effort") != config["effort"]:
            raise ValueError("reported effort does not match the pinned request")
        settings = (payload.get("collaboration_mode") or {}).get("settings") or {}
        for key, expected in (("model", config["model"]), ("reasoning_effort", config["effort"])):
            if key in settings and settings[key] != expected:
                raise ValueError(f"contradictory native {key} settings")
    return {"thread_id": thread, "turn_id": turn, "model": config["model"], "effort": config["effort"],
            "provider": "Codex Desktop local rollout", "event": "turn_context",
            "started_at": started[0].get("timestamp"), "observed_at": contexts[-1].get("timestamp")}


def git_value(*arguments):
    return subprocess.check_output(["git", *arguments], cwd=ROOT, text=True, encoding="utf-8").strip()


def verify_dispatch(state_path, turn_id, session_root=SESSION_ROOT):
    binding = fields(state_path)
    state = fields(ROOT / "CENTRAL" / "CODEX_JOB_STATE.md")
    required = ("task_id", "native_thread_id", "native_turn_id", "runtime_mapping_blob_sha", "input_blob_sha",
                "accepted_input_blob_sha", "requested_main_profile", "requested_main_model", "requested_main_effort")
    if any(not binding.get(field) or binding[field] != state.get(field) for field in required):
        raise ValueError("task and central runtime bindings differ")
    if binding["status"] != "RUNNING" or binding["native_codex_started"] is not True or binding["writer_stopped"] is not False:
        raise ValueError("published task has no running original writer")
    thread = str(uuid.UUID(binding["native_thread_id"]))
    if thread != binding["native_thread_id_to_reuse"] or str(uuid.UUID(turn_id)) != binding["native_turn_id"]:
        raise ValueError("required original thread and native turn differ")
    blob = binding["accepted_input_blob_sha"]
    inputs = ("CENTRAL/CODEX_INPUT.md", f"RESULTS/{binding['task_id']}/INPUT.md")
    if blob != binding["input_blob_sha"] or any(git_value("hash-object", file) != blob for file in inputs):
        raise ValueError("accepted input differs from the current fixed INPUT")
    mapping_sha = binding["runtime_mapping_blob_sha"]
    if re.fullmatch(r"[0-9a-f]{40}", mapping_sha) is None:
        raise ValueError("runtime snapshot must be a Git blob SHA")
    mapping = json.loads(git_value("cat-file", "blob", mapping_sha))
    config = resolve_pinned(mapping, binding)
    paths = sorted(session_root.resolve().rglob(f"*{thread}*.jsonl"))
    if not paths:
        raise ValueError("original Desktop rollout file unavailable")
    for path in paths:
        with path.open(encoding="utf-8") as log:
            records = [json.loads(line) for line in log if '"session_meta"' in line[:180]
                       or (turn_id in line and ('"turn_context"' in line[:180] or '"task_started"' in line))]
        if not any(entry.get("payload", {}).get("turn_id") == turn_id for entry in records):
            continue
        observed = observed_run(records, thread, turn_id, config)
        return {"task_id": binding["task_id"], "input_blob": blob, "mapping_blob": mapping_sha,
                "requested": config, "observed": observed, "verified_at": datetime.now(timezone.utc).isoformat(),
                "host_log": path.name, "resolver_commit": git_value("rev-parse", "HEAD")}
    raise ValueError("exact native Desktop turn was absent from the original thread rollout")


def short_check():
    source = ROOT / "RESULTS/us-historical-database-leadership-selection-longrun-20261117/PAIRED_EFFECTS.csv"
    with source.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    values = {(r["period"], r["method"]): Decimal(r["net_proxy"]) for r in rows
              if r["period"] >= "2024Q1" and r["label"] == "MARK_CLOSE" and r["commission_bps"] == "25" and r["net_proxy"]}
    periods = sorted(p for p, m in values if m == "NEW_M1_B")
    wins = {b: sum(values[p, "NEW_M1_B"] > values[p, b] for p in periods) for b in ("SPY", "QQQ", "SMH")}
    sealed = [r for r in rows if r["period"] == "2025Q4" and r["method"] == "NEW_M1_B" and r["label"] == "NEXT_OPEN_EXIT"]
    if len(rows) != 728 or len(periods) != 8 or set(wins.values()) != {3} or len(sealed) != 2 or any(r["net_proxy"] for r in sealed):
        raise ValueError("published read-only acceptance case did not match its known result")
    return {"rows": len(rows), "quarters": len(periods), "wins": wins, "sealed_exit_rows": len(sealed),
            "published_input_sha256": hashlib.sha256(source.read_bytes()).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--turn-id", required=True)
    parser.add_argument("--short-check", action="store_true")
    args = parser.parse_args()
    try:
        receipt = verify_dispatch(args.state, args.turn_id)
        if args.short_check:
            receipt["short_check"] = short_check()
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"BLOCKED_NATIVE: {exc}\n")
    print(json.dumps(receipt, indent=2))
