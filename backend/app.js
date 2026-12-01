const express = require("express");
const cors = require("cors");
const cookieParser = require("cookie-parser");
const passport = require("./middleware/auth/passport.config");
const ApiError = require("./utils/ApiError");

const authRoutes = require("./routes/auth.routes");
const submissionRoutes = require("./routes/submission.routes");
const userRoutes = require("./routes/user.routes");

const app = express();

// Explicit CORS — owns ALL cors since Lambda Function URL CORS must be DISABLED.
// Two CORS layers (Lambda + Express) produce duplicate headers which browsers reject.
const ALLOWED_ORIGINS = [
  "http://localhost:5173",                          // local dev
  "https://d1vx8ovdborz0r.cloudfront.net",         // production CloudFront
];

const corsOptions = {
  origin: (origin, callback) => {
    // allow server-to-server requests (no origin) and listed origins
    if (!origin || ALLOWED_ORIGINS.includes(origin)) {
      callback(null, true);
    } else {
      callback(new Error(`CORS: origin ${origin} not allowed`));
    }
  },
  credentials: true,                 // allow cookies / Authorization header
  methods: ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
  allowedHeaders: ["Content-Type", "Authorization", "Cookie"],
  exposedHeaders: ["set-cookie"],
};

// Handle OPTIONS preflight for every route BEFORE any other middleware
app.options("*", cors(corsOptions));
app.use(cors(corsOptions));
app.use(express.json());
app.use(cookieParser());
app.use(passport.initialize());

app.use("/api/auth", authRoutes);
app.use("/api/submissions", submissionRoutes);
app.use("/api/users", userRoutes);


// centralized error handler
app.use((err, _req, res, _next) => {
  const statusCode = err instanceof ApiError ? err.statusCode : 500;
  res.status(statusCode).json({ success: false, message: err.message || "Internal server error" });
});

module.exports = app;
