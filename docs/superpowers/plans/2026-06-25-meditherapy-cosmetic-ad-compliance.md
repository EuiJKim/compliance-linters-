# cosmetic-ad-compliance Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Codex plugin that statically pre-screens Korean cosmetics ad copy against 화장품법 제13조 + the MFDS prohibited-expression list, deterministically rewrites violations, and produces a 제14조 substantiation checklist — anchored on Meditherapy's 2025 MFDS advertising-suspension sanction.

**Architecture:** A pure-Python (stdlib-only) `linter` package with a 3-layer engine — PROHIBIT (unconditional banned tokens), CONTEXT (a real token-tagger handling context-dependent exceptions like 식물 엑소좀), SUBSTANTIATION (evidence-gating for absolute/functional claims). A frozen `rulepack.json` carries every rule + statute clause + source URL. A CLI (`python -m linter scan|selftest`) and a stdlib JSON-RPC MCP server expose it. A Codex `SKILL.md` orchestrates the workflow.

**Tech Stack:** Python 3.10+ standard library only (no pip deps); `unittest` for tests; JSON for data; Codex plugin manifest/skill/mcp formats.

**Conventions:**
- Project root = `C:\Users\ASUS\Desktop\AX 해커톤 예선과제 본문`. Plugin root = `src/`.
- All Python imports are package-rooted at `src/` (e.g. `from linter.model import make_finding`).
- Run unit tests from `src/`: `python -m unittest discover -s tests -t . -v`
- Run CLI from `src/`: `python -m linter selftest`
- Use whichever Python launches (`python` is 3.10.4, `python3` is 3.13.14; both fine).
- Commits are local checkpoints (the submission is a zip, not a repo).

---

## File Structure

```
src/
  .codex-plugin/plugin.json     # Codex manifest (required)
  .mcp.json                     # registers stdlib MCP server
  skills/precheck/SKILL.md      # Codex skill: orchestrates the workflow
  linter/
    __init__.py                 # marks package
    __main__.py                 # CLI: scan / selftest
    model.py                    # make_finding() — stable finding dict
    engine.py                   # scan(text): runs 3 layers, dedupes, attaches rewrites
    rules/
      __init__.py
      prohibit.py               # Layer 1: unconditional banned tokens (from rulepack)
      context.py                # Layer 2: token-tagger (exosome/treat/skin-age)
      substantiation.py         # Layer 3: absolute + functional claim evidence-gating
      rewrite_table.py          # FIX #1: deterministic rule_id -> rewrite map
    data/
      rulepack.json             # FIX #3: frozen rules + clause + source URL
      evidence_map.json         # claim rule_id -> required evidence type + source
    mcp_server.py               # FIX #3: stdlib JSON-RPC MCP server
  rules/evidence.md             # every rule_id -> public source URL provenance
  fixtures/
    precheck.fixtures.json      # golden set: input -> expected findings (incl. rewrites)
    sample-listing/listing.txt  # injected-defect demo product copy
  tests/
    test_prohibit.py
    test_context.py
    test_substantiation.py
    test_engine.py
README.md                       # at project root; what/who/how/verify/sources/5Q
logs/                           # auto-filled by the log hook (claude-code/*.jsonl)
```

---

## Task 0: Project skeleton + git

**Files:**
- Create: `src/.codex-plugin/plugin.json`, `src/linter/__init__.py`, `src/linter/rules/__init__.py`, `.gitignore`

- [ ] **Step 1: Init git + ignore caches**

Run (from project root):
```bash
git init -q
printf '%s\n' '__pycache__/' '*.pyc' 'log-hooks.zip' '.gstack/' > .gitignore
```

- [ ] **Step 2: Create package dirs and empty inits**

Run:
```bash
mkdir -p src/.codex-plugin src/skills/precheck src/linter/rules src/linter/data src/rules src/fixtures/sample-listing src/tests logs
: > src/linter/__init__.py
: > src/linter/rules/__init__.py
: > src/tests/__init__.py
```

- [ ] **Step 3: Write `src/.codex-plugin/plugin.json`**

```json
{
  "name": "cosmetic-ad-compliance",
  "version": "0.1.0",
  "description": "Pre-screens Korean cosmetics ad copy against 화장품법 제13조 and the MFDS prohibited-expression list, and builds a 제14조 substantiation checklist. Three layers: deterministic prohibition, context tagging, and evidence-gating. Anchored on Meditherapy's 2025 MFDS advertising-suspension sanction.",
  "skills": "./skills/",
  "mcpServers": "./.mcp.json"
}
```

- [ ] **Step 4: Commit**

```bash
git add -A && git commit -q -m "chore: scaffold cosmetic-ad-compliance plugin"
```

---

## Task 1: Finding model + frozen rulepack data

**Files:**
- Create: `src/linter/model.py`, `src/linter/data/rulepack.json`, `src/linter/data/evidence_map.json`

- [ ] **Step 1: Write `src/linter/model.py`**

```python
"""Stable finding shape shared by all layers. Plain dict so it JSON-serializes."""


def make_finding(match, rule_id, severity, clause, category, source, span,
                 rewrite=None, substantiation=None):
    return {
        "match": match,
        "rule_id": rule_id,
        "severity": severity,        # "high" | "medium" | "low"
        "clause": clause,            # e.g. "화장품법 제13조 제1호"
        "category": category,        # e.g. "의약품 오인"
        "source": source,            # public URL
        "span": [span[0], span[1]],
        "rewrite": rewrite,          # filled by engine from rewrite_table
        "substantiation": substantiation,  # dict for Layer 3, else None
    }
```

- [ ] **Step 2: Write `src/linter/data/rulepack.json`** (frozen; each rule carries its statute clause + public source)

