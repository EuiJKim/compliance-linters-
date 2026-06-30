# honest-ux-darkpattern — 체크아웃 다크패턴 정적 린터 (마이리얼트립)

> 이커머스·여행 **체크아웃/상품/가격 화면**의 다크패턴을 출시 전에 **공정위 다크패턴 6유형 + 전자상거래법 제21조의2** 기준으로 자동 점검하고, 합법 형태로 고치는 법을 제시하며, **before/after 컴플라이언스 회귀 게이트**까지 제공하는 **Codex 플러그인**.

AX 해커톤 예선 제출물 · 대상 기업 **마이리얼트립(MyRealTrip)**.

---

## 1. 무엇을 / 누가 / 어떤 상황에서
- **누가**: 이커머스·OTA의 프론트엔드/커머스 개발자, 마케팅 자동화 담당자.
- **무엇을**: 체크아웃·상품·가격 화면 텍스트/템플릿을 다크패턴 기준으로 정적 점검 + 수정안 + PR 회귀 게이트.
- **어떤 상황에서**: 화면을 **배포하기 전(또는 검수·CI 단계)**.

한 줄: **"드립프라이싱 등 다크패턴을 배포 전에 잡는 정적 게이트 — 사후 제재가 아니라 사전 차단."**

---

## 2. 왜 이 문제인가 (공개·검증 가능한 근거)
- **소비자원이 마이리얼트립을 지목**: 2026-03 6개 OTA 조사에서 첫 화면이 **성인 기준 최소가만** 노출(총액·필수수수료 미포함)하는 **순차공개 가격책정**을 지적 → 마이리얼트립은 이후 **"성인 기준 최소 가격 OO원" + "별도 수수료 부과"** 문구를 추가([daum/krcom](https://v.daum.net/v/20260324120219670)). 이 수정본이 본 린터의 clean-control.
- **라이브 드립 사례**: https://experiences.myrealtrip.com/products/3851257 — "199,550원~ / 최소 인원 1명", 첫 화면 총액 없음.
- **공정위 제재(사업자정보 미표시, MRT 지목)**: https://www.korea.kr/briefing/pressReleaseView.do?newsId=156738274 (제10조/제20조) → SELLER-INFO 규칙.
- **법적 기준**: 전자상거래법 **제21조의2 다크패턴 6유형**(시행 2025-02-14; 지침 2025-10-24)이라는 **객관적 정답지** 존재.

> "그 기업"(소비자원·공정위가 MRT를 지목) + "그 산업"(전 OTA 공통) + "그 고객"(기만적 가격으로부터 보호)에 매핑.

---

## 3. 어떻게 작동하나 — 규칙(6유형 매핑) + 결정론 스코프

| rule_id | 6유형 | 검사 |
|---|---|---|
| DRIP-FROMPRICE | 순차공개 가격책정 | "원~/부터/최소 인원·가격/1인/성인 기준" 유인가 + 같은 view에 총액/소비자원 문구 없음 |
| DRIP-NOTOTAL | 순차공개 가격책정 | 필수 수수료(유류할증료·세금 등) 있는데 같은 view에 총액 없음 |
| BASELINE-CHILD | 기만적 가격표시 | 어린이 가격 근처에 '성인' 기준 표기 없음 |
| PRECHECK-ADDON | 특정옵션 사전선택 | 보험·멤버십 등 유료/동의 옵션 `checked` 기본 선택 |
| AUTORENEW-NONOTICE | 숨은갱신 | 자동갱신 표기 + 사전 고지/별도 동의 없음 |
| REPROMPT-NOOPTOUT | 반복간섭 | 이탈 재확인 팝업 + '다시 묻지 않기' 없음 |
| SELLER-INFO-MISSING | 사업자정보 미표시 | 상호·대표자·주소·전화 누락 또는 사업자등록번호 체크섬 오류 |

**핵심 결정론 primitive `view_of()`**: "총액이 같은 화면(블록)에 있는가"를 본다 — 멀리 떨어진 **푸터 총액이 첫 화면 드립 플래그를 가리지 못하도록** 블록 윈도우로 스코핑. (그냥 grep과의 차이)

---

## 4. 설치 & 실행 (Codex 플러그인, stdlib only)
플러그인 루트 `src/`, 매니페스트 `src/.codex-plugin/plugin.json`. 의존성 0(Python 표준 라이브러리).

CLI — `src/`에서:
```bash
python -m linter scan <체크아웃파일>          # 위반 + 수정안(JSON)
python -m linter diff <before> <after>        # 회귀 게이트(remaining/regressed 시 non-zero exit)
python -m linter selftest                     # 골든 픽스처 검증 (12 passed)
```
MCP 도구: `lint_listing`, `score_claim`, `compliance_checklist`, `diff_compliance`, `list_rules`.
CI: `diff`의 비정상 종료코드로 다크패턴 회귀를 PR에서 차단.

---

## 5. 어떻게 검증했나 (재현 가능)
- **골든 selftest 12/12 PASS** — 라이브 MRT 드립 패턴(known-bad), 소비자원-수용 수정본(clean), **스코프 증명**(푸터 총액이 첫 화면 드립을 안 가림), 6유형 bad/clean 쌍, 사업자번호 체크섬. (`fixtures/sample-checkout/selftest.log`)
- **결정론**: 순수 함수, 동일 입력=동일 출력. 심사자가 `score_claim`/`diff`로 직접 재현.
- **유닛 테스트 14개** + **before/after diff 데모**(`fixtures/sample-checkout/`).
- **출처 추적**: 모든 규칙 → `rules/evidence.md`의 공개 URL + 조문.

---

## 6. AI를 어떻게 활용했나
문제 발굴(소비자원·공정위·라이브 사이트 다각도 리서치 워크플로우) → 적대적 검증(라이브 페이지로 CANCEL-FOOTERONLY 규칙 반증·삭제, 소비자원 수치=합산치 교정) → 9.5 루브릭 3인 패널 채점 → 규칙·엔진·스킬·MCP·골든셋 구현·검증. 전체 대화는 `logs/`에 원본 보존.

---

## 7. 정직한 한계
- **법적 클리어런스가 아니라 사전 점검 보조** — 최종 판단은 사람(법무/준법). 다크패턴은 맥락·이미지 종합 판단.
- **정적 텍스트/템플릿만** 검사(런타임 DOM·시각 인상 미대상). 자유 텍스트 재현율은 정밀도 우선.
- **정합성 주의**: 소비자원 20.5%/2.5%는 **6개 OTA 합산치**(MRT 개별 수치 아님); 공정위 제재는 **사업자정보 미표시**(드립과 별개).
- 룰팩은 스냅샷 — 규정 변경 시 갱신.

---

## 8. 출처
- 소비자원 지목·수정: https://v.daum.net/v/20260324120219670 · https://www.krcom.co.kr/news/articleView.html?idxno=122215
- 통계(합산): https://www.traveldaily.co.kr/news/articleView.html?idxno=70394 · https://www.news1.kr/economy/trend/6111702
- 라이브 드립: https://experiences.myrealtrip.com/products/3851257
- 공정위 다크패턴 지침: https://www.korea.kr/briefing/pressReleaseView.do?newsId=156721448
- 공정위 MRT 사업자정보 제재: https://www.korea.kr/briefing/pressReleaseView.do?newsId=156738274
- deceptive.design: https://www.deceptive.design/types · FTC: https://www.ftc.gov/reports/bringing-dark-patterns-light
