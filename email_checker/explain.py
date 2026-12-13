"""Rule-based warning signs for a message. Independent of the ML score.

Nothing here makes network calls. Every finding names the rule that fired.
"""
import re
from difflib import SequenceMatcher
from urllib.parse import urlparse

URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"']+", re.IGNORECASE)
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy"}
BRANDS = ["paypal", "amazon", "google", "microsoft", "apple", "netflix",
          "sbi", "hdfc", "icici", "paytm", "irs"]
URGENCY = ["urgent", "immediately", "within 24 hours", "will be locked",
           "suspended", "final warning", "act now", "expires today"]
SENSITIVE = ["password", "otp", "pin", "bank details", "aadhaar", "kyc",
             "login credentials", "card number"]
# Common character swaps used to fake brand names (paypa1 -> paypal)
LEET = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "@": "a", "$": "s"})


def _host(url: str) -> str:
    if not url.lower().startswith(("http://", "https://")):
        url = "http://" + url
    return (urlparse(url).hostname or "").lower()


def _lookalike(label: str) -> str | None:
    if label in BRANDS or len(label) < 5:
        return None
    norm = label.translate(LEET)
    best, best_score = None, 0.0
    for brand in BRANDS:
        if norm == brand:
            return brand
        score = SequenceMatcher(None, norm, brand).ratio()
        if score > best_score:
            best, best_score = brand, score
    return best if best_score >= 0.85 else None


def analyze_url(url: str) -> list[tuple[str, str]]:
    findings = []
    host = _host(url)
    if not host:
        return findings
    parts = host.split(".")
    base = parts[-2] if len(parts) >= 2 else host

    if host in SHORTENERS:
        findings.append(("warning", f"Shortened link ({host}) hides the real destination."))
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
        findings.append(("danger", "Link uses a raw IP address instead of a domain name."))
    if url.lower().startswith("http://"):
        findings.append(("warning", "Link uses unencrypted HTTP."))
    if "@" in url.split("//", 1)[-1].split("/")[0]:
        findings.append(("danger", "Link contains '@', which can hide the real host."))
    for brand in BRANDS:
        if any(brand in p for p in parts[:-2]):
            findings.append(("danger", f"'{brand}' appears in the subdomain, not the main domain."))
            break
    look = _lookalike(base)
    if look:
        findings.append(("danger", f"Domain '{base}' imitates '{look}'."))
    if len(parts) > 4:
        findings.append(("warning", "Unusually many subdomains."))
    return findings


def analyze_text(text: str) -> list[tuple[str, str]]:
    findings = []
    low = text.lower()
    urgent = [w for w in URGENCY if w in low]
    if urgent:
        findings.append(("warning", f"Urgency language: {', '.join(urgent)}."))
    sensitive = [w for w in SENSITIVE if re.search(rf"\b{re.escape(w)}\b", low)]
    if sensitive:
        findings.append(("info", f"Asks about or mentions sensitive info: {', '.join(sensitive)}. "
                                 "Real alerts use these words too, so check the context."))
    return findings


def explain(text: str) -> list[tuple[str, str, str | None]]:
    """Return (level, message, evidence) tuples. level is danger, warning, or info."""
    results = []
    for raw in sorted(set(URL_RE.findall(text))):
        url = raw.rstrip(".,;:)")
        for level, msg in analyze_url(url):
            results.append((level, msg, url))
    for level, msg in analyze_text(text):
        results.append((level, msg, None))
    return results