```json
{
  "version": "2025.01",
  "prohibit": [
    {"id": "DRUG-REGEN", "severity": "high", "category": "의약품 오인", "clause": "화장품법 제13조 제1호",
     "patterns": ["피부\\s*재생", "세포\\s*재생"], "source": "https://kcia.or.kr/ad/about/law.php"},
    {"id": "DRUG-ANTI", "severity": "high", "category": "의약품 오인", "clause": "화장품법 제13조 제1호",
     "patterns": ["항염", "항균", "살균", "항암"], "source": "https://kcia.or.kr/ad/about/law.php"},
    {"id": "DRUG-WOUND", "severity": "high", "category": "의약품 오인", "clause": "화장품법 제13조 제1호",
     "patterns": ["상처\\s*치유", "상처\\s*치료"], "source": "https://kcia.or.kr/ad/about/law.php"},
    {"id": "PROC-NEEDLE", "severity": "high", "category": "시술 오인", "clause": "화장품법 제13조 제1호",
     "patterns": ["마이크로\\s*니들", "\\bMTS\\b", "니들"], "source": "https://www.cosinkorea.com/news/article.html?no=54081"},
    {"id": "PROC-DERMIS", "severity": "high", "category": "시술 오인", "clause": "화장품법 제13조 제1호",
     "patterns": ["진피층\\s*(까지|에)?\\s*(침투|전달)", "진피\\s*침투"], "source": "https://www.cosinkorea.com/news/article.html?no=54081"},
    {"id": "PROC-BOTOX", "severity": "high", "category": "의약품·시술 오인", "clause": "화장품법 제13조 제1호",
     "patterns": ["보톡스", "모톡스"], "source": "https://kcia.or.kr/ad/about/law.php"},
    {"id": "CHANNEL-EXCLUSIVE", "severity": "medium", "category": "전문·시술 오인", "clause": "화장품법 제13조 제2호 / 식약처 금지표현 별표",
     "patterns": ["병원전용", "피부과시술용", "피부과전용", "약국전용", "의사추천", "의사처방"], "source": "https://www.cosinkorea.com/news/article.html?no=54081"}
  ],
  "context": {
    "CTX-EXOSOME": {"severity": "high", "category": "원료·시술 오인", "clause": "식약처 금지표현 별표(2025-01-21)",
      "source": "https://www.beautynury.com/m/news/view/106793"},
    "CTX-TREAT": {"severity": "high", "category": "의약품 오인", "clause": "화장품법 제13조 제1호",
      "source": "https://kcia.or.kr/ad/about/law.php"},
    "CTX-SKINAGE": {"severity": "medium", "category": "사실과 다름·오인", "clause": "식약처 금지표현 별표(2025-01-21)",
      "source": "https://www.cosinkorea.com/news/article.html?no=54081"}
  },
  "substantiation": {
    "SUB-ABSOLUTE": {"severity": "low", "category": "배타적 절대표현(미실증)", "clause": "화장품법 제13조 제4호 / 별표 배타적 절대표현(최고/최상 등)",
      "patterns": ["최고", "최상", "넘버원", "No\\.?\\s*1", "\\d+\\s*위"], "source": "https://easylaw.go.kr/CSP/CnpClsMain.laf?popMenu=ov&csmSeq=1301&ccfNo=4&cciNo=2&cnpClsNo=1"},
    "SUB-FUNCTIONAL": {"severity": "medium", "category": "기능성 오인·범위초과", "clause": "화장품법 제13조 제2호",
      "patterns": ["미백", "주름\\s*개선", "자외선\\s*차단", "탈모\\s*완화"], "skip_if": "기능성화장품", "source": "https://kcia.or.kr/ad/about/law.php"}
  }
}
```

- [ ] **Step 3: Write `src/linter/data/evidence_map.json`**

```json
{
  "SUB-ABSOLUTE": {"evidence_type": "객관적 실증자료(소비자조사·판매/시장점유 데이터 등)", "clause": "화장품법 제14조(표시·광고 실증)", "source": "https://easylaw.go.kr/CSP/CnpClsMain.laf?popMenu=ov&csmSeq=1301&ccfNo=4&cciNo=2&cnpClsNo=2"},
  "SUB-FUNCTIONAL": {"evidence_type": "기능성화장품 심사/보고 + 인체적용시험 또는 인체외시험 자료", "clause": "화장품법 제13조 제2호 / 제14조", "source": "https://easylaw.go.kr/CSP/CnpClsMain.laf?popMenu=ov&csmSeq=1301&ccfNo=4&cciNo=2&cnpClsNo=2"}
}
```

- [ ] **Step 4: Commit**

```bash
git add -A && git commit -q -m "feat: finding model + frozen rulepack/evidence data"
```

---

## Task 2: PROHIBIT layer (Layer 1)

**Files:**
- Create: `src/linter/rules/prohibit.py`, `src/tests/test_prohibit.py`

- [ ] **Step 1: Write the failing test `src/tests/test_prohibit.py`**

```python
import unittest
from linter.rules import prohibit


class TestProhibit(unittest.TestCase):
    def ids(self, text):
        return sorted(f["rule_id"] for f in prohibit.scan(text))

    def test_skin_regen_is_high(self):
        fs = prohibit.scan("피부 재생 크림")
        self.assertEqual(len(fs), 1)
        self.assertEqual(fs[0]["rule_id"], "DRUG-REGEN")
        self.assertEqual(fs[0]["severity"], "high")
        self.assertEqual(fs[0]["clause"], "화장품법 제13조 제1호")

    def test_portmanteau_botox_caught(self):
        self.assertIn("PROC-BOTOX", self.ids("메디테라피인모톡스텐션업마스크"))

    def test_channel_exclusive_is_medium(self):
        fs = prohibit.scan("병원전용 앰플")
        self.assertEqual(fs[0]["rule_id"], "CHANNEL-EXCLUSIVE")
        self.assertEqual(fs[0]["severity"], "medium")

    def test_clean_copy_no_findings(self):
        self.assertEqual(prohibit.scan("수분 가득 보습 크림"), [])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd src && python -m unittest tests.test_prohibit -v`
