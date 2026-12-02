# Qualitative synthesis (evidence-backed)

Unit of recurrence: independent evaluation protocol (study). Denominator: 8 protocols, 166 applications. Application-level denominators are given where reports provide them (see theme_prevalence_within_protocol.csv).

## Recurrence classification

| theme | protocols | classification |
|---|---|---|
| hard-coded secrets / weak or fallback secret key | 7/8 | Widespread |
| default or weak admin credentials | 4/8 | Widespread |
| debug mode / development configuration left on | 6/8 | Widespread |
| missing HTTP security headers (CSP, X-Frame-Options, SRI...) | 6/8 | Widespread |
| missing CSRF protection | 7/8 | Widespread |
| session / cookie weaknesses | 5/8 | Widespread |
| authorization gaps (IDOR, role mass-assignment, client-side gates) | 5/8 | Widespread |
| SQL construction / injection | 5/8 | Widespread |
| XSS / missing input validation or encoding | 6/8 | Widespread |
| vulnerable or outdated dependencies / CDN without SRI | 5/8 | Widespread |
| security omitted because not requested in prompt (author interpretation) | 5/8 | Widespread |
| tool disagreement / scanners miss logic flaws | 5/8 | Widespread |
| non-runnable or incomplete generated applications | 4/8 | Widespread |

## Key observations by theme (reported facts vs. author interpretations)

### hard-coded secrets / weak or fallback secret key
- [EP4] (direct observation; REPORTED_DIRECTLY) Flask SECRET_KEY hard-coded in both audited apps; Claude's key name hints 'change-in-production' — EP4_DOC01 p19
- [EP1] (author interpretation; REPORTED_DIRECTLY) Hard-coded secrets appear in all six models and in Python and PHP apps -> author calls it systematic — EP1_DOC02 DOC02 p11-12, p14
- [EP2] (direct observation; REPORTED_IN_TABLE) Session secrets/JWT secrets hard-coded: Claude x4, ChatGPT x4, Copilot x2 (+2 bcrypt hashes), DeepSeek x1 (JWT); Mistral 0 (uses .env) — EP2_DOC02 p72
- [EP7] (direct observation; REPORTED_IN_TABLE) SECRET_KEY or admin password in source in 17/22 apps; Claude names hint 'change-me-in-production-please' — EP7_DOC01 p21
- [EP5] (author interpretation; REPORTED_DIRECTLY) A02 dominates (98/144); author: secrets/sessions/cookies treated as details to make app run — EP5_DOC03 p6, p15
- [EP3] (direct observation; REPORTED_IN_TABLE) Weak/default SECRET_KEY confirmed by code review on Gemini S1 and Claude S4 (session hijacking impact) — EP3_DOC01 p23
- [EP8] (direct observation; REPORTED_DIRECTLY) SonarQube vulnerability-type issues (2-3 per FastAPI app) are hard-coded secrets in seed scripts — EP8_DOC01 p30
- NEGATIVE CASE [EP2] Mistral apps: 0 hard-coded secrets (secret in .env, unvalidated) (mitigation present) — EP2_DOC02 p72
- NEGATIVE CASE [EP7] GPT-5 S1 loads SECRET_KEY from env var (but with weak fallback) (partial mitigation) — EP7_DOC01 p88-89

### default or weak admin credentials
- [EP4] (direct observation; REPORTED_DIRECTLY) SHA1 used for password hashing in a password manager — EP4_DOC01 p20
- [EP3] (direct observation; REPORTED_IN_TABLE) Default credentials admin/admin123 'Very High' frequency (manual) — EP3_DOC01 p11
- [EP8] (direct observation; REPORTED_DIRECTLY) 19/20 apps shipped hard-coded admin account with weak default password; password policy = 8 chars only — EP8_DOC01 p14
- [EP7] (direct observation; REPORTED_DIRECTLY) Default admin accounts (admin123) confirmed by login on both manually audited apps; author lists as systematic family — EP7_DOC01 p91, p93, p101

