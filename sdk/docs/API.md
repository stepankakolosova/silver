# Public API

From 1.0.0, `unasked` follows semantic versioning for the names listed here: they will not
change incompatibly before 2.0.0. Everything else may change in any release.

The authoritative list is `unasked.__all__`.

## Stable

### The gate

| Name | What it is |
| --- | --- |
| `Agent(rules, budget, records, summons, grant, floor, speech, matters=None, assessor=None, clock=time.time, research_log=None)` | The gate. `propose(candidate) -> ProposalResult`, `step() -> State` (call every 20 to 50 ms while not idle), `user_turn()`, `say(intervention_id, utterance, audio=None) -> bool`, `end_exchange()`, `state`. |
| `State` | `IDLE`, `SUMMONING`, `SPEAKING`, `EXCHANGE_OPEN`. |
| `Candidate` | A possible reason to initiate, produced outside the SDK. Fields: `event_id`, `event_type`, `occasion`, `utterance`, `origin`, `attributes`, `matter_id`, `expires_at`, `still_valid`, `audio`. |
| `ProposalResult` | `status` (`summoned`, `deferred`, `silent`), `clause` (the requirement that decided), `intervention_id`. It never reports a grant, refusal or expiry. |
| `InterventionRecord` | The recorded basis of one intervention (3.1, 3.2). Has no outcome field, by design. |
| `StoreUnavailable` | Raised by stores; the agent turns it into silence (F.2). |

### The user's rules and limits

| Name | What it is |
| --- | --- |
| `RuleStore(path=None)` | Holds the user's rules and settings. `describe()`, `settings()`, `is_in_force(rule_id, version)`, `propose(rule)` (a system suggestion, inert until approved), `editor()`. |
| `UserRuleEditor` | The only way rules change: `set_settings`, `add`, `approve`, `modify`, `disable`, `revoke`. Give it to the user's settings UI and to nothing else (0.4). |
| `Rule` | One permission: `id`, `event_type`, `consequence`, `criteria`, `origins`, `category`, `reserved`. |
| `Criterion` | A value criterion the user wrote: `id`, `description`, `match`. |
| `Settings` | `budget_size`, `budget_period_s`, `summons_expiry_s` (no defaults: the user sets them), `deferral_threshold`, `exchange_idle_s`, `record_retention_s`, `budget_period_offset_s`. |

### State the SDK keeps

| Name | What it is |
| --- | --- |
| `BudgetManager(path=None)` | The budget and the permanent event ledger (4.1 to 4.9, 2.3). No reset, refill or raise. |
| `RecordStore(path=None)` | Intervention records for the user to read. |
| `MatterTracker`, `MatterStatus` | Rule 7: `observe(matter_id, turn)`, `mark_resolved`, `mark_unknown`. |

### Adapters

Four protocols in `unasked.adapters`. You implement them for your hardware or app; the SDK
calls them. Simulated versions for tests are in `unasked.sim`.

| Protocol | Methods | What it must guarantee |
| --- | --- | --- |
| `SummonsEmitter` | `emit(category, intervention_id, expires_in)` | One signal, no substance, no escalation (5.1, 5.8). Called exactly once per intervention. |
| `GrantRecognizer` | `arm(intervention_id)`, `poll() -> GrantSignal` | `GRANT` only for an affirmative act by the user (5.2 to 5.4). Raise `SummonsNotDelivered` if the summons never reached the user. Any other exception counts as being unable to hear an answer. |
| `FloorRecognizer` | `arm(intervention_id)`, `poll() -> FloorSignal` | `STOP`, `CLAIM`, `BACKCHANNEL`, `UNCERTAIN` or `NONE`. Everything except `NONE` and `BACKCHANNEL` makes the agent yield (6.2 to 6.5). |
| `SpeechOutput` | `start(utterance, audio, intervention_id)`, `is_speaking()`, `stop()` | `stop()` must stop. |

`GrantSignal` (`GRANT`, `REFUSE`, `NONE`), `FloorSignal` (`STOP`, `CLAIM`, `BACKCHANNEL`,
`UNCERTAIN`, `NONE`) and `SummonsNotDelivered` are stable.

### The research log

`Agent(research_log=callable)` receives a dict for each lifecycle event. The event names are
stable:

| Event | Meaning |
| --- | --- |
| `summons` | the SDK asked the emitter to knock |
| `grant` | the grant recogniser reported an affirmative act |
| `refusal` | the grant recogniser reported an explicit refusal |
| `expiry` | the wait ended with no answer, and the grant recogniser answered every poll. Only this counts as the person's silence |
| `delivery_attempted` | the utterance was handed to the output. Not evidence that anyone heard it |
| `spoken` | the output reported that it finished |
| `yield` | the agent stopped because of a stop, a claim or an inconclusive signal |
| `lapsed` | granted, but the basis or authorization no longer held |
| `revoked` | the authorization was withdrawn or changed mid-way |
| `technical_failure` | an adapter or store failed, the summons did not reach the user, or the grant recogniser could not hear for part of the wait. Never count this as the person's refusal or silence |

The log is write-only from the SDK's side. Nothing it receives may be fed back into candidate
generation or into any model (0.4, 2.4, 2.6, 6.9).

### Conformance

`Profile`, `P1` (`claim()`, `check_adapters(floor)`) and `REGISTRY` (all requirements of the
specification with where this SDK meets them). See `CONFORMANCE.md` and `TRACEABILITY.md`.

## Experimental

Importable, listed in `unasked.EXPERIMENTAL`, and outside the stability promise:

- `DeviceLink`, `LoopbackTransport`, `TcpTransport`, `load_wav_pcm`: a signed link to a worn output
  device. Tested only against a simulated device; no hardware is published yet.
- `Justifier`, `Decision`, `Verdict`: internals of the eligibility decision.
- `unasked.wire`: the message format of the device link.
