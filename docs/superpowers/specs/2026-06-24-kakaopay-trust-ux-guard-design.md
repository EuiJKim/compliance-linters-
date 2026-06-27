# 설계 문서 — `trust-ux-guard` (카카오페이증권 신뢰 UX 진단기)

- 작성일: 2026-06-24
- 대상 기업: **카카오페이증권** (모회사 카카오페이 포함)
- 산출물: AX 해커톤 예선 제출용 Codex 플러그인 (`submission.zip` 1개)
- 상태: 구현 전 설계 검토 단계

---

## 0. 한 줄 정의

> **속이지 않고(다크패턴) 방치하지 않는(나쁜 에러 메시지) — 사용자 신뢰를 지키는 UX 린터.**
> 핀테크·트레이딩 앱 개발자가 Codex에서 자기 코드베이스에 돌려, 사용자가 보는 **실패 상태 UX**와 **알림/동의 다크패턴**을 출시 전에 진단·수정한다.

플러그인이 검사하는 문제는 **카카오페이증권이 공개적으로 드러낸 실제 사용성 문제**를 anchor로 삼는다. 즉 "이 플러그인이 있었다면 그 사고의 사용자 경험을 출시 전에 잡았다"가 핵심 서사다.

---

## 1. 문제 정의 — 공개·검증 가능한 근거

대상 회사가 **실제로** 겪은, **공개 자료로 AI가 검증 가능한** 사용성 문제만 사용한다. 모두 1차/언론/자사 문서 출처가 있다.

### 1-1. 실패 상태 UX 결함 (플래그십이 푸는 문제)

- **카카오페이증권 MTS 장애 (2025.10, 한 달 4회)** — 주문 체결 지연·실패. 장애 시 사용자에게는 **"일시적인 문제" 일반 팝업만** 노출되고 **원인·복구 방법·예상 시간(ETA)이 없었다.** 알림톡은 **늦게**, **이전 공지와 동일한 내용**으로, **원인 미표기** 상태로 도착.
  - 출처: https://www.dailian.co.kr/news/view/1557754 , https://news.nate.com/view/20251027n02780 , https://v.daum.net/v/20251027071622348
- **카카오페이 자사 공식 에러코드표가 그 자체로 증거** — 사용자/통합 개발자에게 노출되는 메시지가 원인·복구를 담지 못함:
  - `-1` = "내부 처리 오류" (catch-all, 행동 지침 0)
  - `-103` = 응답 **메시지 없이 코드만** 반환 (의미는 포럼에서 물어봐야 알 수 있었음)
  - `-799` = "등록된 도메인과 다름" — 그러나 **어디에 등록하는지** 안내 없음
  - 결제 실패 시 "**일시적인 오류입니다. 다시 시도해주세요**" — 원인·해결 경로 없음
  - 출처: https://www.codemshop.com/pg-error-code/kakaopay-error/ , https://developers.kakaopay.com/docs/getting-started/api-common-guide/error-code , https://developers.kakaopay.com/forum/t/api-103/188 , https://devtalk.kakao.com/t/topic/67001

이는 **Nielsen 휴리스틱 #9 — "사용자가 오류를 인지·진단·복구하도록 도와라"**(평이한 언어로 문제를 정확히 알리고, 건설적 해결책 제시)의 교과서적 위반이며, 대상이 **텍스트 아티팩트**라 정적 분석으로 결정론적 검사·자동 수정이 가능하다.

### 1-2. 알림/동의 다크패턴 (스트레치가 푸는 문제)

- 설정에서 **알림을 끄거나 서비스를 해지해도 카카오톡 광고가 계속 도착** — 별도 "플러스친구" 채널을 따로 차단해야 하는 발견성(discoverability) 실패.
  - 출처: https://www.clien.net/service/board/park/7841316
- 카카오페이 **자사 광고 상품 자료**: 송금/결제/충전 등 **핵심 금융 행동을 완료하는 순간 전면(interstitial) 광고**를 노출(2,410만 사용자 자동 노출).
  - 출처: 카카오페이 광고 product deck (t1.kakaocdn.net 배포 PDF)

이는 deceptive.design / FTC 다크패턴 taxonomy의 **nagging(반복 간섭)·forced action(강제 행동)·hard opt-out(해지 방해)** 및 **Nielsen #3(사용자 통제·자유)** 위반에 해당한다.

> 참고: 회사를 직접 지목한 규제 처분(예: 소비자원)이 있는 다크패턴은 **마이리얼트립** 플러그인에서 다룬다. 본 플러그인에서 알림 다크패턴은 카카오 자사 자료로 입증되는 **보조 rule-pack**으로만 포함한다.

### 1-3. "이 회사의 문제"가 맞는가 (정합성 방어)

