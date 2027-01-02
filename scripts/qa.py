#!/usr/bin/env python3
"""Content QA gate for keithjones.cpa site files.

Verifies the working tree against the canonical facts in CLAUDE.md.
Run from the repository root; exits non-zero on any violation so CI
blocks the merge.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LICENSE = "AC0028367"
FIRM_LICENSE = "AD0016958"
PHONE = "904-420-0100"
DOMAIN = "https://fdor.keithjones.cpa"
EMAIL = "keith@keithjones.cpa"
DISCLAIMER = "not a guarantee"
# Protected brand wording (Keith, 2026-08-05). The tagline is brand equity:
# every occurrence must match exactly, so no contributor or tool can quietly
# "improve" it. See CLAUDE.md.
TAGLINE = "Solving Bad Tax Problems for Good People"
TAGLINE_TM = TAGLINE + "\u2122"
# Every mark claimed in the README trademark notice. Asserting these verbatim is
# what catches an edit anywhere inside a mark — scanning for known-bad variants
# can never be exhaustive.
MARKS = [
    "TheCPATaxProblemSolver\u2122",
    TAGLINE_TM,
    "Helping Good People With Bad Tax Problems\u2122",
    "Florida Tax Guy\u2122",
    "Florida Tax Survival Engine\u2122",
    "FDOR Insider Advantage\u2122",
]
TAGLINE_DRIFT_RE = re.compile(
    r"Solving\s+Bad\s+Tax\s+Problems(?!\s+for\s+Good\s+People)", re.I
)

# Values that must appear nowhere in tracked text files.
STALE = [
    "AC0029107", "info@example.com", '"url": "#"', "904-467-0868",
    # fonts must be self-hosted (Brand System v5.0 + CSP default-src 'self')
    "fonts.googleapis.com", "fonts.gstatic.com",
]

CASE_COUNT_RE = re.compile(
    r"\b(?:over\s+)?\d[\d,]*\+?\s+(?:[A-Za-z][\w&.-]*\s+){0,4}cases?\b",
    re.I,
)
EA_CLAIM_RE = re.compile(r"\benrolled[\s\-]+agents?\b", re.I)
TAG_RE = re.compile(r"<[^>]+>")
# Root-level files .assetsignore keeps off the deployed site.
UNPUBLISHED_NOTES = {
    line.strip()
    for line in (ROOT / ".assetsignore").read_text(encoding="utf-8").splitlines()
    if line.strip() and "/" not in line.strip()
}
TEXT_GLOBS = ["*.html", "js/*.js", "css/*.css", "*.md", "*.xml", "*.txt"]

failures = []


def fail(msg):
    failures.append(msg)


def text_files():
    for pattern in TEXT_GLOBS:
        yield from ROOT.glob(pattern)


pages = sorted(p for p in ROOT.glob("*.html") if p.name != "404.html")

# 1. Stale values anywhere
for f in text_files():
    body = f.read_text(encoding="utf-8")
    for s in STALE:
        if s in body:
            fail(f"{f.name}: stale value {s!r} present")
    if re.search(r"\bwww\.keithjones\.cpa\b", body, re.I):
        fail(f"{f.name}: non-canonical www hostname present")
    if ("$15M+" in body or "70%+" in body or CASE_COUNT_RE.search(body)) and DISCLAIMER not in body.lower():
        fail(f"{f.name}: results claim without no-guarantee disclaimer")
    # Keith is a CPA, not an EA: published files must never claim that credential.
    # Search three views so nothing slips past: the entity-decoded source
    # (attributes such as meta content, alt, title, aria-label), the text with
    # tags as spaces (<br>, block boundaries) and the text with tags removed
    # (inline splits such as "Ag<strong>ent</strong>"). Only notes that
    # .assetsignore keeps off the site are exempt.
    if f.name not in UNPUBLISHED_NOTES:
        views = (
            html.unescape(body),
            html.unescape(TAG_RE.sub(" ", body)),
            html.unescape(TAG_RE.sub("", body)),
        )
        if any(EA_CLAIM_RE.search(v) for v in views):
            fail(f"{f.name}: 'Enrolled Agent' credential claim present")
    if "™," in body:
        fail(f"{f.name}: comma immediately after ™ — list marks one per line instead")
    for m in re.finditer(re.escape(TAGLINE), body, re.I):
        if m.group(0) != TAGLINE:
            fail(f"{f.name}: tagline capitalisation altered — {m.group(0)!r} must be {TAGLINE!r}")
        elif body[m.end():m.end() + 1] != "\u2122":
            fail(f"{f.name}: tagline is missing its ™ symbol")
    for m in TAGLINE_DRIFT_RE.finditer(body):
        fail(f"{f.name}: tagline reworded — {m.group(0)!r} must read {TAGLINE!r}")
    for m in re.finditer("\u2122", body):
        # A ™ preceded by whitespace is prose discussing the symbol itself, not a
        # mark attached to a phrase.
        if m.start() > 0 and body[m.start() - 1].isspace():
            continue
        if not any(body[:m.end()].endswith(mark) for mark in MARKS):
            ctx = body[max(0, m.end() - 55):m.end()].replace("\n", " ")
            fail(f"{f.name}: unrecognised trademarked phrase ...{ctx!r} — "
                 "every ™ must belong to a claimed mark")

readme = ROOT / "README.md"
if not readme.exists():
    fail("README.md missing")
else:
    # The tagline must be used as the brand line, not merely listed in the
    # trademark notice — otherwise the brand line could be swapped for softer
    # wording while the notice alone keeps the check green.
    lines = readme.read_text(encoding="utf-8").splitlines()
    # Map the trademark-notice block so a mark listed there cannot, on its own,
    # satisfy the brand-line requirement. Detected case-insensitively and across
    # multiple lines, since the notice lists one mark per line.
    notice, in_notice = set(), False
    for i, line in enumerate(lines):
        if re.search(r"trademarks? of", line, re.I):
            in_notice = True
        if in_notice:
            notice.add(i)
        if in_notice and "</sub>" in line:
            in_notice = False
    notice_text = "\n".join(lines[i] for i in sorted(notice))
    body_text = "\n".join(l for i, l in enumerate(lines) if i not in notice)

    if TAGLINE_TM not in body_text:
        fail(f"README.md: tagline {TAGLINE_TM!r} must appear as the brand line, "
             "not only inside the trademark notice")
    if not notice:
        fail("README.md: trademark notice missing")
    for mark in MARKS:
        if mark not in notice_text:
            fail(f"README.md: trademark notice is missing or alters {mark!r}")

# 2. Per-page canonical facts
for p in pages:
    body = p.read_text(encoding="utf-8")
    page_url = DOMAIN + "/" if p.name == "index.html" else f"{DOMAIN}/{p.stem}"
    if f"<link rel='canonical' href='{page_url}'>" not in body:
        fail(f"{p.name}: canonical link missing or not {page_url}")
    m = re.search(r"<script type='application/ld\+json'>(.*?)</script>", body, re.S)
    if not m:
        fail(f"{p.name}: JSON-LD block missing")
    else:
        try:
            data = json.loads(m.group(1))
            for d in data:
                url = d.get("url", "")
                if url and not url.startswith(DOMAIN):
                    fail(f"{p.name}: JSON-LD url {url!r} not under {DOMAIN}")
        except json.JSONDecodeError as e:
            fail(f"{p.name}: JSON-LD invalid: {e}")
# 2a. Both credentials must be DBPR-verifiable LINKS in the footer of every
# page, 404 included. Raw license text alone is not verifiable by a visitor,
# so checking for the number is not enough — check the anchor and its target.
# Each number must link to its own DBPR record (Keith, 2026-12-23): the old
# wl11.asp search page stopped responding.
DBPR_RECORD = "https://www.myfloridalicense.com/portalsearches/VerifyLicensee/LicenseDetail?ID="
DBPR_URLS = {
    LICENSE: DBPR_RECORD + "F28F2929578FD9FCBCCFEB4C5EA37996",
    FIRM_LICENSE: DBPR_RECORD + "ED7C424EFC390393F7E0B4E2AD2E158B",
}
# Match the href *value*, not its formatting: quote style and spacing are
# incidental, so asserting them would fail CI on a harmless reformat.
HREF_RE = re.compile(r"""href\s*=\s*["']([^"']*)["']""", re.I)
anchor_re = re.compile(r"<a\s+([^>]*?)>\s*#([A-Z]{2}\d+)\s*</a>", re.I)
FOOTER_RE = re.compile(r"<footer\b.*?</footer>", re.S | re.I)
for p in sorted(ROOT.glob("*.html")):
    page = p.read_text(encoding="utf-8")
    fm = FOOTER_RE.search(page)
    if not fm:
        fail(f"{p.name}: no <footer> block to carry the credentials")
        continue
    # Scope to the footer: the invariant is that both credentials are verifiable
    # *there*, so a link elsewhere on the page must not satisfy it.
    body = fm.group(0)
    linked = {}
    for attrs, num in anchor_re.findall(body):
        href = HREF_RE.search(attrs)
        linked[num] = bool(href) and href.group(1).strip() == DBPR_URLS.get(num)
    if PHONE not in body:
        fail(f"{p.name}: phone {PHONE} missing")
    for num in (LICENSE, FIRM_LICENSE):
        if num not in body:
            fail(f"{p.name}: license #{num} missing")
        elif num not in linked:
            fail(f"{p.name}: license #{num} present but not a link")
        elif not linked[num]:
            fail(f"{p.name}: license #{num} link does not point at {DBPR_URLS[num]}")

# 2b. Typography per Brand System v5.0: Playfair headings, Inter body, self-hosted
css_path = ROOT / "css" / "style.css"
if not css_path.exists():
    fail("css/style.css: missing")
else:
    css = css_path.read_text(encoding="utf-8")
    for needle, msg in [
        ("'Playfair Display', Georgia, serif", "heading font stack missing"),
        ("'Inter', Arial, sans-serif", "body font stack missing"),
        ("assets/fonts/inter-latin.woff2", "self-hosted Inter face missing"),
        ("assets/fonts/playfair-display-latin.woff2", "self-hosted Playfair face missing"),
    ]:
        if needle not in css:
            fail(f"css/style.css: {msg}")
    if not re.search(r"h1\s*,\s*h2\s*,\s*h3\s*\{[^}]*font-family\s*:\s*var\(--font-heading\)", css):
        fail("css/style.css: h1-h3 not mapped to var(--font-heading)")
    if "Lora" in css:
        fail("css/style.css: retired font Lora referenced")
for fname in ["assets/fonts/inter-latin.woff2", "assets/fonts/playfair-display-latin.woff2"]:
    if not (ROOT / fname).exists():
        fail(f"{fname}: font file missing")

# 2c. Deployment and CSP invariants. These exist because a QA sweep on
# 2026-08-05 found three defects that render- and content-checks could not see:
# an inline style silently blocked by the CSP, a branded 404 page Cloudflare was
# never told to serve, and CSS classes referenced in markup but never defined.
CSP_BLOCKED = [
    (re.compile(r"<[^>]+\sstyle\s*=", re.I), "inline style attribute",
     "move it to a class in css/style.css"),
    (re.compile(r"<style\b", re.I), "inline <style> block",
     "move it to css/style.css"),
    (re.compile(r"<[^>]+\son[a-z]+\s*=", re.I), "inline event-handler attribute",
     "attach the listener in js/script.js"),
]
INLINE_SCRIPT_RE = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.S | re.I)
for p in sorted(ROOT.glob("*.html")):
    body = p.read_text(encoding="utf-8")
    for rx, what, remedy in CSP_BLOCKED:
        if rx.search(body):
            fail(f"{p.name}: {what} — blocked by CSP default-src 'self'; {remedy}")
    for attrs, content in INLINE_SCRIPT_RE.findall(body):
        # JSON-LD is data, not executable script, so the policy does not apply.
        if "application/ld+json" in attrs.lower():
            continue
        if "src=" not in attrs.lower() and content.strip():
            fail(f"{p.name}: inline <script> body — blocked by CSP default-src 'self'; "
                 "move it to js/script.js")

wrangler = ROOT / "wrangler.jsonc"
if not wrangler.exists():
    fail("wrangler.jsonc missing")
else:
    def strip_jsonc(text):
        """Remove // and /* */ comments without touching string literals."""
        out, i, n = [], 0, len(text)
        in_str = esc = False
        while i < n:
            ch = text[i]
            if in_str:
                out.append(ch)
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
                i += 1
                continue
            if ch == '"':
                in_str = True
                out.append(ch)
            elif text.startswith("//", i):
                i = text.find("\n", i)
                if i == -1:
                    break
                continue
            elif text.startswith("/*", i):
                end = text.find("*/", i + 2)
                i = n if end == -1 else end + 2
                continue
            else:
                out.append(ch)
            i += 1
        return "".join(out)

    try:
        cfg = json.loads(strip_jsonc(wrangler.read_text(encoding="utf-8")))
    except json.JSONDecodeError as e:
        cfg = None
        fail(f"wrangler.jsonc: not valid JSONC ({e})")
    if cfg is not None and cfg.get("assets", {}).get("not_found_handling") != "404-page":
        fail('wrangler.jsonc: assets.not_found_handling must be "404-page", '
             "otherwise Cloudflare returns a bare 404 and 404.html is never served")

