# 설계 문서 — `cosmetic-ad-compliance` (메디테라피 「심의-카피」 화장품 광고 컴플라이언스 코파일럿)

- 작성일: 2026-06-25
- 대상 기업: **메디테라피 (Meditherapy)** — 한국 더마 화장품 브랜드 (Cafe24몰 meditherapy.co.kr)
- 산출물: AX 해커톤 예선 제출용 Codex 플러그인 (`submission.zip` 1개)
- 목표 적합도: **9.5/10** (3인 적대적 패널 루브릭 기준; 설계 그대로는 9.0, 3대 수정 반영 시 9.5)
- 상태: 구현 직전 (이 문서 승인 → writing-plans → TDD 빌드)

---

## 0. 한 줄 정의

> **화장품 광고 카피를 출시 전에 화장품법 제13조·식약처 금지표현 기준으로 사전 점검하고, 실증(substantiation)이 필요한 주장은 15일 제출용 증거 체크리스트까지 만들어 주는 Codex 컴플라이언스 코파일럿.**

단순 금지어 블로클리스트가 아니라 **실제 광고 심의·실증 워크플로우를 자동화**하는 것이 핵심 차별점.

---

## 1. 문제 정의 — 공개·검증된 근거 (교정 반영)

### 1-1. 회사가 실제로 받은 규제 처분 (anchor, load-bearing)

- **메디테라피**(판매원)와 **현대교역**(공동)이 제품 **「메디테라피인모톡스텐션업마스크」** 등을 인터넷에 광고하면서 **소비자가 의약품으로 오인할 우려가 있는 광고**를 하여 **광고업무정지 3개월(2025-03-04 ~ 2025-06-03)** 처분을 받음.
  - 출처: https://www.cosinkorea.com/news/article.html?no=54564 (verbatim 확인)
  - **교정①**: 함께 적발된 **「네리아셀룰라이트PPC크림」은 현대교역 제품** → 메디테라피 단독 제품으로 귀속하지 말 것.
  - **교정②**: 기사에 "제13조 **제1호**"라는 문구는 없음 → "의약품 오인 = 제13조 제1호"는 **올바른 추론**임을 명시(법조문 인용은 추론으로 표기, 과장 금지).
- 브랜드 자체가 게시한 **미실증 서열 주장**: 상품 제목 "[SET] **재구매율 1위**ㅣ급속 진정 루틴"
  - 출처(fetchable): https://m.meditherapy.co.kr/product/detail.html?product_no=2116 → **web.archive.org 스냅샷 필수**(영속 검증).
  - 보조: https://www.etoday.co.kr/news/view/1750100 (재구매율 44% / 누적 1000만장 / 최대 6시간 청량감 등 정량 주장).

### 1-2. 인코딩할 공개 룰셋 (비할루시네이션, 출처 핀)

- **화장품법 제13조** 금지 광고 4개 호 (KCIA verbatim): 제1호 의약품 오인 / 제2호 기능성 오인·심사 범위 초과 / **제3호 = 삭제(천연·유기농 등 인코딩 금지)** / 제4호 사실과 다르거나 소비자 오인 우려.
  - 출처: https://kcia.or.kr/ad/about/law.php
- **식약처 2025-01-21 금지표현 확장**: 병원전용/피부과시술용/약국전용/엑소좀/마이크로니들/피부나이 -N살 등.
  - 출처: https://www.cosinkorea.com/news/article.html?no=54081 (thekbs 13115, k-health 77792 교차).
  - **핵심 예외(도메인 깊이 증명)**: 엑소좀은 금지지만 **"식물 엑소좀 / 우유 엑소좀"(비인체유래)은 허용**.
    - 출처: https://www.beautynury.com/m/news/view/106793 (verbatim).
- **절대적 표현 금지**: "배타성을 띤 '최고' 또는 '최상' **등**의 절대적 표현".
  - 출처: https://easylaw.go.kr/CSP/CnpClsMain.laf?popMenu=ov&csmSeq=1301&ccfNo=4&cciNo=2&cnpClsNo=1
  - **교정③**: "1위/No.1"은 별표에 문자 그대로 열거되지 않고 **"등"에 포함** → 인용은 "별표 배타적 절대표현(최고/최상 **등**)"으로 표기.
