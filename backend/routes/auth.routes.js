const express = require("express");
const passport = require("passport");
const { register, login, logout, googleCallback, me } = require("../controllers/auth.controller");
const { verifyJWT } = require("../middleware/auth");

const router = express.Router();

router.post("/register", register);
router.post("/login", login);
router.post("/logout", verifyJWT, logout);

router.get("/google", passport.authenticate("google", { scope: ["profile", "email"], session: false }));
router.get(
  "/google/callback",
  passport.authenticate("google", { session: false, failureRedirect: "/login" }),
  googleCallback
);

router.get("/me", verifyJWT, me);

module.exports = router;
