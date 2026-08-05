const express = require("express");
const { profile } = require("../controllers/user.controller");
const { verifyJWT } = require("../middleware/auth");

const router = express.Router();

router.get("/profile", verifyJWT, profile);

module.exports = router;
