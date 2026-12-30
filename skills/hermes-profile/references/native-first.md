# Native Hermes capabilities first

Use the installed version and target profile as source of truth. Start from Hermes' own `hermes-agent` skill if discoverable, official docs, installed skill list, and verified tool availability. Do not assume any catalog name or plugin is present in every release. Use `skills_list` / `skill_view` and `skill_manage` if available, otherwise verified CLI equivalents. Inspect official optional skills before installation. Native skill selection is contextual: do not activate all skills, preload all documents, or duplicate procedures.

| Need | Discover and prefer |
|---|---|
| Configure/extend Hermes | bundled hermes-agent; official hermes-agent-skill-authoring for relevant authored skills |
| Research and verification | grounded-citations; web_search/web_extract; domain skills when needed |
| Development | test-driven-development, systematic-debugging, requesting-code-review; codebase-inspection; optional subagent-driven-development when appropriate |
| Independent audit | requesting-code-review for code; qualified specialist and native delegate_task, not a new mandatory auditor |
| Parallel work and handoff | delegate_task; native Kanban/dispatcher and injected worker guidance where present; older kanban-worker/orchestrator skills only when discovered; verified profile-based delegation or external agent skills when needed |
| Memory and learning | memory, session search, skill_manage, native curator, approval and locks if supported |
| Recurring tasks | cronjob, gateway and native delivery controls; enable only agreed schedules |
| Knowledge | scoped sources and native search; optional llm-wiki if useful, no required notes/RAG app |
| Recovery and changes | native checkpoints/rollback when available; systematic-debugging; verified backup/restore |

For every relevant capability record source, installed version/evidence, required tools, disposition (enabled, deferred, unavailable, not applicable), and representative behavioral test in native_capabilities. Select and load existing skills before creating custom equivalents. Install only approved missing skills using `hermes skills inspect` and `hermes skills install` with verified source identifiers; use native update/audit/curator controls. Keep default skills unless owner explicitly removes them. Do not force restore modified bundled skills or bypass locks, scans, or approval. Profile distribution install is not a replacement for installing one skill.

A generated profile should contain a short verified standing instruction: "Before substantive work, discover applicable installed skills and follow the most relevant verified procedure; use native tools and authorized specialists, and create a new skill only for a genuine reusable gap. Do not repeatedly scan every catalog or stop routine work because an optional skill is absent." Place this in the actual loaded context, not only in this setup skill. Re-test after upgrades.

Official references (check installed version):
- https://hermesagent.com/docs/user-guide/features/skills
- https://hermesagent.com/docs/reference/skills-catalog
- https://hermesagent.com/docs/user-guide/features/delegation
- https://hermesagent.com/docs/user-guide/features/kanban
- https://hermesagent.com/docs/user-guide/features/memory
- https://hermesagent.com/docs/reference/profile-commands
- https://hermesagent.com/docs/user-guide/features/context-files
