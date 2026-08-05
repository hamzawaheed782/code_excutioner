const mongoose = require("mongoose");

const studentSchema = new mongoose.Schema(
  {
    name: { type: String, required: true },
    email: { type: String, required: true, unique: true },
    password: { type: String, default: null },
    googleId: { type: String, default: null },
    authProvider: { type: String, enum: ["local", "google"], required: true },
  },
  { timestamps: true, collection: "students" }
);

module.exports = mongoose.model("Student", studentSchema);
