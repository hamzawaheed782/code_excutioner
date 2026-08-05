const express = require("express");
const { run, list, getOne } = require("../controllers/submission.controller");
const { verifyJWT } = require("../middleware/auth");

const router = express.Router();

router.use(verifyJWT);
router.post("/run", run);
router.get("/", list);
router.get("/:id", getOne);

module.exports = router;