# The CSP may name only Google's ad-tag hosts (Google tag approved by Keith
# 2026-12-22) and Cloudflare's Web Analytics beacon beyond 'self', and never re-enable inline or eval'd script.
ALLOWED_CSP_HOSTS = {
    "https://www.googletagmanager.com", "https://www.googleadservices.com",
    "https://googleads.g.doubleclick.net", "https://www.google.com",
    "https://ad.doubleclick.net", "https://td.doubleclick.net",
    # Cloudflare Web Analytics beacon (2026-12-23); script-src only.
    "https://static.cloudflareinsights.com",
}
headers_file = ROOT / "_headers"
csp_lines = [l for l in headers_file.read_text(encoding="utf-8").splitlines()
             if l.strip().lower().startswith("content-security-policy:")]
if len(csp_lines) != 1:
    fail("_headers: expected exactly one Content-Security-Policy line")
else:
    csp = csp_lines[0].split(":", 1)[1]
    for bad in ("'unsafe-inline'", "'unsafe-eval'", "*"):
        if bad in csp.split():
            fail(f"_headers: CSP must not contain {bad}")
    for tok in csp.replace(";", " ").split():
        if tok.startswith(("http:", "https:")) and tok not in ALLOWED_CSP_HOSTS:
            fail(f"_headers: CSP host {tok} is not an approved Google Ads tag host")

