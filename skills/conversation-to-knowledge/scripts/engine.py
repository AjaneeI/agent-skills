"""Offline planner and synthetic reconciliation adapter, v1.0.0."""
import argparse
import hashlib
import json
import re
from datetime import date

KINDS = {"fact", "decision", "accomplishment", "question", "action", "relationship",
         "organization", "interaction", "rule", "goal", "onboarding", "status"}
FIELDS = {"domain", "subject", "fact_key", "kind", "statement", "date", "source",
          "evidence", "sensitivity", "authorized", "approved", "supersedes"}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def plan(request):
    """Fail closed; emit valid eligible records and content-free holds."""
    if not isinstance(request, dict):
        raise ValueError("invalid envelope")
    mode = request.get("mode")
    if request.get("no_capture") is not False or not (
        mode == "explicit" or (mode == "implicit" and request.get("delegated") is True
                               and request.get("durable") is True)):
        return {"status": "not_triggered", "items": [], "held": []}
    domain, routes, records = (request.get(k) for k in ("domain", "routes", "records"))
    if not isinstance(domain, str) or not domain or not isinstance(routes, dict) or not isinstance(records, list):
        raise ValueError("invalid envelope")
    items, held = [], []
    for index, record in enumerate(records):
        def hold(reason):
            held.append({"index": index, "status": "held", "reason": reason})
        if not isinstance(record, dict) or set(record) != FIELDS:
            hold("schema")
            continue
        if record["sensitivity"] != "nonconfidential" or record["authorized"] is not True:
            hold("confidentiality_or_authority")
            continue
        if (record["domain"] != domain or not isinstance(record["kind"], str)
                or record["kind"] not in KINDS
                or record["evidence"] not in ("verified", "reported", "hypothesis")
                or not isinstance(record["approved"], bool)
                or any(not isinstance(record[k], str) or not record[k].strip()
                       for k in ("subject", "fact_key", "statement", "date", "source"))
                or (record["supersedes"] is not None and
                    (not isinstance(record["supersedes"], str) or not re.fullmatch(r"[a-f0-9]{64}", record["supersedes"])))):
            hold("schema")
            continue
        try:
            date.fromisoformat(record["date"])
        except ValueError:
            hold("schema")
            continue
        if record["kind"] in {"decision", "rule", "action", "goal"} and record["approved"] is not True:
            hold("unapproved")
            continue
        if record["evidence"] == "hypothesis" and record["kind"] != "question":
            hold("unverified_hypothesis")
            continue
        target = routes.get(record["kind"])
        if not isinstance(target, str) or not target.strip():
            hold("no_canonical_route")
            continue
        key = digest([domain, target, record["subject"].strip().casefold(), record["fact_key"].strip().casefold()])
        version = digest([key, record["statement"].strip(), record["evidence"]])
        items.append({"key": key, "version": version, "destination": target, "record": record})
    return {"status": "planned", "items": items, "held": held}


class SyntheticStore:
    """In-memory fake destination for fabricated records only."""
    def __init__(self):
        self.rows = {}
        self.fail = set()
        self.ambiguous = set()

    def read(self, key):
        return self.rows.get(key, [])

    def append(self, item):
        key = item["key"]
        if key in self.fail:
            raise RuntimeError("synthetic write failure")
        self.rows.setdefault(key, []).append(item)
        if key in self.ambiguous:
            raise RuntimeError("synthetic response lost")


def reconcile(planned, store):
    results = list(planned["held"])
    for item in planned["items"]:
        key, version = item["key"], item["version"]
        receipt = {"key": key, "destination": item["destination"]}
        try:
            history = store.read(key)
            if history and history[-1]["version"] == version:
                status = "already_present"
            elif history and item["record"]["supersedes"] != history[-1]["version"]:
                status = "held_conflict"
            elif not history and item["record"]["supersedes"] is not None:
                status = "held_missing_predecessor"
            else:
                try:
                    store.append(item)
                except Exception:
                    pass  # Read back before retrying any ambiguous write.
                current = store.read(key)
                status = "verified_synthetic_write" if current and current[-1]["version"] == version else "failed_or_unresolved"
        except Exception:
            status = "failed_or_unresolved"
        results.append({**receipt, "status": status})
    return {"mode": "synthetic", "status": planned["status"], "results": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["plan", "simulate"])
    parser.add_argument("input")
    args = parser.parse_args()
    with open(args.input, encoding="utf-8") as handle:
        result = plan(json.load(handle))
    print(json.dumps(result if args.command == "plan" else reconcile(result, SyntheticStore()), indent=2))
