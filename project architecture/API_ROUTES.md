# API ROUTES — code-runner backend

Base path: `/api`

## Auth — `auth.routes.js`
| Method | Path                     | Auth? | Description                                  |
|--------|--------------------------|-------|-----------------------------------------------|
| POST   | `/api/auth/register`     | no    | create account, bcrypt-hash password           |
| POST   | `/api/auth/login`        | no    | verify creds, issue JWT cookie                 |
| POST   | `/api/auth/logout`       | yes   | clear JWT cookie                               |
| GET    | `/api/auth/google`       | no    | start Google OAuth flow                        |
| GET    | `/api/auth/google/callback` | no | Google OAuth callback → issue JWT cookie      |
| GET    | `/api/auth/me`           | yes   | return current logged-in user                  |

## Submissions — `submission.routes.js`
| Method | Path                          | Auth? | Description                                          |
|--------|-------------------------------|-------|--------------------------------------------------------|
| POST   | `/api/submissions/run`        | yes   | send code to Judge0, save + return result               |
| GET    | `/api/submissions`            | yes   | list current user's submissions, sorted `createdAt` desc |
| GET    | `/api/submissions/:id`        | yes   | get one submission's full detail                        |

## Users — `user.routes.js`
| Method | Path              | Auth? | Description        |
|--------|-------------------|-------|----------------------|
| GET    | `/api/users/profile` | yes | basic profile info  |

## Conventions
- All authenticated routes go through `verifyJWT` middleware (reads httpOnly cookie).
- Errors return `{ success: false, message }` via a shared `ApiError` handler.
- Success responses return `{ success: true, data }`.