# Google Ads destinations need a reachable privacy policy. This landing page
# links its own /privacy page, which describes the Ads tag actually loaded here.
if "href='/privacy'" not in (ROOT / "index.html").read_text(encoding="utf-8"):
    fail("index.html: privacy policy link missing from the footer")
if not (ROOT / "privacy.html").exists():
    fail("privacy.html: missing; /privacy must describe Ads measurement on this site")
else:
    privacy = (ROOT / "privacy.html").read_text(encoding="utf-8")
    for needle, msg in [
        ("Google Ads", "must name the Google Ads tag"),
        ("booking", "must mention booking conversion events"),
        ("call", "must mention call conversion events"),
        ("HubSpot", "must mention HubSpot booking"),
        ("does not use Google Ads enhanced conversions",
         "must say enhanced conversions are not used"),
        ("does not send Google a hashed email address or phone number",
         "must say hashed email/phone are not sent to Google"),
        ("data-consent='accept'", "must let visitors change ads consent"),
        ("data-consent='reject'", "must let visitors withdraw ads consent"),
        ("Calls to our phone lines, including (904) 420-0100, may be recorded for quality and recordkeeping.",
         "must disclose call recording"),
        ("Callers hear a spoken notice at the start of the call (s. 934.03, F.S.).",
         "must state the spoken call-recording notice"),
        ("Our phone service provider processes call data on our behalf.",
         "must say the phone provider processes call data"),
        ("Recordings are retained as long as needed for the engagement and our professional recordkeeping obligations.",
         "must state call-recording retention"),
    ]:
        if needle not in privacy:
            fail(f"privacy.html: {msg}")
