const axios = require("axios");

// Judge0 CE language_id mapping for the languages this app supports
const LANGUAGE_IDS = {
  c: 50,
  cpp: 54,
  java: 62,
  python: 71,
  csharp: 51,
  go: 60,
  rust: 73,
  swift: 83,
  javascript: 63,
  php: 68,
  kotlin: 78,
  ruby: 72,
  scala: 81,
};

// DEVELOPER: set JUDGE0_API_URL in backend/.env — base URL of the private Judge0 instance
const judge0Client = axios.create({
  baseURL: process.env.JUDGE0_API_URL,
  // headers: {
  //   // DEVELOPER: set JUDGE0_API_KEY in backend/.env — sent if the instance requires auth
  //   "X-Auth-Token": process.env.JUDGE0_API_KEY,
  // },
});

const runCode = async ({ language, code, stdin = "" }) => {
  const language_id = LANGUAGE_IDS[language];
  if (!language_id) throw new Error(`Unsupported language: ${language}`);

  const { data } = await judge0Client.post("/submissions?base64_encoded=false&wait=true", {
    source_code: code,
    language_id,
    stdin,
  });

  return {
    language_id,
    output: data.stdout || data.stderr || data.compile_output || "",
    status: data.status?.description || "Unknown",
    time_taken: Number(data.time) || 0,
    memory_used: Number(data.memory) || 0,
  };
};

module.exports = { runCode, LANGUAGE_IDS };
