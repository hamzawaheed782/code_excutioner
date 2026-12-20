const express = require("express");
const { run, list, getOne, deleteMany } = require("../controllers/submission.controller");
const { verifyJWT } = require("../middleware/auth");

const router = express.Router();

router.use(verifyJWT);
router.post("/run", run);
router.get("/", list);
router.get("/:id", getOne);
router.delete("/", deleteMany); // bulk delete — accepts { ids: [...] } in body

module.exports = router;