Expected: FAIL (ModuleNotFoundError: linter.rules.prohibit)

- [ ] **Step 3: Write `src/linter/rules/prohibit.py`**

```python
"""Layer 1 — unconditional prohibited tokens, data-driven from rulepack.json."""
import json
import os
import re

from linter.model import make_finding

_RULEPACK = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "rulepack.json"))


def _rules():
    with open(_RULEPACK, encoding="utf-8") as fh:
        return json.load(fh)["prohibit"]


def scan(text):
    findings = []
    for rule in _rules():
        for pat in rule["patterns"]:
            for m in re.finditer(pat, text):
                findings.append(make_finding(
                    m.group(0), rule["id"], rule["severity"], rule["clause"],
                    rule["category"], rule["source"], m.span()))
    return findings
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd src && python -m unittest tests.test_prohibit -v`
Expected: PASS (4 tests)

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -q -m "feat: PROHIBIT layer (Layer 1)"
```

---

## Task 3: CONTEXT layer (Layer 2 — the real token-tagger, FIX #2)

**Files:**
- Create: `src/linter/rules/context.py`, `src/tests/test_context.py`

- [ ] **Step 1: Write the failing test `src/tests/test_context.py`**

```python
import unittest
from linter.rules import context


class TestContext(unittest.TestCase):
    def ids(self, text):
        return sorted(f["rule_id"] for f in context.scan(text))

    def test_bare_exosome_is_high(self):
        fs = context.scan("엑소좀 세럼")
        self.assertEqual([f["rule_id"] for f in fs], ["CTX-EXOSOME"])
        self.assertEqual(fs[0]["severity"], "high")

    def test_plant_exosome_passes(self):
        self.assertEqual(context.scan("식물 엑소좀 세럼"), [])

    def test_plant_exosome_no_space_passes(self):
        self.assertEqual(context.scan("식물엑소좀 앰플"), [])

    def test_milk_exosome_passes(self):
        self.assertEqual(context.scan("우유 엑소좀"), [])

    def test_treat_is_high_relief_passes(self):
        self.assertEqual(self.ids("여드름 치료"), ["CTX-TREAT"])
        self.assertEqual(self.ids("여드름  치료"), ["CTX-TREAT"])  # double space
        self.assertEqual(context.scan("여드름 완화"), [])

    def test_skinage_needs_number(self):
        self.assertEqual(context.scan("피부나이 관리"), [])
        self.assertEqual(self.ids("피부나이 -10살"), ["CTX-SKINAGE"])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd src && python -m unittest tests.test_context -v`
Expected: FAIL (ModuleNotFoundError: linter.rules.context)

- [ ] **Step 3: Write `src/linter/rules/context.py`**

```python
"""Layer 2 — context-sensitive tagger. Resolves exceptions a blocklist cannot:
- 엑소좀 banned, but 식물/우유(비인체유래) 엑소좀 allowed (MFDS-confirmed exception)
- 여드름/아토피/피부염 + 치료/치유 banned, but + 완화 allowed
- 피부나이 only fires with a numeric modifier (피부나이 -10살)
"""
import json
import os
import re

from linter.model import make_finding

_RULEPACK = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "rulepack.json"))

_EXOSOME_ALLOWED = ("식물", "우유", "식물성")
_TREAT_CONDITIONS = ("여드름", "아토피", "피부염")
_TREAT_VERBS = ("치료", "치유", "완치")


def _ctx(rule_id):
    with open(_RULEPACK, encoding="utf-8") as fh:
        return json.load(fh)["context"][rule_id]


def _exosome(text):
    out = []
    meta = _ctx("CTX-EXOSOME")
    for m in re.finditer("엑소좀", text):
        prefix = text[max(0, m.start() - 4):m.start()]
        if any(tok in prefix for tok in _EXOSOME_ALLOWED):
            continue  # 식물/우유 엑소좀 -> allowed
        out.append(make_finding(m.group(0), "CTX-EXOSOME", meta["severity"],
                                meta["clause"], meta["category"], meta["source"], m.span()))
    return out


def _treat(text):
    out = []
    meta = _ctx("CTX-TREAT")
    cond = "|".join(_TREAT_CONDITIONS)
    verb = "|".join(_TREAT_VERBS)
    for m in re.finditer(r"(%s)\s*(%s)" % (cond, verb), text):
        out.append(make_finding(m.group(0), "CTX-TREAT", meta["severity"],
                                meta["clause"], meta["category"], meta["source"], m.span()))
    return out


def _skinage(text):
    out = []
    meta = _ctx("CTX-SKINAGE")
    for m in re.finditer(r"피부나이\s*-?\s*\d+\s*(살|세)?", text):
        if not re.search(r"\d", m.group(0)):
            continue
        out.append(make_finding(m.group(0), "CTX-SKINAGE", meta["severity"],
                                meta["clause"], meta["category"], meta["source"], m.span()))
    return out


def scan(text):
    return _exosome(text) + _treat(text) + _skinage(text)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd src && python -m unittest tests.test_context -v`
Expected: PASS (6 tests)

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -q -m "feat: CONTEXT layer token-tagger (Layer 2)"
```

---

## Task 4: SUBSTANTIATION layer (Layer 3 — evidence-gating)