- **제14조 실증 책임**: 광고 실증 요청 시 **15일 이내 실증자료 제출**, 증거 유형(인체적용시험·인체외시험·SPF ISO 측정·소비자조사 등), 미제출 시 광고 중지 → 위반 시 형사처벌 가능.
  - 출처: https://easylaw.go.kr/CSP/CnpClsMain.laf?popMenu=ov&csmSeq=1301&ccfNo=4&cciNo=2&cnpClsNo=2 (verbatim)
- **KCIA 광고자문 = 법적 사전심의가 아닌 "자율적 자문"** → **출시 전 게이트 부재**가 본 플러그인의 명분.
  - 출처: https://kcia.or.kr/ad/about/intro.php

### 1-3. 산업 ROI / 정합성

- 2025년 화장품 행정처분 **265건 중 광고 관련 177건(최다 카테고리)**. 출처: https://cosinkorea.com/mobile/article.html?no=56505
- 적발 유형 분해(과장 금지): 표본 144건 = **의약품 오인 83건(57.6%)** / 상품 혼동 39건 / 기능성 22건.
  - **교정④**: "144건 의약품오인"으로 쓰지 말 것 → "**83건(57.6%)**"으로 정확히.
- 경쟁 공백: Beauty Intelligence(beautyintelligence.kr)는 성분×5개국 분석기로 **한국 광고 카피 사전심의/실증 도구가 아님** → 본 플러그인의 화이트스페이스.
- **교정⑤**: "Shopify · 20개국" 주장은 미검증 → **삭제/약화** (Cafe24 + Amazon 글로벌만 확인됨).

### 1-4. "이 회사의 문제"가 맞는가

- **그 기업**: 메디테라피가 바로 이 조항(의약품 오인 광고, 제13조)으로 2025년 실제 처분받음 + 자사 페이지에 "재구매율 1위" 게시.
- **그 산업**: 광고가 화장품 행정처분 1위 카테고리 → 모든 K-뷰티 브랜드에 재사용.
- **그 고객**: 의약품 오인·과장 광고로부터 소비자 보호.

---

## 2. 동작 방식 — 3층 아키텍처 ("단순 린터"가 아닌 이유)

### Layer 1 — PROHIBIT (결정론적 탐지)
2단 인코딩: ① 제13조 4개 호를 **법적 카테고리 레이어**(제3호=삭제, 천연·유기농 인코딩 안 함), ② 식약처 별표를 **구체 규칙 레이어**. 토큰셋 → severity + 인용 호 + 출처 URL.

### Layer 2 — CONTEXT (의미 레이어 / FIX #2)
정규식 negative-lookahead "꼼수"를 "regex 아님"이라 과장하지 않고 **실제 토큰 태거**로 구현:
- `엑소좀` 금지 **but** `식물/우유 엑소좀` PASS (규제기관 verbatim 확인 예외)
- `완화`(허용) vs `치료`(금지) 구분
- `피부나이`는 **숫자 수식어가 붙을 때만** 발동 (`피부나이 -10살`)

### Layer 3 — SUBSTANTIATION (해자 / stateful evidence-gating)
금지어가 **0개**인 주장도 잡는 층. 살아남은 각 주장을 분류:
- 삭제 대상(금지) vs **실증 첨부 가능**(기능성/정량/서열 주장)
- 기능성 표현 → 필요 증거 유형 매핑
- **제14조 15일 실증 패킷 체크리스트** 생성 (열: 주장 / 인용 조문 / 필요 증거유형 / **증거 보유 플래그(사용자 입력)** / 미보유 시 리스크 등급)
- → "**재구매율 1위**"(금지 토큰 0개)를 잡아냄 = 블로클리스트와 결정적 차이
- **정직한 스코핑**: 증거 보유 플래그·리스크 등급은 *사용자 입력의 결정론적 함수*이지 플러그인이 단정하지 않음(advisory).

### Severity 등급
- **high** — 제13조 제1호 의약품 오인(피부재생/세포재생/항염/항균/살균/항암/상처치유/진피층침투; 시술오인 마이크로니들/니들/MTS/엑소좀[인체유래])
- **medium** — 제13조 제2호 기능성 범위초과(기능성 등록 플래그 없는 기능성 주장); 병원전용/피부과시술용/약국전용
- **low** — 제13조 제4호 / 별표 절대표현(최고/최상/1위/No.1/재구매율 1위) — 실증 패킷 해소 전까지

