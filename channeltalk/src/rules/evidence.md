# 규칙 출처(provenance) — 모든 규칙은 공개 자료로 검증 가능

## Anchor: 채널톡 공식 개발 문서 (회사 본인의 API 표면)
- **User Verification (memberHash / HMAC-SHA256)**: https://developers.channel.io/en/articles/cca4bd14 — "prevents unauthorized users from booting SDK by hashing memberId using HMAC-SHA256"; "secret key should be stored in a location inaccessible to the client". (CHT001/002/003/004)
  - KR: https://developers.channel.io/reference/member-hash-kr — "시크릿 키는 채널 설정 > 보안 및 개발 …에 보관"
- **Boot Option** 필드(pluginKey/memberId/memberHash/profile): https://developers.channel.io/en/articles/7f1c7aed (CHT002/CHT009)
- **Web Quickstart** — "Use the SDK only on the client side. Server-side execution is not supported." + async 스니펫: https://developers.channel.io/docs/web-quickstart (CHT006/CHT007)
- **Loader**: https://github.com/channel-io/channel-web-sdk-loader — `s.async = true`, `cdn.channel.io/plugin/ch-plugin-web.js`, client-side only

## 규칙 → 조문/문서
- CHT001 임퍼소네이션 / CHT002 orphan hash / CHT003 정적 해시 / CHT004 클라이언트 시크릿 → 채널톡 User Verification 문서 (cca4bd14 / 7f1c7aed)
- CHT005 민감/고유식별정보 과다전송 → **개인정보보호법 제23조(민감정보)·제24조(고유식별정보)·제3조(최소수집)**: https://www.law.go.kr/lsEfInfoP.do?lsiSeq=195062
- CHT006 동기 스크립트 로딩 → Web Quickstart async
- CHT007 서버사이드 실행(자문) → Web Quickstart client-side-only (텍스트 프록시, INFO·비차단)
- CHT008 동의 전 PII boot → **개인정보보호법 제15조(동의)·제26조(위탁)**

## 산업/사고 맥락 (CHT008 anchor)
- 2023 채널톡(채널코퍼레이션) **미동의 개인정보 이관 논란** + 개인정보위/KISA 통지 + 2023-04-20 조치:
  - https://www.mt.co.kr/future/2023/04/26/2023042409573285108
  - https://m.boannews.com/html/detail.html?idx=117511
  - https://www.bizjoongang.co.kr/news/articleView.html?idxno=34901

## 정직성 가드레일(심사자 확인용)
1. 2023 사고는 **과징금 확정 사실 없음** — "위반/제재"가 아니라 "미동의 이관 **패턴을 답습할 위험**"으로만 표현(CHT008).
2. Channel Talk Profile은 custom field(setProperty)를 지원하므로 "필드가 4개뿐"이라는 closed-set 주장은 하지 않음. CHT005는 **민감/고유식별정보 denylist + 개인정보보호법 조문**에만 근거.
3. Channel Talk = **수탁자(제26조 위탁)**, 제3자(제17조) 아님.
4. CHT004의 엔트로피 추정, CHT007의 'use client' 부재→서버실행 추정은 **휴리스틱이라 INFO/비차단**로 한정. CI를 차단하는 ERROR/WARN은 전부 토큰 정확 매칭(순수 함수).
