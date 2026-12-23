# IntervAI — Interview Coach with Career Crafting

A three-member computer science Final Year Project (2025–2026) that connects resume analysis, technical assessment, mock interview practice, personalized feedback, and recruiter-facing candidate profiles.

**Muhammad Hamza's primary contribution:** the AI interview module, including role- and experience-based question selection, spoken-answer processing, ML/reference-keyword and MiniLM semantic scoring, browser-based monitoring, and feedback reports.

> Educational prototype, not a validated hiring or proctoring system. Use fictional data in all demonstrations. Do not use the scores to make employment decisions.

## Explore the project

- **Interactive sample walkthrough:** open [demo/index.html](demo/index.html) in a browser or host the `demo/` folder as a static website. It illustrates the candidate and recruiter journeys, with fictional inputs, prewritten example analysis and a locally graded four-question quiz. It does not run the AI backend.
- **Full application on demand:** run the original React/Django workflow with fresh synthetic accounts using the instructions below.
- **Example resume:** [samples/Demo_Candidate_Resume.pdf](samples/Demo_Candidate_Resume.pdf) is fictional and can be used to test real resume analysis.
- **Test status:** [docs/TEST_STATUS.md](docs/TEST_STATUS.md) records passing checks and remaining failures.

## Architecture

| Layer | Implementation |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, MediaPipe |
| Backend | Python, Django, Django REST Framework, JWT |
| Database | PostgreSQL in the original application; SQLite only for the isolated recruiter demo |
| Resume and interview analysis | PDF processing, NLP, scikit-learn models, reference-keyword matching and Sentence Transformers (all-MiniLM-L6-v2) |
| Interview input and monitoring | Speech recognition and MediaPipe-based face/gaze signals |
| Hosting | Static walkthrough on Netlify; full app in a temporary GitHub Codespace |

## Run the full application on demand (GitHub Codespaces)

1. Create a public GitHub repository and commit these source files at its root, including the hidden `.devcontainer` directory. Do not commit old databases, credentials, real uploaded files, or installed dependencies.
2. Open the repository, choose **Code → Codespaces → Create codespace** and use a small machine within your included usage. The development container installs the Python and Node dependencies, caches optional NLP resources, and builds the frontend. First setup can take several minutes.
3. When the setup is complete, in the Codespaces terminal run:

   ```bash
   bash scripts/start-demo.sh
   ```

4. Open **Ports → 8000 → Open in Browser**. The port is private by default. Log in as `candidate@example.invalid` or `recruiter@example.invalid` using the temporary password printed in your terminal. The script creates the two synthetic accounts and a fictional candidate listing; it does not import the original database.
5. Demonstrate resume analysis using the provided fictional PDF, take the quiz, submit practice interview answers and review feedback, then sign in as the recruiter.
6. For a recruiter interview, screen-share your private tab. If the recipient specifically needs a temporary external link, you may change the forwarded port visibility to public for that session, where permitted by GitHub settings. Share the disposable login separately. Do not leave the port public or use real data.
7. When finished, stop the running application and stop the Codespace. Deleting an unneeded Codespace also frees its stored environment.

GitHub personal free accounts include limited Codespaces usage, subject to GitHub's current quotas and account policies. Do not enable paid usage if you want to stay within the free allowance. The static walkthrough is independent of the Codespace and can remain accessible while the full app is stopped. The temporary app is not an always-on production service.

## Run locally (Linux / WSL)

Use Python 3.12, Node.js 22, ffmpeg, tesseract-ocr and a network connection for the initial dependencies. In a clean copy:

```bash
bash scripts/setup-demo.sh
bash scripts/start-demo.sh
```

Open http://localhost:8000. The scripts use CPU PyTorch and a fresh SQLite demo database. The optional semantic model and stopwords are cached when available; without them, the pipeline may fall back to less capable local scoring. Generated files and session secrets are excluded from version control.

### Original development configuration (PostgreSQL)

To run outside demo mode, install the dependencies as above, create a new PostgreSQL database, copy `backend/.env.example` to `backend/.env`, and supply a new secret and local database connection. Never reuse old secrets. Use the console email backend for local development. Configure mail credentials only privately if required.

```bash
cd backend
../.venv/bin/python manage.py migrate
../.venv/bin/python manage.py runserver
```

In a second terminal:

```bash
cd frontend
cp .env.example .env
npm run dev
```

Ensure the frontend API base URL and backend CORS/CSRF origins match the addresses actually used. The demo runner serves the frontend and API from the same origin instead.

## Privacy and limitations

The public-ready package excludes the original database backup, environment secrets, private files, and personal payment/contact details. Public registration and OTP sending are disabled in recruiter demo mode. Payment instructions have been disabled; do not use the demo for real transactions. Use text answers or non-sensitive fictional audio; the original speech recognition integration can contact an external Google service. Webcam and audio behavior depend on permissions, browser and service availability and have not been validated end-to-end in this preparation.

This is the team's educational project with deployment-related adjustments; the original assessment algorithms are retained. Existing third-party attributions are in [frontend/ATTRIBUTIONS.md](frontend/ATTRIBUTIONS.md). No new general-purpose license is asserted for the team or third-party materials.
