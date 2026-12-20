# Code Runner Authentication — Code Analysis

Inspection date: 29 November 2026  
Scope: user authentication (local signup, local login, Google sign-in, session cookie, logout, and access checks)  
Method: source inspection only. Application code was not modified. Environment files were not opened, so secret values and deployed URLs are not recorded here.

This note is the evidence base for `Code_Runner_Authentication_SRS.docx`. Requirements in that document follow this analysis. Where the code is incomplete or inconsistent, both files say so.

## Authentication architecture

Code Runner is a React single-page application talking to an Express API, with student records in MongoDB (Mongoose model `Student`, collection `students`).

The browser does not receive the JSON Web Token in the JSON body. After a successful local registration or login, the API sets an HTTP cookie named `token`. The cookie is `HttpOnly`, `Secure`, and `SameSite=None`, with a max age of seven days. The SPA calls the API with `withCredentials: true`, so the browser attaches that cookie on later requests.

`verifyJWT` accepts the cookie first. If the cookie is absent, it accepts an `Authorization` header (a `Bearer` token, or the raw header value). The React client also copies `res.token` into `localStorage` and would send it as a bearer token, but the register and login JSON bodies do not contain a `token` field. In the current implementation, the cookie is the session that actually gets issued. The `localStorage` path remains in the client and is cleared on logout and on a failed session restore.

There is no server-side session store. Passport is initialized with `session: false` on the Google routes. Authorization is not role-based. A valid token identifies one student. Submission queries then add `student_id: req.user.id`, so a student can read and delete only submissions tied to that id.

The same Express application is started by `backend/server.js` (HTTP listen) and wrapped for AWS Lambda by `backend/lambda.js`.

```text
Browser (React, Vite)
  LandingPage  -- login / register forms, Google link
  AuthContext  -- user state, GET /auth/me on load
  axios        -- withCredentials, optional Bearer from localStorage
        |
        |  HTTPS JSON + cookie (production origins are cross-site)
        v
Express app
  CORS allow-list, cookie-parser, passport.initialize
  /api/auth        register, login, logout, google, google/callback, me
  /api/users       profile  (verifyJWT)
  /api/submissions run, list, get, delete  (verifyJWT on the router)
        |
        v
MongoDB
  students
  student_submissions.student_id -> Student
```

## Source files examined

| File | Responsibility |
| --- | --- |
| `frontend/src/pages/LandingPage.jsx` | Route `/`. Shows login or signup. Toggles between them in component state. If `user` is already set, redirects to `/editor`. Does not wait for the session-loading flag. |
| `frontend/src/components/auth/LoginForm.jsx` | Email and password form. Submits through `AuthContext.login`. Renders API or fallback error text. Link labeled “Continue with Google”. |
| `frontend/src/components/auth/RegisterForm.jsx` | Name, email, and password form. Submits through `AuthContext.register`. HTML `required` on each field. No confirm-password field and no strength check. |
| `frontend/src/context/AuthContext.jsx` | Holds `user`, `loading`, `login`, `register`, `logout`. On mount, calls `getMe`. Stores a bearer token only when the JSON body contains `token`. |
| `frontend/src/api/auth.api.js` | `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`, `GET /auth/me`. Builds the Google URL as `` `${VITE_API_BASE_URL}/auth/google` ``. |
| `frontend/src/api/axiosClient.js` | Axios instance. `baseURL` is `VITE_API_BASE_URL`. `withCredentials: true`. Adds `Authorization: Bearer` when `localStorage.token` exists. |
| `frontend/src/App.jsx` | Routes. `/editor` and `/history` are wrapped in `ProtectedRoute`. While `loading` is true the guard renders nothing. Without `user` it redirects to `/`. |
| `frontend/src/pages/EditorPage.jsx` | Shows `user.name` and a Log out button that calls `logout`. Username is hidden at viewport widths of 900px and below (CSS). |
| `frontend/src/pages/HistoryPage.jsx` | Protected page. No logout control and no call to the profile API. |
| `frontend/src/styles/theme.css` | Landing layout: side-by-side from 901px up, auth column 320px on tablet, stacked below 640px. |
| `frontend/src/main.jsx` | Renders `App` inside `React.StrictMode`. In development, Strict Mode can run the session-restore effect twice. |
| `frontend/package.json` | React 18, React Router 6, Axios, Vite 5. No authentication library. |
| `backend/app.js` | CORS, JSON body parser, cookie parser, Passport, route mounts, centralized error JSON. |
| `backend/routes/auth.routes.js` | Auth route table, including Google routes and `verifyJWT` on logout and `/me`. |
| `backend/controllers/auth.controller.js` | Register, login, logout, Google callback, current user. bcrypt cost 10. JWT cookie helper. |
| `backend/middleware/auth/verifyJWT.js` | Cookie or Authorization token check. `jwt.verify`. Sets `req.user` to the decoded payload. |
| `backend/middleware/auth/passport.config.js` | Google OAuth 2.0 strategy. Find by `googleId` or create a student with `authProvider: "google"`. |
| `backend/middleware/auth/index.js` | Re-exports Passport and `verifyJWT`. |
| `backend/routes/user.routes.js` | `GET /profile` behind `verifyJWT`. |
| `backend/controllers/user.controller.js` | Loads `name`, `email`, `authProvider`, `createdAt` for `req.user.id`. |
| `backend/routes/submission.routes.js` | Entire router behind `verifyJWT`. |
| `backend/controllers/submission.controller.js` | Writes and filters `student_id` from `req.user.id`. |
| `backend/db/models/Student.model.js` | Student schema and collection name `students`. |
| `backend/db/models/Submission.model.js` | `student_id` reference to `Student`. Used to confirm how authentication is applied to owned data. |
| `backend/utils/ApiError.js` | Error with `statusCode` and `success: false`. |
| `backend/utils/asyncHandler.js` | Forwards rejected promises to the error middleware. |
| `backend/db/connect.js` | Connects with `MONGO_URI`. |
| `backend/server.js` | Loads environment variables and listens on `PORT` or 5000. |
| `backend/lambda.js` | Same app behind `serverless-http`, one Mongo connection per warm container. |
| `backend/package.json` | express, mongoose, jsonwebtoken, bcryptjs, passport, passport-google-oauth20, cookie-parser, cors, dotenv, serverless-http. |