# Header hardening (2026-12-23): keep COOP, form-action and HTTPS upgrade.
_hdr = headers_file.read_text(encoding="utf-8")
for need in ("Cross-Origin-Opener-Policy: same-origin", "form-action 'self'", "upgrade-insecure-requests"):
    if need not in _hdr:
        fail(f"_headers: missing {need}")

# Every class referenced in markup must exist in the stylesheet.
if css_path.exists():
    css_all = css_path.read_text(encoding="utf-8")
    used = set()
    for p in sorted(ROOT.glob("*.html")):
        for attr in re.findall(r"""class\s*=\s*["']([^"']+)["']""", p.read_text(encoding="utf-8")):
            used.update(attr.split())
    for cls in sorted(used):
        if not re.search(r"\." + re.escape(cls) + r"[\s,{:.]", css_all):
            fail(f"css/style.css: class {cls!r} is used in markup but never defined")

# 2d. The nav and footer are hand-copied into every page, so they drift. A
# 2026-08-05 audit caught one page missing an accessibility attribute the other
# seven had. Require the shared blocks to be byte-identical everywhere.
for block, pattern in (("nav", r"<nav class='top-nav'>.*?</nav>"),
                       ("footer", r"<footer>.*?</footer>")):
    seen = {}
    for p in sorted(ROOT.glob("*.html")):
        m = re.search(pattern, p.read_text(encoding="utf-8"), re.S)
        if not m:
            fail(f"{p.name}: shared {block} block missing")
        else:
            seen.setdefault(m.group(0), []).append(p.name)
    if len(seen) > 1:
        groups = " | ".join(", ".join(v) for v in seen.values())
        fail(f"shared {block} block differs between pages: {groups}")

