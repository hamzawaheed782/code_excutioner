require("dotenv").config();
const serverless = require("serverless-http");
const app = require("./app");
const connectDB = require("./db/connect");

// Cache the connection across warm Lambda invocations
let dbConnected = false;

const wrappedHandler = serverless(app);

module.exports.handler = async (event, context) => {
  // Keep the Lambda container alive while DB ops are pending
  context.callbackWaitsForEmptyEventLoop = false;

  if (!dbConnected) {
    await connectDB();
    dbConnected = true;
  }

  return wrappedHandler(event, context);
};