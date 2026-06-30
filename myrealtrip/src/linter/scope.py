"""Deterministic 'view scope' primitive — the difference between a scoped grep and a
real static-analysis view model.

A dark-pattern check like drip pricing must ask "is the total on the SAME view as the
lure price?" — not "anywhere in the whole document" (a far-away footer total must not
suppress a true first-screen flag). view_of() returns the block around a position,
bounded to a window so a giant single-line blob can't over-scope. Pure function of
(text, pos): same input -> same output.
"""


def view_of(text, pos, max_chars=300):
    # block boundary = blank line (\n\n); fall back to a bounded char window
    start = text.rfind("\n\n", 0, pos)
    start = 0 if start == -1 else start + 2
    end = text.find("\n\n", pos)
    end = len(text) if end == -1 else end
    lo = max(start, pos - max_chars)
    hi = min(end, pos + max_chars)
    return text[lo:hi]
