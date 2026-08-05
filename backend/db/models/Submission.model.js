const mongoose = require("mongoose");

const submissionSchema = new mongoose.Schema(
  {
    student_id: { type: mongoose.Schema.Types.ObjectId, ref: "Student", required: true, index: true },
    code: { type: String, required: true },
    language: { type: String, required: true },
    language_id: { type: Number, required: true },
    stdin: { type: String, default: "" },
    output: { type: String, default: "" },
    status: { type: String, required: true },
    time_taken: { type: Number, default: 0 },
    memory_used: { type: Number, default: 0 },
  },
  { timestamps: { createdAt: "createdAt", updatedAt: false }, collection: "student_submissions" }
);

submissionSchema.index({ student_id: 1, createdAt: -1 });

module.exports = mongoose.model("Submission", submissionSchema);