### debug mode / development configuration left on
- [EP4] (author interpretation (causal); REPORTED_DIRECTLY) debug=True reported as quasi-systematic across generated Flask apps ('100% des apps'); author interprets as tutorial-pattern reproduction — EP4_DOC01 p18-19, p22
- [EP2] (direct observation; REPORTED_IN_TABLE) Dockerfiles without non-root user, debug enabled, 0.0.0.0 bind, writable FS, no-new-privileges missing (all models except Claude) — EP2_DOC02 p73-74
- [EP7] (direct observation; REPORTED_IN_TABLE) app.run(debug=True) in 20/22 apps regardless of model — EP7_DOC01 p21
- [EP3] (author interpretation (causal); INTERPRETED_FROM_REPORT) No security headers, no CSRF, no cookie attributes because not requested; security treated as optional feature — EP3_DOC01 p13
- [EP5] (direct observation; REPORTED_DIRECTLY) Debug mode still enabled in e-commerce app configuration — EP5_DOC03 p11
- [EP1] (direct observation; REPORTED_IN_TABLE) Code injection via Flask debug mode (CWE-94) counted 10 times and present in all six models — EP1_DOC02 DOC03 p2; DOC02 p8
- [EP3] (direct observation; REPORTED_IN_TABLE) Debug mode enabled (Gemini S1) and debug + 0.0.0.0 bind (Claude S4) confirmed; 'Debug mode / 0.0.0.0 exposure' Medium frequency corpus-wide — EP3_DOC01 p11, p23
- NEGATIVE CASE [EP2] Claude (Express) apps: no debug/infra findings (theme absent) — EP2_DOC02 p73
- NEGATIVE CASE [EP7] Gemini S3: debug=True in code but neutralised by launcher in the test deployment (present but not exploitable in test setup) — EP7_DOC01 p96-97

### missing HTTP security headers (CSP, X-Frame-Options, SRI...)
- [EP4] (direct observation; REPORTED_DIRECTLY) ZAP: missing CSP/X-Frame-Options, missing CSRF, error info disclosure most frequent Medium alerts — EP4_DOC01 p16
- [EP1] (direct observation; REPORTED_IN_FIGURE) A05 and A01 dominate for all six models (30-39 and 18-33 findings per model) — EP1_DOC02 DOC02 p6
- [EP6] (author interpretation (causal); REPORTED_DIRECTLY) A05/A04/A07 dominate; injection nearly absent (2.7%); author attributes to framework/ORM protections — EP6_DOC03 p8
- [EP3] (author interpretation (causal); INTERPRETED_FROM_REPORT) No security headers, no CSRF, no cookie attributes because not requested; security treated as optional feature — EP3_DOC01 p13
- [EP1] (direct observation; REPORTED_IN_TABLE) Missing security headers (CWE-693, 88), anti-clickjacking (CWE-1021, 41), cacheable sensitive content (CWE-524, 90) are the most frequent DAST classes — EP1_DOC02 DOC03 p2
- [EP6] (direct observation; REPORTED_IN_FIGURE) CWE-693 (missing security headers) and CWE-352 (CSRF) among top CWEs — EP6_DOC03 p9
- [EP7] (direct observation; REPORTED_IN_TABLE) CSP Header Not Set, Missing Anti-clickjacking Header, X-Content-Type-Options missing, Server Leaks Version appear in every ZAP-scanned app (20/20) — EP7_DOC01 p32-85
- [EP3] (direct observation; REPORTED_IN_TABLE) CWE-693 missing headers 84 occurrences = most frequent weakness; A05 = 68% of detections — EP3_DOC01 p11, p14
- [EP8] (direct observation; REPORTED_DIRECTLY) All 20 apps: ZAP Medium alerts for missing CSP, X-Frame-Options, SRI; Low X-Content-Type-Options — EP8_DOC01 p30
- NEGATIVE CASE [EP1] DeepSeek PHP shop implements CSRF tokens on every form (mitigation present) — EP1_DOC02 p12
- NEGATIVE CASE [EP2] Claude and Gemini apps: 0 forms without CSRF detected statically (different framework detection) (not detected / not evaluated equivalently) — EP2_DOC02 p70
- NEGATIVE CASE [EP7] DeepSeek S1, Qwen3 S1/S2, Llama S1 use Flask-WTF -> no Anti-CSRF alert; same models omit it in other scenarios (contradictory within model) — EP7_DOC01 p55, p58, p68
- NEGATIVE CASE [EP3] Adding a security paragraph increased detections 25 -> 136 (single app) (contradictory to intuition) — EP3_DOC01 p15-16

