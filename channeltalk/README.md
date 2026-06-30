# channel-boot-guard — 채널톡 SDK 연동 안전 정적 린터

> 개발자가 **채널톡(Channel Talk) 위젯 연동 코드**를 배포 전에 점검 — 사용자 검증(memberHash) 누락, 클라이언트 시크릿 노출, boot profile의 민감정보 과다전송, 동기 스크립트 로딩, 동의 전 PII 전송을 **채널톡 공식 문서 + 개인정보보호법** 기준으로 잡아내는 **Codex 플러그인**.

AX 해커톤 예선 제출물 · 대상 기업 **채널톡(채널코퍼레이션)**.

---

## 1. 무엇을 / 누가 / 어떤 상황에서
- **누가**: 채널톡 위젯/SDK를 연동하는 웹·앱 개발자(채널톡을 임베드하는 수천 개 사이트 + 채널톡 자사 팀).
- **무엇을**: `ChannelIO('boot', …)` / `ChannelService.boot(…)` / `ch-plugin-web.js` 로딩 코드를 정적 점검 + 수정안 + before/after PR 게이트.
- **어떤 상황에서**: 연동 코드를 **배포/리뷰하기 전(CI 포함)**.

한 줄: **"채널톡 연동의 보안·프라이버시 사고를 머지 전에 잡는 정적 게이트."**

---