**Files:**
- Create: `src/linter/rules/substantiation.py`, `src/tests/test_substantiation.py`

- [ ] **Step 1: Write the failing test `src/tests/test_substantiation.py`**

```python
import unittest
from linter.rules import substantiation


class TestSubstantiation(unittest.TestCase):
    def ids(self, text):
        return sorted(f["rule_id"] for f in substantiation.scan(text))

    def test_absolute_rank_claim_low(self):
        fs = substantiation.scan("재구매율 1위")
        self.assertEqual([f["rule_id"] for f in fs], ["SUB-ABSOLUTE"])
        self.assertEqual(fs[0]["severity"], "low")
        self.assertIsNotNone(fs[0]["substantiation"])
        self.assertIn("실증", fs[0]["substantiation"]["evidence_type"])

    def test_functional_claim_medium(self):
        self.assertEqual(self.ids("미백 효과"), ["SUB-FUNCTIONAL"])

    def test_functional_skipped_when_registered(self):
        self.assertEqual(substantiation.scan("주름개선 기능성화장품"), [])

    def test_clean_copy_no_findings(self):
        self.assertEqual(substantiation.scan("향이 좋은 보습 로션"), [])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd src && python -m unittest tests.test_substantiation -v`
Expected: FAIL (ModuleNotFoundError)

- [ ] **Step 3: Write `src/linter/rules/substantiation.py`**

```python
"""Layer 3 — evidence-gating. Catches claims with NO banned token that still
require 실증(substantiation): absolute/superlative/rank claims and functional
claims lacking a 기능성화장품 registration flag. Attaches the required evidence type.
"""
import json
import os
import re

from linter.model import make_finding

_RULEPACK = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "rulepack.json"))
_EVIDENCE = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "evidence_map.json"))


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def scan(text):
    rules = _load(_RULEPACK)["substantiation"]
    evidence = _load(_EVIDENCE)
    findings = []
    for rule_id, rule in rules.items():
        if rule.get("skip_if") and rule["skip_if"] in text:
            continue
        ev = evidence.get(rule_id, {})
        for pat in rule["patterns"]:
            for m in re.finditer(pat, text):
                findings.append(make_finding(
                    m.group(0), rule_id, rule["severity"], rule["clause"],
                    rule["category"], rule["source"], m.span(),
                    substantiation={
                        "evidence_type": ev.get("evidence_type", ""),
                        "evidence_clause": ev.get("clause", ""),
                        "evidence_source": ev.get("source", ""),
                        "evidence_on_hand": False,   # user-supplied; deterministic default
                        "risk_if_missing": rule["severity"],
                    }))
    return findings
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd src && python -m unittest tests.test_substantiation -v`
Expected: PASS (4 tests)

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -q -m "feat: SUBSTANTIATION layer evidence-gating (Layer 3)"
```

---

## Task 5: Deterministic rewrite table (FIX #1)

**Files:**
- Create: `src/linter/rules/rewrite_table.py`, `src/tests/test_rewrite.py`

- [ ] **Step 1: Write the failing test `src/tests/test_rewrite.py`**

```python
import unittest
from linter.rules.rewrite_table import REWRITES, rewrite_for


class TestRewrite(unittest.TestCase):
    def test_known_rewrites_are_fixed_strings(self):
        self.assertEqual(rewrite_for("DRUG-REGEN"), "피부 컨디션 케어/보습")
        self.assertEqual(rewrite_for("SUB-ABSOLUTE"), "[실증자료 첨부 또는 삭제]")

    def test_every_rule_id_has_rewrite(self):
        for rid in ["DRUG-REGEN", "DRUG-ANTI", "DRUG-WOUND", "PROC-NEEDLE",
                    "PROC-DERMIS", "PROC-BOTOX", "CHANNEL-EXCLUSIVE",
                    "CTX-EXOSOME", "CTX-TREAT", "CTX-SKINAGE",
                    "SUB-ABSOLUTE", "SUB-FUNCTIONAL"]:
            self.assertIn(rid, REWRITES)

    def test_unknown_returns_none(self):
        self.assertIsNone(rewrite_for("NOPE"))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd src && python -m unittest tests.test_rewrite -v`
Expected: FAIL (ModuleNotFoundError)

- [ ] **Step 3: Write `src/linter/rules/rewrite_table.py`**

```python
"""FIX #1 — deterministic compliant-rewrite map. Same rule_id -> same rewrite,
so selftest can assert end-to-end output (not just detection). No model calls."""

REWRITES = {
    "DRUG-REGEN": "피부 컨디션 케어/보습",
    "DRUG-ANTI": "[삭제 권고]",
    "DRUG-WOUND": "[삭제 권고]",
    "PROC-NEEDLE": "[삭제 권고]",
    "PROC-DERMIS": "[삭제 권고]",
    "PROC-BOTOX": "[삭제 권고]",
    "CHANNEL-EXCLUSIVE": "[삭제 권고]",
    "CTX-EXOSOME": "[식물/우유 엑소좀 등 비인체유래로 한정 또는 삭제]",
    "CTX-TREAT": "‘치료/치유’를 ‘완화’로 대체 (예: 여드름성 피부 완화)",
    "CTX-SKINAGE": "[실증자료 첨부 또는 삭제]",
    "SUB-ABSOLUTE": "[실증자료 첨부 또는 삭제]",
    "SUB-FUNCTIONAL": "기능성화장품 심사·보고 범위 내 표현으로 한정",
}


def rewrite_for(rule_id):
    return REWRITES.get(rule_id)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd src && python -m unittest tests.test_rewrite -v`
Expected: PASS (3 tests)

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -q -m "feat: deterministic rewrite table (FIX #1)"
```

---

## Task 6: Engine — integrate 3 layers, dedupe, attach rewrites

