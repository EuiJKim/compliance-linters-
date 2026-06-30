"""Deterministic 'view scope' primitive — the difference between a scoped grep and a
real static-analysis view model.

A dark-pattern check like drip pricing must ask "is the total on the SAME view as the
lure price?" — not "anywhere in the whole document" (a far-away footer total, or a
total in a *different* product card, must not suppress a true first-screen flag).
view_of() returns the block around a position, bounded by blank lines OR HTML block
tags, then clamped to a char window so a giant single-line blob can't over-scope.
Pure function of (text, pos): same input -> same output.
"""

_BOUNDARIES = ("\n\n", "</div>", "</li>", "</article>", "</section>", "</td>", "</tr>", "</ul>")


def view_of(text, pos, max_chars=300):
    start = 0
    end = len(text)
    for b in _BOUNDARIES:
        i = text.rfind(b, 0, pos)
        if i != -1:
            start = max(start, i + len(b))
        j = text.find(b, pos)
        if j != -1:
            end = min(end, j)
    lo = max(start, pos - max_chars)
    hi = min(end, pos + max_chars)
    return text[lo:hi]
