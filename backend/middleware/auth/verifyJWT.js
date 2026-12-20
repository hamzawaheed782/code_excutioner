const jwt = require("jsonwebtoken");
const ApiError = require("../../utils/ApiError");
const asyncHandler = require("../../utils/asyncHandler");

const verifyJWT = asyncHandler(async (req, _res, next) => {
  const authHeader = req.headers.authorization;
  const token =
    req.cookies?.token ||
    (authHeader && authHeader.startsWith("Bearer ") ? authHeader.split(" ")[1] : authHeader);

  if (!token) throw new ApiError(401, "Not authenticated");

  try {
    // DEVELOPER: set JWT_SECRET in backend/.env
    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    req.user = decoded;
    next();
  } catch (_err) {
    throw new ApiError(401, "Invalid or expired token");
  }
});

module.exports = verifyJWT;
