# cosmetic-ad-compliance — 화장품 광고 컴플라이언스 코파일럿 (메디테라피)

> 화장품 광고 카피를 **출시 전에** 화장품법 제13조·식약처 금지표현 기준으로 자동 점검하고, 위반을 **합법 문구로 리라이트**하며, 실증이 필요한 주장은 **제14조 15일 제출용 증거 체크리스트**까지 만들어 주는 **Codex 플러그인**.

AX 해커톤 예선 제출물 · 대상 기업 **메디테라피(Meditherapy)**.

---

## 1. 무엇을 / 누가 / 어떤 상황에서

- **누가**: K-뷰티 브랜드의 개발자·마케터(특히 상품 카피가 코드/CMS/마케팅 파일에 있는 D2C 팀), 이커머스/마케팅 자동화 담당자.
- **무엇을**: 상품 상세·광고 카피 텍스트를 화장품법 기준으로 사전 점검 + 합법 리라이트 + 실증 체크리스트 생성.
- **어떤 상황에서**: 상품/광고를 **올리기 전(또는 검수·배포 전)**. Codex에서 카피를 다루는 그 자리에서 즉시.

한 줄: **"속이지 않고(과장·의약품 오인) 빠뜨리지 않는(실증) 광고를 위한 출시 전 자동 게이트."**

---

## 2. 왜 이 문제인가 (공개·검증 가능한 근거)