과제 규칙은 *"그 기업, 그 기업의 산업, 또는 그 기업의 고객이 겪는 실제 문제"*를 허용한다. 본 플러그인은:

- **그 기업**: 카카오페이증권이 공개적으로 드러낸 실패-상태 UX 결함을 anchor로 한다.
- **그 산업**: 모든 핀테크/트레이딩 앱 개발자가 동일 위험을 가진다 → 재사용 가능한 도구.
- **그 고객**: 장애·실패 시 원인/복구를 못 받는 최종 사용자의 경험을 개선한다.

즉 "카카오페이증권(또는 동종 핀테크)의 개발자가 **재발 방지용으로 출시 전에 돌리는 린터**"라는 직접적 매핑이 성립한다.

---

## 2. 동작 방식 (rule-pack 아키텍처)

플러그인은 **확장 가능한 rule-pack** 구조다. 플래그십 1개를 완성·검증한 뒤 스트레치를 추가한다.

### 2-1. 플래그십 — Failure-State UX 린터 (`pack: failure-state`)

**입력 스캔 대상**
- 메시지 카탈로그(결정론적 1차 모드): `.json`, `.yaml/.yml`, iOS `.strings`, Android `strings.xml`, `.properties`, `.arb`
- 에러코드→메시지 맵(객체/딕셔너리)
- (보조·best-effort) 소스 문자열: `toast(`, `Alert`, `alert(`, `Snackbar`, `showError`, `throw new Error(`, `setError(` 인자 등

**규칙 (각 규칙 = boolean 통과/실패, id·severity·근거·taxonomy 참조 포함)**

| ID | 이름 | 검사 | 근거 | severity |
|---|---|---|---|---|
| FS001 | EmptyApology | 원인 없는 공허한 일반 오류 문구만 ("일시적인 오류", "내부 처리 오류", "알 수 없는 오류", "문제가 발생했습니다" / "something went wrong", "an error occurred", "internal/temporary/unknown error") | Nielsen #9 (원인 명시) | high |
| FS002 | NoRecovery | 문제만 알리고 **다음 행동/복구 경로** 없음(명령형 복구 지침 부재) | Nielsen #9 (건설적 해결책) | high |
| FS003 | CodeOnly | 사람이 읽을 텍스트 없이 **코드 단독** ("-103", "ERR_103", "error -103") | Nielsen #9 (평이한 언어) | high |
| FS004 | DevJargon | 미번역 개발자 용어 노출 ("파라미터", "퍼미션", "토큰", "예외", "null", "exception", "bad request", raw 4xx/5xx, "stacktrace") | Nielsen #2 (현실 세계 언어) | medium |
| FS005 | BlameOrDeadEnd | 사용자 비난("당신/잘못") 또는 막다른 길("문의하세요"인데 **채널·연락처 없음**) | Nielsen #9 | medium |
| FS006 | NoReference | 오류 상태인데 **지원 참조코드·구체정보 모두 없음** → 도움 요청 불가 | UX writing 가이드 | low |

**좋은 메시지의 형태(자동수정 목표)**: `원인(무엇이 왜) + 복구 행동(무엇을 하라) + (선택) 지원 참조코드 + 사람이 읽는 말` — 비난·미번역 jargon 없이.

**출력**: 구조화된 findings + **자동수정 제안**(나쁜 메시지 → 좋은 메시지 리라이트 scaffold). 탐지는 결정론적, 리라이트는 스킬(모델)이 루브릭에 따라 생성.

### 2-2. 스트레치 — Notification/Consent 다크패턴 린터 (`pack: notification`)

정적 콜그래프/패턴 분석(휴리스틱, **advisory**):

| ID | 이름 | 검사 | taxonomy |
|---|---|---|---|
| NC001 | NaggingNoCap | 알림/전면광고 트리거에 빈도 제한·쿨다운 가드 없음 | deceptive.design: nagging |
| NC002 | OptOutCoverage | 마케팅 발송 지점이 동의 플래그로 가드되지 않거나, 채널별 플래그만 있고 **"전체 마케팅 끄기"** 단일 컨트롤 없음 | Nielsen #3 / forced action |
| NC003 | InterstitialOnCoreAction | 핵심 행동(송금/결제/충전/checkout) **성공 핸들러에서** 광고/전면 노출 | nagging / forced action |
| NC004 | HardOptOut | opt-out이 opt-in보다 단계가 많음(opt-in은 단순 setter, opt-out은 CS 라우팅) | hard opt-out |

> **정직성 원칙**: FS pack은 골든 픽스처로 검증되는 **결정론적 핵심**이고, NC pack은 정적 분석 특성상 **휴리스틱(거짓음성 가능)**임을 README·출력에 명시한다. 커버리지를 조용히 줄이지 않는다.

---

## 3. 디렉터리 구조 (Codex 공식 스키마 준수)

