const bcrypt = require("bcrypt");
const jwt = require("jsonwebtoken");
const Student = require("../db/models/Student.model");
const ApiError = require("../utils/ApiError");
const asyncHandler = require("../utils/asyncHandler");

const SALT_ROUNDS = 10;

const issueTokenCookie = (res, student) => {
  // DEVELOPER: set JWT_SECRET / JWT_EXPIRES_IN in backend/.env
  const token = jwt.sign({ id: student._id, name: student.name, email: student.email }, process.env.JWT_SECRET, {
    expiresIn: process.env.JWT_EXPIRES_IN,
  });

  res.cookie("token", token, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    maxAge: 7 * 24 * 60 * 60 * 1000,
  });
};

const register = asyncHandler(async (req, res) => {
  const { name, email, password } = req.body;
  if (!name || !email || !password) throw new ApiError(400, "name, email and password are required");

  const existing = await Student.findOne({ email });
  if (existing) throw new ApiError(409, "Email already registered");

  const hashed = await bcrypt.hash(password, SALT_ROUNDS);
  const student = await Student.create({ name, email, password: hashed, authProvider: "local" });

  issueTokenCookie(res, student);
  res.status(201).json({ success: true, data: { id: student._id, name: student.name, email: student.email } });
});

const login = asyncHandler(async (req, res) => {
  const { email, password } = req.body;
  const student = await Student.findOne({ email });
  if (!student || !student.password) throw new ApiError(401, "Invalid credentials");

  const match = await bcrypt.compare(password, student.password);
  if (!match) throw new ApiError(401, "Invalid credentials");

  issueTokenCookie(res, student);
  res.json({ success: true, data: { id: student._id, name: student.name, email: student.email } });
});

const logout = asyncHandler(async (_req, res) => {
  res.clearCookie("token");
  res.json({ success: true, data: null });
});

const googleCallback = asyncHandler(async (req, res) => {
  issueTokenCookie(res, req.user);
  // DEVELOPER: set CLIENT_URL in backend/.env
  res.redirect(process.env.CLIENT_URL);
});

const me = asyncHandler(async (req, res) => {
  const student = await Student.findById(req.user.id).select("-password");
  if (!student) throw new ApiError(404, "User not found");
  res.json({ success: true, data: student });
});

module.exports = { register, login, logout, googleCallback, me };
