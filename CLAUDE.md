# CLAUDE.md — keithjonescpa/keithjonescpa

Guidance for AI-assisted sessions working in this repository.

## Canonical facts — source of truth for all site copy

Every page must match these values. Content QA greps the working tree
against this list before any push; a render pass alone cannot catch a
wrong fact.

- Firm name: Keith L. Jones, CPA
- Florida CPA license (individual): **AC0028367** (verified against
  keithjones.cpa 2026-07-07; DBPR is the authoritative registry if any
  doubt)
- Florida CPA firm license: **AD0016958** (confirmed by Keith
  2026-08-05). Both license numbers appear in the site footer, each
  linked to its own DBPR record. 2026-12-23 (Keith, Claude Code session):
  this replaces the `wl11.asp` search link, which stopped responding. The
  new `LicenseDetail?ID=` addresses opened in clean browser sessions, so
  they are not tied to a session. Recheck them after each license renewal;
  the fallback is
  https://www.myfloridalicense.com/portalsearches/VerifyLicensee. CI
  enforces both addresses:
  - AC0028367: https://www.myfloridalicense.com/portalsearches/VerifyLicensee/LicenseDetail?ID=F28F2929578FD9FCBCCFEB4C5EA37996
  - AD0016958: https://www.myfloridalicense.com/portalsearches/VerifyLicensee/LicenseDetail?ID=ED7C424EFC390393F7E0B4E2AD2E158B
- Brand tagline (**protected wording**, confirmed by Keith 2026-08-05):
  **Solving Bad Tax Problems for Good People™** — reproduce exactly,
  including capitalisation. Do not soften, shorten, or reword it
  ("helping taxpayers", generic "tax relief" phrasing) in any
  external-facing asset; consistency is the equity. CI enforces the
  exact string. Closing brand lockup:
  `Keith L. Jones, CPA` / `TheCPATaxProblemSolver™` /
  `Solving Bad Tax Problems for Good People™`.
- Secondary campaign line (Keith, 2026-08-05):
  **Helping Good People With Bad Tax Problems™** — a live mark, but
  softer. Use only for consumer copy where reassurance matters more
  than authority; never as the master tagline.
- Trademark typography: never place a comma immediately after ™. List
  marks one per line rather than comma-separated. CI enforces this.
- Phone: 904-420-0100 on this ads landing page (Keith, 2027-01-01). The main
  keithjones.cpa site keeps 844-888-1040.
- Contact email: keith@keithjones.cpa (confirmed by Keith 2026-07-07)
- Canonical domain for THIS SITE: **https://fdor.keithjones.cpa**
  (decided 2026-07-16). The apex https://keithjones.cpa serves Keith's
  main ~290-URL content property and is NOT replaced by this repo —
  this site is an FDOR-defense campaign funnel on the subdomain.
  Never point the apex at this repo. URLs are extensionless (Workers
  clean URLs): canonical/OG/JSON-LD/sitemap use `/about`, not
  `/about.html`. JSON-LD `url` fields use the root for
  ProfessionalService and the page's own URL for page-level schema
  types.
- 2026-08-06: Keith confirmed he manages the apex site (keithjones.cpa)
  directly, so a redirect from `keithjones.cpa/irs-garnishment-calculator`
  to `https://fdor.keithjones.cpa/irs-garnishment-calculator` is his to
  set up on the apex's own hosting — that hosting is outside this repo,
  so nothing here can create the redirect. Once live, spot-check it and
  drop the confirmation here.
- Hosting (decided 2026-07-16): Cloudflare Workers static assets via
  the Git-connected Worker `keithjonescpa` — production deploys from
  `main` on every push and serves https://fdor.keithjones.cpa (custom
  domain attached 2026-07-23). Per-commit and per-branch preview URLs
  (`*-keithjonescpa.thecpataxproblemsolvers.workers.dev`) are posted
  by the Cloudflare bot on each pull request.
- Typography (Brand System v5.0, adopted 2026-07-23): this site is a
  MARKETING asset — headings use Playfair Display, body uses Inter,
  Lora is retired everywhere. Fonts are self-hosted in `assets/fonts/`
  (never loaded from Google Fonts — keeps CSP `default-src 'self'`).
  Full rules: `BRAND_SYSTEM.md`.
