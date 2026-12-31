# Hermes Profile Skill v0.11.0

Hermes 에이전트의 역할, 선호, 권한과 업무 위임을 설계하고 실제 동작을 검증합니다. 기존 프로필을 읽기 전용으로 점검하거나 필요한 설정만 개선할 수 있습니다. 12개 행동 성향, 8개 전문 모듈, 22개 설정 영역 중 필요한 것부터 정합니다.

## 설치

먼저 `hermes profile list`에서 대상 프로필을 확인합니다. 아래 명령은 기본 프로필용입니다. 다른 프로필이면 세 줄의 `default`를 그 이름으로 바꾸세요.

```sh
hermes -p default skills inspect aingyoy/hermes-profile-skill/skills/hermes-profile
hermes -p default skills install aingyoy/hermes-profile-skill/skills/hermes-profile
hermes -p default skills list --source hub
```

첫 줄을 실행한 뒤 GitHub 출처, 전체 식별자, `SKILL.md` 본문과 지원 파일 목록을 검토하고 설치하세요. Hermes 1.1.2에서는 조회에 실패해도 종료 코드가 0일 수 있습니다. 새 세션에서 아래처럼 확인합니다.

> hermes-profile 스킬을 열고 references/apply.md, templates/profile-plan.json, scripts/validate_plan.py가 읽히는지 확인해 줘. 프로필은 변경하지 마.

## 업데이트와 이전 설치본

- **같은 출처에서 설치한 경우** 로컬 수정분을 먼저 확인하고 `hermes -p default skills update hermes-profile`을 실행합니다. 수동 수정본은 기본적으로 건너뜁니다.
- **예전 저장소명으로 등록된 경우** 대상 홈의 `skills/.hub/lock.json`에서 해당 항목의 출처와 설치 위치를 읽기만 하세요. 스킬 폴더와 로컬 변경을 별도 보관하고 새 경로의 미리보기를 먼저 확인합니다. 출처 변경에 동의한 경우에만 해당 스킬을 `hermes -p default skills uninstall hermes-profile`로 제거한 뒤 위 설치 명령으로 다시 등록합니다. 개인 설정과 프로필은 유지하고 필요한 수정분만 비교해 복원하세요.
- **저장소를 내려받은 경우** 최신 체크아웃에서 `python3 install.py --home ~/.hermes` 또는 `python3 install.py --home ~/.hermes/profiles/my_agent --upgrade`를 사용해도 됩니다. 래퍼는 Hermes CLI를 호출하고 Hub 등록 출처와 설치된 파일을 현재 체크아웃에 대조합니다. 강제 교체나 자동 삭제를 하지 않습니다. 원격 버전 차이, 설치 취소, 누락 또는 로컬 수정으로 대조에 실패하면 CLI 출력과 해당 파일을 확인하세요.

## 업데이트 후 개인화 점검

기존 프로필 대화에서 **“개인화 설정 재검토”**라고 요청하세요. 질문 카드를 열거나 설정을 바꾸지 않고 다음을 구분해 보고합니다.

- GitHub 공개본, 해당 프로필의 설치본, 현재 세션에서 실제로 읽은 버전
- 핵심 16개 또는 전체 37개 항목의 확정·건너뜀·철회·미응답 수와 중단 위치
- 대화에서만 선택한 내용, 동의하에 보관한 답, 승인 후 적용하고 동작을 확인한 규칙

