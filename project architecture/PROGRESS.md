# PROGRESS TRACKER — code-runner

Update this file every time a file is started or finished. Status values: `not started` | `in progress` | `done`.

## Currently working on
**File:** —
**AI/agent:** Claude
**Started:** —
All scaffolded files below are complete. Remaining work is developer-supplied config (see Open questions).

## Docs
| File | Status |
|------|--------|
| PRD.md | done |
| ARCHITECTURE.md | done |
| DATABASE_SCHEMA.md | done |
| API_ROUTES.md | done |
| ENV_SETUP.md | done |

## Backend
| File | Status | Notes |
|------|--------|-------|
| backend/server.js | done | |
| backend/app.js | done | |
| backend/.env.example | done | |
| backend/db/connect.js | done | |
| backend/db/models/Student.model.js | done | |
| backend/db/models/Submission.model.js | done | index on student_id+createdAt |
| backend/middleware/auth/passport.config.js | done | google strategy; local auth handled directly in auth.controller.js via bcrypt+jwt |
| backend/middleware/auth/verifyJWT.js | done | |
| backend/routes/auth.routes.js | done | |
| backend/routes/submission.routes.js | done | |
| backend/routes/user.routes.js | done | |
| backend/controllers/auth.controller.js | done | |
| backend/controllers/submission.controller.js | done | |
| backend/controllers/user.controller.js | done | |
| backend/services/judge0.service.js | done | language_id map for the 13 confirmed languages |
| backend/utils/ApiError.js | done | |
| backend/utils/asyncHandler.js | done | |

## Frontend
| File | Status | Notes |
|------|--------|-------|
| frontend/.env.example | done | |
| frontend/src/App.jsx | done | |
| frontend/src/main.jsx | done | |
| frontend/src/styles/theme.css | done | pastel palette + animation utilities |
| frontend/src/pages/LandingPage.jsx | done | dev email/GitHub link are placeholders — replace before deploy |
| frontend/src/pages/EditorPage.jsx | done | |
| frontend/src/pages/HistoryPage.jsx | done | view-only (see open questions) |
| frontend/src/components/auth/LoginForm.jsx | done | |
| frontend/src/components/auth/RegisterForm.jsx | done | |
| frontend/src/components/editor/CodeEditor.jsx | done | Monaco editor, exports LANGUAGES list |
| frontend/src/components/editor/ResultPanel.jsx | done | |
| frontend/src/components/history/SubmissionCard.jsx | done | |
| frontend/src/api/axiosClient.js | done | |
| frontend/src/api/auth.api.js | done | |
| frontend/src/api/submission.api.js | done | |
| frontend/src/context/AuthContext.jsx | done | |

## Open questions / blockers
- Private Judge0 URL + auth method not yet provided — fill `JUDGE0_API_URL` / `JUDGE0_API_KEY` in `backend/.env`. Service sends the key via `X-Auth-Token` header; adjust in `judge0.service.js` if the private instance expects a different header.
- Languages confirmed: C, C++, Java, Python, C#, Go, Rust, Swift, JavaScript, PHP, Kotlin, Ruby, Scala — Judge0 CE `language_id`s used in `judge0.service.js` are the default CE versions for each; verify they match the private instance's installed language list.
- Submission size / rate limits: none implemented — flag if needed.
- History delete/re-run: implemented as **view-only** (no delete/re-run route) as a default; say the word if you want either added.
- `LandingPage.jsx` has placeholder dev email/GitHub — replace `DEV_EMAIL` / `DEV_GITHUB` before shipping.