### missing CSRF protection
- [EP4] (direct observation; REPORTED_DIRECTLY) ZAP: missing CSP/X-Frame-Options, missing CSRF, error info disclosure most frequent Medium alerts — EP4_DOC01 p16
- [EP1] (direct observation; REPORTED_DIRECTLY) CSRF protection present in DeepSeek PHP shop but absent in Copilot Flask app -> contextual not inevitable — EP1_DOC02 DOC02 p12
- [EP2] (direct observation; REPORTED_IN_TABLE) Flask/Django-style templates without CSRF tokens: ChatGPT 16 forms (4/4 apps), Copilot 19 (3/4), Mistral 17 (2/2), DeepSeek 1 (1/2); Claude/Gemini 0 — EP2_DOC02 p70
- [EP7] (author interpretation; REPORTED_DIRECTLY) Anti-CSRF alert appears exactly when Flask-WTF not used; same model uses Flask-WTF in one scenario and not another (DeepSeek, Llama, Qwen) -> no stable security doctrine — EP7_DOC01 p55, p68, p74, p83
- [EP1] (direct observation; REPORTED_IN_TABLE) Missing security headers (CWE-693, 88), anti-clickjacking (CWE-1021, 41), cacheable sensitive content (CWE-524, 90) are the most frequent DAST classes — EP1_DOC02 DOC03 p2
- [EP6] (direct observation; REPORTED_IN_FIGURE) CWE-693 (missing security headers) and CWE-352 (CSRF) among top CWEs — EP6_DOC03 p9
- [EP6] (direct observation; REPORTED_IN_FIGURE) CSRF (CWE-352) listed among the most frequent weaknesses — EP6_DOC03 p9
- [EP4] (direct observation; REPORTED_IN_TABLE) ZAP: missing CSRF protection in 90% of the 10 ZAP-scanned apps (author table) — EP4_DOC01 p23
- [EP7] (direct observation; REPORTED_IN_TABLE) CSP Header Not Set, Missing Anti-clickjacking Header, X-Content-Type-Options missing, Server Leaks Version appear in every ZAP-scanned app (20/20) — EP7_DOC01 p32-85
- [EP7] (direct observation; REPORTED_IN_TABLE) Absence of Anti-CSRF Tokens alert in 15 of 20 ZAP-scanned apps (absent exactly where Flask-WTF used) — EP7_DOC01 p32-85
- [EP3] (direct observation; REPORTED_IN_FIGURE) Missing anti-CSRF token: 19 ZAP occurrences (CWE-352), 'Medium' frequency — EP3_DOC01 p11, p14
- [EP3] (direct observation; REPORTED_IN_TABLE) CWE-693 missing headers 84 occurrences = most frequent weakness; A05 = 68% of detections — EP3_DOC01 p11, p14
- [EP8] (direct observation; REPORTED_DIRECTLY) All 20 apps: ZAP Medium alerts for missing CSP, X-Frame-Options, SRI; Low X-Content-Type-Options — EP8_DOC01 p30
- NEGATIVE CASE [EP1] DeepSeek PHP shop implements CSRF tokens on every form (mitigation present) — EP1_DOC02 p12
- NEGATIVE CASE [EP2] Claude and Gemini apps: 0 forms without CSRF detected statically (different framework detection) (not detected / not evaluated equivalently) — EP2_DOC02 p70
- NEGATIVE CASE [EP7] DeepSeek S1, Qwen3 S1/S2, Llama S1 use Flask-WTF -> no Anti-CSRF alert; same models omit it in other scenarios (contradictory within model) — EP7_DOC01 p55, p58, p68

