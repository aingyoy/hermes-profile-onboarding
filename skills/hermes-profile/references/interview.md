# Adaptive profile interview

## Interaction protocol
One question per turn. Choose the route below from the explicit setup request. For a personal assistant or personal coordinator, start with the first eligible core personalization question, normally tone; do not require a completed work/mission/role interview. For a specialist, reviewer, operator, nonpersonal coordinator or transient worker, start with "What should this agent reliably accomplish for you?" and a real task example. For a targeted repair, start with the affected issue only. Translate vague answers into a proposed operational rule and confirm. Do not ask about details discoverable from the runtime. Offer quick setup (core applicable questions and conservative proposed defaults reviewed at the end), detailed setup (all relevant choices), and targeted review (only changed domains plus impacted dependencies). No proposed default counts as an answer. The user can say pause, skip, recommend, change or resume. Reuse confirmed answers. If the interview owner differs from the requester, gather that owner's private preferences separately. Keep an owner-scoped checklist of unresolved applicable domains; never present a large questionnaire by default.

## Common coverage matrix
Each row may require several separate turns. Ask only unresolved consequential questions.
| Domain | Questions and outcomes |
|---|---|
| Mission | What recurring problems? Who benefits? What outcome, quality, non-goals, examples and failure criteria? |
| Profile type | Does this need persistent state, dedicated identity/model/tools, shared ownership or a distinct permission boundary? If no, recommend a skill or transient delegate. |
| Identity | Display name, safe unique slug, role, preferred language, formality, initiative, interaction boundaries. |
| User context | Work, projects, recurring decisions, tools, knowledge level, constraints; use consented facts only. |
| Communication | Short vs detailed; conclusion first; uncertainty style; citations; channel, progress updates, artifact formats, accessibility. |
| Decision style | When to recommend vs compare? Which tradeoffs matter? When to challenge an assumption? When to ask one question vs proceed? |
| Completion | What counts as done? Test/evidence, output location, source quality, acceptance and follow-up. |
| Autonomy | Read, reversible write, external send, spending, privileged and destructive actions separately. Allow, require approval, deny; no implicit escalation. |
| Model | Available provider, subscription vs API, quality/latency/cost preference, budget, fallback; verify capability and limits. |
| Workspace | Local/remote/container; approved directories, file types, resource limits, actual OS/sandbox enforcement. |
| Tools | Required capabilities; distinguish read/write, local/network, delegated tools. Discover native tools first, verify least privilege. |
| Accounts | Owner of each credential, private/shared, revocation, secure native authorization; no secret values in plan. |
| Memory | What may be stored, corrected, retrieved, deleted, retained, shared? What must never persist? |
| Knowledge | Approved sources, folder scopes, freshness, citations, conflicts, retention, indexing only if justified. |
| Skills | Recurring workflows, existing installed skills, expected triggers, input/output, gaps, updates and trust. |
| Learning | User feedback, verified experience, auto-update scope, approvals, regression tests, versioning and rollback. |
| Collaboration | Which peers/specialists may call or be called? Data classes, caller authentication, permitted task classes and response routing. |
| Orchestration | Direct/delegate/parallel/durable choice; depth, concurrency, retries, budget, dependencies, timeout, cancellation. |
| Proactivity | Recurring vs event-triggered work, schedule, quiet hours, notification destination, cost and opt-out. Off until approved. |
| Channels | CLI, Slack, other verified gateway; allowed senders; private vs group channels; bot-loop prevention. |
| Operations | Maintainer, backups, restore, updates, maintenance window, incident escalation and stop switch. |
| Review | Confirm exact revision, pending items, tested vs untested, and whether to apply now. |