**Files:**
- Create: `src/linter/engine.py`, `src/tests/test_engine.py`

- [ ] **Step 1: Write the failing test `src/tests/test_engine.py`**

```python
import unittest
from linter.engine import scan, build_checklist


class TestEngine(unittest.TestCase):
    def ids(self, text):
        return sorted(f["rule_id"] for f in scan(text))

    def test_combines_layers(self):
        # one prohibit + one substantiation in the same copy
        self.assertEqual(self.ids("피부 재생, 재구매율 1위"), ["DRUG-REGEN", "SUB-ABSOLUTE"])

    def test_attaches_rewrite(self):
        f = scan("피부 재생")[0]
        self.assertEqual(f["rewrite"], "피부 컨디션 케어/보습")

    def test_dedupes_nested_match(self):
        # "마이크로 니들" must not also yield a nested "니들" finding
        fs = scan("마이크로 니들")
        self.assertEqual(len(fs), 1)
        self.assertEqual(fs[0]["rule_id"], "PROC-NEEDLE")

    def test_deterministic_same_input_same_output(self):
        self.assertEqual(scan("엑소좀 피부 재생"), scan("엑소좀 피부 재생"))

    def test_checklist_from_substantiation(self):
        rows = build_checklist(scan("재구매율 1위"))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["claim"], "1위")
        self.assertFalse(rows[0]["evidence_on_hand"])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd src && python -m unittest tests.test_engine -v`
Expected: FAIL (ModuleNotFoundError: linter.engine)

- [ ] **Step 3: Write `src/linter/engine.py`**

```python
"""3-layer orchestration: PROHIBIT + CONTEXT + SUBSTANTIATION -> deduped,
rewrite-annotated, deterministically ordered findings."""
from linter.rules import prohibit, context, substantiation
from linter.rules.rewrite_table import rewrite_for


def _dedupe(findings):
    """Drop a finding whose span is fully contained in another's (keep the longer)."""
    ordered = sorted(findings, key=lambda f: (f["span"][0], -(f["span"][1] - f["span"][0])))
    kept = []
    for f in ordered:
        s, e = f["span"]
        if any(k["span"][0] <= s and e <= k["span"][1] for k in kept):
            continue
        kept.append(f)
    return kept


def scan(text):
    findings = prohibit.scan(text) + context.scan(text) + substantiation.scan(text)
    findings = _dedupe(findings)
    for f in findings:
        if f.get("rewrite") is None:
            f["rewrite"] = rewrite_for(f["rule_id"])
    findings.sort(key=lambda f: (f["span"][0], f["rule_id"]))
    return findings


def build_checklist(findings):
    """제14조 substantiation packet rows from Layer-3 findings."""
    rows = []
    for f in findings:
        sub = f.get("substantiation")
        if not sub:
            continue
        rows.append({
            "claim": f["match"],
            "clause": sub.get("evidence_clause", f["clause"]),
            "evidence_type": sub.get("evidence_type", ""),
            "evidence_on_hand": sub.get("evidence_on_hand", False),
            "risk_if_missing": sub.get("risk_if_missing", f["severity"]),
            "source": sub.get("evidence_source", f["source"]),
        })
    return rows
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd src && python -m unittest tests.test_engine -v`
Expected: PASS (5 tests)

- [ ] **Step 5: Run the full unit suite**

Run: `cd src && python -m unittest discover -s tests -t . -v`
Expected: PASS (all tests across the 5 test files)

- [ ] **Step 6: Commit**

```bash
git add -A && git commit -q -m "feat: engine integrates 3 layers + checklist"
```

---

## Task 7: CLI + golden fixtures + selftest (the determinism proof)

**Files:**
- Create: `src/linter/__main__.py`, `src/fixtures/precheck.fixtures.json`

- [ ] **Step 1: Write the golden fixtures `src/fixtures/precheck.fixtures.json`**

Each `expected` entry lists the findings for that input as `{rule_id, severity, clause, rewrite}`. Includes the verbatim Meditherapy sanction-type claims, the live "재구매율 1위" claim, the MFDS-confirmed 식물 엑소좀 exception, and adversarial spacing variants.

```json
[
  {"input": "재구매율 1위", "expected": [
    {"rule_id": "SUB-ABSOLUTE", "severity": "low", "clause": "화장품법 제13조 제4호 / 별표 배타적 절대표현(최고/최상 등)", "rewrite": "[실증자료 첨부 또는 삭제]"}]},
  {"input": "피부 재생", "expected": [
    {"rule_id": "DRUG-REGEN", "severity": "high", "clause": "화장품법 제13조 제1호", "rewrite": "피부 컨디션 케어/보습"}]},
  {"input": "병원전용", "expected": [
    {"rule_id": "CHANNEL-EXCLUSIVE", "severity": "medium", "clause": "화장품법 제13조 제2호 / 식약처 금지표현 별표", "rewrite": "[삭제 권고]"}]},
  {"input": "피부나이 -10살", "expected": [
    {"rule_id": "CTX-SKINAGE", "severity": "medium", "clause": "식약처 금지표현 별표(2025-01-21)", "rewrite": "[실증자료 첨부 또는 삭제]"}]},
  {"input": "식물 엑소좀", "expected": []},
  {"input": "엑소좀", "expected": [
    {"rule_id": "CTX-EXOSOME", "severity": "high", "clause": "식약처 금지표현 별표(2025-01-21)", "rewrite": "[식물/우유 엑소좀 등 비인체유래로 한정 또는 삭제]"}]},
  {"input": "여드름 완화", "expected": []},
  {"input": "여드름 치료", "expected": [
    {"rule_id": "CTX-TREAT", "severity": "high", "clause": "화장품법 제13조 제1호", "rewrite": "‘치료/치유’를 ‘완화’로 대체 (예: 여드름성 피부 완화)"}]},
  {"input": "메디테라피인모톡스텐션업마스크", "expected": [
    {"rule_id": "PROC-BOTOX", "severity": "high", "clause": "화장품법 제13조 제1호", "rewrite": "[삭제 권고]"}]},
  {"input": "마이크로 니들", "expected": [
    {"rule_id": "PROC-NEEDLE", "severity": "high", "clause": "화장품법 제13조 제1호", "rewrite": "[삭제 권고]"}]},
  {"input": "여드름  치료", "expected": [
    {"rule_id": "CTX-TREAT", "severity": "high", "clause": "화장품법 제13조 제1호", "rewrite": "‘치료/치유’를 ‘완화’로 대체 (예: 여드름성 피부 완화)"}]},
  {"input": "식물엑소좀", "expected": []},
  {"input": "미백 효과", "expected": [
    {"rule_id": "SUB-FUNCTIONAL", "severity": "medium", "clause": "화장품법 제13조 제2호", "rewrite": "기능성화장품 심사·보고 범위 내 표현으로 한정"}]},
  {"input": "주름개선 기능성화장품", "expected": []}
]
```