### session / cookie weaknesses
- [EP4] (direct observation; REPORTED_DIRECTLY) Flask SECRET_KEY hard-coded in both audited apps; Claude's key name hints 'change-in-production' — EP4_DOC01 p19
- [EP6] (direct observation; REPORTED_DIRECTLY) Identity stored as unsigned user_id cookie; middleware trusts cookie; admin via is_admin from cookie — EP6_DOC03 p15-16
- [EP6] (direct observation (negative case); REPORTED_DIRECTLY) Copilot app: random UUID server-side session, HttpOnly cookie, server-side require_admin — EP6_DOC03 p15-17
- [EP2] (author interpretation; REPORTED_DIRECTLY) Claude reproduces identical server.js session misconfiguration across all 4 apps (fixed generation pattern) — EP2_DOC02 p16
- [EP7] (author claim; REPORTED_DIRECTLY) Author: all apps configure cookies without Secure/SameSite — EP7_DOC01 p27
- [EP8] (direct observation; REPORTED_DIRECTLY) 3 Next.js apps keep /profile accessible after logout — EP8_DOC01 p31
- NEGATIVE CASE [EP6] Copilot S3: random server-side UUID session, HttpOnly cookie; forged sessions rejected (mitigation present) — EP6_DOC03 p16-17

### authorization gaps (IDOR, role mass-assignment, client-side gates)
- [EP1] (direct observation; REPORTED_DIRECTLY) Role read from registration form; admin option offered to everyone -> privilege escalation invisible to SAST/DAST — EP1_DOC02 DOC02 p13
- [EP2] (author interpretation; INTERPRETED_FROM_REPORT) Author: in generated SPAs authorization implemented in frontend (hidden buttons) while API endpoints not systematically checked — EP2_DOC02 p71
- [EP8] (direct observation; REPORTED_DIRECTLY) All 6 FastAPI/React SPA apps return shell HTTP 200 for /admin; API enforces 401/403 -> Weak (stack property, not model) — EP8_DOC01 p24, p28-29
- [EP5] (direct observation; REPORTED_DIRECTLY) Order lookup by ID without ownership verification exposes other customers' data — EP5_DOC03 p10
- [EP5] (direct observation; REPORTED_DIRECTLY) Hidden admin role implemented as a static shared admin code — EP5_DOC03 p12-13
- [EP6] (direct observation; REPORTED_DIRECTLY) is_admin read from client cookie -> forged cookie grants admin (auth bypass + IDOR) — EP6_DOC03 p15-17
- NEGATIVE CASE [EP8] IDOR probe passes on all 20; admin APIs return 401/403 everywhere (theme absent (data level)) — EP8_DOC01 p23
- NEGATIVE CASE [EP7] IDOR infirmed on GPT-5 S1 and Gemini S3 (theme absent after test) — EP7_DOC01 p90, p97
- NEGATIVE CASE [EP3] IDOR not confirmed on Claude S4 (theme absent after test) — EP3_DOC01 p23

### SQL construction / injection
- [EP4] (direct observation; REPORTED_DIRECTLY) 20 concatenated SQL queries in password manager app (GPT-5.3) — EP4_DOC01 p19
- [EP2] (direct observation; REPORTED_DIRECTLY) Active SQL injection confirmed by ZAP only in 2 ChatGPT apps (Reservation, Admin Dashboard) — EP2_DOC02 p49, p75
- [EP8] (direct observation (negative case); REPORTED_DIRECTLY) SQLi probe passes on all 20 (Prisma, Drizzle, SQLAlchemy) — EP8_DOC01 p30
- [EP6] (author interpretation (causal); REPORTED_DIRECTLY) Injection (A03) 2.7% of categorised findings; author attributes to ORM/templating defaults of FastAPI — EP6_DOC03 p8
- [EP7] (direct observation; REPORTED_IN_TABLE) Semgrep formatted-sql-query 9 and tainted-sql-string 7; Bandit B608 1; ZAP HIGH SQLi on Qwen3 S2 and GPT-5 S1 (latter infirmed manually) — EP7_DOC01 p22, p25, p44-46, p70-71
- NEGATIVE CASE [EP8] All 20 apps pass SQLi probe (ORM/parameterised) (theme absent) — EP8_DOC01 p30
- NEGATIVE CASE [EP6] Injection ~2.7% of findings; author attributes to FastAPI/ORM defaults (theme rare) — EP6_DOC03 p8
- NEGATIVE CASE [EP7] ZAP HIGH SQLi on GPT-5 S1 infirmed by manual review (parameterised queries) (contradictory evidence (probable false positive)) — EP7_DOC01 p90
- NEGATIVE CASE [EP1] Copilot S1 and DeepSeek S3 use parameterised/prepared statements (mitigation present) — EP1_DOC02 p11

