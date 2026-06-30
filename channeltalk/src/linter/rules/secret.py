"""CHT004 — client-side HMAC secret. The memberHash must be computed on the server;
a crypto.createHmac('sha256', ...) call in client code means the secret key is shipped
to the browser (Channel Talk docs: 'secret key should be stored in a location
inaccessible to the client')."""
import re

from linter.model import make_finding
from linter.rulepack import meta

_CREATE_HMAC = re.compile(r"createHmac\s*\(\s*['\"]sha256['\"]", re.IGNORECASE)


def scan(text):
    md = meta("CHT004")
    return [make_finding(m.group(0), "CHT004", md["severity"], md["clause"],
                         md["category"], md["source"], m.span(), rewrite=md["rewrite"])
            for m in _CREATE_HMAC.finditer(text)]