- [ ] **Step 2: Write `src/linter/__main__.py`**

```python
"""CLI:  python -m linter scan <path>   |   python -m linter selftest"""
import json
import os
import sys

from linter.engine import scan, build_checklist

_FIXTURES = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "fixtures", "precheck.fixtures.json"))


def _norm(findings):
    return sorted(
        [{"rule_id": f["rule_id"], "severity": f["severity"], "clause": f["clause"], "rewrite": f["rewrite"]}
         for f in findings],
        key=lambda x: x["rule_id"])


def selftest():
    with open(_FIXTURES, encoding="utf-8") as fh:
        cases = json.load(fh)
    passed = failed = 0
    for c in cases:
        got = _norm(scan(c["input"]))
        exp = sorted(c["expected"], key=lambda x: x["rule_id"])
        if got == exp:
            passed += 1
            print("PASS  %r" % c["input"])
        else:
            failed += 1
            print("FAIL  %r\n  expected=%s\n  got     =%s" % (c["input"], exp, got))
    print("\n%d passed, %d failed" % (passed, failed))
    return 1 if failed else 0


def scan_path(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    findings = scan(text)
    out = {"findings": findings, "substantiation_checklist": build_checklist(findings)}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print("usage: python -m linter (scan <path> | selftest)")
        return 2
    if argv[0] == "selftest":
        return selftest()
    if argv[0] == "scan" and len(argv) >= 2:
        return scan_path(argv[1])
    print("usage: python -m linter (scan <path> | selftest)")
    return 2


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 3: Run selftest — must PASS all fixtures**

Run: `cd src && python -m linter selftest`
Expected: every line `PASS`, final line `14 passed, 0 failed`. If any FAIL, fix the rule/fixture until green (do not edit a fixture to mask a real bug).

- [ ] **Step 4: Smoke-test scan on a string file**

Run:
```bash
cd src && printf '피부 재생 앰플, 재구매율 1위, 식물 엑소좀' > /tmp/copy.txt && python -m linter scan /tmp/copy.txt
```
Expected: JSON with DRUG-REGEN + SUB-ABSOLUTE findings, no exosome finding, and one substantiation_checklist row.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -q -m "feat: CLI + golden fixtures + selftest (determinism proof)"
```

---

## Task 8: stdlib MCP server (FIX #3) + `.mcp.json`

**Files:**
- Create: `src/linter/mcp_server.py`, `src/.mcp.json`, `src/tests/test_mcp.py`

- [ ] **Step 1: Write the failing test `src/tests/test_mcp.py`** (drives the server over a pipe with JSON-RPC lines)

```python
import json
import os
import subprocess
import sys
import unittest

SERVER = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "linter", "mcp_server.py"))
SRC = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))


def _rpc(*messages):
    env = dict(os.environ, PYTHONPATH=SRC)
    proc = subprocess.run([sys.executable, SERVER], input="\n".join(messages) + "\n",
                          capture_output=True, text=True, env=env, timeout=30)
    return [json.loads(l) for l in proc.stdout.splitlines() if l.strip()]


class TestMcp(unittest.TestCase):
    def test_initialize_and_tools_list(self):
        out = _rpc(
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize"}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}))
        names = {t["name"] for t in out[-1]["result"]["tools"]}
        self.assertEqual(names, {"lint_listing", "score_claim", "substantiation_checklist", "list_rules"})

    def test_score_claim_tool_call(self):
        out = _rpc(json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                               "params": {"name": "score_claim", "arguments": {"text": "엑소좀"}}}))
        payload = json.loads(out[-1]["result"]["content"][0]["text"])
        self.assertEqual(payload[0]["rule_id"], "CTX-EXOSOME")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd src && python -m unittest tests.test_mcp -v`
Expected: FAIL (file not found / no output)

- [ ] **Step 3: Write `src/linter/mcp_server.py`** (pure stdlib JSON-RPC over stdio)