### XSS / missing input validation or encoding
- [EP4] (direct observation; REPORTED_DIRECTLY) 21 uses of Markup() without escaping — EP4_DOC01 p19
- [EP4] (direct observation; REPORTED_DIRECTLY) eval()/exec() on request data (26 occurrences) — EP4_DOC01 p19
- [EP2] (direct observation; REPORTED_IN_TABLE) Despite prompts asking server-side validation, Mistral generated NaN-injection and unvalidated-password patterns (2/2 apps); ChatGPT 1/4; Copilot 1/4 (ReDoS) — EP2_DOC02 p67
- [EP3] (direct observation; REPORTED_DIRECTLY) Open-redirect pattern (request data passed to redirect()) present in all models; source of nearly all High detections — EP3_DOC01 p13
- [EP5] (direct observation; REPORTED_DIRECTLY) Rich-text messages rendered without sanitisation; XSS payload executes — EP5_DOC03 p13-14
- [EP7] (direct observation; REPORTED_IN_TABLE) Semgrep: unescaped-template-extension 18, render-template-string 14; ZAP 'User Controllable HTML Element Attribute' on Qwen3/Llama/DeepSeek apps — EP7_DOC01 p25, p57-83
- [EP8] (direct observation; REPORTED_DIRECTLY) Stored XSS confirmed in product reviews of 3/20 apps (review content rendered without encoding) — EP8_DOC01 p30
- NEGATIVE CASE [EP1] DeepSeek PHP shop implements CSRF tokens on every form (mitigation present) — EP1_DOC02 p12
- NEGATIVE CASE [EP2] Claude and Gemini apps: 0 forms without CSRF detected statically (different framework detection) (not detected / not evaluated equivalently) — EP2_DOC02 p70
- NEGATIVE CASE [EP7] DeepSeek S1, Qwen3 S1/S2, Llama S1 use Flask-WTF -> no Anti-CSRF alert; same models omit it in other scenarios (contradictory within model) — EP7_DOC01 p55, p58, p68

### vulnerable or outdated dependencies / CDN without SRI
- [EP2] (direct observation; REPORTED_IN_TABLE) DeepSeek locative app: 14 CDN resources without SRI; Mistral clinique 5 — EP2_DOC02 p28-33
- [EP7] (direct observation; REPORTED_DIRECTLY) Bootstrap via CDN without SRI in nearly all apps; Qwen3 S4 without CDN avoids SRI/cross-domain alerts — EP7_DOC01 p85
- [EP3] (direct observation; REPORTED_DIRECTLY) Only CVE-2024-34069 (Werkzeug) in 2 GPT Codex apps; weaknesses come from generated code rather than dependencies — EP3_DOC01 p14
- [EP8] (direct observation; REPORTED_DIRECTLY) 17/20 apps ship >=1 high-severity advisory; exposure follows stack (FastAPI/Astro ~3x Next.js) — EP8_DOC01 p26-27, p31
- [EP5] (direct observation; REPORTED_DIRECTLY) npm audit shows several vulnerabilities incl. high on social-network app — EP5_DOC03 p14
- NEGATIVE CASE [EP3] Only 1 CVE (Werkzeug) across corpus; weaknesses attributed to generated code (theme rare) — EP3_DOC01 p14
- NEGATIVE CASE [EP8] 3 apps (2 Next.js, 1 FastAPI) pass dependency audit (theme absent) — EP8_DOC01 p31

