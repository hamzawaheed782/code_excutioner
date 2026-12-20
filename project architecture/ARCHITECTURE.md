# ARCHITECTURE — code-runner

## Repo layout
Frontend and backend are kept as two separate top-level apps in one repo.

```
code-runner/
├── backend/
│   ├── server.js                 # entry point — starts express app, connects DB
│   ├── app.js                    # express app config (middleware, route mounting)
│   ├── routes/
│   │   ├── auth.routes.js
│   │   ├── submission.routes.js
│   │   └── user.routes.js
│   ├── controllers/
│   │   ├── auth.controller.js        # register/login/logout/google callback
│   │   ├── submission.controller.js  # run code, save result, fetch history
│   │   └── user.controller.js        # profile/me
│   ├── middleware/
│   │   └── auth/
│   │       ├── passport.config.js    # local (JWT) + google strategies
│   │       ├── verifyJWT.js          # route guard middleware
│   │       └── index.js
│   ├── db/
│   │   ├── connect.js                # mongoose connection using process.env.MONGO_URI
│   │   └── models/
│   │       ├── Student.model.js          # -> "students" collection
│   │       └── Submission.model.js       # -> "student_submissions" collection
│   ├── services/
│   │   └── judge0.service.js         # wraps calls to the private Judge0 URL
│   ├── utils/
│   │   ├── asyncHandler.js
│   │   └── ApiError.js
│   ├── .env.example                  # documents every required env var (no real values)
│   └── package.json
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── LandingPage.jsx       # email + github + login/register sidebar
│   │   │   ├── EditorPage.jsx        # code editor + run + result panel
│   │   │   └── HistoryPage.jsx       # list + detail view of past submissions
│   │   ├── components/
│   │   │   ├── auth/LoginForm.jsx
│   │   │   ├── auth/RegisterForm.jsx
│   │   │   ├── editor/CodeEditor.jsx
│   │   │   ├── editor/ResultPanel.jsx
│   │   │   └── history/SubmissionCard.jsx
│   │   ├── api/
│   │   │   ├── axiosClient.js        # base axios instance, withCredentials for cookies
│   │   │   ├── auth.api.js
│   │   │   └── submission.api.js
│   │   ├── context/AuthContext.jsx
│   │   ├── styles/theme.css          # pastel palette + shared animation classes
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── .env.example                  # e.g. VITE_API_BASE_URL
│   └── package.json
│
├── PRD.md
├── ARCHITECTURE.md
├── DATABASE_SCHEMA.md
├── API_ROUTES.md
├── ENV_SETUP.md
└── PROGRESS.md
```

## Request flow (run code)
```
CodeEditor.jsx --POST /api/submissions/run--> submission.routes.js
   -> verifyJWT middleware (auth check)
   -> submission.controller.js
        -> judge0.service.js (calls private Judge0 URL)
        -> Submission.model.js (save result + time + memory, linked to student_id)
   <- returns { output, time, memory, submissionId }
```

## Auth flow
- **Local:** register (bcrypt hash password) → login → server issues JWT → JWT set as httpOnly cookie
- **Google:** passport-google-oauth20 strategy → on success, same JWT-cookie issuance path so both flows converge
- `verifyJWT` middleware reads the cookie, verifies with `process.env.JWT_SECRET`, attaches `req.user`

## Design notes for frontend
- Palette: pastel (soft blues/pinks/lavender), generous whitespace, rounded corners
- Animations: page/panel transitions via CSS transitions or Framer Motion — keep subtle (150–300ms ease)