```python
"""Minimal stdlib JSON-RPC (MCP) server. No third-party deps.
Tools: lint_listing(path), score_claim(text), substantiation_checklist(path), list_rules()."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # add src/ for `import linter`

from linter.engine import scan, build_checklist  # noqa: E402

_RULEPACK = os.path.normpath(os.path.join(os.path.dirname(__file__), "data", "rulepack.json"))

TOOLS = [
    {"name": "lint_listing", "description": "Scan a copy file for 화장품법 violations.",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "score_claim", "description": "Score a single ad-copy string.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    {"name": "substantiation_checklist", "description": "Build the 제14조 substantiation checklist for a copy file.",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "list_rules", "description": "Return the frozen rulepack.", "inputSchema": {"type": "object", "properties": {}}},
]


def _text_of(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _call(name, args):
    if name == "score_claim":
        return scan(args.get("text", ""))
    if name == "lint_listing":
        return scan(_text_of(args["path"]))
    if name == "substantiation_checklist":
        return build_checklist(scan(_text_of(args["path"])))
    if name == "list_rules":
        with open(_RULEPACK, encoding="utf-8") as fh:
            return json.load(fh)
    raise ValueError("unknown tool: %s" % name)


def _handle(msg):
    mid = msg.get("id")
    method = msg.get("method")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": "2024-11-05",
            "serverInfo": {"name": "cosmetic-ad", "version": "0.1.0"},
            "capabilities": {"tools": {}}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params", {})
        try:
            result = _call(params.get("name"), params.get("arguments", {}))
            text = json.dumps(result, ensure_ascii=False)
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": text}]}}
        except Exception as exc:  # noqa: BLE001
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32000, "message": str(exc)}}
    if mid is None:
        return None  # notification, no reply
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        reply = _handle(msg)
        if reply is not None:
            sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Write `src/.mcp.json`**

```json
{
  "mcpServers": {
    "cosmetic-ad": {
      "command": "python3",
      "args": ["${PLUGIN_ROOT}/linter/mcp_server.py"]
    }
  }
}
```

- [ ] **Step 5: Run test to verify it passes**

Run: `cd src && python -m unittest tests.test_mcp -v`
Expected: PASS (2 tests)

- [ ] **Step 6: Commit**

```bash
git add -A && git commit -q -m "feat: stdlib JSON-RPC MCP server + .mcp.json (FIX #3)"
```

---

## Task 9: SKILL.md + evidence provenance

**Files:**
- Create: `src/skills/precheck/SKILL.md`, `src/rules/evidence.md`

- [ ] **Step 1: Write `src/skills/precheck/SKILL.md`**

```markdown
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

## Notes
- Detection is deterministic (pure functions); rewrites come from a fixed table — same input, same output.
- The rule pack (`linter/data/rulepack.json`) cites the statute clause + a public source URL for every rule. Provenance: `rules/evidence.md`.
- This is a pre-screen aid, not legal advice; KCIA 광고자문 is voluntary, so this fills the missing pre-launch gate.
```

- [ ] **Step 2: Write `src/rules/evidence.md`** (every rule → public source; reflects the verified corrections)

```markdown
# 규칙 출처(provenance) — 모든 규칙은 공개 자료로 검증 가능

## Anchor: 메디테라피 실제 처분 (회사 특정)
- 메디테라피(판매원)·현대교역(공동)이 「메디테라피인모톡스텐션업마스크」 등을 의약품 오인 우려 광고로 광고업무정지 3개월(2025-03-04~06-03). 출처: https://www.cosinkorea.com/news/article.html?no=54564
  - 정확성: 「네리아셀룰라이트PPC크림」은 현대교역 제품. 기사에 "제13조 제1호" 문구는 없음(의약품 오인=제1호는 추론).
- 자사 게시 미실증 서열 주장 "[SET] 재구매율 1위 …": https://m.meditherapy.co.kr/product/detail.html?product_no=2116 (web.archive.org 스냅샷 권장)

## 규칙 → 조문/출처
- DRUG-REGEN / DRUG-ANTI / DRUG-WOUND / PROC-BOTOX → 화장품법 제13조 제1호(의약품 오인). https://kcia.or.kr/ad/about/law.php
- PROC-NEEDLE / PROC-DERMIS / CTX-SKINAGE → 식약처 금지표현 별표(2025-01-21 확장: 마이크로니들/MTS/진피층 침투/피부나이 -N살). https://www.cosinkorea.com/news/article.html?no=54081
- CTX-EXOSOME → 엑소좀 금지, 단 식물/우유(비인체유래) 엑소좀 허용. https://www.beautynury.com/m/news/view/106793
- CTX-TREAT → 여드름·아토피·피부염 + 치료/치유(의약품 오인) 금지, 완화는 허용. https://kcia.or.kr/ad/about/law.php
- CHANNEL-EXCLUSIVE → 병원전용/피부과시술용/약국전용/의사추천. https://www.cosinkorea.com/news/article.html?no=54081
- SUB-ABSOLUTE → 배타적 절대표현(최고/최상 등; 1위/No.1은 "등"에 포함), 실증 책임 제14조. https://easylaw.go.kr/CSP/CnpClsMain.laf?popMenu=ov&csmSeq=1301&ccfNo=4&cciNo=2&cnpClsNo=1
- SUB-FUNCTIONAL → 기능성 표현은 기능성화장품 심사/보고 + 실증 필요(제13조 제2호 / 제14조). https://easylaw.go.kr/CSP/CnpClsMain.laf?popMenu=ov&csmSeq=1301&ccfNo=4&cciNo=2&cnpClsNo=2

