const dns=require('dns');
dns.setServers(['0.0.0.0','8.8.8.8']);
const mongoose = require("mongoose");

const connectDB = async () => {
  // DEVELOPER: set MONGO_URI in backend/.env — MongoDB Atlas connection string
  await mongoose.connect(process.env.MONGO_URI);
  console.log("MongoDB connected");
};

module.exports = connectDB;
