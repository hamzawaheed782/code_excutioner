const Submission = require("../db/models/Submission.model");
const { runCode } = require("../services/judge0.service");
const ApiError = require("../utils/ApiError");
const asyncHandler = require("../utils/asyncHandler");

const run = asyncHandler(async (req, res) => {
  const { code, language, stdin } = req.body;
  if (!code || !language) throw new ApiError(400, "code and language are required");

  const result = await runCode({ language, code, stdin });

  const submission = await Submission.create({
    student_id: req.user.id,
    code,
    language,
    language_id: result.language_id,
    stdin: stdin || "",
    output: result.output,
    status: result.status,
    time_taken: result.time_taken,
    memory_used: result.memory_used,
  });

  res.status(201).json({ success: true, data: submission });
});

const list = asyncHandler(async (req, res) => {
  const submissions = await Submission.find({ student_id: req.user.id })
    .select("language status time_taken memory_used createdAt code")
    .sort({ createdAt: -1 });

  res.json({ success: true, data: submissions });
});

const getOne = asyncHandler(async (req, res) => {
  const submission = await Submission.findOne({ _id: req.params.id, student_id: req.user.id });
  if (!submission) throw new ApiError(404, "Submission not found");

  res.json({ success: true, data: submission });
});

// DELETE /api/submissions — bulk delete by id array.
// Always AND-s student_id so a user can never delete another user's submissions.
const deleteMany = asyncHandler(async (req, res) => {
  const { ids } = req.body;

  if (!Array.isArray(ids) || ids.length === 0) {
    throw new ApiError(400, "ids must be a non-empty array");
  }

  const result = await Submission.deleteMany({
    _id: { $in: ids },
    student_id: req.user.id, // security: ownership check — never trust client-supplied ids alone
  });

  res.json({
    success: true,
    message: `Deleted ${result.deletedCount} submission(s)`,
    deletedCount: result.deletedCount,
  });
});

module.exports = { run, list, getOne, deleteMany };
