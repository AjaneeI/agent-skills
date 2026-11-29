"""Synthetic deterministic contract tests; never contact a real destination."""
import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / "skills/conversation-to-knowledge/scripts/engine.py"
spec = importlib.util.spec_from_file_location("engine", path)
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)


def record(**changes):
    base = dict(domain="aurora", subject="fictional widget", fact_key="completion",
                kind="accomplishment", statement="Prototype finished", date="2026-11-29",
                source="synthetic-turn-1", evidence="reported", sensitivity="nonconfidential",
                authorized=True, approved=False, supersedes=None)
    return {**base, **changes}


def request(*records, **changes):
    base = dict(mode="explicit", delegated=False, durable=True, no_capture=False,
                domain="aurora", routes={"accomplishment": "wins", "action": "tasks",
                "decision": "decisions", "question": "questions", "fact": "facts",
                "relationship": "relationships", "rule": "rules"}, records=list(records))
    return {**base, **changes}


class EngineTests(unittest.TestCase):
    def test_explicit(self):
        self.assertEqual(engine.plan(request(record()))["status"], "planned")

    def test_implicit(self):
        self.assertEqual(len(engine.plan(request(record(), mode="implicit", delegated=True))["items"]), 1)

    def test_unwanted_trigger(self):
        for change in (dict(mode="none"), dict(mode="implicit"), dict(mode="implicit", delegated=True, durable=False),
                       dict(no_capture=True), dict(no_capture=None)):
            with self.subTest(change=change):
                self.assertEqual(engine.plan(request(record(), **change))["status"], "not_triggered")

    def test_routing(self):
        kinds = {"accomplishment": "wins", "action": "tasks", "decision": "decisions",
                 "question": "questions", "fact": "facts", "relationship": "relationships", "rule": "rules"}
        for kind, target in kinds.items():
            with self.subTest(kind=kind):
                self.assertEqual(engine.plan(request(record(kind=kind, approved=True)))["items"][0]["destination"], target)

    def test_missing_route_and_domain_mismatch(self):
        result = engine.plan(request(record(kind="organization"), record(domain="other")))
        self.assertEqual([x["reason"] for x in result["held"]], ["no_canonical_route", "schema"])

    def test_schema_validation(self):
        for change in (dict(date="invalid"), dict(statement=""), dict(kind=[]), dict(approved="yes"),
                       dict(supersedes="invalid"), dict(source=None)):
            with self.subTest(change=change):
                self.assertEqual(engine.plan(request(record(**change)))["held"][0]["reason"], "schema")

    def test_confidentiality(self):
        for change in (dict(sensitivity="unknown"), dict(sensitivity="sensitive"), dict(authorized=False)):
            result = engine.plan(request(record(statement="FICTIONAL_SECRET", **change)))
            self.assertEqual(result["items"], [])
            self.assertNotIn("FICTIONAL_SECRET", str(result))

    def test_approval_and_hypothesis(self):
        result = engine.plan(request(record(kind="decision"), record(evidence="hypothesis")))
        self.assertEqual([x["reason"] for x in result["held"]], ["unapproved", "unverified_hypothesis"])

    def test_idempotency(self):
        store = engine.SyntheticStore()
        planned = engine.plan(request(record(), record(source="synthetic-turn-2")))
        first = engine.reconcile(planned, store)
        second = engine.reconcile(planned, store)
        self.assertEqual([r["status"] for r in first["results"]], ["verified_synthetic_write", "already_present"])
        self.assertTrue(all(r["status"] == "already_present" for r in second["results"]))
        self.assertEqual(len(next(iter(store.rows.values()))), 1)

    def test_reconciliation(self):
        store = engine.SyntheticStore()
        first = engine.plan(request(record()))
        engine.reconcile(first, store)
        changed = engine.plan(request(record(statement="Prototype revised")))
        self.assertEqual(engine.reconcile(changed, store)["results"][0]["status"], "held_conflict")
        corrected = engine.plan(request(record(statement="Prototype revised", supersedes=first["items"][0]["version"])))
        self.assertEqual(engine.reconcile(corrected, store)["results"][0]["status"], "verified_synthetic_write")
        self.assertEqual(len(next(iter(store.rows.values()))), 2)

    def test_failed_write_and_partial_success(self):
        store = engine.SyntheticStore()
        planned = engine.plan(request(record(), record(fact_key="other")))
        store.fail.add(planned["items"][0]["key"])
        self.assertEqual([r["status"] for r in engine.reconcile(planned, store)["results"]],
                         ["failed_or_unresolved", "verified_synthetic_write"])

    def test_ambiguous_write(self):
        store = engine.SyntheticStore()
        planned = engine.plan(request(record()))
        store.ambiguous.add(planned["items"][0]["key"])
        self.assertEqual(engine.reconcile(planned, store)["results"][0]["status"], "verified_synthetic_write")
        self.assertEqual(engine.reconcile(planned, store)["results"][0]["status"], "already_present")
        self.assertEqual(len(next(iter(store.rows.values()))), 1)


if __name__ == "__main__":
    unittest.main()