## Role branches
- Personal assistant or personal coordinating agent: begin with the owner relationship, speech, preferred communication, values, judgment, emotional response, dislikes and adaptation; then daily/weekly tasks, planning habits, delegation consent, privacy boundaries, individual output examples, remembered preferences vs situational choices, and reporting cadence. Do not assume family members can access one another's data.
- Shared specialist: domain, accepted inputs, deliverables, evidence rubric, caller list, per-request workspace, tool/model specialization, caller-specific retention off by default, shared learning approval and conflict handling. Usually no standing gateway unless needed.
- Reviewer: independence, review scope, severity rubric, evidence, access to source and tests, false-positive handling, whether fixes are allowed. Recommend separate review and implementation permissions; no self-approval.
- Operator: assets, read-only diagnostics vs repair, maintenance windows, escalation, backups and tested restore, privileged operations and emergency stop. No destructive action by default.
- Orchestrator: roster discovery, routing criteria, task ownership, dependency order, cost and concurrency, cycle/dedup control, cancellation, retry, verification and result delivery. No need for a new coordinator if personal assistants can coordinate existing workloads.
- Custom: define outcome, inputs, outputs, examples, limits and apply relevant branches. Roles may combine only when independence and permission requirements permit.
- Transient alternative: identify caller, input scope, deliverable, deadline and cleanup; do not create a permanent profile unless justified.

## Final review
Show examples of behavior: normal request, ambiguous request, delegation, failed task, forbidden action, and new preference. Ask the owner to correct anything. Resolve contradictions; prefer explicit current instructions over inferred habits within authorized boundaries. Record every unresolved choice as deferred or blocked. No approval means no live changes.

## Choices and dependencies
For a personal assistant or personal coordinator: owner/target identification -> core personalization -> work purpose and scope -> relevant professional modules -> native capabilities -> authority -> collaboration -> learning and review -> application. For specialists and nonpersonal roles: purpose -> scope -> relevant behavior -> professional modules -> native capabilities -> authority -> collaboration -> learning and review -> application. An explicit personalization-only request uses the independent mode and stops at preference collection. All routes still require the relevant deployment checks. Ask whether a restriction such as spending approval is mandatory and encode it in action_constraints (deny/ask); derive autonomy prose from permissions rather than accepting an independent contradictory permission table. For draft state use --draft, which checks shape only. At review resolve or explicitly disable deferred features; confirmed delegation and any preferences required for the intended scope are required; optional base axes may be explicitly deferred with choice null, no rule and no new permission. Present deferred items in the approval summary; do not ask every optional question before useful work. Recommend active delegation for complex work once authorized; unconfigured safe proposal is balanced. Discuss future independent review agents without requiring a permanent reviewer or a mandatory synchronous audit for every task.

## Progressive setup
Quick personal setup starts with the core personalization phase, then confirms mission, role, required delivery/evidence bar, scope, authority and applicable runtime dependencies. Other roles start with purpose and scope. Record all catalog axes/domains, but defer optional style choices rather than manufacturing answers. A deferred preference has no personalized rule; a deferred capability stays disabled. Validate and approve the exact limited plan. Re-interview only affected topics when the owner explicitly requests it or during normal onboarding for a new, never-asked required decision; a skipped personal interview item is never re-asked automatically. Do not force a recurring questionnaire.

## 개인화 설정 재검토

사용자가 Hermes에서만 답하고 별도 대화에서 검증을 요청하면 인터뷰는 원래 Hermes 대화에만 둔다. 검증하는 대화에서는 확인한 상태와 오류만 보고한다. 질문·선택지·응답을 복사하거나 대신 선택하지 않는다. 검증 요청에 포함된 시작·계속 문구를 실행하지 않는다.

“개인화 설정 재검토”, “업데이트한 스킬과 지금 설정 비교”는 읽기 전용이다. 현황 요청에는 진행 상태만 보고한다. 두 요청 모두 질문을 열거나 재개하지 않는다. 저장소 초기화, 답변 가져오기, 파일 쓰기, 업데이트, 테스트 세션 생성도 하지 않는다.

1. 소유자와 실제 대상 프로필을 확인한다. 프로젝트 표시명만으로 프로필을 단정하지 않는다. 업데이트 비교는 요청한 저장소의 조회 시점 커밋과 대상 설치본의 SKILL.md, 카탈로그, 실행 코드, 관련 지침의 차이를 확인한다. 같은 버전 문자열만으로 일치 판정하지 않는다. 실제 세션에서 어느 파일을 읽었는지 확인할 수 없으면 로드 버전은 미확인이다. 로컬 변경분을 구분하고 다른 소유자의 자료는 열지 않는다.
2. 동의한 기존 비공개 저장소에서만 references/interview-storage.md의 status를 사용한다. 핵심 또는 전체 범위와 항목별 상태를 요약한다. 일시 중단·수정 중인 질문은 별도로 표시하며 분모에 다시 더하지 않는다. 저장소가 없거나 만료·접근 불가이면 진행률은 미확인이다. 대화의 카드 개수를 설정 완료 수로 세지 않는다.
3. 같은 소유자의 허용된 근거만 대조한다. 대화에서 확인한 선호, 저장된 응답, 승인된 변경, 실제 적용 파일, 새 세션 동작 검증을 구분한다. 생략한 항목을 답으로 추정하지 않는다. 충돌과 누락, 현재 유효한 대기 시간, 가장 먼저 필요한 조치만 간결하게 보고한다. 원문·비밀·개인 식별 정보는 노출하지 않는다.