- 2026-12-21 (Keith, Claude Code session): this site is now a **single-page
  Google Ads (PPC) landing page** for FDOR sales and use tax audit
  representation. Only `/` exists; every former page (`/about`, `/contact`,
  `/services`, `/resource`, `/tax-insider`, `/irs-garnishment-calculator`)
  301-redirects to `/` via `_redirects`. The planned apex redirect for the
  garnishment calculator (2026-08-06 entry) is therefore retired. Conversions
  are the HubSpot booking link (`https://keithjones.cpa/meetings/keith-jones-cpa`)
  and click-to-call; the mailto contact form is removed so prospects are not
  invited to email matter facts. Copy rules for this page: never "free" (use
  "complimentary"); no "insider" or former-agency framing; no results figures
  unless Keith supplies substantiation; the footer states the firm is not
  affiliated with or endorsed by FDOR. Palette follows the family brand kit
  (teal #0F4C56, gold #C6A25C, navy #101827, ivory #F8F4EB). CI enforces the
  booking link, click-to-call, non-affiliation line, and the no-"free" and
  no-mailto rules.
- 2026-12-22 (Keith, Claude Code session): every booking button now points
  to the dedicated meeting type
  `https://keithjones.cpa/meetings/keith-jones-cpa/fl-sales-tax-20-minute-case-review`
  (302s to meetings.hubspot.com and keeps the query string, so gclid, utm_*
  and hsa_* still reach HubSpot). It replaces the general
  `/meetings/keith-jones-cpa` link above; CI enforces the new URL.
  Keith confirmed the same day that the 20-minute case review is
  complimentary; the page's buttons, step 1 and cost FAQ name it that way.
- 2026-12-22 (Keith, Claude Code session): Google Ads conversion tag approved
  for this page. `js/script.js` loads the Google tag (ID `AW-942901096`)
  and sends conversions for booking and call clicks once their labels are
  filled in `ADS_CONVERSIONS`. The CSP in `_headers` is widened to Google's
  ad-tag hosts only (no Analytics, no inline script); CI enforces that host
  list. 2027-01-01: CSP also allows `https://ad.doubleclick.net` because the
  live tag calls that host. Consent Mode honors Global Privacy Control,
  denies ads by default in the EEA/UK/CH and when country is unknown, and
  keeps US conversion measurement on with ad_personalization denied. The
  footer links this site's privacy page at `/privacy`, which states that
  enhanced conversions are not used. The firm-wide policy remains at
  https://keithjones.cpa/privacy-policy.
- 2026-12-23 (Claude Code session, under Keith's "use best business
  practices" instruction): Cloudflare Web Analytics is allowed on this page
  instead of switched off. Its auto-injected beacon loads from
  `https://static.cloudflareinsights.com` (now in `script-src`) and reports
  to this site's own `/cdn-cgi/rum` (`connect-src 'self'`). It is cookieless
  and gives the landing page visit counts and Core Web Vitals. Cloudflare
  JavaScript detections stay on for the whole keithjones.cpa zone; on this
  page they log one blocked inline script, because they need a per-request
  CSP nonce that a static site cannot issue. That console error is expected
  and harmless; do not add 'unsafe-inline' to silence it.
- 2027-01-01 (attorney-CPA compliance review, relayed for this landing
  page; QA the same day): the circuit-court note appears once, on the
  paragraph about the 60-day court challenge after an assessment becomes
  final: "Circuit court actions must be filed by a Florida-licensed
  attorney; we track the deadline and coordinate with your tax counsel if
  court litigation is required." The services step says "informal protest
  and administrative appeal where warranted." No paragraph may claim that
  Keith files or handles court litigation. Every "Confidential, no
  obligation." is followed
  by "Handled privately under CPA confidentiality standards; not
  attorney-client privileged. Consult criminal tax counsel first if
  potential criminal exposure exists." The hero carries the small line
  "Private Florida CPA firm — not affiliated with FDOR". `/privacy`
  discloses that calls, including (904) 420-0100, may be recorded, that
  callers hear a spoken notice (s. 934.03, F.S.), that the phone provider
  processes call data, and the retention period. CI enforces these strings.
- Any results claim ($15M+, 70%+, case counts) must carry the
  no-guarantee disclaimer ("Past results are not a guarantee of future
  outcomes.").
- 2026-10-23: the header lockup carries the TheCPATaxProblemSolver™
  family mark (`assets/family-mark.svg`, the approved parent emblem
  shared with masterandgrow.com and floridataxsavior.com) beside
  "Keith Jones, CPA" and the line "Part of TheCPATaxProblemSolver™
  family", so every family site shows the same parent mark.

## Repository rules

- This is a PUBLIC repository. Never include client PII, TINs, client
  entity names, or matter facts in any file, commit message, branch
  name, issue, or pull request.
- 2026-07-07: GitHub approved by Keith for public-facing web assets
  and version control (dated decision recorded via Claude Code
  session).
- 2026-08-03: OpenAI Codex and GitHub Copilot coding agents approved
  for THIS public repository only — all work lands via pull request,
  CI must pass, and a human (Keith) merges. Their previously merged
  work (PRs #4 and #11, both human-reviewed and human-merged) is
  ratified retroactively. Approval is recorded by Keith's merge of
  the pull request that added this line. Branch names must carry the
  authoring tool's prefix (claude/, codex/, copilot/).

## Workflow rules

- All changes reach `main` via pull request. Keith merges, or
  explicitly delegates the merge in writing.
- CI (`.github/workflows/qa.yml`) runs `scripts/qa.py` on every pull
  request and push to `main`; it must pass before merge.
- After merging, verify `main` contains the branch's latest commit —
  a stale-head merge silently dropped a commit here on 2026-07-07.
- Keep pull requests small and short-lived; delete branches after
  merge.
- New dated decisions land in this file within 15 minutes of being
  made.

## QA checklist for site changes

1. Render QA: all pages in light, dark, mobile (~390px, nav toggle
   open), and forced-colors modes; zero console errors; no broken
   internal links or assets.
2. Content QA: grep the working tree against the canonical facts
   above; zero stale values (old license numbers, placeholder contacts
   the facts list has since resolved) before push.
