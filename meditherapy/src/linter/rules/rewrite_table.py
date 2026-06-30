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