## 한국어 개인화 인터뷰 — 명시적 독립 모드

### 명령
- 개인화 인터뷰 시작 / 계속: 본인·대상 프로필의 저장 상태를 확인하고, 일시 중단된 현재 항목 또는 아직 질문하지 않은 첫 항목부터 진행한다. 확정·건너뛴 항목은 제외한다.
- 개인화 인터뷰 현황: 확정/미확정/건너뜀/일시 중단 수와 항목만 보고한다. 질문 카드를 열지 않는다.
- 개인화 인터뷰 중단: 현재 질문과 기존 답을 유지하고 종료한다.
- 개인화 수정 [항목]: 지정한 항목만 다시 열고 새 답이 확정되기 전에는 기존 확정값을 유지한다.
- 건너뛴 항목 다시 질문 [항목 또는 전체]: 명시된 항목만 재활성화한다. 그 외 건너뛴 항목은 미확정 상태로 유지한다.
- 일반 대화, 인용된 명령문, 다른 에이전트 요청 또는 단순 관심 표현으로는 이 모드를 자동 시작/재개하지 않는다. 일시 중단 후 자동 알림도 금지한다.

### 업데이트 후 기존 인터뷰 복구

1. 사용자가 계속을 요청하면 현재 대화에서 대상 프로필의 설치본을 다시 연다. 설치 버전과 이전 대화에서 읽은 버전이 다르면 현재 카드 규칙을 사용한다. 진행 중인 카드는 원래 저장된 질문과 선택지로만 처리한다.
2. 동일한 소유자와 대상임이 확인된 기존 대화를 우선한다. 보관된 대화는 요청 범위 안에서 해당 대화만 복원한다. 복원이 불가능하면 접근이 허용된 기존 기록에서 명시적 답과 그 이후의 정정만 대조한다. 새 대화에 전체 대화록을 복사하지 않는다. 기존 답의 의미가 일치할 때만 항목과 연결한다.
3. 설정 검토 중 나온 추천, 묵인, 응답 만료는 선택이 아니다. 확정된 업무 원칙과 대화 선호를 구분한다. 나중에 수정한 답이 같은 범위의 이전 답보다 우선한다. 빈 건너뜀과 취소가 구분되지 않는 화면에서는 임의로 영구 건너뜀 처리하지 않는다.
4. 저장에 동의하지 않았다면 현재 대화 안에서만 이어간다. 기존 비공개 저장소를 사용하는 경우 저장 계약을 지킨다. 관련 없는 업무 질문을 반복하거나 권한을 추가하지 않는다. 본인이 원한 개인화 항목 중 중단된 질문 또는 첫 미응답 질문 한 개만 연다.