- **회사 본인이 실제로 제재받음**: 메디테라피(판매원)·현대교역(공동)이 「메디테라피인모톡스텐션업마스크」 등을 **의약품으로 오인될 우려가 있는 광고**(화장품법 제13조)로 **광고업무정지 3개월(2025-03-04~06-03)** 처분. → https://www.cosinkorea.com/news/article.html?no=54564
- **지금도 자사 페이지에 미실증 주장**: "[SET] **재구매율 1위** …" → https://m.meditherapy.co.kr/product/detail.html?product_no=2116
- **산업 차원으로 빈번·고비용**: 2025년 화장품 행정처분 **265건 중 광고가 177건(최다)**. → https://cosinkorea.com/mobile/article.html?no=56505
- **현재 대안의 빈틈**: 사내 수기 검토(비일관)·KCIA 광고자문(법적 사전심의 아닌 **자율 자문**, 의무 아님 → https://kcia.or.kr/ad/about/intro.php)·법무 자문(고가)·사후 적발(이미 늦음)뿐. *"기준이 없으면 마케팅은 속도를 위해 문구를 만들고 RA·품질은 사후에 막는 충돌이 반복"* (→ https://www.jm.co.kr/231). **출시 전 자동 게이트가 없다.**

> "그 기업"(메디테라피 제재 anchor) + "그 산업"(광고가 처분 1위) + "그 고객"(과장·오인 광고로부터 보호)에 모두 매핑됩니다.

---

## 3. 어떻게 작동하나 — 3층 아키텍처

단순 금지어 블로클리스트가 아니라, 실제 심의·실증 워크플로우를 자동화합니다.

| Layer | 역할 | 예시 |
|---|---|---|
| **① PROHIBIT** | 무조건 금지 토큰(제13조 제1호 의약품·시술 오인) | `피부 재생`, `바르는 보톡스`, `마이크로 니들`, `병원전용` → 차단 |
| **② CONTEXT** | 문맥 의존 판정(토큰 태거) | `엑소좀`❌ vs `식물 엑소좀`✅ / `여드름 치료`❌ vs `여드름 완화`✅ / `피부나이`✅ vs `피부나이 -10살`❌ |
| **③ SUBSTANTIATION** | 금지어가 없어도 **실증이 필요한 주장**을 게이팅 | `재구매율 1위`(금지어 0개) → 제14조 15일 증거 체크리스트 |

각 지적은 `rule_id` · `severity`(high/medium/low) · 인용 `clause`(제13조 호) · 공개 `source` URL · **고정 리라이트**를 포함합니다.

---

## 4. 설치 & 실행 (Codex 플러그인)

플러그인 루트는 `src/`이며 `src/.codex-plugin/plugin.json`이 매니페스트입니다. 의존성은 **Python 표준 라이브러리뿐**(별도 설치 불필요).

**Codex 플러그인으로 등록**: `src/`를 플러그인으로 설치(마켓플레이스 항목에 플러그인 경로 추가)하면 `skills/precheck` 스킬과 `cosmetic-ad` MCP 서버(`.mcp.json`)가 로드됩니다. (참고: https://developers.openai.com/codex/plugins/build)

**CLI (1차 경로, 어디서나 동작)** — `src/`에서:
```bash
python -m linter scan <카피파일경로>   # 위반 + 실증 체크리스트(JSON)
python -m linter selftest             # 골든 픽스처 검증 (14 passed)
```

**MCP 도구**: `lint_listing(path)`, `score_claim(text)`, `substantiation_checklist(path)`, `list_rules()`.

**CI 게이트**: `python -m linter scan`을 배포 전 단계에 넣고 high 심각도 발견 시 빌드를 실패시키면, "사후 차단"이 "사전 게이트"가 됩니다.

> Windows에서 `python3`가 없으면 `python`을 사용하세요. `.mcp.json`의 `${PLUGIN_ROOT}`는 플러그인 루트로 치환됩니다.

---

## 5. 어떻게 검증했나 (재현 가능)

- **골든 픽스처 selftest**: 메디테라피 실제 문구(`재구매율 1위`, `피부 재생`, 포트만토 `…모톡스…`) + MFDS 확인 예외(`식물 엑소좀` 통과) + **적대적 변형**(`여드름  치료` 이중공백, `식물엑소좀` 붙임)을 라벨링. 결과: **14 passed, 0 failed** (`src/fixtures/sample-listing/selftest.log`).
- **결정론**: 엔진은 순수 함수 + 고정 리라이트표 → 동일 입력=동일 출력. 심사자가 `score_claim("엑소좀")`→high, `score_claim("식물 엑소좀")`→통과를 직접 재현 가능 (`src/fixtures/sample-listing/mcp-transcript.txt`).
- **유닛 테스트**: 32개(레이어별 + 적대적 리뷰 회귀 테스트). `cd src && python -m unittest discover -s tests -t . -v`
- **데모**: `src/fixtures/sample-listing/listing.txt` 스캔 시 9개 위반 탐지 + 준수 표현 2개(식물 엑소좀/여드름 완화)는 미탐지.
- **출처 추적성**: 모든 규칙 → `src/rules/evidence.md`의 공개 URL + 조문.

---

## 6. AI를 어떻게 활용했나

문제 발굴(앱리뷰·규제·언론·자사 페이지 다각도 리서치 워크플로우) → 적대적 검증·사실 교정(현대교역 제품 귀속, 144→83건 등) → 9.5 루브릭 3인 패널 채점 → 룰팩·3층 엔진·스킬·MCP·골든셋 구현·검증까지 전 과정에 AI를 사용했고, 전체 대화는 `logs/`에 원본 그대로 보존됩니다.

---

## 7. 디렉터리 구조

```
src/
  .codex-plugin/plugin.json     # 매니페스트(필수)
  .mcp.json                     # MCP 서버 등록
  skills/precheck/SKILL.md      # Codex 스킬
  linter/                       # 순수 stdlib 엔진(engine, 3 layers, rewrite_table, mcp_server) + data/
  rules/evidence.md             # 규칙→공개 출처
  fixtures/                     # 골든 픽스처 + 데모 listing + 캡처 로그
  tests/                        # 유닛 테스트
README.md
logs/                           # AI 대화 로그(원본)
```

---

## 8. 정직한 한계 (과장하지 않음)

- **법적 클리어런스가 아니라 사전 점검 보조**입니다. 식약처도 "단어가 아닌 전체 문맥·이미지 종합 판단"이라 최종 판단은 사람(RA/법무) 몫. 이 도구는 명백한 위반·미실증 주장을 걸러 **양을 줄이고** 사람을 회색지대에 집중시킵니다.
- **자유 텍스트 한국어 재현율은 완벽하지 않음** — 새로운 완곡 표현은 피해갈 수 있음(정밀도 우선, 망라적 아님).
- **텍스트만** 검사 — 이미지(JPG에 박힌 카피)·전체 시각 인상은 미대상.
- **룰팩은 스냅샷** — 규정 변경 시 갱신 필요(그래서 버전드 `rulepack.json`).
- `최고`/`최상` 등 배타적 절대표현은 식약처 별표의 verbatim 목록이라 **의도적으로 광범위하게** 탐지(low·권고). 일상 회화체 카피에선 노이즈가 될 수 있으나, 광고 카피 사전점검 목적상 "검토 권고"가 의도된 동작.
- 제재 기사에 "제13조 **제1호**" 문구는 없으며(의약품 오인=제1호는 합리적 추론), 「네리아셀룰라이트PPC크림」은 현대교역 제품임을 명시.

---

## 9. 출처

- 메디테라피 제재: https://www.cosinkorea.com/news/article.html?no=54564
- "재구매율 1위" 라이브: https://m.meditherapy.co.kr/product/detail.html?product_no=2116
- 화장품법 제13조: https://kcia.or.kr/ad/about/law.php
- 식약처 금지표현 확장(2025-01-21): https://www.cosinkorea.com/news/article.html?no=54081
- 엑소좀 예외(식물/우유 허용): https://www.beautynury.com/m/news/view/106793
- 표시·광고 실증(제14조): https://easylaw.go.kr/CSP/CnpClsMain.laf?popMenu=ov&csmSeq=1301&ccfNo=4&cciNo=2&cnpClsNo=2
- KCIA 광고자문(자율): https://kcia.or.kr/ad/about/intro.php
- 행정처분 통계: https://cosinkorea.com/mobile/article.html?no=56505
- 실무 통증(마케팅 vs RA): https://www.jm.co.kr/231
