# Incubyte submission checklist

Follow this checklist **after downloading the project**. Items marked `[ ]` require a real action from you; the files created in this chat are not a GitHub repository or a fully verified final submission.

## Implemented in the provided project

- [x] Backend routes for authentication, events, search and bookings
- [x] Persistent relational database and database integrity constraints
- [x] Admin-only event CRUD and seat management
- [x] Booking and cancellation rules with atomic seat updates
- [x] React single-page interface source using HTML5, CSS3 and Tailwind CSS
- [x] Automated tests (including competing last-seat buyers)
- [x] TDD-oriented Git history containing a tests-first commit and green backend commit
- [x] Detailed README with setup, API docs and `My AI Usage` disclosure
- [x] Test report and raw test output

## Required actions before submission

- [ ] Install frontend dependencies (`cd frontend && npm install`), run `npm run build`, and launch `npm run dev`.
- [ ] Run the full application with the backend (`uvicorn app.main:app --reload`).
- [ ] Seed events and create a secure admin using the documented scripts.
- [ ] Test register → log in → search → book → my bookings → cancel.
- [ ] Test admin create/edit/delete/add-seats; verify sold-out button is disabled.
- [ ] Capture **genuine screenshots from the running React app** in `docs/screenshots/` and embed them in the README. The screenshot README lists suggested filenames.
- [ ] Save the **full, original, unedited AI conversation history** for this chat and any other tools/sessions in `prompts/` (or provide public share links). No paraphrases or edited summaries. Allowed redaction only for credentials, personal information or local paths.
- [ ] Review code, test results and AI disclosures yourself. Ensure you understand each feature and the concurrency protection.
- [ ] Run `pytest -q` again in your local environment; update the test report if your results differ.
- [ ] Commit your screenshots, raw prompt export and any corrections. Use an AI coauthor trailer for every commit that used AI.
- [ ] Use a **new** repository for this assessment. Check the first commit date is after you personally received the assessment. The generated history begins on 12 December 2026 UTC, which is appropriate **only if you received it before that time**.
- [ ] Submit the newly created **public GitHub URL** or a freshly generated and verified **Git bundle**. The PDF's bundle upload location is shown as `[upload link]`; refer to the actual instruction email or assessment portal for the real destination.

## Public GitHub steps

From the downloaded Git working tree (not a source-only archive without `.git`):

```bash
git status
# Make and commit all final changes first, including screenshots and original AI transcript files.
git remote add origin https://github.com/YOUR-USERNAME/YOUR-NEW-REPOSITORY.git
git push -u origin main
```

Create an empty **new** GitHub repository before running those commands. Do not reuse an existing project or prior Incubyte assessment.

## Private Git bundle steps

```bash
git add .
# Commit any outstanding work, using the prescribed AI co-author trailer where applicable.
git bundle create Ankush-Kumar.bundle --all
git bundle verify Ankush-Kumar.bundle
```

A bundled repository only includes **committed changes**. Recreate the bundle after adding all required files; don't submit the preliminary bundle without chat exports or screenshots.

## AI co-authorship template

```text
feat: improve event booking validation

Used ChatGPT to propose test cases and reviewed the logic manually.

Co-authored-by: ChatGPT <AI@users.noreply.github.com>
```

If the AI tool was not used for a given commit, don't add a co-author that did not contribute.
