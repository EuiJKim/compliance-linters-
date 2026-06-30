# 규칙 출처(provenance) — 모든 규칙은 공개 자료로 검증 가능

## Anchor: 마이리얼트립 — 공개적으로 지목된 가격 다크패턴
- **한국소비자원(2026-03)** 6개 OTA(놀·마이리얼트립·와그·KKday·클룩·트리플) 해외여행 상품 200개 조사: 첫 화면이 **성인 기준 최소가만** 표시(총액·필수수수료 미포함)하는 **순차공개 가격책정** 등 지적. **마이리얼트립은 지목 후 "성인 기준 최소 가격 OO원" + "별도 수수료 부과" 안내 문구를 추가**(= 우리 clean-control).
  - https://v.daum.net/v/20260324120219670 · https://www.krcom.co.kr/news/articleView.html?idxno=122215
  - 통계 보강(합산치, 회사 개별 수치 아님): https://www.traveldaily.co.kr/news/articleView.html?idxno=70394 · https://www.news1.kr/economy/trend/6111702
- **라이브 드립 사례(아카이브 권장)**: https://experiences.myrealtrip.com/products/3851257 — "199,550원~ / 최소 인원 1명", 첫 화면 총액 없음.
- **공정위 제재(사업자정보 미표시, MRT 지목)**: https://www.korea.kr/briefing/pressReleaseView.do?newsId=156738274 — 전자상거래법 제10조/제20조 위반 → SELLER-INFO 규칙.

## 법적 taxonomy (공정위 다크패턴 6유형 / 전자상거래법 제21조의2)
- 전자상거래법 **제21조의2**(다크패턴 금지) 시행 **2025-02-14**; 온라인 다크패턴 **소비자보호 지침** 시행 **2025-10-24**; 순차공개 가격책정 **계도기간 종료 2025-08-13**.
  - 지침 보도자료: https://www.korea.kr/briefing/pressReleaseView.do?newsId=156721448

## 규칙 → 6유형 / 조문
- DRIP-FROMPRICE / DRIP-NOTOTAL → **순차공개 가격책정**, 제21조의2 ①1 (첫 화면 총액 표시 의무). **라이브 검증.**
- BASELINE-CHILD → 기만적 가격표시(어린이/최소가 기준), 제21조의2 ①1 (소비자원 지적 패턴).
- PRECHECK-ADDON → **특정옵션 사전선택**, 제21조의2 ①2.
- AUTORENEW-NONOTICE → **숨은갱신**, 제13조 ⑥ / 제21조의2.
- REPROMPT-NOOPTOUT → **반복간섭**, 제21조의2 ①5.
- SELLER-INFO-MISSING → **사업자정보 미표시**, 제10조 ① / 제20조 ② (공정위 MRT 제재). 사업자등록번호 체크섬 검증 포함.

## 국제 taxonomy 교차참조
- deceptive.design 유형: https://www.deceptive.design/types
- FTC "Bringing Dark Patterns to Light"(2022): https://www.ftc.gov/reports/bringing-dark-patterns-light

## 정합성 주의(심사자 확인용)
1. 소비자원 **20.5% / 2.5% / 22% / 50%는 6개 OTA 합산치** — 마이리얼트립 개별 비율로 주장하지 않음. 회사 특정 사실은 "지목 후 문구 추가"만 사용.
2. 공정위 **사업자정보 미표시 제재는 드립프라이싱과 별개**(제10조/제20조). SELLER-INFO 규칙은 별도 family로 분리.
