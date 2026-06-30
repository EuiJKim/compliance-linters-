"""Deterministic scope primitives.

view_of(): generic block window (blank-line / HTML-tag bounded) — used for the
consent-before-boot proximity check.

boot_objects(): the load-bearing novelty. To answer "is memberHash inside the SAME
boot() call as this memberId?", a generic text window is not enough — a distant boot
or a commented hash would mask a real omission. boot_objects() finds each
ChannelIO('boot', {...}) / ChannelService.boot({...}) call and BRACE-BALANCES the
option object, returning exactly that one object's text. Pure function.

Balancer awareness: string literals ('/"/`, incl. escaped quotes) and // and /* */
comments are handled. KNOWN LIMITATION: a JavaScript regex literal whose body contains
an unbalanced brace (e.g. `{re: /a}/}`) can truncate the object early — regex-literal
lexing is intentionally omitted (it is ambiguous with division and not worth the risk
for an unusual boot-option value). Such a case under-reads, never crashes.
"""
import re

_BOUNDARIES = ("\n\n", "</div>", "</li>", "</article>", "</section>", "</td>", "</tr>", "</ul>")

_BOOT_CALL = re.compile(
    r"(?:ChannelIO\s*\(\s*['\"]boot['\"]\s*,\s*"
    r"|(?:ChannelService|ChannelIO|ChannelTalk|channelTalk)\s*\.\s*boot\s*\(\s*)\{",
    re.IGNORECASE,
)


def view_of(text, pos, max_chars=300):
    start, end = 0, len(text)
    for b in _BOUNDARIES:
        i = text.rfind(b, 0, pos)
        if i != -1:
            start = max(start, i + len(b))
        j = text.find(b, pos)
        if j != -1:
            end = min(end, j)
    return text[max(start, pos - max_chars):min(end, pos + max_chars)]


def _balance(text, brace_start):
    """Return (start, end) of the brace-balanced object beginning at brace_start.
    String-literal aware ('/"/`) and comment aware (// and /* */)."""
    depth, i, in_str = 0, brace_start, None
    n = len(text)
    while i < n:
        c = text[i]
        if in_str:
            if c == "\\":
                i += 2
                continue
            if c == in_str:
                in_str = None
        elif c in "'\"`":
            in_str = c
        elif c == "/" and i + 1 < n and text[i + 1] == "/":
            nl = text.find("\n", i)
            i = n if nl == -1 else nl
            continue
        elif c == "/" and i + 1 < n and text[i + 1] == "*":
            end = text.find("*/", i + 2)
            i = n if end == -1 else end + 2
            continue
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return brace_start, i + 1
        i += 1
    return brace_start, n


def boot_objects(text):
    """Yield {'obj': option-object-text, 'start': boot-call-start-pos} for each boot call."""
    out = []
    for m in _BOOT_CALL.finditer(text):
        s, e = _balance(text, m.end() - 1)  # m.end()-1 is the opening '{'
        out.append({"obj": text[s:e], "start": m.start()})
    return out