---

## 3. 3대 필수 수정 (각각 깎인 점수를 복구)

- **FIX #1 — 결정론적 리라이트 테이블** (determinism 1.5→2.0): "준수 문구 제안"을 모델 생성이 아닌 **고정 변환표**로. 예: `여드름 치료→여드름성 피부 완화`, `피부 재생→피부 컨디션 케어/보습`, `상처 치유→[삭제 권고]`, `재구매율 1위→[실증자료 첨부 또는 삭제]`. `expected.json`에 리라이트까지 단언 → selftest가 **end-to-end** 검증.
- **FIX #2 — 진짜 토큰 태거** (novelty 2.0 보호): CONTEXT를 유닛테스트 있는 태거로 구현; 신규성의 본체는 SUBSTANTIATION 워크플로우.
- **FIX #3 — 룰팩 오프라인 동결 + 출처 핀 + 실행 로그** (codexValue 1.5→2.0): `rulepack.json`/`evidence_map.json` 리포 vendoring(플래키 endpoint 의존 X), selftest PASS 로그 + MCP 트랜스크립트 동봉 → "읽는 게 아니라 돈다" 증명.

---

## 4. 디렉터리 구조 (Codex 공식 스키마 준수)

```
submission.zip
├── src/                                   # 플러그인 루트
│   ├── .codex-plugin/plugin.json          # 필수 매니페스트
│   ├── skills/
│   │   └── precheck/SKILL.md              # 호출·워크플로우 문서 (채점 경로 밖)
│   ├── .mcp.json                          # stdlib JSON-RPC MCP 서버 등록
│   ├── linter/
│   │   ├── __init__.py
│   │   ├── __main__.py                    # python -m linter (scan|selftest)
│   │   ├── engine.py                      # 순수 함수 scan(text)->findings[]
│   │   ├── rules/
│   │   │   ├── prohibit.py                # Layer1 탐지
│   │   │   ├── context.py                 # Layer2 토큰 태거 (FIX #2)
│   │   │   ├── substantiation.py          # Layer3 주장→증거 매퍼
│   │   │   └── rewrite_table.py           # 결정론적 변환표 (FIX #1)
│   │   ├── data/
│   │   │   ├── rulepack.json              # 동결·버전드 규칙+조문 인용 (FIX #3)
│   │   │   └── evidence_map.json          # 주장유형→필요 증거유형 (출처 핀)
│   │   └── mcp_server.py                  # stdlib JSON-RPC MCP (의존성 0)
│   ├── rules/evidence.md                  # 규칙→공개 URL provenance 전수
│   └── fixtures/
│       ├── precheck.fixtures.json         # 메디테라피 실제 문구 라벨링
│       ├── precheck.expected.json         # 기대 출력(리라이트 포함)
│       └── sample-listing/                # 결함 주입 데모 상품 페이지
├── README.md                             # what/who/how/검증/출처/5문항
└── logs/                                 # 로그 훅 자동 수집(claude-code/*.jsonl)
```

---

## 5. 핵심 컴포넌트 명세

### 5-1. `src/.codex-plugin/plugin.json`
```json
{
  "name": "cosmetic-ad-compliance",
  "version": "0.1.0",
  "description": "Pre-screens Korean cosmetics ad copy against 화장품법 제13조 and the MFDS prohibited-expression list, and builds a 제14조 substantiation checklist. Three layers: deterministic prohibition, context tagging, and evidence-gating. Anchored on Meditherapy's 2025 MFDS advertising-suspension sanction.",
  "skills": "./skills/",
  "mcpServers": "./.mcp.json"
}
```

### 5-2. `src/.mcp.json`
```json
{
  "mcpServers": {
    "cosmetic-ad": {
      "command": "python3",
      "args": ["${PLUGIN_ROOT}/linter/mcp_server.py"]
    }
  }
}
```
- `${PLUGIN_ROOT}` 치환 가능성은 구현 중 검증; 불가 시 상대경로/래퍼. Windows: `python` 폴백 안내. CLI가 1차 경로, MCP는 showcase.

