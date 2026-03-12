const express = require('express');
const router = express.Router();
const { submitVote, getUserInteractions } = require('../controllers/feedbackController');
const auth = require('../middleware/auth');
const { feedbackLimiter } = require('../middleware/rateLimiter');

router.post('/', auth, feedbackLimiter, submitVote);
router.get('/history', auth, getUserInteractions);

module.exports = router;
