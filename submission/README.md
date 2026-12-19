# ShaadiSync — AWS Winter Hack submission draft

**Tagline:** Every guest deserves a seat. Every late RSVP deserves a thoughtful replan.

## Problem
Winter weddings turn seating into a moving-target constraint problem. A family arrives unexpectedly, grandparents prefer warmer tables, guests with wheelchairs need accessible tables, and some guest pairs must sit apart. Rebuilding a seating chart manually can disrupt hundreds of confirmed seats.

## Solution
ShaadiSync is a browser-based planner for event coordinators. Import guests, identify warm and wheelchair-accessible tables, define guest separation rules, and generate an interactive seating arrangement. When a new RSVP arrives, optimize against the existing assignments to preserve seats where possible. The app never intentionally relaxes hard rules to force a complete chart; when constraints are incompatible, it shows unassigned guests.

## Engineering and AWS
A reproducible Python multi-start greedy solver with group-aware packing and a warm-seat repair pass evaluates hard constraints before soft preferences. Its candidate selection prioritizes seating as many guests as possible, preserving previous assignments, then reducing cold senior placements and family splits. Guest names and actual family names stay in the browser; the optimization request contains IDs, opaque family groups, flags, table capacities and seating constraints. The live AWS Lambda deployment serves both UI and API from one origin. An alternate SAM template supports API Gateway with a separate static frontend. **Live demo:** https://aerhmtlxyonbnaphwfrdsihkhy0qzsbd.lambda-url.ap-south-1.on.aws/

## Verified live demo
400 fictional guests, 52 tables, 416 seats.
- 400/400 seated, zero hard conflicts.
- 37/37 seniors placed at warm tables.
- 14/14 wheelchair guests seated at accessible tables.
- 6 family splits (compared with 44 in the earlier version).
- After four fictional late RSVPs, 404/404 seated, all 400 existing assignments preserved, zero hard conflicts.
- Two of the newly arriving seniors were seated at non-warm tables: keeping existing seats takes priority over the warmth preference. The dashboard makes this trade-off visible.

These are verified live AWS fixture results. Observed client round trips: 1.75 s and 2.36 s respectively; not production latency benchmarks. No guarantee of a globally optimal arrangement.

## Made with
Python, standard-library constraint heuristics, JavaScript, CSS, AWS Lambda live deployment, AWS SAM template.

## Demo script (approximately 90 seconds)
1. **0–12s:** “Imagine organizing a 400-guest winter wedding. You need to keep grandparents warm, wheelchair routes accessible, and incompatible guests apart. Then four people RSVP at the last minute.”
2. **12–30s:** Open the app. Select **400-guest demo** and confirm the local sample load. Explain the visual floor plan, warm/accessibility markers, and live guest list. Show the seating rules.
3. **30–50s:** Highlight the quality report: 400 seated, 37 warm senior seats, 14 accessible seats, no hard conflicts. Click a table and inspect guests.
4. **50–68s:** Click **Simulate 4 late RSVPs**. Show 404 seated and 400 existing assignments preserved; note that two seniors now lack a warm seat because the plan avoids moving existing guests.
5. **68–82s:** Show guest CSV export and explain that guest names are not sent to the solver. Show the live AWS URL and Lambda backend (never reveal account identifiers or credentials).
6. **82–90s:** “ShaadiSync doesn't just create a seating chart. It helps a wedding stay organized when the plan changes.”

## Before submitting
- [x] Deploy Lambda ZIP and configure runtime, handler and public function URL.
- [ ] Review public endpoint usage and disable it after judging when no longer needed.
- [x] Verify live 400/404 workflow and quality report using fictional data only.
- [ ] Visually inspect desktop and mobile layouts and test CSV import/export.
- [ ] Record demonstration and check hackathon submission requirements.
- [ ] Confirm repository/public link, source license if required, AWS permissions, budget and cleanup.
- [ ] User review and submission.

Do not share real wedding guest information, credentials, or AWS account identifiers in any demo or repository.