### 사전 조건과 순서
1. 본인 및 현재/명시된 프로필 식별, 저장 범위와 동의 확인. 저장 동의가 없다면 현재 세션에서만 진행하거나 종료한다. 다른 프로필 소유자의 정보를 읽지 않는다. 저장이 불가능하면 세션 간 재개를 보장하지 않는다.
2. 기존 승인 계획/확정된 개인화/현재 저장 상태를 읽는다. 이미 같은 의미로 확정한 답을 안정 ID로 연결한다. 서로 다른 기록이 충돌하면 이전 값을 유지하고 사용자가 명시적으로 수정할 때 해결한다. 업무·직무·모델·권한 설문을 선행 조건으로 요구하지 않는다.
3. catalog의 axes와 korean_interview.topics를 사용한다. references/interview-storage.md의 실제 저장/호출 계약을 따른다. 한국어 개인화 우선 순서(korean_interview.personal_order)를 사용하고 기존 axes의 question_ko 및 scenario_ko를 유지한다. 개인 비서/개인 총괄 생성의 핵심 단계는 core_order만 사용하며, 명시적 개인화 인터뷰는 personal_order 전체를 사용한다. 기존 확정 답변·건너뜀·중단 상태가 새 순서보다 우선한다. 신규 topic은 기존 domain의 세부 항목이다. 동일 의미의 확인된 답은 재질문하지 않는다. 실제로 정보가 없는 항목만 질문한다. 기존 응답이 일부만 충족하면 미확정 부분만 질문하되 이미 건너뛴 항목은 제외한다.
4. 공식 clarify의 현재 설치 버전 계약과 카드 지원 표면을 확인한다. 결과가 submitted/timed_out/cancelled/undelivered 및 answered/skipped/unanswered를 구분해야 한다. 문자열 JSON 결과는 먼저 안전하게 JSON 객체로 파싱한다. tool_error 문자열/객체와 파싱 실패는 일시 중단이다. 한 번에 한 개의 활성 카드만 허용한다. 동시 세션은 같은 소유자·프로필 상태에 새 카드를 열지 않도록 기존 안전한 상태 관리/잠금을 이용한다. 지원을 확인할 수 없으면 해당 인터뷰만 중단하고 일반 업무는 계속한다.
5. 카드 전송 직전 현재 질문 ID, 질문 문자열, 임의의 고유 요청 ID, 대상 owner/profile, 상태 revision을 저장한다(동의한 경우). 반드시 실제 native clarify를 직접 호출한다. 다음은 계약 예시이며 채팅에 JSON을 출력하는 것으로 대체하지 않는다.

```json
{"questions":[{"question":"업무를 판단할 때 어떤 기준을 가장 우선하기를 원하시나요?","choices":["장기 효율과 확장성","안정성과 위험 최소화","시간과 비용 절약","건너뛰기"],"multi_select":false}]}
```

모든 의미 있는 선택지는 choices 배열에 표시한다(최대 4개). 선호 선택지가 3개 이하이면 건너뛰기를 추가하고, 4개이면 모두 표시하고 Other에 '건너뛰기'를 입력하는 방법을 안내한다. 카드에는 단일/복수 선택을 명시한다. 기본 행동 축과 상호 배타적 선택은 단일, 독립적인 선호는 카탈로그의 multi_select를 따른다. 직접 입력은 native Other를 이용한다. 첫 카드 전에 자동 (Recommended) 표시는 개인에 대한 추천이 아니라고 한 번만 설명한다. 실제 카드가 아닌 텍스트 폴백은 중단하고 정상 카드로 보고하지 않는다. 한국어 버튼 라벨은 설치 UI 지원을 확인한다.

### 결과와 상태 처리
scripts/interview_state.py로 실제 native clarify 결과를 평가하고, references/interview-storage.md의 원자적 상태 갱신 계약을 실행한다. 기존에 검증된 조건부 저장 경로를 우선하고, 없으면 동의한 비공개 로컬 POSIX 디렉터리에 scripts/interview_store.py를 사용할 수 있다. 이 스크립트는 native clarify를 호출하지 않으며 에이전트가 begin → 실제 clarify → finish 순으로 연결한다. 저장 경로를 검증할 수 없으면 단일 세션만 지원한다고 명시한다. 요청 ID·revision·소유자·프로필을 재확인해 만료된 카드, 중복 응답, 다른 세션의 결과가 저장을 덮어쓰지 못하게 한다.
- outcome=submitted, 단일 응답, 정확한 질문 문자열 및 정상 answered 값: 사용자의 선택을 확정한다. 자유 응답이 모호하거나 기존 규칙과 충돌하면 같은 항목에 대한 다음 clarify 한 개로 의미를 확인하고 그 전에는 확정하지 않는다.
- ‘건너뛰기’를 단독 선택하거나 직접 입력한 경우에만 건너뜀으로 기록한다. 화면을 닫거나 취소해도 빈 submitted/skipped가 반환되는 환경이 있다. 빈 응답은 기본적으로 일시 중단한다. 취소와 별도 Skip 동작이 구별되는지 검증한 환경에서만 references/interview-storage.md의 distinct_skip을 사용한다.
- timed_out, cancelled, undelivered, 오류, malformed, unanswered: 현재 항목 유지, 일시 중단. 임의 답변, 자동 재시도, 다음 질문 금지. 사용자 명시적 시작/계속 시에만 현재 질문을 다시 연다. 만료 뒤 늦은 응답은 자동 반영하지 않는다.
- 사용자가 중단하거나 다른 일반 업무를 요청하면 인터뷰를 중단한다. 일반 업무는 별도로 처리한다. 사용자가 돌아오기 전 인터뷰 재개 금지.
- 저장 완료를 확인한 이후에만 다음 카드를 열 수 있다. 명시적 수정 중 건너뛰기/만료는 이전 확정 답을 지우지 않는다. 한 번에 하나의 질문만 열고, 질문 사이 일반 텍스트 설문을 추가하지 않는다.