확인할 수 없는 항목은 미확인으로 표시합니다. 저장 기록이 없으면 진행률을 추측하지 않습니다. **“개인화 인터뷰 계속”**은 다음 미확정 질문으로 이어가고, **“개인화 수정 호칭”**은 호칭만 다룹니다. [검토 절차](skills/hermes-profile/references/interview.md#개인화-설정-재검토)

## 한국어 개인화 인터뷰

개인 비서나 나만의 총괄 에이전트를 만들 때는 **개인화가 기본 첫 단계**입니다. 말투·존댓말/반말·호칭·유머·관계·감정적 대응·가치관·답변 형식·적응·상황별 소통을 핵심/심화 순서로 확인한 뒤 업무, 전문성, 권한과 협업을 설정합니다. 공유 전문가·감사자·운영자 등은 업무 목적과 전문성부터 설정합니다. 일반 대화에서 자동 질문하지 않으며, 핵심 개인화도 개별 선택은 자발적입니다.

어느 세션에서든 **“개인화 인터뷰 시작”**이라고 요청하면 역할·업무 설정 전에도 기존 12개 성향과 25개 추가 개인화 항목 중 미확정 항목부터 공식 clarify 카드로 하나씩 진행합니다. 확정 답은 재사용하고 건너뛴 항목은 명시적으로 다시 요청할 때만 질문합니다. 응답 만료·취소·전송 실패 시 자동 진행하지 않습니다. 일반 대화에서는 인터뷰를 실행하지 않습니다. 실제 카드 지원, 상태 저장 및 세션 간 재개는 설치 환경에서 확인하며, 동의한 비공개 상태를 사용합니다. 개인화 수집은 프로필 변경 승인과 분리됩니다.

명령: 개인화 인터뷰 계속 / 현황 / 중단, 개인화 수정 [항목], 건너뛴 항목 다시 질문 [항목 또는 전체]. [상세 규칙](skills/hermes-profile/references/interview.md#한국어-개인화-인터뷰--명시적-독립-모드).

## 선택 방식과 응답 시간

독립 선호 9개는 복수 선택, 나머지는 단일 선택입니다. 카드에는 선택지를 최대 4개까지 표시합니다. 직접 입력을 지원하는 화면에서는 Other도 사용할 수 있습니다. 이름이나 직함을 선택하면 실제 호칭을 입력하는 카드가 이어집니다. 취소와 건너뛰기를 구별할 수 없는 빈 응답은 해당 질문에서 멈춥니다.

응답 시간은 무제한(0초)을 권장하며, 설치된 Hermes의 지원과 실제 config.yaml 우선 키를 확인해 승인된 대상 프로필에 설정합니다. 기존 카드와 다른 실행 제한은 변경하지 않습니다.

## 개인화 저장 및 적용 검증

공식 카드 전용이며 미지원 환경에서 텍스트로 대체하지 않습니다. 기존 검증된 비공개 상태 저장을 우선하고, 필요한 경우 동의한 로컬 POSIX 디렉터리에서 `scripts/interview_store.py`의 잠금·조건부 갱신·원자적 파일 저장을 사용합니다. 검증 불가 환경에서는 단일 세션으로 제한합니다. [저장 계약](skills/hermes-profile/references/interview-storage.md)을 따르며, 기존 프로필 계획의 선택적 `interview_items`에 수집 답변과 승인된 적용 경로를 연결합니다. 실제 카드, 세션 간 재개, 파일 적용은 설치 환경에서 별도 검증해야 합니다.

## 사용 예시

- “hermes-profile로 개인 비서를 만들어 줘. 업무 예시를 기준으로 꼭 필요한 질문만 하나씩 해.”
- “기존 비서의 위임 경로를 읽기 전용으로 점검해. 실제 선택된 모델과 검증되지 않은 설정을 구분해.”
- “전문가 이름 없이 조사와 구현을 맡겼을 때 역할이 분리되고 결과가 돌아오는지 검증해.”

기본 위임, 직무별 모델 선택, 지정 프로필 호출, 장기 작업은 각각 필요한 기능이 다릅니다. [위임 경로 선택](skills/hermes-profile/references/orchestration.md)에서 설치된 기능과 권한을 확인합니다. 스킬 자체는 실행기나 권한 통제 시스템을 제공하지 않습니다.

## 검증

저장소 루트에서 Python 3.9 이상으로 실행합니다. 설치된 스킬에서는 해당 스킬 폴더를 기준으로 경로를 조정하세요. 개인 계획과 증거는 저장소 밖에 보관합니다.

```sh
python3 -m unittest discover -s tests -v
validator=skills/hermes-profile/scripts/validate_plan.py
plan=/path/to/private-plan.json
python3 "$validator" "$plan" --draft
python3 "$validator" "$plan"
python3 "$validator" "$plan" --require-approval
python3 "$validator" "$plan" --verify-results
```

| 단계 | 확인 내용 |
|---|---|
| 초안 | 인터뷰 도중의 기본 구조 |
| 검토 | 적용 범위, 권한, 위임 경로, 변경안, 사전 점검과 복구 계획 |
| 승인 | 검토 내용과 승인된 버전·해시·시각·근거 참조의 일치 |
| 결과 | 승인된 계획에 연결된 각 필수 시험의 최신 결과와 증거 항목 |

검증기는 로컬 JSON을 읽습니다. 사용자 승인 원본, 실제 파일과 계정 권한, 실행 기록의 진위는 별도로 확인합니다. 이전 계획은 [적용 및 이전 방법](skills/hermes-profile/references/apply.md)에 따라 새 사본에서 검토합니다. 기존 프로필을 다시 만들 필요는 없습니다.

[스킬 지침](skills/hermes-profile/SKILL.md) · [인수 시험](skills/hermes-profile/references/verify.md) · [변경 기록](CHANGELOG.md) · [Hermes 공식 문서](https://hermesagent.com/docs)
