# 질문 5문항 — 채널톡 channel-boot-guard

한 줄: 채널톡 공식 문서와 실제 사고에서 문제를 읽고, "같은 boot 호출 안에 검증이 있는가"까지 파싱해, AI로 오주장을 스스로 철회하며 다듬은 연동 안전 린터.

1. 무엇을 / 누가 / 어떤 상황에서
채널톡 위젯/SDK(`ChannelIO('boot', {...})`)를 임베드하는 웹·앱 개발자가 Codex/CI에서, 연동 코드를 배포·리뷰 전에 점검합니다. 잡아내는 것은 5가지 구체적 결함: ① memberHash 없이 memberId만 넘기는 임퍼소네이션 허용(CHT001), ② memberHash만 있고 memberId가 없는 orphan hash(CHT002), ③ 하드코딩된 정적 해시 문자열(CHT003), ④ HMAC 시크릿 키가 클라이언트 코드에 노출(CHT004), ⑤ 주민번호·계좌 등 민감정보가 profile로 그대로 전송(CHT005), 그리고 성능/동의 이슈(CHT006 동기 로딩, CHT008 동의 전 PII 전송). MCP 툴 `lint_boot`(파일 스캔)·`diff_boot`(before/after 비교로 PR 게이트)로 수정안까지 제시합니다.

2. 왜 이 문제인가 — 공식 문서 + 실제 사고에서 도출
채널톡 공식 문서(User Verification, developers.channel.io/en/articles/cca4bd14)가 "memberHash는 HMAC-SHA256으로 서버에서 생성" "시크릿 키는 클라이언트가 접근 못하는 곳에 보관"을 명시합니다. 2023-04 채널코퍼레이션의 미동의 개인정보 이관 논란(개인정보위/KISA 통지, mt.co.kr 보도)은 실제 사례입니다. 이 두 결함 — 사용자검증 누락으로 인한 임퍼소네이션, 동의 없는 PII 이관 — 은 배포 전 정적 코드 스캔으로 결정론적으로 잡히는데도 채널톡 생태계에 그런 린터가 없었습니다.

3. 어떻게 작동하나 — 호출 단위로 정확히 뜯어봄
8개 규칙(CHT001~008, [rulepack.json](src/linter/data/rulepack.json))을 채널톡 공식 문서 3종(User Verification/Boot Option/Web Quickstart) + 개인정보보호법 제3·15·23·24·26조에 조문 단위로 매핑했습니다. 핵심은 신규 primitive `boot_objects()`([scope.py](src/linter/scope.py), 80줄) — 정규식만으로는 "파일 어딘가에 memberHash가 있다"와 "이 boot() 호출 안에 memberHash가 있다"를 구분 못 하는데, 중괄호 균형 파싱으로 각 `ChannelIO('boot', {...})` 호출의 객체 리터럴 경계를 정확히 잘라내 호출 단위로 판정합니다. CHT001~006/008(ERROR/WARN)은 순수 정적 매칭이라 CI를 차단하고, 휴리스틱 성격의 CHT007('use client' 부재→서버실행 추정)만 INFO로 비차단 처리해 오탐이 빌드를 막지 않게 했습니다. MCP 서버([mcp_server.py](src/linter/mcp_server.py))는 `lint_boot`/`score_boot`/`boot_checklist`/`diff_boot`/`list_rules` 5개 툴을 노출합니다.

4. AI를 어떻게 활용했나 — 틀린 주장을 스스로 거둠
채널톡 문서·2023 사고·개인정보보호법을 리서치해 규칙 초안을 만들었지만, 적대적 검증(adversarial review) 과정에서 스스로 확인한 오류를 철회했습니다: (a) "Channel Talk profile 필드는 4개뿐"이라는 닫힌 집합 주장을 철회 — 실제로는 `setProperty`로 custom field 추가가 가능해, CHT005는 필드 개수가 아니라 민감/고유식별정보 denylist + 법 조문에만 근거하도록 재작성. (b) "2023년 사고로 제재/과징금" 표현을 "과징금 확정 사실 없음, 미동의 이관 패턴을 답습할 위험"으로 정정([evidence.md](src/rules/evidence.md) 정직성 가드레일 항목 1). (c) CHT004(엔트로피 추정)·CHT007(휴리스틱)을 ERROR에서 INFO/비차단으로 강등해 오탐이 CI를 막지 않게 조정. 리서치 → 초안 규칙 → 적대적 검증으로 자기 주장 반박 → boot_scope/엔진/MCP 구현 → 최종 리뷰 순으로 진행했고, 원본 리서치·수정 로그를 보존했습니다.

5. 어떻게 검증했나 — 거짓음성까지 잡아 증명
골든 selftest 15개 케이스([selftest.log](src/fixtures/sample-integration/selftest.log)) — 규칙별 bad/clean 쌍(CHT001~008) + 익명 boot(pluginKey만, 정상 케이스 CHT009) + 8개 결함을 한 번에 결합한 known-bad 통합 케이스 — 전부 PASS. 유닛 테스트 28개: test_rules.py 11개, test_precision.py 6개(중괄호 균형·quoted/shorthand 키 등 정밀도 케이스), test_scope.py 5개, test_engine.py 4개, test_mcp.py 2개. 실제 파일 쌍 [before.jsx](src/fixtures/sample-integration/before.jsx)→[after.jsx](src/fixtures/sample-integration/after.jsx)에 `diff_boot`를 돌려 5개 위반(CHT001·005·006·007·008)이 모두 fixed, remaining/regressed 0으로 확인([mcp-transcript.txt](src/fixtures/sample-integration/mcp-transcript.txt)). 독립 리뷰 라운드에서 거짓음성 2건(따옴표로 감싼 키, `data-async` 속성을 boot async 옵션으로 오인)을 실제로 잡아내 수정 + 회귀 테스트를 추가했고, 정규식 리터럴 안의 boot() 오탐이나 npm 번들러 로더 미지원 같은 한계는 감추지 않고 문서에 명시했습니다.