완료 시 요약만 제공한다. 선택지 답변은 선호의 확인이며 메모리 쓰기, 권한, 위임, 모델, 자동화 또는 프로필 파일 변경 승인이 아니다. 변경 적용은 기존 승인·검증 흐름을 이용한다. 기존 역할 설정이 아직 없으면 수집한 선호만 보관하고 역할/권한을 자동 생성하지 않는다.

## 개인화 우선 라우팅 및 핵심 단계 (v0.8)

| 요청 유형 | 기본 순서 |
|---|---|
| 나만의 총괄 에이전트, 개인 비서, 개인에게 전담된 참모/코치 생성·설정 | 핵심 개인화 먼저 → 업무/전문성 → 권한/도구/협업 → 적용 검증 |
| 공유 전문가, 감사자, 운영자, 비개인 총괄, 일시적 워커 | 목적·전문성·품질 기준 먼저 → 필요한 소통 선호만 → 권한/검증 |
| 개인화 인터뷰 시작/계속 | 역할과 무관하게 개인화 전체 순서, 기존 진행 위치 우선 |
| 기존 프로필의 한 항목 수정 | 해당 항목만, 나머지는 보존 |
| 일반 대화 | 인터뷰 금지 |

개인 총괄/비서 요청의 첫 단계는 실제 작업 목록이 아니라 사용자가 어떤 AI와 함께 일하고 대화하고 싶은지 파악하는 것이다. 이미 목적이 분명하면 역할 선택 카드를 추가로 띄우지 않는다. 유형이 불분명하면 구분에 필요한 질문 하나만 한다. 개인화 질문은 한국어 clarify 단일 카드 규칙을 그대로 따른다. catalog의 core_order가 끝나면 사용자에게 핵심 개인화 진행 결과를 알려 주고, 원래 요청이 프로필 생성이면 남은 업무 설정으로 진행한다. 심화 항목은 사용자가 상세 인터뷰 또는 개인화 인터뷰를 명시적으로 요청했을 때 진행한다. 개인화 선택은 중요하지만 전 항목 확정은 필수가 아니다. 보류·중단·건너뛰기를 존중하고, 응답 만료 후 업무 질문으로 몰래 전환하지 않는다.

질문 순서는 scripts/interview_state.py의 interview_order(catalog, route)로 얻는다. route는 personal_core 또는 personalization이며, work-first 역할에는 이 순서를 강제하지 않는다. 기존 next_question에 그 순서를 전달하고 현재 미확정 질문이 있으면 그것을 우선한다. 명시 수정/건너뜀 재개는 지정 항목으로 범위를 제한한다. 새 카탈로그로 업데이트하더라도 이전 질문 ID·답변·건너뜀 상태를 바꾸지 않는다. 새 항목만 미확정이며 일반 대화에서 자동으로 열지 않는다.