# 3. Single-page PPC landing (2026-12-21): the page must carry both conversion
# paths (booking link and click-to-call), must not collect matter facts through
# a mailto form, and must state that the firm is not affiliated with FDOR.
BOOKING = "https://keithjones.cpa/meetings/keith-jones-cpa/fl-sales-tax-20-minute-case-review"
index = (ROOT / "index.html").read_text(encoding="utf-8")
if BOOKING not in index:
    fail(f"index.html: booking link {BOOKING} missing")
if "tel:+19044200100" not in index:
    fail("index.html: click-to-call link missing")
if '"telephone": "+1-904-420-0100"' not in index:
    fail("index.html: ProfessionalService telephone must be +1-904-420-0100")
TEL_HREF_RE = re.compile(r"""href\s*=\s*["'](tel:[^"']+)["']""", re.I)
TEL_ANCHOR_RE = re.compile(r"<a\b([^>]*href\s*=\s*[\"']tel:[^\"']+[\"'][^>]*)>", re.I)
for p in sorted(ROOT.glob("*.html")):
    page = p.read_text(encoding="utf-8")
    if "844-888-1040" in page or "18448881040" in page:
        fail(f"{p.name}: old ads phone number still present")
    hrefs = TEL_HREF_RE.findall(page)
    if not hrefs:
        fail(f"{p.name}: no tel: link")
    for href in hrefs:
        if href != "tel:+19044200100":
            fail(f"{p.name}: tel link {href} is not tel:+19044200100")
    for attrs in TEL_ANCHOR_RE.findall(page):
        if not re.search(r"""data-conversion\s*=\s*["']call["']""", attrs):
            fail(f"{p.name}: tel link missing data-conversion='call'")
if "not affiliated with" not in index:
    fail("index.html: Department of Revenue non-affiliation statement missing")
COURT_NOTE = "Circuit court actions must be filed by a Florida-licensed attorney; we track the deadline and coordinate with your tax counsel if court litigation is required."
CONFIDENTIAL_NOTE = "Handled privately under CPA confidentiality standards; not attorney-client privileged. Consult criminal tax counsel first if potential criminal exposure exists."
if "Private Florida CPA firm — not affiliated with FDOR" not in index:
    fail("index.html: hero must say the firm is private and not affiliated with FDOR")