공식 문서 확인 결과: `.codex-plugin/`에는 `plugin.json`만, `skills/`·`.mcp.json`은 플러그인 루트에 둔다. 매니페스트 경로는 `./`로 시작.

```
submission.zip
├── src/                                      # 플러그인 루트
│   ├── .codex-plugin/
│   │   └── plugin.json                       # 필수 매니페스트
│   ├── skills/
│   │   ├── failure-state-ux/
│   │   │   └── SKILL.md                       # 플래그십 스킬
│   │   └── notification-consent/
│   │       └── SKILL.md                       # 스트레치 스킬
│   ├── .mcp.json                             # 린터를 MCP 도구로 노출
│   ├── linter/                               # 순수 Python(stdlib) 엔진
│   │   ├── __init__.py
│   │   ├── __main__.py                        # CLI: python -m linter scan ...
│   │   ├── engine.py                          # 규칙 실행 엔진(순수 함수)
│   │   ├── rules_failure_state.py             # FS001~FS006
│   │   ├── rules_notification.py              # NC001~NC004
│   │   ├── parsers.py                         # json/yaml/strings/xml/properties 파서
│   │   ├── lexicon.py                         # 한/영 jargon·공허문구·복구동사 사전
│   │   └── mcp_server.py                      # stdlib JSON-RPC MCP 서버(의존성 0)
│   ├── rules/                                # 사람이 읽는 규칙 카탈로그
│   │   ├── failure-state.md                   # 루브릭 + Nielsen #9 + 카카오 예시
│   │   ├── notification-consent.md            # 다크패턴 taxonomy 매핑
│   │   └── evidence.md                        # 공개 출처 모음(URL)
│   └── fixtures/
│       ├── failure-state.fixtures.json        # 골든셋(카카오 실제 문구=known-bad 포함)
│       ├── failure-state.expected.json        # 기대 출력
│       └── sample-app/                         # 데모용 결함 주입 미니 앱(i18n + 알림코드)
├── README.md                                 # what/who/how/검증/출처/5문항
└── logs/                                     # 로그 훅이 자동 수집(원본 그대로)
```

---

## 4. 핵심 컴포넌트 명세

### 4-1. `src/.codex-plugin/plugin.json`

```json
{
  "name": "trust-ux-guard",
  "version": "0.1.0",
  "description": "Audits user-facing failure-state messages and notification/consent dark patterns for trustworthy, humane UX. Rule-packs grounded in Nielsen heuristics and dark-pattern taxonomy; anchored on publicly documented KakaoPay Securities incidents.",
  "skills": "./skills/",
  "mcpServers": "./.mcp.json"
}
```

### 4-2. `src/.mcp.json`

```json
{
  "mcpServers": {
    "trust-ux": {
      "command": "python3",
      "args": ["${PLUGIN_ROOT}/linter/mcp_server.py"]
    }
  }
}
```

- `${PLUGIN_ROOT}` 치환 가능 여부는 구현 중 검증한다. 불가 시 상대경로/래퍼로 대체.
- Windows 환경 대비: `python3`가 없으면 `python`로 폴백하는 안내를 README에 둔다. **CLI(스킬이 직접 호출)가 1차 경로**이고 MCP는 showcase이므로, MCP 미동작이 제출물 실행을 막지 않는다.

**MCP 노출 도구**
- `lint_failure_messages(path)` → findings JSON
- `score_message(text, locale?)` → 위반 규칙 + 리라이트 scaffold
- `scan_notification_consent(path)` → NC findings
- `list_rules()` → 규칙 카탈로그(타xonomy 참조 포함)

MCP 서버는 stdlib만으로 JSON-RPC(`initialize`, `tools/list`, `tools/call`)를 stdin/stdout으로 구현한다.

### 4-3. 스킬

**`skills/failure-state-ux/SKILL.md`** (frontmatter `name`, `description` — 트리거 키워드: error message, failure state, 에러 메시지, 실패 UX, toast, alert, 오류 문구, error copy review). 본문 절차:
1. 메시지 카탈로그/소스에서 사용자 노출 문자열 수집 위치 파악
2. 린터 실행(`python -m linter scan <path> --pack failure-state` 또는 MCP `lint_failure_messages`)
3. findings를 Nielsen #9 루브릭으로 해석
4. 각 위반에 대해 원인+복구+참조 형태로 리라이트 제안(필요 시 적용)
5. `rules/failure-state.md`·`rules/evidence.md` 참조

**`skills/notification-consent/SKILL.md`** — NC pack 절차(휴리스틱·advisory 명시).

### 4-4. CLI

```
python -m linter scan <path> [--pack failure-state|notification|all] [--format json|text]
python -m linter selftest     # 골든 픽스처 실행 → 기대 출력과 일치 검증
```

