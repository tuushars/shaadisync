# ShaadiSync
A winter wedding seating planner with a Python constraint solver and responsive floor plan.

**Live demo:** [ShaadiSync on AWS](https://aerhmtlxyonbnaphwfrdsihkhy0qzsbd.lambda-url.ap-south-1.on.aws/)

### Verified live demo (19 December 2026)
| Metric | Initial plan | After 4 late RSVPs |
|---|---:|---:|
| Guests seated | 400/400 | 404/404 |
| Hard constraint violations | 0 | 0 |
| Wheelchair-accessible placements | 14/14 | 15/15 |
| Seniors seated in warm zones | 37/37 | 37/39 |
| Existing guests moved | — | 0 |
| Client round trip (single observed run) | 1.75 s | 2.36 s |

Warmth and family grouping are preferences; preserving confirmed seating may take priority. These are fictional fixture results, not guarantees for every input.

### Architecture
```mermaid
flowchart LR
  U[Browser] -->|HTTPS| L[AWS Lambda Function URL]
  L --> W[Python web handler]
  W -->|Static assets| U
  W -->|POST /api/optimize| S[Constraint solver]
  S --> W
  U --> B[(Browser local storage)]
```
The live deployment uses a single Lambda in Mumbai (ap-south-1), Python 3.12, 256 MB memory, and a 15-second timeout. No AWS credentials or real guest information are included.

## Run locally (no package installation)
```bash
python3 backend/server.py
```
Open http://127.0.0.1:8080. The 80-guest sample optimizes automatically. Select “400-guest demo” above the floor plan to load a larger sample.
The guest list, seating rules and assignments are saved in browser local storage. Import CSV, add tables, move guests, add late RSVPs, and export CSV.

## Tests
```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

## Alternative AWS deployment (SAM + separate frontend)
AWS CLI and SAM CLI are required. Configure a dedicated IAM identity with appropriate deployment permissions; never store credentials in this repository. Review AWS service pricing, expiring credits, and budgets first. Budget alerts are not spending caps.

```bash
aws sts get-caller-identity --profile winter-hack
sam validate
sam build
sam deploy --guided --profile winter-hack
```

Copy the OptimizeUrl stack output into frontend/config.js as OPTIMIZE_URL, then upload the frontend/ contents to AWS Amplify Hosting (manual static deployment). Do not publish real guest data. The API is publicly callable and has basic API throttling but no authentication; use demo data only until auth, throttling and abuse controls are added. Delete the SAM stack and frontend deployment when finished.

## Algorithm
A deterministic multi-start greedy constraint solver prioritizes hard conditions (capacity, accessibility, separation), then soft conditions (warmth for seniors, grouping families, preserving seat assignments). One pass starts with valid existing assignments to reduce late-RSVP disruption. It returns unassigned guests rather than violating a hard rule. It is a heuristic, not a guaranteed globally optimal solver.

## Current MVP scope
Vanilla JavaScript and Python standard library, rather than React/OR-Tools, to keep local setup zero dependency. Live AWS Lambda Function URL deployment and optional API Gateway deployment template; data persists locally, not DynamoDB. Step Functions, shared accounts, authentication and live collaboration are future work.

## Standalone preview
Open `ShaadiSync-preview.html` from Finder in your browser; no localhost server needed. It uses an offline JavaScript approximation of the Python solver. Rebuild it with `python3 scripts/build_preview.py`. Run `node tests/test_preview.mjs` for scripted render and demo interaction checks. The test does not replace a visual browser test.

## Single-origin Lambda deployment (preferred for demo)
`python3 scripts/build_lambda.py` creates `deploy/shaadisync-lambda.zip`. Upload the ZIP to a Python 3.12 Lambda, set handler to `web_handler.lambda_handler`, memory to 256 MB and timeout to 15 seconds. Configure a Function URL for the demo only with explicit permission for public access, and review concurrency and billing limits. It serves only allowlisted web assets and the optimization endpoint; the Lambda has no database permissions. Do not use it for real event data. See `submission/README.md` for the submission draft and demonstration script.
