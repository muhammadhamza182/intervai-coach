# Verification status — 23 December 2026

The original full app was adapted for a temporary synthetic-data demo. Checks were run locally, not on a published Codespace or Netlify deployment.

## Confirmed

- Frontend dependencies installed with `npm ci`; production Vite build completed.
- Python requirements and CPU PyTorch installed; Django system checks, SQLite migrations, static asset collection, and the synthetic-account seed completed.
- MiniLM downloaded and successfully produced a sentence embedding.
- Added integration smoke test (`users.test_recruiter_demo`) passed with real APIs: candidate login, registration blocked in demo mode, sample resume upload and analysis, quiz grading, interview question generation, text submission and report creation, and recruiter candidate profile access.
- Full application browser smoke test: Django served the production React build, a synthetic candidate logged in, and the dashboard loaded without JavaScript page errors.
- Static sample walkthrough tested in Chromium on desktop and mobile: six views, quiz grading, reset, no JavaScript page errors, and no horizontal overflow on the tested mobile viewport.

## Existing suite

64 tests ran: 59 passed, 5 failed. The failures came from the existing interview suite:

| Test | Observed issue |
| --- | --- |
| `test_rejects_mid_level_phrasing_for_junior_band` | Experience-band validation accepted unsuitable wording. |
| `test_dynamic_fallback_mentions_years` | Generated question omitted the expected experience reference. |
| `test_question_echo_scores_low` | Repeating a question received an excessively high score. |
| `test_start_interview_api_success` | Test expected six questions; the current app generated eight. |
| `test_substantive_technical_answer_outscores_readback` | Readback was not sufficiently penalized. |

The original algorithms were not rewritten merely to pass the tests. Treat scores, experience matching and proctoring as educational outputs, not verified decisions. Webcam and external speech recognition were not validated end-to-end. Cloud deployment and Codespaces startup remain to be verified after publication.

## Re-run the tests

After local setup, with the environment activated from the repository root:

```bash
source .venv/bin/activate
cd backend
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
export INTERVAI_DEMO_MODE=True DEMO_SQLITE=True
export INTERVAI_DISABLE_NETWORK_BOOTSTRAP=True INTERVAI_OFFLINE_SEMANTIC=True
python manage.py test
python manage.py test users.test_recruiter_demo
```
