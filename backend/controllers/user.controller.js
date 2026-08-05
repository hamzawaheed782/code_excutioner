const Student = require("../db/models/Student.model");
const ApiError = require("../utils/ApiError");
const asyncHandler = require("../utils/asyncHandler");

const profile = asyncHandler(async (req, res) => {
  const student = await Student.findById(req.user.id).select("name email authProvider createdAt");
  if (!student) throw new ApiError(404, "User not found");

  res.json({ success: true, data: student });
});

module.exports = { profile };