## 2. 왜 이 문제인가 (공개·검증 가능한 근거)
- **채널톡 자사 문서가 명시한 의무**: memberId만 넘기고 **memberHash(HMAC-SHA256) 사용자 검증을 빠뜨리면 임퍼소네이션** 가능; **시크릿 키는 클라이언트에 두면 안 됨** ([User Verification 문서](https://developers.channel.io/en/articles/cca4bd14)). 위젯은 **클라이언트 전용**이며 스크립트는 **async** 로드 권장 ([Web Quickstart](https://developers.channel.io/docs/web-quickstart)).
- **개인정보 사고 맥락**: 2023년 채널톡 **미동의 개인정보 이관 논란**(개인정보위/KISA 통지·조치) — 동의 전 PII 전송 위험의 실제 사례 ([머니투데이](https://www.mt.co.kr/future/2023/04/26/2023042409573285108)). *주의: 과징금 확정 사실 없음 → "패턴 답습 위험"으로만 표기.*
- **법적 기준**: 민감/고유식별정보 최소수집(개인정보보호법 제3·23·24조), 동의·위탁(제15·26조)이라는 **객관적 정답지** 존재. 채널톡 = **수탁자(제26조)**.

> "그 기업"(채널톡 자사 문서/2023 사고) + "그 산업"(임베드한 모든 사이트) + "그 고객"(임퍼소네이션·PII 노출로부터 보호)에 매핑.

---

## 3. 어떻게 작동하나 — 규칙 + boot_scope 결정론 primitive

| rule | 심각도 | 검사 | 근거 |
|---|---|---|---|
| CHT001 | error | 같은 boot 호출에 memberId 있고 memberHash 없음(임퍼소네이션) | 채널톡 User Verification |
| CHT002 | error | memberHash만 있고 memberId 없음 | 채널톡 Boot Option |
| CHT003 | error | memberHash 값이 문자열 하드코딩 | 채널톡 User Verification |
| CHT004 | error | 클라이언트 코드에 `createHmac('sha256', …)` | 채널톡(시크릿 키 클라이언트 금지) |
| CHT005 | error | boot profile에 주민번호/카드/계좌/비밀번호 등 | 개인정보보호법 제23·24·3조 |
| CHT006 | warn | `ch-plugin-web.js` 동기 로딩(async 없음/`async=false`) | 채널톡 Web Quickstart |
| CHT007 | info | React 모듈에서 boot인데 `'use client'` 없음(자문) | 채널톡(클라이언트 전용) |
| CHT008 | warn | profile 포함 boot가 동의 가드 없이 호출 | 개인정보보호법 제15·26조 / 2023 사고 |

**핵심 신규 primitive `boot_objects()`**: 각 boot 호출의 옵션 객체를 **중괄호 균형 파싱**(문자열·주석 인식)으로 추출 → "이 memberId와 같은 호출 안에 memberHash가 있나"를 정확히 판정. 먼 곳의 다른 boot나 주석 처리된 해시가 누락을 가리지 못함.

---

## 4. 설치 & 실행 (Codex 플러그인, stdlib only)
플러그인 루트 `src/`, 매니페스트 `src/.codex-plugin/plugin.json`. 의존성 0.

```bash
python -m linter scan <연동파일>             # 위반 + 수정안(JSON)
python -m linter diff <before> <after>       # CI 게이트(ERROR/WARN 잔존·회귀 시 non-zero; INFO 비차단)
python -m linter selftest                    # 골든 픽스처 검증 (15 passed)
```
MCP 도구: `lint_boot`, `score_boot`, `boot_checklist`, `diff_boot`, `list_rules`.

---

## 5. 어떻게 검증했나 (재현 가능)
- **골든 selftest 15/15 PASS** — 규칙별 bad/clean 쌍 + 익명 boot clean + 결합 known-bad(`fixtures/sample-integration/selftest.log`).
- **결정론**: 순수 함수, 동일 입력=동일 출력. ERROR/WARN은 100% 정적 토큰 매칭. 심사자가 `score_boot`/`diff_boot`로 재현.
- **유닛 테스트 22개** + **before.jsx→after.jsx diff 데모**(5개 위반 모두 fixed, exit 0).
- **출처 추적**: 모든 규칙 → `rules/evidence.md`의 채널톡 문서 URL/조문.

---

## 6. AI를 어떻게 활용했나
문제 발굴(채널톡 공식 문서·2023 사고·표준 다각도 리서치 워크플로우) → 적대적 검증(CHT005 "필드 4개뿐" 오주장 철회·법조문 재anchoring, CHT007/엔트로피 휴리스틱 INFO 강등) → 9.5 루브릭 3인 패널 채점 → boot_scope primitive·규칙·엔진·스킬·MCP·골든셋 구현·검증. 전체 대화 `logs/` 원본 보존.

---

## 7. 정직한 한계
- **법적 클리어런스가 아니라 사전 점검 보조** — 최종 판단은 사람(보안/준법).
- **정적 코드/HTML만** 검사(런타임 데이터플로우 미대상). CHT007은 **휴리스틱이라 INFO·비차단**.
- 2023 사고는 **과징금 확정 없음** — "패턴 답습 위험"으로만 표기(CHT008).
- **CHT008은 근접 휴리스틱** — boot 주변 ±300자에 무관한 consent 토큰이 있으면 억제될 수 있음(CHT005가 민감정보는 별도 포착).
- **알려진 한계**: ① `boot_objects` 중괄호 파서는 JS **정규식 리터럴 내 `}`** 는 인식하지 않음(드문 케이스, 조용히 under-read). ② 공식 `@channel.io/...loader`(`<script>` 태그 없음)는 기본 async라 CHT006 비대상(정상 동작).
- 룰팩은 스냅샷 — 채널톡 문서·법 개정 시 갱신.

---

## 8. 출처
- 채널톡 User Verification: https://developers.channel.io/en/articles/cca4bd14
- 채널톡 Boot Option: https://developers.channel.io/en/articles/7f1c7aed
- 채널톡 Web Quickstart(클라이언트 전용·async): https://developers.channel.io/docs/web-quickstart
- 채널톡 Web SDK loader: https://github.com/channel-io/channel-web-sdk-loader
- 개인정보보호법: https://www.law.go.kr/lsEfInfoP.do?lsiSeq=195062
- 2023 미동의 이관 논란: https://www.mt.co.kr/future/2023/04/26/2023042409573285108 · https://m.boannews.com/html/detail.html?idx=117511