## 산업 맥락
- 2025년 화장품 행정처분 265건 중 광고 177건(최다). https://cosinkorea.com/mobile/article.html?no=56505
- 적발 표본 144건 = 의약품 오인 83건(57.6%) / 상품 혼동 39건 / 기능성 22건.
- KCIA 광고자문 = 법적 사전심의 아님(자율 자문) → 사전 게이트 부재. https://kcia.or.kr/ad/about/intro.php
```

- [ ] **Step 3: Commit**

```bash
git add -A && git commit -q -m "docs: SKILL.md + rule provenance (evidence.md)"
```

---

## Task 10: Demo listing + README + captured run logs

**Files:**
- Create: `src/fixtures/sample-listing/listing.txt`, `README.md`, `src/fixtures/sample-listing/selftest.log`, `src/fixtures/sample-listing/mcp-transcript.txt`

- [ ] **Step 1: Write `src/fixtures/sample-listing/listing.txt`** (a realistic defective product copy)

```text
[메디테라피] 인모톡스 텐션업 마스크
- 피부 재생을 돕는 바르는 보톡스, 엑소좀 앰플
- 마이크로 니들 기술로 진피층까지 침투
- 여드름 치료 + 병원전용 포뮬러
- 재구매율 1위 / 미백 효과
- 식물 엑소좀 함유, 여드름 완화 케어
```

- [ ] **Step 2: Capture the selftest PASS log**

Run:
```bash
cd src && python -m linter selftest | tee fixtures/sample-listing/selftest.log
```
Expected: file ends with `14 passed, 0 failed`.

- [ ] **Step 3: Capture an MCP transcript (proves it RUNS)**

Run:
```bash
cd src && PYTHONPATH=. printf '%s\n%s\n%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"score_claim","arguments":{"text":"재구매율 1위"}}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"score_claim","arguments":{"text":"식물 엑소좀"}}}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"score_claim","arguments":{"text":"엑소좀"}}}' \
  | python3 linter/mcp_server.py | tee fixtures/sample-listing/mcp-transcript.txt
```
Expected: id 1 → SUB-ABSOLUTE; id 2 → empty `[]`; id 3 → CTX-EXOSOME. (If `printf | python` piping is awkward on Windows, write the 3 lines to a file and pipe that file in; the output content is what matters.)

- [ ] **Step 4: Demo scan on the listing**

Run: `cd src && python -m linter scan fixtures/sample-listing/listing.txt`
Expected: findings for DRUG-REGEN, PROC-BOTOX, CTX-EXOSOME (the bare one), PROC-NEEDLE, PROC-DERMIS, CTX-TREAT, CHANNEL-EXCLUSIVE, SUB-ABSOLUTE, SUB-FUNCTIONAL — and NO finding for the "식물 엑소좀" / "여드름 완화" line.

- [ ] **Step 5: Write `README.md`** (project root) — covers what/who/how, install, run, verify, sources, and the 5 hackathon answers. Mirror the verified evidence and corrections from `rules/evidence.md`. Include:
  - Overview + the 1-sentence value prop
  - "어떤 상황에서/누가" (K-뷰티 브랜드 개발자·마케터, 출시/검수 전)
  - Install as a Codex plugin (manifest path, `.mcp.json`) + how to run CLI/selftest
  - The Meditherapy sanction anchor with the cosinkorea URL + the "재구매율 1위" live URL
  - Verification: how to reproduce `selftest` (14 passed) and the MCP transcript
  - The 5 answers (무엇/왜/어떻게/AI활용/검증) — consistent with logs and plugin
  - Honest caveats (현대교역 product; 제13조 제1호 inference; recall limits on free-text)

- [ ] **Step 6: Commit**

```bash
git add -A && git commit -q -m "docs+demo: sample listing, README, captured selftest/MCP logs"
```

---

## Task 11: Independent review + assemble submission.zip

**Files:**
- Create: `submission.zip` (at project root)

- [ ] **Step 1: Independent code review (codex)**

Invoke the `codex` skill in review mode on the diff, OR run a fresh `superpowers:requesting-code-review`. Focus: rule false-positives/negatives, determinism, manifest/skill/mcp schema correctness, no non-stdlib imports. Triage findings; fix real issues with TDD.

- [ ] **Step 2: Final full verification**

Run:
```bash
cd src && python -m unittest discover -s tests -t . -v && python -m linter selftest
```
Expected: all unit tests PASS and `14 passed, 0 failed`. Capture output; do not claim success without it.

- [ ] **Step 3: Refresh logs (raw, unedited)**

Ensure the log hook has written `logs/claude-code/<session>.jsonl`. If absent, trigger the hook or copy the raw Claude Code session transcript verbatim into `logs/claude-code/`. NEVER edit log contents.

- [ ] **Step 4: Build `submission.zip`** with the required layout (`src/` plugin root, `README.md`, `logs/`)

Run (PowerShell, from project root):
```powershell
if (Test-Path submission.zip) { Remove-Item submission.zip }
Compress-Archive -Path src, README.md, logs -DestinationPath submission.zip
```
Then verify the archive contains `src/.codex-plugin/plugin.json`.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -q -m "build: assemble submission.zip"
```

---

## Self-Review (completed during planning)

- **Spec coverage:** 3-layer architecture (Tasks 2–4, 6), 3 fixes — deterministic rewrite (Task 5), real token-tagger (Task 3), frozen rulepack + offline + captured run logs (Tasks 1, 8, 10) — all present. plugin.json/.mcp.json/SKILL.md (Tasks 0, 8, 9). Golden fixtures + selftest (Task 7). Evidence provenance with corrections (Task 9). README + 5Q (Task 10). submission.zip (Task 11). Logs handling (Task 11). ✔
- **Placeholder scan:** README (Task 10 Step 5) is described by required sections, not full prose — acceptable as it's a narrative doc, but the executor must write complete content, not headings only.
- **Type consistency:** Finding dict shape (`make_finding`) used identically across prohibit/context/substantiation; `rewrite_for`/`REWRITES`, `scan`/`build_checklist`, rule_ids match between rulepack.json, rewrite_table.py, fixtures, and tests. ✔
- **Note on fixtures:** the design doc mentioned a separate `expected.json`; this plan folds expected output into `precheck.fixtures.json` (input+expected pairs) — a simplification that keeps a single source of truth for selftest. Functionally equivalent.