Files under `frontend/dist` were treated as build output and were not used as the source of behavior.

## API endpoints

Server mounts:

| Method and path | Auth gate | Behavior in code |
| --- | --- | --- |
| `POST /api/auth/register` | None | Requires truthy `name`, `email`, and `password`. 409 if email exists. bcrypt hash, create student, set cookie, 201 with `{ id, name, email }`. |
| `POST /api/auth/login` | None | Looks up email. 401 `Invalid credentials` if no student, if `password` is null, or if bcrypt comparison fails. Sets cookie. 200 with `{ id, name, email }`. No explicit missing-field check. |
| `POST /api/auth/logout` | `verifyJWT` | `clearCookie("token")` with no options. `{ success: true, data: null }`. |
| `GET /api/auth/google` | None | Passport Google, scopes `profile` and `email`, `session: false`. |
| `GET /api/auth/google/callback` | Passport | `failureRedirect: "/login"`, `session: false`, then `googleCallback`. |
| `GET /api/auth/me` | `verifyJWT` | Student by id, password excluded. 404 `User not found` if the id no longer exists. |
| `GET /api/users/profile` | `verifyJWT` | Subset of student fields. No frontend caller in `frontend/src`. |
| `POST /api/submissions/run` | `verifyJWT` | Creates a submission owned by `req.user.id`. |
| `GET /api/submissions` | `verifyJWT` | Lists submissions for that id. |
| `GET /api/submissions/:id` | `verifyJWT` | One submission for that id, otherwise 404. |
| `DELETE /api/submissions` | `verifyJWT` | Deletes only ids that belong to that student. |

The browser calls paths relative to `VITE_API_BASE_URL` (`/auth/register`, `/auth/login`, `/auth/logout`, `/auth/me`, `/auth/google`). Those calls reach the table above only when the base URL already ends with `/api`. That variable was not read during this inspection.

Success JSON shape: `{ success: true, data: ... }`.  
Error JSON shape: `{ success: false, message }` with the `ApiError` status, or 500 for any other exception.

### Cookie and token

Issued in `issueTokenCookie`:

- Claims: `id` (the student `_id`), `name`, `email`. No role and no provider.
- Signed with `process.env.JWT_SECRET`.
- `expiresIn` is `process.env.JWT_EXPIRES_IN` (not a literal in source).
- Cookie name `token`; `httpOnly: true`; `secure: true`; `sameSite: "none"`; `maxAge: 7 days`. Path is the cookie default (`/`).

The cookie lifetime and the JWT `exp` claim are configured in different places and are not tied together in code.

Logout clears the cookie by name only. It does not repeat `secure`, `sameSite`, or `path`. Whether every browser drops the `SameSite=None; Secure` cookie is not settled by the source.

## Implemented features

