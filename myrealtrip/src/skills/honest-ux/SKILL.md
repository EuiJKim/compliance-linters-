---
name: honest-ux-darkpattern
description: Use BEFORE shipping or reviewing e-commerce/travel checkout, product, or pricing UI (체크아웃·상품·가격 화면, 결제 플로우). Flags 공정위 다크패턴 6유형 / 전자상거래법 제21조의2 violations — drip pricing (첫 화면 총액 누락), pre-checked paid add-ons (옵션 사전선택), hidden auto-renew (숨은갱신), nagging re-prompts (반복간섭), and missing seller info (사업자등록번호). Trigger on: 다크패턴, 가격표시, 드립프라이싱, 체크아웃 검수, dark pattern, checkout review, drip pricing, OTA pricing.
---

# 다크패턴 사전 점검 (honest-ux)

Statically pre-screen checkout/pricing UI the way 공정위 enforces 전자상거래법 제21조의2. Block-scoped, deterministic detection + remediation + a before/after compliance gate.

## When to use
The team is building or reviewing a checkout/product/pricing view and wants to avoid 다크패턴 (특히 순차공개 가격책정 / drip pricing) before shipping.

## Workflow
1. Locate the view: rendered checkout/product HTML, a pricing/template descriptor, or pasted copy.
2. Run the linter (from the plugin `src/` dir):
   - Whole file: `python -m linter scan <path>`
   - Single string: MCP tool `score_claim(text)` via the `honest-ux` server
3. Read each finding: `rule_id`, `severity`, cited `clause` (제21조의2 호), `category` (6유형), and the `rewrite` (remediation).
4. Fix high/medium findings. For drip: show 총금액(필수 수수료 포함) on the first screen, or the 소비자원-accepted disclosure (성인 기준 최소 가격 + 별도 수수료). Uncheck pre-selected paid options. Add auto-renew 사전 고지. Provide 다시 묻지 않기. Show 상호·대표자·주소·전화·유효 사업자등록번호.
5. PR gate: `python -m linter diff <before> <after>` — exits non-zero if violations remain or a regression is introduced (`remaining`/`regressed`). Wire into CI.
6. Re-run `python -m linter selftest` to confirm the rule engine is intact.

## Notes
- Detection is deterministic (pure functions over static text); the `view_of` block-scope primitive ensures a far-away footer total does NOT suppress a true first-screen drip flag.
- Every rule cites the 6유형 + 전자상거래법 clause + a public source. Provenance: `rules/evidence.md`.
- Integrity: 소비자원 20.5%/2.5% figures are 6-OTA POOL aggregates (not an MRT per-company rate); the 공정위 seller-info sanction is identity-disclosure (제10조/제20조), distinct from the 제21조의2 pricing rules.
- This is a pre-screen aid, not legal advice.
