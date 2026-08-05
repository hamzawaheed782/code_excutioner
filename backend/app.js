const express = require("express");
const cors = require("cors");
const cookieParser = require("cookie-parser");
const passport = require("./middleware/auth/passport.config");
const ApiError = require("./utils/ApiError");

const authRoutes = require("./routes/auth.routes");
const submissionRoutes = require("./routes/submission.routes");
const userRoutes = require("./routes/user.routes");

const app = express();

// DEVELOPER: set CLIENT_URL in backend/.env — frontend origin allowed to send cookies
app.use(cors({ origin: process.env.CLIENT_URL, credentials: true }));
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
