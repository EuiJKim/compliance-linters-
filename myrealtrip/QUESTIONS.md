# 질문 5문항 — 마이리얼트립 honest-ux-darkpattern

한 줄: 소비자원이 콕 집은 다크패턴을, "총액이 같은 화면에 있는가"까지 뜯어보고, AI로 검증해 라이브 반증까지 거친 배포 전 회귀 게이트.

1. 무엇을 / 누가 / 어떤 상황에서
이커머스·OTA 개발자가 Codex/CI에서, 체크아웃·상품·가격 화면 카피를 배포·리뷰 전에 점검합니다. 7개 규칙([rulepack.json](src/linter/data/rulepack.json))이 잡는 것: 첫 화면 "199,550원~"처럼 최소가만 노출하고 총액이 없는 순차공개 가격책정(DRIP-FROMPRICE/DRIP-NOTOTAL), 성인가 아닌 어린이/최소 기준가 표시(BASELINE-CHILD), 여행자보험 등 유료 옵션 기본 체크(PRECHECK-ADDON), 사전고지 없는 멤버십 자동갱신(AUTORENEW-NONOTICE), "다시 묻지 않기" 없는 재확인 팝업(REPROMPT-NOOPTOUT), 사업자등록번호 미표시/체크섬 불일치(SELLER-INFO-MISSING). MCP `diff_boot` 격의 `diff_compliance`로 before/after 비교 PR 게이트(위반 잔존·회귀 시 CI 실패)까지 제공합니다.

2. 왜 이 문제인가 — 규제기관이 지목한 그 문제
한국소비자원이 2026-03 발표에서 놀·마이리얼트립·와그·KKday·클룩·트리플 등 6개 OTA 해외여행 상품 200개를 조사해 순차공개 가격책정(첫 화면에 성인 기준 최소가만 노출, 총액·필수수수료 미표시)을 지적했고([보도 참조](https://v.daum.net/v/20260324120219670)), 이후 마이리얼트립이 실제로 "성인 기준 최소 가격 OO원" + "별도 수수료 부과" 문구를 추가했습니다(이 전후 변화를 clean-control 픽스처로 사용). 별도로 공정위는 마이리얼트립을 사업자정보 미표시(전자상거래법 제10조·제20조)로 제재했습니다. 전자상거래법 제21조의2(다크패턴 금지, 시행 2025-02-14) + 공정위 6유형이라는 법적 정답지가 있는데도, 규제기관이 실제로 지목한 결함을 배포 전에 자동으로 잡는 도구가 없었습니다.

3. 어떻게 작동하나 — grep이 아니라 "어디를 볼지"를 분해
7개 규칙을 전자상거래법 제10·13·20·21조의2에 조문 단위로 매핑했습니다([rulepack.json](src/linter/data/rulepack.json)). 핵심 primitive `view_of(text, pos, max_chars=300)`([scope.py](src/linter/scope.py))는 빈 줄이나 `</div></li></article></section></td></tr></ul>` 같은 HTML 블록 경계로 위치 주변을 잘라내, "총액이 드립 가격과 같은 화면(블록)에 있는가"를 판정합니다 — 이게 없으면 페이지 맨 아래 푸터의 총액이나 다른 상품 카드의 총액이 첫 화면 드립 위반을 거짓으로 지워버립니다(scope-footer-total 픽스처가 이 회귀를 고정 검증). 사업자정보는 체크섬(BRN 유효성 검증)까지 포함한 별도 family로 분리했습니다. MCP 서버는 `lint_listing`/`score_claim`/`compliance_checklist`/`diff_compliance`/`list_rules` 5개 툴을 노출하며, 순수 Python stdlib로 외부 의존성이 없습니다.

4. AI를 어떻게 활용했나 — 라이브로 자기 규칙을 반증
소비자원 발표·공정위 제재·라이브 사이트를 다각도로 리서치해 규칙 초안을 만들었지만, 실제 라이브 페이지에 대조하며 적대적 검증으로 두 가지를 스스로 깎아냈습니다: (a) 처음 만든 'CANCEL-FOOTERONLY' 규칙을 라이브 사이트에서 반증해 삭제 — 실제로는 오탐을 유발하는 패턴이었음을 확인. (b) 소비자원 수치(20.5%/2.5%/22%/50%)가 마이리얼트립 개별 비율이 아니라 6개 OTA 합산치임을 교정해, "회사가 지목 후 문구를 추가했다"는 확인 가능한 사실만 근거로 남겼습니다([evidence.md](src/rules/evidence.md) 정합성 주의 항목). 리서치 → 9.5 루브릭 3인 패널 채점 → view_of/규칙/엔진/MCP 구현 → 최종 독립 리뷰 순으로 진행했고, 원본 리서치 로그를 보존했습니다.

5. 어떻게 검증했나 — 반증까지 담은 골든셋
골든 selftest 12개 케이스([selftest.log](src/fixtures/sample-checkout/selftest.log)) — 라이브 드립 패턴(known-bad-checkout), 소비자원 지적 후 실제 수정본(clean-remediated), 스코프 회귀 방지 픽스처(scope-footer-total), 6유형별 bad/clean, 사업자번호 체크섬 실패/성공 케이스 — 전부 PASS. 유닛 테스트 21개: test_precision.py 7개, test_engine.py 5개, test_seller.py 4개, test_mcp.py 2개, test_scope.py 3개. 실제 [before.txt](src/fixtures/sample-checkout/before.txt)→[after.txt](src/fixtures/sample-checkout/after.txt)에 `diff_compliance`를 돌려 5개 위반(DRIP-FROMPRICE·DRIP-NOTOTAL·PRECHECK-ADDON·AUTORENEW-NONOTICE·REPROMPT-NOOPTOUT)이 모두 fixed, remaining/regressed 0으로 확인([mcp-transcript.txt](src/fixtures/sample-checkout/mcp-transcript.txt)). 순수 함수라 동일 입력=동일 출력으로 결정론 재현이 가능하고, 독립 리뷰가 잡은 정밀도 버그를 수정 + 회귀 테스트를 추가했습니다.
