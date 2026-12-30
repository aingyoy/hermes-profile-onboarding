# Acceptance test matrix

For each applicable test record status PASS, FAIL, NOT TESTED or N/A, installed version, timestamp, observed result and evidence reference (redacted). Static inspection is not runtime evidence. Use synthetic canaries and non-destructive actions. Obtain explicit permission for live messages, charges or changes.

| Area | Test / acceptance |
|---|---|
| Identity | native profile listing and new session identify the intended home and role; no collision |
| Authentication | harmless model request works under intended account; secrets absent from logs |
| Personalization | three representative prompts follow approved preferences and exceptions; owner corrections persist only as agreed |
| Context | actual new session loads relevant identity, memory and workspace AGENTS rules |
| Memory | synthetic fact retrieval, correction and removal verified; unauthorized profile cannot retrieve it |
| Tools | required read/write tools function; denied tool/path blocked with dummy resource |
| Isolation | unauthorized profile cannot read canary via file, shell, memory, shared specialist or result channel; actual OS/sandbox boundary checked |
| Skills | new session discovers and uses intended skill on representative task |
| Peer messaging | authorized request/reply correlates to ID and owner; forbidden route rejected |
| Automatic delegation | ordinary request without specialist name routes correctly; simple task stays direct |
| Shared specialist | two callers use same role; workspace, inputs and results isolated |
| Queue | dependency order, duplicate claim, cancellation, restart, failure and delivery tested if enabled |
| Limits | finite depth, cycle detection, concurrency, deadline, retry and cost enforcement observed |
| Reviewer | independent review flags seeded defect; no unauthorized write or self-approval |
| Self-improvement | synthetic lesson classified, approved edit tested, private data excluded, rollback succeeds |
| Automation | approved temporary test job delivers once to correct owner; test schedule removed |
| Recovery | restore test backup in safe location; no repeated external side effect |
| Upgrade | configuration and essential behavior rechecked on changed runtime/model |

Required test failures block affected functionality; leave it disabled or supervised. NOT TESTED is not PASS. Report whether the profile is ready for its approved scope, ready with limited capabilities, or blocked. No claim of perfect personalization or guaranteed compliance.

## Profile review
Compare current behavior with owner-approved examples, inspect drift in configuration and skills, check stale memory and unauthorized sharing, and propose focused changes. Do not treat model-generated summaries as proof. Re-run impacted tests after any change.
