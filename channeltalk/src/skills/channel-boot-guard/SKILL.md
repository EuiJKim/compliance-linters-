---
name: channel-boot-guard
description: Use BEFORE shipping or reviewing a Channel Talk (채널톡) SDK integration — anywhere code calls ChannelIO('boot', ...) / ChannelService.boot(...) or loads ch-plugin-web.js. Flags missing user verification (memberHash/HMAC), client-side secrets, over-shared sensitive PII in the boot profile (주민번호/카드/계좌), sync script loading, and PII boot before consent. Trigger on: 채널톡, channel talk, ChannelIO boot, channel.io, memberHash, 위젯 연동, chat widget integration.
---

# Channel Talk 연동 안전 점검 (channel-boot-guard)

Statically check a Channel Talk integration against Channel Talk's OWN docs + 개인정보보호법, per boot() call.

## When to use
The team is integrating or reviewing Channel Talk (web SDK / loader / mobile) and wants to avoid impersonation, leaked secrets, PII oversharing, and consent issues before shipping.

## Workflow
1. Point at the integration: the component/file that loads the SDK and calls `boot`.
2. Run the linter (from the plugin `src/` dir):
   - File: `python -m linter scan <path>`
   - Snippet: MCP tool `score_boot(text)` via the `channel-boot-guard` server
3. Read each finding: `rule_id`, `severity` (error/warn/info), `clause` (Channel Talk doc or 개인정보보호법), `category`, and `fix`.
4. Fix: pass a server-generated `memberHash` with `memberId` (never hardcode it; never run `createHmac` in client code); drop 주민번호/카드/계좌 from the boot `profile`; load the SDK script `async`; gate a PII-bearing `boot` behind user consent.
5. PR gate: `python -m linter diff <before> <after>` — exits non-zero if a BLOCKING (error/warn) rule remains or is introduced. INFO findings never block.
6. Re-run `python -m linter selftest` to confirm the rule engine is intact.

## Notes
- The `boot_objects()` primitive brace-balances each boot() option object, so a `memberHash` in a *different* boot call cannot mask a missing one (analogous to the companion plugin's footer-total scope test).
- ERROR/WARN rules are pure functions of static text (deterministic, CI-gating). The only INFO rule (CHT007 server-side) is an advisory text proxy and never affects the exit code.
- Provenance: every rule → a Channel Talk doc URL or a statute, in `rules/evidence.md`.
- Legal framing: Channel Talk is a 수탁자 (개인정보보호법 제26조 위탁), not a 제3자 (제17조).
- This is a pre-ship aid, not legal advice.