confidential_claims = list(re.finditer(r"Confidential, no obligation\.", index))
if not confidential_claims:
    fail("index.html: 'Confidential, no obligation.' missing")
for claim in confidential_claims:
    after = index[claim.end():]
    if not re.match(r"\s*" + re.escape(CONFIDENTIAL_NOTE), after):
        fail("index.html: each 'Confidential, no obligation.' must be followed by the CPA confidentiality note")
if index.count(COURT_NOTE) < 1:
    fail("index.html: circuit-court attorney note missing")
court_paras = []
for para in re.findall(r"<p\b[^>]*>.*?</p>", index, re.S):
    text = re.sub(r"<[^>]+>", "", para)
    if "court challenge" in text.lower():
        court_paras.append(text)
        if COURT_NOTE not in text:
            fail("index.html: the court-challenge paragraph must carry the circuit-court attorney note")
    # The required note itself says the firm coordinates with tax counsel.
    # Any other claim that Keith or the firm files or handles court work is barred.
    remainder = text.replace(COURT_NOTE, " ")
    if re.search(
        r"\b(?:Keith|we|the firm)\b.{0,80}\b(?:files?|filed|filing|handles?|handled|handling)\b.{0,80}\b(?:court|litigation|circuit)\b",
        remainder,
        re.I | re.S,
    ):
        fail("index.html: a paragraph claims Keith or the firm files or handles court litigation")
if not court_paras:
    fail("index.html: court-challenge paragraph missing")
if "informal protest and administrative appeal where warranted" not in index:
    fail("index.html: services step must say informal protest and administrative appeal")
for f in text_files():
    if "mailto:" in f.read_text(encoding="utf-8") and f.suffix in (".html", ".js"):
        fail(f"{f.name}: mailto link/form present; prospects must not be invited to email matter facts")
# Firm marketing never says "free" (Keith's standing rule); use "complimentary"
# or "no-cost" only where accurate.
for f in list(ROOT.glob("*.html")) + [ROOT / "js" / "script.js"]:
    if re.search(r"\bfree\b", f.read_text(encoding="utf-8"), re.I):
        fail(f"{f.name}: the word 'free' is not used in firm marketing")

# 4. Internal links and assets resolve
link_re = re.compile(r"""(?:href|src)=['"]([^'"]+)['"]""")
for p in list(pages) + [ROOT / "404.html"]:
    if not p.exists():
        continue
    for target in link_re.findall(p.read_text(encoding="utf-8")):
        if target.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
            continue
        path = target.split("#")[0].lstrip("/")
        if path == "":
            path = "index.html"
        elif "." not in path.rsplit("/", 1)[-1]:
            path += ".html"
        if not (ROOT / path).exists():
            fail(f"{p.name}: broken internal reference {target!r}")

# 5. Sitemap covers every page and only real files
sitemap = ROOT / "sitemap.xml"
if not sitemap.exists():
    fail("sitemap.xml missing")
else:
    locs = re.findall(r"<loc>(.*?)</loc>", sitemap.read_text(encoding="utf-8"))
    for loc in locs:
        if not loc.startswith(DOMAIN):
            fail(f"sitemap.xml: {loc} not under {DOMAIN}")
        path = loc[len(DOMAIN):].lstrip("/") or "index.html"
        if "." not in path.rsplit("/", 1)[-1]:
            path += ".html"
        if not (ROOT / path).exists():
            fail(f"sitemap.xml: {loc} has no matching file")
    def loc_file(loc):
        path = loc[len(DOMAIN):].lstrip("/") or "index.html"
        return path if "." in path.rsplit("/", 1)[-1] else path + ".html"
    listed = {loc_file(loc) for loc in locs}
    for p in pages:
        if p.name not in listed:
            fail(f"sitemap.xml: {p.name} not listed")

if failures:
    print("CONTENT QA FAILED:")
    for msg in failures:
        print(f"  - {msg}")
    sys.exit(1)
print(f"Content QA passed: {len(pages)} pages checked against canonical facts.")