---

## 5. 검증 전략 (질문 5 "어떻게 검증했나요" 직결)

1. **골든 픽스처 회귀 테스트** — `fixtures/failure-state.fixtures.json`에 좋은/나쁜 메시지를 라벨링(각 메시지의 기대 위반 규칙 id). **카카오 실제 문구**("일시적인 오류입니다. 다시 시도해주세요" → FS001/FS002, "내부 처리 오류" → FS001, "-103" → FS003)를 known-bad로 포함. `python -m linter selftest`가 린터 출력 == `failure-state.expected.json`을 단언.
2. **결정론** — 엔진은 순수 함수. 동일 입력 = 동일 출력. AI 심사자가 임의 메시지를 `score_message`에 넣어 직접 재현 가능.
3. **데모 앱** — `fixtures/sample-app/`에 결함을 주입한 미니 i18n + 알림 코드를 두고, 스캔 → 빨강 → 리라이트 → 재스캔 초록을 보여준다.
4. **공개 표준 추적성** — 모든 규칙은 Nielsen 휴리스틱 또는 deceptive.design/FTC taxonomy 항목에 매핑되고, 모든 문제 주장은 `rules/evidence.md`의 공개 URL로 추적된다.

정직성: NC pack은 휴리스틱이라 골든 검증 대상이 아니며 advisory로 표기. selftest 통과/실패 결과를 README에 실제 출력 그대로 기재한다(가공 금지).

---

## 6. 기술 결정

- **순수 Python 표준 라이브러리만** 사용(외부 의존성 0). YAML은 간이 파서 또는 json 우선 지원(필요 시 제한 명시). 심사자 환경에서 `pip install` 없이 실행 보장.
- MCP 서버도 stdlib JSON-RPC로 구현(의존성 0).
- 한/영 메시지 모두 처리(UTF-8, 한국어 사전 내장).
- OS 무관(Windows/macOS/Linux). 경로·인코딩 주의.

---

## 7. 로그(logs/) 처리

- 본 플러그인을 만드는 **AI와의 전체 대화 로그**를 `logs/`에 **원본 그대로** 넣는다(편집·발췌·삭제 시 실격).
- 수집은 과제 제공 `log-hooks.zip`을 작업 폴더 루트에 풀어 훅이 자동 저장하게 한다. (사용 도구: Claude Code)
- **API 키/비밀번호/토큰 등 비밀정보를 대화에 입력하지 않는다.**

---

## 8. 질문 5문항 매핑 (정합성 보장용)

1. **무엇을/누가/어떤 상황에서** — 핀테크·트레이딩 앱 개발자가 Codex에서, 사용자 노출 실패 메시지·알림 동의 흐름을 출시/리뷰 전에 진단·수정.
2. **왜 이 문제** — 카카오페이증권 MTS 장애의 실패-상태 UX, 카카오 자사 에러코드표가 공개·검증 가능하게 입증; 동종 핀테크 전반의 재발 위험.
3. **어떻게 작동** — rule-pack 정적 린터 + 스킬 + MCP. FS pack은 결정론적 탐지 + 모델 리라이트, NC pack은 휴리스틱.
4. **AI 활용** — 문제 발굴(UX 리서치: 앱리뷰·포럼·언론·자사 문서), 규칙·루브릭 설계, 린터/스킬/MCP 구현, 골든셋 작성·검증 전반에 AI 사용(로그로 입증).
5. **검증** — 골든 픽스처 selftest(카카오 실제 문구 포함) + 결정론 재현 + 데모 앱 before/after + 공개 표준 추적.

---

## 9. 범위 / 비범위 (YAGNI)

- **범위(MVP)**: FS pack(FS001~FS006) 완전 구현 + 골든셋 검증 + CLI + 스킬 + MCP + README. 데모용 sample-app.
- **스트레치**: NC pack(NC001~NC004) advisory.
- **비범위**: 실시간 브라우저/DOM 렌더 분석(이번 플러그인은 정적 텍스트/코드 분석으로 한정 — 드립프라이싱 같은 렌더 의존 검사는 마이리얼트립 플러그인에서 다룸), 자동 PR 생성, CI 통합 스크립트(문서로만 안내).

---

## 10. 이후 2개 플러그인과의 관계

- 본 `trust-ux-guard`의 rule-pack 엔진 구조·스킬·MCP·골든셋 패턴을 **공통 틀**로 재사용한다.
- 마이리얼트립: `honest-ux`(드립프라이싱/취소방해, 소비자원 지목) — 렌더/DOM 또는 가격 조립 정적분석.
- 무신사: 접근성 또는 microcopy/dev-token-leak 등 (별도 설계 문서에서 확정).
- 각 플러그인은 **회사별 별도 제출물**(별도 README·logs).
