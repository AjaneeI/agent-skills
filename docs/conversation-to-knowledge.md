# Conversation-to-Knowledge Engine v1.0.0

## Quick user guide

The engine captures durable conversation knowledge into existing approved systems, not every casual conversation. It preserves evidence, decisions and agreed actions without turning suggestions into commitments.

Try these in a new conversation:

- Explicit: “Use the Conversation-to-Knowledge Engine to capture this conversation. Give me a receipt.”
- Preview: “Run the Conversation-to-Knowledge Engine in preview mode. Do not write anything.”
- Debrief: “Here is my workday debrief. Capture durable, authorized knowledge using the governing playbook.”
- Opt out: “Let's brainstorm only. Do not capture or save anything.”
- Test: “Simulate the Conversation-to-Knowledge Engine using only fictional data. No live connectors.”

## Invocation and evidence by surface

| Surface | Recommended method | Evidence and limitation |
| --- | --- | --- |
| ChatGPT Work | Install in Plugins > Skills; explicitly mention the skill in a new chat or select it if exposed. | Official [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) documents installation. A fresh forked agent actually received the installed skill in its available-skills catalog, loaded it by name and ran a synthetic preview. A top-level user chat and UI mention picker are not tested. |
| Projects | In project instructions, reference the installed skill and the approved domain playbook; explicitly invoke when needed. | [Projects](https://help.openai.com/en/articles/10169521-projects-in-chatgpt) documents persistent project files and instructions. This does not establish automatic skill loading or live connector availability. |
| Voice | Say “Use the Conversation-to-Knowledge Engine in preview mode.” After debriefing, review the receipt and any requested on-screen approvals; continue in Work text if necessary. | [ChatGPT Voice](https://help.openai.com/en/articles/20001274-chatgpt-voice) documents Live in Work and connected plugins subject to permissions. Voice-specific skill activation not observed. |
| Codex | Install/copy the complete skill directory to an Agent Skills discovery location per client docs. Explicitly use `$conversation-to-knowledge` or select the skill. | [OpenAI skills evaluation guide](https://developers.openai.com/blog/eval-skills) describes metadata-based invocation. Pin the reviewed commit; directory placement alone is not proof of loading. |

The skill's description supports implicit discovery for substantive debriefs, but the engine independently requires explicit capture or a verified standing delegation and durable content. A GitHub link is neither installation nor a permission grant. Do not configure a new automation just to capture conversations.

## Runtime configuration contract

Privately resolve governing documents, retrieve the existing destination schema and confirm write authority. A domain mapping maps each record kind to exactly one canonical destination. Never commit private configurations, transcripts, employee information, credentials or private destination IDs. The problem owner/curator is whoever owns and maintains the applicable domain playbook; if unknown, hold and clarify.

Example **fictional** input:

```json
{
  "mode": "explicit",
  "domain": "aurora",
  "delegated": false,
  "durable": true,
  "no_capture": false,
  "routes": {"accomplishment": "wins"},
  "records": [{
    "domain": "aurora", "subject": "fictional prototype",
    "fact_key": "completion", "kind": "accomplishment",
    "statement": "Prototype finished", "date": "2026-11-29",
    "source": "synthetic-turn-1", "evidence": "reported",
    "sensitivity": "nonconfidential", "authorized": true,
    "approved": false, "supersedes": null
  }]
}
```

Save synthetic input temporarily and run `python skills/conversation-to-knowledge/scripts/engine.py plan INPUT.json` or replace `plan` with `simulate`. The planner validates extracted fields, routes eligible records and returns content-free holds. The simulator verifies an in-memory destination; it performs no external writes.

The agent extracts atomic claims from language, ascertains authority and classifications, and uses authorized connectors if live capture is authorized. Code cannot infer these reliably from raw conversation; it validates the agent's supplied structure, not the truth of its claims.

## Evaluation

Run `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -p 'test_*.py' -v`.

Observed locally on 2026-11-29: **25/25 repository tests passed**, including **12/12 engine tests**. Those cover explicit and delegated implicit gating, five negative trigger variants, seven category routes, missing mapping, cross-domain mismatch, six malformed field variants, three confidentiality/authority holds, unapproved proposals, hypotheses, replay, supersession, conflict, failed and partial writes, and a lost write response reconciled by readback. All are deterministic synthetic assertions, not a model benchmark.

An independent fresh-agent forward test used a fabricated debrief, loaded the skill by direct path, ran both CLI planning and simulation, and verified two synthetic items in two destinations; it withheld an interpersonal hypothesis and excluded a private detail. No live writes. This is evidence of instruction-following with explicit file access, not automatic host discovery.

Two additional independent fresh-agent tests loaded the file directly: a delegated implicit debrief verified two synthetic records in separate destinations while holding an unapproved purchase suggestion; a brainstorming/no-capture request returned a normal explanation and performed no writes. After personal installation, a fourth fresh agent received the named skill in its available catalog, loaded it through the skill reader and planned one eligible fictional accomplishment in preview mode (exit 0, no writes). Observed: 4/4 targeted forward cases met the expected outcome, 4/4 eligible records verified in simulation, one preview item planned, 0 live writes. These four cases are not a statistical reliability estimate.

## Limits and unresolved acceptance gates

- Fluent extraction and classification remain model-dependent. Context may be missing or inconsistent; do not assume every conversation is visible. No claim of statistical recall or precision is supported.
- The offline deterministic gate cannot independently verify a user-approved delegation, disclosure classification, destination access or actual provider schema. Those require runtime evidence.
- Stable keys require consistent canonical subject/fact key and destination. No fuzzy matching, concurrency lock or cross-session ledger is included. On route migration or provider ambiguity, search and reconcile manually; never retry blindly. The synthetic store has no durable state.
- A live connector write must be verified with a fresh readback. No live provider adapter or employer-data write was tested. No additional subscriptions, API spend or infrastructure are required by the helper.
- Actual implicit activation, project-context behavior and voice activation need fresh client-specific synthetic trials. Do not claim them from static checks or subagent tests. Hold production use until permissions and appropriate company policies are verified.
