"""Read-only agent reuse decision guard for 004. Does not invoke an agent or change tasks."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEVELS = ROOT / "CENTRAL" / "AI_RUNTIME_LEVELS.json"


def route(work_class, agents, inventory_verified, spawn_reason=None, l6_user_approved=False):
    """Return decision and evidence, failing closed if identity or host status is unknown."""
    levels = json.loads(LEVELS.read_text(encoding="utf-8"))
    rule = levels["work_classes"].get(work_class)
    if not rule:
        return {"decision": "BLOCKED_NATIVE", "reason": "UNKNOWN_WORK_CLASS"}
    if work_class == "L6" and not l6_user_approved:
        return {"decision": "BLOCKED_NATIVE", "reason": "L6_USER_APPROVAL_REQUIRED"}
    profile = rule["profile"]
    wanted = levels["profiles"][profile]
    if not inventory_verified or not isinstance(agents, list):
        return {"decision": "BLOCKED_NATIVE", "reason": "AGENT_INVENTORY_UNVERIFIED"}
    inspected = []
    for a in agents:
        # No cross-project reuse; a model name alone is not a compatible identity.
        if not isinstance(a, dict) or not a.get("agent_id") or not a.get("status"):
            return {"decision": "BLOCKED_NATIVE", "reason": "AGENT_STATUS_OR_ID_UNKNOWN"}
        inspected.append({"agent_id": a["agent_id"], "status": a["status"]})
        if a["status"] not in ("idle", "completed", "running", "busy"):
            return {"decision": "BLOCKED_NATIVE", "reason": "AGENT_STATUS_UNKNOWN"}
        if a.get("project") != "004_AI_Stock_US":
            continue
        if a["status"] not in ("idle", "completed"):
            continue
        if not a.get("previous_result_saved") or not a.get("context_compatible") or not a.get("scope_compatible"):
            continue
        conf = a.get("requested_configuration")
        if not isinstance(conf, dict) or not all(k in conf for k in ("profile", "model", "reasoning")):
            return {"decision": "BLOCKED_NATIVE", "reason": "EXISTING_CONFIG_UNKNOWN"}
        if (conf["profile"], conf["model"], conf["reasoning"]) == (profile, wanted["model"], wanted["reasoning"]):
            return {"decision": "FOLLOWUP", "agent_id": a["agent_id"], "profile": profile, "inspected": inspected}
    if not spawn_reason or not spawn_reason.strip():
        return {"decision": "BLOCKED_NATIVE", "reason": "SPAWN_REASON_REQUIRED", "inspected": inspected}
    return {"decision": "SPAWN_ELIGIBLE_NOT_EXECUTED", "spawn_reason": spawn_reason, "profile": profile,
            "model": wanted["model"], "reasoning": wanted["reasoning"], "inspected": inspected}


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("evidence_json", type=Path, help="Existing agent inventory and scope evidence, not private credentials")
    args = p.parse_args()
    a = json.loads(args.evidence_json.read_text(encoding="utf-8"))
    result = route(a.get("work_class"), a.get("existing_agents"), a.get("inventory_verified", False),
                   a.get("spawn_reason"), a.get("l6_user_approved", False))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["decision"] != "BLOCKED_NATIVE" else 2)
