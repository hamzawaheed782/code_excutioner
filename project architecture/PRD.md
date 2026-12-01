# PRD — Online Code Runner ("code-runner")

## 1. Overview
A MERN-stack web app that lets a logged-in user write and run code online via the Judge0 API (hosted at a private URL), and keeps a history of every submission — including execution time and memory used.

## 2. Stack
- **Frontend:** React (pastel color palette, smooth animations)
- **Backend:** Node.js + Express
- **Database:** MongoDB Atlas
- **Code execution:** Judge0 API (private hosted instance)
- **Auth:** Passport.js (JWT + cookies), Google OAuth, bcrypt for password hashing

## 3. User Flow

### 3.1 Landing Page (unauthenticated)
- Shows: developer's email, GitHub link
- Right sidebar: Login panel + Register panel

### 3.2 Editor Page (post-login)
- Left/right split: code editor on one side
- On submit → run via Judge0 → show output, **time taken**, **memory used**
- supporting languages → C, C++, Java, Python, Python3C, C#, Go, Rust, Swift, JavaScript, PHP, SwiftKotlin, Ruby, Scala
### 3.3 History Page
- Reachable via a button from the editor page
- Lists past submissions, **sorted by date/time (most recent first)**
- Each entry: preview (snippet), date, time
- Click an entry → view full submission detail

## 4. Backend Requirements
- Clear separation of concerns — layered like a real production app:
  `server.js` (entry point) → `routes/` → `controllers/` (business logic) → feature modules (`auth/`, `db/`, etc.)
- Each concern in its own folder (e.g. `middleware/auth/`, `db/`) — not flat files
- All secrets (Judge0 API key/URL, MongoDB URI, JWT secret, Google OAuth secret) come from a `.env` file — **never hardcoded**. Every place a secret is consumed must be clearly marked with a comment showing the `process.env.VAR_NAME` the developer needs to fill in.

## 5. Database
- **DB name:** `code-runner`
- **Collections:**
  - `students` — user accounts
  - `student_submissions` — one doc per submission, references `student_id`

See [DATABASE_SCHEMA.md](./DATABASE_SCHEMA.md) for field-level detail.

## 6. Non-functional
- Passwords bcrypted before storage
- JWT + cookie-based session auth, plus Google OAuth as an alternative login method
- Frontend should feel light/modern: pastel palette, smooth transitions/animations

## 7. Open Questions (flag to developer before/while building)
- Exact Judge0 private URL + auth method (API key header? none?) — needed for `.env`
- Which languages must the editor support (affects Judge0 `language_id` mapping + editor syntax highlighting list)
- Any submission size / rate limits desired
- Should history support delete/re-run of a past submission, or view-only?
