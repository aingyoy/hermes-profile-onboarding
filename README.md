# Hermes Profile Skill

범용 Hermes Agent 프로필 설계·개인화·전문성·멀티에이전트 협업 설정 스킬입니다. 기존 서버나 특정 사용자, 모델, 지식 저장 프로그램에 종속되지 않습니다.

**버전 0.3.0** · 스킬 이름 `hermes-profile` · 프로젝트 이름 `hermes-profile-skill`

## 주요 기능
- 개인 비서, 공용 전문가, 독립 검토자, 운영자, 오케스트레이터, 사용자 정의 역할.
- 질문을 하나씩 진행하는 적응형 인터뷰. 12개의 독립적인 업무 성향 축(A/B/C, 사용자 정의)과 상황별 예외. MBTI를 모방한 심리 검사가 아닌 원하는 비서 행동 설계.
- 8개의 독립 전문 업무 모듈: 조사, 개발, 검토, 운영, 데이터 분석, 문서, 계획, 협업. 역할, 업무 범위, 실행 수준, 결과물, 테스트를 별도로 설계.
- 적극적 오케스트레이션 권장: 일반 하위 워커, 공용 전문 프로필, 장기 업무 큐, 승인된 비서 간 통신, 외부 워커를 실제 지원 범위에서 활용. 단순 업무는 직접 처리.
- 권한·개인정보·기억·자기개선·비용의 분리. 선택 충돌 검사, 계획 승인, 실제 실행 검증.
- 개인화 정보를 공개 Git에 저장하지 않습니다.

## 설치
먼저 공식 Hermes 설치 및 대상 관리 프로필 초기화를 완료합니다. 이 저장소를 복제하거나 ZIP을 받은 후 루트 폴더에서 실행합니다.

```sh
git clone https://github.com/aingyoy/hermes-profile-onboarding.git
cd hermes-profile-onboarding
python3 install.py --home "$HOME/.hermes"
```

대상 프로필의 실제 홈이 다르면 해당 경로를 명시하세요. 기존 스킬을 업데이트하려면 소스 변경을 검토한 뒤 `python3 install.py --home "<actual-profile-home>" --upgrade`를 사용합니다. 이전 스킬은 홈의 비공개 .skill-backups 폴더에 보존합니다. 사용자 기억, 인증, 프로필 설정은 설치기가 변경하지 않습니다. 설치 후 새 Hermes 세션에서 스킬의 검색 및 로딩을 확인합니다.

## 사용 예
- "hermes-profile 스킬로 나에게 맞는 개인 비서를 만들고 질문은 하나씩 해 줘."
- "부부가 함께 사용하는 개발·조사·검토 전문가와 자동 협업하는 개인 비서를 설계해 줘."
- "내 기존 프로필의 업무 방식과 하위 워커 활용을 다시 인터뷰해 개선해 줘."

기본 흐름: 목표 → 역할 → 개인화 성향 → 전문 역량 → 실제 권한 및 협업 → 모순 검토 → 계획 승인 → 적용 → 검증. 사용자에게 에이전트 이름을 매번 선택시키지 않는 운영 지침을 생성하고, 실제 설치 버전에서 사용할 수 있는 위임 기능과 권한을 확인합니다.

## 검증
```sh
python3 -m unittest discover -s tests -v
```

인터뷰 결과는 공개 저장소 밖의 승인된 비공개 위치에 저장해야 합니다. 구조적 검증 예시:

```sh
python3 hermes-profile/scripts/validate_plan.py /path/to/private-plan.json
python3 hermes-profile/scripts/validate_plan.py /path/to/private-plan.json --require-approval
```

검증기는 구조와 일부 상호 제약을 확인합니다. 자유 문장 의미의 모든 모순, 실제 파일 접근 권한, 실제 오케스트레이션 동작을 보장하지 않습니다. 실행 전 설치 버전에서 공식 기능을 확인하고 실환경 인수 테스트를 수행합니다. 기본값은 제안이며 권한을 부여하지 않습니다.

## 구성
- hermes-profile/SKILL.md: 전체 절차
- references/interview.md: 적응형 역할 인터뷰
- references/dimensions.md: 개인화 축, 전문 모듈, 충돌 우선순위
- references/personalization.md: 기억 및 자기개선
- references/collaboration.md: 프로필 협업·보안
- references/orchestration.md: 적극적 위임·병렬·순차 작업·검토·결과 통합
- references/apply.md / verify.md: 안전한 적용 및 인수 검사
- templates/choice-catalog.json / profile-plan.json: 선택 카탈로그와 상태 계획
- scripts/validate_plan.py: 읽기 전용 구조 검사
- install.py / tests/: 설치·오프라인 검증

## 범위와 공식 참고
이 프로젝트는 구성 스킬과 검증 도구이며, 자체 에이전트 실행기, 샌드박스 또는 작업 큐는 아닙니다. 실제 Hermes에 없는 기능이나 미검증 플러그인을 자동으로 활성화하지 않습니다. https://hermes-agent.nousresearch.com/ 및 https://github.com/NousResearch/hermes-agent 를 참조하세요.