### 5-3. MCP 도구
`lint_listing(path)`, `score_claim(text)`, `substantiation_checklist(path)`, `list_rules()`. stdlib JSON-RPC(`initialize`/`tools/list`/`tools/call`), 의존성 0.

### 5-4. CLI
```
python -m linter scan <path> [--format json|text]
python -m linter selftest        # 골든 픽스처 == expected.json 단언, PASS/FAIL 출력
```

---

## 6. 검증 전략 (질문 5 직결)

골든 픽스처 — `python -m linter selftest`가 `scan(text) == precheck.expected.json` 단언(리라이트 포함):

| 입력 | 기대 출력 |
|---|---|
| 재구매율 1위 | 제13조 제4호/별표 절대표현, low; 리라이트 → "[실증 첨부 또는 삭제]" |
| 피부 재생 | 제13조 제1호, high; 리라이트 → "피부 컨디션 케어/보습" |
| 병원전용 | 시술/전문 오인, medium |
| 피부나이 -10살 | medium (숫자 수식어에서 발동) |
| 식물 엑소좀 | PASS (무탐지) |
| 엑소좀 | high FAIL |
| 여드름 완화 | PASS |
| 여드름 치료 | 제13조 제1호, high; 리라이트 → "여드름성 피부 완화" |
| 메디테라피인모톡스텐션업마스크 | portmanteau 보톡스 → high |

- **적대적 변형** 포함: `마이크로 니들`(띄움) / `여드름  치료`(이중공백) / `식물엑소좀`(붙임) → 기대 결과 명시(태거가 curated 과적합 아님 증명).
- **결정론**: 순수 함수, 동일 입력=동일 출력. 심사자가 `score_claim(text)`에 임의 문구 투입해 재현.
- **실행 증거**: selftest PASS 로그 + MCP 트랜스크립트(`score_claim("재구매율 1위")`→제4호, `score_claim("식물 엑소좀")`→PASS, `score_claim("엑소좀")`→high FAIL) 캡처해 리포 포함.
- **추적성**: 모든 규칙 → `evidence.md`의 공개 URL + 조문.

---

## 7. 질문 5문항 매핑

1. **무엇을/누가/어떤 상황** — K-뷰티 브랜드 개발자/마케터가 Codex에서, 상품·광고 카피를 출시/리뷰 전에 화장품법 기준으로 사전 점검 + 실증 체크리스트 생성.
2. **왜 이 문제** — 메디테라피가 2025년 의약품 오인 광고로 광고업무정지 3개월 처분(공개), 자사 "재구매율 1위" 게시; 광고는 화장품 행정처분 1위 카테고리.
3. **어떻게 작동** — 3층(PROHIBIT/CONTEXT/SUBSTANTIATION) 정적 린터 + 스킬 + stdlib MCP; 결정론 탐지 + 고정 리라이트 + 실증 게이팅.
4. **AI 활용** — 문제 발굴(다각도 리서치 워크플로우), 적대적 검증·교정, 9.5 루브릭 패널 채점, 룰팩·엔진·스킬·MCP·골든셋 구현 전반(로그로 입증).
5. **검증** — 골든 픽스처 selftest(메디테라피 실제 문구+적대적 변형) + 결정론 재현 + 실행 로그/트랜스크립트 + 공개 출처 추적.

---

## 8. 범위 / 비범위 (YAGNI)

- **범위(MVP=9.5)**: 3층 엔진 + 고정 리라이트표 + 골든셋 selftest + CLI + 스킬 + stdlib MCP + 동결 룰팩 + evidence.md + 데모 sample-listing + README + 실행 로그 캡처.
- **비범위**: 자동 PR 생성, 브라우저/DOM 렌더 분석, OCR(이미지 정책 전사), CI 통합 스크립트(문서 안내만), LLM 기반 리라이트(스킬 레이어의 비채점 scaffold로만).

---

## 9. 이후 2개 플러그인

- 본 플러그인의 rule-pack 엔진/스킬/MCP/골든셋 패턴을 **공통 틀**로 재사용.
- 마이리얼트립: honest-ux(드립프라이싱/취소방해, 소비자원 지목).
- 채널톡: 별도 설계(추후 조사·확정).
- 각 플러그인은 **회사별 별도 제출물**.