- Local account creation with name, email, and password.
- Duplicate email rejection before insert, plus a unique index on `email`.
- Password hashing with bcryptjs, 10 salt rounds. Plaintext is not written to MongoDB and is not returned by register, login, `/me` (`select("-password")`), or profile (field omitted).
- Local login by email and password, with one shared failure message.
- Stateless JWT in an HTTP-only cookie.
- Logout API and an editor Log out button. The client clears React state even if the logout request fails, which sends protected pages back to `/`.
- Session restore through `GET /api/auth/me` when the app loads.
- Client route guards on `/editor` and `/history`.
- Server guards on logout, `/me`, profile, and every submission route.
- Submission ownership enforced in the query, not only by hiding buttons.
- Google OAuth routes, Passport strategy, a `google` value on `authProvider`, and a “Continue with Google” link on the login form.
- CORS allow-list with credentials for `http://localhost:5173` and `https://d1vx8ovdborz0r.cloudfront.net`.
- Toggle between login and signup on the landing page without a separate route.
- Basic browser validation: `required` on the fields, `type="email"` and `type="password"`.

## Missing or incomplete features

These are absent. They must not be read as current requirements.

- Email verification, OTP, magic links, and password reset or change.
- Password length, complexity, confirmation, or expiry. Any truthy string is accepted on the server.
- Account lockout, throttling, and CAPTCHA.
- Multi-factor authentication.
- Server sessions, refresh tokens, and a token denylist. Logout does not invalidate a JWT that was copied elsewhere; it only attempts to clear the cookie. Logout itself requires a still-valid token.
- Role-based access control. The student schema has no role.
- A profile screen. `GET /api/users/profile` has no caller under `frontend/src`.
- CSRF tokens. The cookie is `SameSite=None` so it is sent on cross-site requests, and state-changing routes do not check a second token.
- Audit log of logins, logouts, or failures.
- Normalization of email (trim or case-fold) before uniqueness and login lookup.
- An explicit login check for missing email or password. A missing password can reach `bcrypt.compare` and throw, which the error middleware turns into HTTP 500.
- A unique index on `googleId`.
- Linking a Google identity to an existing local account with the same email. The strategy inserts a new document. The unique email index can then reject that insert.
- A working Google sign-in completion path. See the defect below.
- A `/login` route in the SPA. Passport’s failure redirect is the relative path `/login` on the API host.
- Loading state on the landing page. The form renders before `getMe` finishes, so a returning user can see the login form briefly.
- A logout control on the history page.
- Numeric performance, availability, or recovery targets. None are configured in the auth code.
- Dedicated end-user documentation. No project README was present.

### Defect: Google callback

`googleCallback` in `backend/controllers/auth.controller.js` starts with `cosole.log(req.user)`. `cosole` is not defined. The statements that set the cookie and redirect to `CLIENT_URL` sit after that call, so they do not run. The thrown `ReferenceError` is handled as HTTP 500.

The Passport strategy and the two Google routes are real. Successful end-to-end Google login is not, until that identifier is corrected. The SRS records the defect as observed behavior and does not treat “user is signed in with Google” as a working requirement.

### Other inconsistencies

- Register and login return `data.id`. `GET /api/auth/me` returns a Mongoose document whose identifier is `_id`, and it includes `googleId`, `authProvider`, `createdAt`, and `updatedAt`. The editor only reads `name`, which both shapes provide.
- The client expects `res.token` and the server does not send it.
- Cookie max-age is fixed at seven days. JWT expiry follows `JWT_EXPIRES_IN`.
- `clearCookie("token")` does not mirror the options used when the cookie was set.
- The landing page ignores `loading`; protected pages do not.
- Google failure redirect `/login` does not match the SPA, which only defines `/`, `/editor`, and `/history`.
- A duplicate email that wins the race between `findOne` and `create` is a MongoDB duplicate-key error and becomes HTTP 500, not the 409 used by the explicit check.
- `GET /api/auth/me` can return `googleId`. Profile selection does not ask for that field.

## Assumptions and ambiguities

- `VITE_API_BASE_URL` is assumed to be the API origin plus `/api`. The value was not read.
- `JWT_SECRET`, `JWT_EXPIRES_IN`, `CLIENT_URL`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_CALLBACK_URL`, `MONGO_URI`, and `PORT` are required by name in code. Their values were not read and are not copied into the SRS.
- Production hosting is inferred from the CORS list (CloudFront) and from `lambda.js` (Lambda plus `serverless-http`). TLS is assumed to terminate at that edge because the cookie is marked `Secure`. The Node process does not contain TLS configuration.
- Mongoose will create the unique email index from `unique: true`. The live index was not queried.
- `jwt.sign` is called with a string secret and no `algorithm` option. Library default for that call is HS256. The source does not name the algorithm.
- Browser acceptance of a `Secure` cookie on `http://localhost` is browser-defined. The source always sets `secure: true`.
- No automated auth tests were found; behavior above is from reading the handlers, not from executing them.
