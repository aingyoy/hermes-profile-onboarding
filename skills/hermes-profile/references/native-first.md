# Native Hermes capabilities first

Use the installed version and target profile as source of truth. Start from Hermes' own `hermes-agent` skill if discoverable, official docs, installed skill list, and verified tool availability. Do not assume any catalog name or plugin is present in every release. Use `skills_list` / `skill_view` and `skill_manage` if available, otherwise verified CLI equivalents. Inspect official optional skills before installation. Native skill selection is contextual: do not activate all skills, preload all documents, or duplicate procedures.

| Need | Discover and prefer |
|---|---|
| Configure/extend Hermes | bundled hermes-agent; official hermes-agent-skill-authoring for relevant authored skills |
| Research and verification | grounded-citations; web_search/web_extract; domain skills when needed |
| Development | test-driven-development, systematic-debugging, requesting-code-review; codebase-inspection; optional subagent-driven-development when appropriate |
| Independent audit | requesting-code-review for code; sdlc-review for an actual Kanban review lane with the matching lifecycle; qualified specialist and native delegate_task, not a new mandatory auditor |
| Parallel work and handoff | delegate_task; native Kanban/dispatcher and injected worker guidance where present; older kanban-worker/orchestrator skills only when discovered; verified profile-based delegation or bundled codex / claude-code skills when their authorized CLI and account are available |
| Memory and learning | memory, session search, skill_manage, native curator, approval and locks if supported |
| Recurring tasks | cronjob, gateway and native delivery controls; enable only agreed schedules |
| Knowledge | scoped sources and native search; optional llm-wiki if useful, no required notes/RAG app |
| Recovery and changes | native checkpoints/rollback and doctor when available; systematic-debugging; verified backup/restore |

For every relevant capability record source, installed version/evidence, required tools, disposition (enabled, deferred, unavailable, not applicable), and representative behavioral test in native_capabilities. Select and load existing skills before creating custom equivalents. Install only approved missing skills using `hermes skills inspect` and `hermes skills install` with verified source identifiers; use native update/audit/curator controls. Keep default skills unless owner explicitly removes them. Do not force restore modified bundled skills or bypass locks, scans, or approval. Profile distribution install is not a replacement for installing one skill.

A generated profile should contain a short verified standing instruction: "Before substantive work, discover applicable installed skills and follow the most relevant verified procedure; use native tools and authorized specialists, and create a new skill only for a genuine reusable gap. Do not repeatedly scan every catalog or stop routine work because an optional skill is absent." Place this in the actual loaded context, not only in this setup skill. Re-test after upgrades.

## Paseo and mobile card delivery

Paseo can display a conversation without serving as a task dispatcher. Hermes internal delegation does not automatically create Paseo workspaces. If visible separate workers are requested for a work task, verify the current session exposes the intended Paseo creation and status tools, authorization, independent tasks, result collection and cancellation. A past creation or the presence of a provider does not prove current parallel execution. An interview belongs in one owner conversation.

- Verify the intended workspace, effective Hermes home, selected provider/model and authenticated owner in the actual session. Keep automatic routing and connected channels intact. If the session lacks clarify, compare the target launcher's new-session and resume behavior, disabled toolsets and the installed ACP adapter. A newer GitHub release does not establish which code this session loaded.
- Before a requested interview, check that the active surface supports the next card. A form, a single-choice permission adapter and a device that actually returns multiple choices have different capabilities. Verify multi-select and direct input when needed. Keep Skip separate from cancellation. Never treat an unrelated execution approval as an answer. If the surface cannot represent the question, pause that item without silently changing the selection mode.
- On an authorized live run, distinguish the outgoing card, display on the intended device, submitted result and committed state. A pending request alone proves only the first step. Reuse the existing conversation when possible. Do not create a recorded session or modify a provider during a review.

Official references (check installed version):
- https://hermesagent.com/docs/user-guide/features/skills
- https://hermesagent.com/docs/reference/skills-catalog
- https://hermesagent.com/docs/user-guide/features/delegation
- https://hermesagent.com/docs/user-guide/features/kanban
- https://hermesagent.com/docs/user-guide/features/memory
- https://hermesagent.com/docs/user-guide/profiles
- https://hermesagent.com/docs/reference/profile-commands
- https://hermesagent.com/docs/user-guide/features/context-files

For complex planning use native /plan where supported. For learned workflows prefer native /learn or skill_manage; for review use the existing curator lifecycle rather than a new mandatory polling service. Native Kanban review lane semantics take precedence when an artifact explicitly requires that lane; avoid adding another review queue. Consult https://hermesagent.com/docs/user-guide/features/curator and https://hermesagent.com/docs/reference/slash-commands for installed-version compatibility.

Record native_capabilities as described in apply.md. For enabled rows, test is the ID of an acceptance check in tests. Include observed version, source and tool availability in the referenced evidence. Required inventory IDs: skills (always), memory when enabled, learning when enabled, plus each enabled worker mode (transient, specialist, durable_queue, peer, external). Enabled rows must correspond to discovered capability and a planned representative test, not an unobserved claim of runtime PASS. If a mode is unavailable, keep it disabled and record its deferral; do not block unrelated scopes or install optional capabilities indiscriminately.

For clarify, inspect installed approval/clarify_gateway.py and TUI/gateway support. Current upstream resolves legacy clarify.timeout before agent.clarify_timeout; 0 or negative means unlimited. Prefer 0 when the owner requests unlimited waiting, verify the effective profile and actual new-card deadline; never change unrelated timeouts.
