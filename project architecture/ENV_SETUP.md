# ENV SETUP

Secrets are **never** committed. The developer fills in real values in `.env` files (git-ignored); the repo only ships `.env.example` files documenting what's needed.

## backend/.env  (see backend/.env.example)
```
# MongoDB Atlas connection string — used in db/connect.js as process.env.MONGO_URI
MONGO_URI=

# Judge0 — private hosted instance
# used in services/judge0.service.js as process.env.JUDGE0_API_URL / process.env.JUDGE0_API_KEY
JUDGE0_API_URL=
JUDGE0_API_KEY=

# Auth — used in middleware/auth/passport.config.js and verifyJWT.js
JWT_SECRET=
JWT_EXPIRES_IN=7d

# Google OAuth — used in middleware/auth/passport.config.js as
# process.env.GOOGLE_CLIENT_ID / process.env.GOOGLE_CLIENT_SECRET / process.env.GOOGLE_CALLBACK_URL
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_CALLBACK_URL=http://localhost:5000/api/auth/google/callback

# Server
PORT=5000
CLIENT_URL=http://localhost:5173
NODE_ENV=development
```

## frontend/.env  (see frontend/.env.example)
```
# used in src/api/axiosClient.js as import.meta.env.VITE_API_BASE_URL
VITE_API_BASE_URL=http://localhost:5000/api
```

## Rule for the coding agent
Wherever a secret is consumed in code, add an inline comment directly above it:
```js
// DEVELOPER: set MONGO_URI in backend/.env — MongoDB Atlas connection string
mongoose.connect(process.env.MONGO_URI);
```
This makes every required secret searchable/greppable (`grep -rn "DEVELOPER:" backend/`).
