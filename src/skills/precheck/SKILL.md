---
name: cosmetic-ad-precheck
description: Use BEFORE publishing or reviewing Korean cosmetics product/marketing copy (화장품 광고·상품 카피). Pre-screens text against 화장품법 제13조 and the MFDS prohibited-expression list (의약품/시술 오인, 기능성 범위초과, 배타적 절대표현), proposes compliant rewrites, and builds a 제14조 substantiation checklist. Trigger on: 화장품 광고, 상품 상세, 광고 문구 검수, ad copy compliance, cosmetics claims, 식약처 금지표현.
---

# 화장품 광고 컴플라이언스 사전 점검 (Sim-Copilot)

Pre-screen cosmetics ad copy the way 식약처 enforces 화장품법 제13조. Deterministic detection + fixed compliant rewrites + a 제14조 substantiation checklist.

## When to use
The user is writing/reviewing Korean cosmetics product or marketing copy and wants to avoid 의약품 오인·과장 광고 before publishing.

## Workflow
1. Locate the copy: product-detail HTML/markdown, marketing strings, or a pasted snippet.
2. Run the linter:
   - Whole file: `python -m linter scan <path>` (run from the plugin `src/` dir)
   - Single line: MCP tool `score_claim(text)` via the `cosmetic-ad` server
3. Read each finding: `rule_id`, `severity` (high/medium/low), cited `clause` (제13조 호), and the deterministic `rewrite`.
4. Apply the rewrites (or delete) for high/medium findings. Confirm 완화 vs 치료, and keep only 비인체유래(식물/우유) 엑소좀 wording.
5. For SUB-* findings, generate the substantiation packet: `substantiation_checklist(path)` — fill the `evidence_on_hand` column; any 미보유 high-risk claim must be removed or evidenced within 15일 (제14조).
6. Re-run `python -m linter selftest` to confirm the rule engine is intact.

## CI usage
`python -m linter scan <path>` exits 0 and prints findings as JSON; wire it into a pre-publish/CI step and fail the build when high-severity findings are present.

## Notes
- Detection is deterministic (pure functions); rewrites come from a fixed table — same input, same output.
- The rule pack (`linter/data/rulepack.json`) cites the statute clause + a public source URL for every rule. Provenance: `rules/evidence.md`.
- This is a pre-screen aid, not legal advice; KCIA 광고자문 is voluntary, so this fills the missing pre-launch gate.
