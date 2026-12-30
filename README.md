# Hermes Profile Skill v0.5.0

범용 Hermes 프로필 설계·개인화·전문 업무·자율 협업 스킬. 12개 독립 행동 성향, 8개 전문 모듈, 22개 설정 영역을 상황별로 조합합니다. 기존 서버나 특정 모델에 종속되지 않습니다.

## 설치
Hermes 공식 설치 및 대상 프로필 초기화 후 해당 프로필에서:
```sh
hermes skills inspect aingyoy/hermes-profile-onboarding/hermes-profile
hermes skills install aingyoy/hermes-profile-onboarding/hermes-profile
```
공식 Skills Hub의 GitHub 식별자 방식입니다. 설치 버전에서 inspect 결과가 올바른 경로와 내용을 보여주는지 확인하세요. 저장소는 표준 tap 경로 `skills/hermes-profile/`를 사용합니다. 설치 후 새 세션에서 스킬 검색 및 참조 파일 로딩 확인이 필요합니다. `install.py --home <실제 프로필 홈>`는 같은 네이티브 CLI를 호출하는 선택적 래퍼이며 직접 복사하지 않습니다. 업데이트는 공식 방식 우선, 로컬 수정 검토 후 명시적으로 --upgrade. 실제 Hermes 설치 시험은 별도 필요합니다.

## 사용
"hermes-profile 스킬로 개인 비서를 만들어 줘. 질문은 하나씩." 또는 "공용 전문가와 협업하고 기존 프로필을 개선해 줘."

- 공식 Hermes 스킬·메모리·위임·Kanban·Curator·Cron을 먼저 탐색하고 관련 기능만 활용.
- 적극 위임 권장, 권한은 별도 승인, 최초 위임 깊이 1로 시작.
- 독립 검토를 별도 에이전트에게 맡겨 실행과 병행; 영향받지 않은 업무를 멈추지 않음.
- 개인화와 전문성을 분리하고 상충하는 설정을 검사. 선택적 성향은 명시적으로 보류하고 핵심 범위부터 사용.
- 업무 결과까지 책임지고, 실제 성과·독립 검토를 근거로 성장하며 기존 능력의 퇴행을 방지. 모델 교체와 워커 선택도 검증 근거 중심.
- 승인 전 증거는 해시로 고정하고 실행 후 결과는 별도 기록.
- 상세 지침은 단계별로 로딩. 개인 정보 및 인증은 공개 Git에 저장하지 않음.

## 검증
```sh
python3 -m unittest discover -s tests -v
python3 skills/hermes-profile/scripts/validate_plan.py /path/to/private-plan.json --draft
python3 skills/hermes-profile/scripts/validate_plan.py /path/to/private-plan.json
python3 skills/hermes-profile/scripts/validate_plan.py /path/to/private-plan.json --require-approval
```
draft는 형식 검사만 수행하며 적용 권한이 아닙니다. 실제 승인 증거와 네이티브 기능/권한은 별도 확인합니다. 자유문장 의미의 모든 모순과 실제 런타임을 보장하지 않습니다. 기존 v0.3 계획은 새 템플릿에 명시적으로 마이그레이션하고 재승인하세요.

## 핵심 문서
- [SKILL.md](skills/hermes-profile/SKILL.md)
- [공식 기능 우선](skills/hermes-profile/references/native-first.md)
- [비차단형 독립 검토](skills/hermes-profile/references/nonblocking-audit.md)
- [오케스트레이션](skills/hermes-profile/references/orchestration.md)
- [개인화](skills/hermes-profile/references/dimensions.md)
- [운영·성장·퇴행 방지](skills/hermes-profile/references/lifecycle.md)
- [변경 기록](CHANGELOG.md)

이 스킬은 프로필 구성 절차와 검증 도구이며 독자적인 실행기, 보안 엔진, 큐가 아닙니다. 공식 문서: https://hermesagent.com/docs