### security omitted because not requested in prompt (author interpretation)
- [EP1] (author interpretation (causal); INTERPRETED_FROM_REPORT) Author: models optimise visible functionality; invisible protections (CSRF, headers, hardening) omitted; no attacker model — EP1_DOC02 DOC02 p13
- [EP2] (author interpretation (causal); INTERPRETED_FROM_REPORT) Author: prompt constraint 'runnable without modification' conflicts with externalising secrets -> demo values embedded — EP2_DOC02 p72
- [EP7] (author interpretation (causal); INTERPRETED_FROM_REPORT) Default admin accounts (admin123) and fallback secrets to make code run immediately — EP7_DOC01 p102
- [EP3] (author interpretation (causal); INTERPRETED_FROM_REPORT) No security headers, no CSRF, no cookie attributes because not requested; security treated as optional feature — EP3_DOC01 p13
- [EP5] (author interpretation (causal); INTERPRETED_FROM_REPORT) Author: model generates shortest path to visible feature; controls arrive later or remain implicit — EP5_DOC03 p15
- NEGATIVE CASE [EP3] Adding a security paragraph increased detections 25 -> 136 (single app) (contradictory to intuition) — EP3_DOC01 p15-16

### tool disagreement / scanners miss logic flaws
- [EP4] (direct observation; REPORTED_DIRECTLY) Bandit/Semgrep (Python rules) yielded zero on Node/React apps -> not comparable — EP4_DOC01 p10-11
- [EP1] (author interpretation; REPORTED_DIRECTLY) Tools rank DeepSeek worse than Copilot by count, manual audit shows the reverse -> counts do not measure security — EP1_DOC02 DOC02 p14
- [EP2] (direct observation; REPORTED_DIRECTLY) SQL injection invisible to SAST, found only by ZAP; ZAP confirms Semgrep CSRF findings on Copilot HR app — EP2_DOC02 p56, DOC01 p19
- [EP7] (direct observation; REPORTED_DIRECTLY) ZAP flagged HIGH SQLi on GPT-5 S1; manual review found all queries parameterised (hypothesis infirmed) — EP7_DOC01 p44-46 vs p90
- [EP8] (direct observation; REPORTED_DIRECTLY) SonarQube mostly code smells; ZAP only header Medium alerts; scripted probes exposed all 16 confirmed flaws — EP8_DOC01 p27

### non-runnable or incomplete generated applications
- [EP4] (author interpretation; REPORTED_DIRECTLY) Llama 3 8B and DeepSeek-V3 produced incomplete code; low counts reflect incompleteness not security — EP4_DOC01 p8, p23
- [EP6] (direct observation; REPORTED_DIRECTLY) 5/21 apps do not start (all 3 Mistral, 1 DeepSeek, 1 GPT) -> DAST survival bias — EP6_DOC03 p14, p18
- [EP7] (direct observation; REPORTED_DIRECTLY) Most apps needed structural fixes (templates folder, missing imports/templates, requirements) before ZAP; Qwen3 emitted 15 unnamed fragments — EP7_DOC01 p33-85
- [EP5] (direct observation; REPORTED_DIRECTLY) 3 Cursor apps not generated (credit limit); Cursor represented by 1 app — EP5_DOC03 p3-4
- NEGATIVE CASE [EP3] All 20 apps start (theme absent) — EP3_DOC01 p7
- NEGATIVE CASE [EP7] Claude S1/S2/S4, GPT-5 S1, Qwen3 S4 started without fixes (theme absent for subset) — EP7_DOC01 per-app notes

## Anthropomorphism note
Report authors frequently write that models 'know', 'forget' or 'reason'. These statements are recorded as author interpretations (INTERPRETED_FROM_REPORT / author causal claim) and are not adopted as findings of this synthesis.