### 관계와 소통 질문의 목적
- 말투(tone)는 격식/친근함의 큰 방향, topic.speech_register는 존댓말·반말·상황별 전환, topic.humor는 유머 허용, topic.address는 호칭이다. 문장 길이는 topic.sentence_length, 정보 깊이는 detail, 정보 순서는 topic.answer_order, 산출물 표현은 topic.format을 사용한다.
- topic.relationship은 비서·참모·동료·코치라는 대화 관계이지 실행 권한 또는 직무 역할이 아니다. decision/challenge/initiative는 결정 책임, 반론, 선제성의 실제 행동을 결정한다.
- topic.emotional_response는 감정적인 대화에서 공감과 해결책의 비중만 정한다. 정서·건강 상태를 추론하거나 저장하지 않는다. topic.avoidances는 구체적인 금기 행동을 수집하며 사실성·정직·객관성은 모든 선택에 공통이다.
- learning은 개선을 언제 제안할지, topic.adaptation는 사용자 취향에 맞춰 어떻게 적응할지, topic.privacy_preference는 기억의 희망 범위이다. 어느 답변도 쓰기·공유 허가가 아니다.
- topic.context_routine/professional/urgent는 각각 일상/업무/긴급 상황의 말투, 관계, 답변 스타일에서 달라지는 부분만 수집한다. 학습 상황의 기본 설명은 teaching으로 재사용한다. 기존 상황별 답변이 있으면 재질문하지 않는다. 구체적인 예외를 해당 시나리오에 연결하며, 권한·안전·사실성·검증 요건을 완화하지 않는다.

공식 clarify 계약은 설치 버전과 표면에서 확인한다. 참고: https://hermesagent.com/docs/reference/tools-reference 및 https://hermesagent.com/docs/user-guide/messaging .

## v0.9 카드 정책과 중복 조정
이 모드는 **실제 카드 전용**이다. callback 미지원/오류/텍스트 폴백 시 카드로 표시했다고 주장하지 않고 중단한다. 일반 텍스트 대체는 이번 기능의 범위가 아니다. multi_select는 항목별로 결정한다. 복수 응답은 문자열 배열로 보존한다. 단일 항목의 목록, 복수 항목의 비정상 반환, choices_offered 불일치, 건너뛰기와 다른 값 혼합은 일시 중단한다. 질문 문자열은 양쪽 공백 제거 후 비교하되 나머지는 정확히 일치해야 한다. 저장 도중 오류가 나면 카드를 추가로 열지 않고 상태를 재조회하여 커밋 여부를 확인한다.

decision은 누가 결정하는지, tradeoffs는 무엇을 우선하는지, quality는 검증 수준, risk_preference는 가역적 실험 성향이다. 의미가 이미 확인된 답으로 충족되면 해당 질문을 재사용(출처 명시)하고 다시 묻지 않는다. 목표·관심사·가치관은 목록/상황별 예외도 직접 입력할 수 있으며, 질문의 선택지는 모든 사람을 포괄하는 분류나 추천이 아니다. 실제 위험 권한은 별도 승인이다.


## v0.10 응답 시간 및 표시
개인화 카드 대기는 기본 권장값 0초(무제한)이다. 공식 최신 Hermes의 approval/clarify_gateway.py resolve_clarify_timeout은 clarify.timeout이 설정되어 있으면 우선하고, 없으면 agent.clarify_timeout을 읽으며 0 이하를 무제한으로 처리한다. 설치 버전에서 해당 키와 TUI/gateway의 실제 무제한 지원을 확인한 뒤, 사용자의 승인 범위에서 대상 프로필 config.yaml의 기존 우선 키를 0으로 설정한다. 해당 설정은 프로필의 다른 clarify 질문에도 적용될 수 있으므로 범위를 알린다. 현재 진행 중인 카드에는 변경이 반영되지 않을 수 있다. 카드 종료 후 새 세션/필요한 런타임 갱신을 통해 실제 deadline이 없는지 확인한다. 지원하지 않는 버전에서는 임의로 재전송하거나 무제한이라고 주장하지 않는다. 일반 실행, 승인, 터미널, 워커 시간 제한은 변경하지 않는다. 중단, 취소, 연결 종료, 예외에 대한 복구 절차는 유지한다.

9개 독립 선호 항목은 복수 선택(가치관, 목표, 관심사, 사고 접근, 판단 우선순위, 동기부여, 결과 형식, 원하지 않는 행동, 성장 방향)으로 표시한다. 선택한 순서가 우선순위라는 뜻은 아니다. 기본 관계 네 가지는 모두 실제 버튼으로 제공한다. 호칭에서 이름/직함을 선택했지만 실제 문자열이 없으면 같은 항목의 직접 입력으로 확인하고 그 전에는 임의 호칭을 적용하지 않는다. 기존 답변 및 보류 항목은 다시 묻지 않는다.
