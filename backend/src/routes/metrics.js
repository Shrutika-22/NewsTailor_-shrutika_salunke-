const express = require('express');
const router = express.Router();
const { getUserMetrics } = require('../controllers/metricsController');
const auth = require('../middleware/auth');

router.get('/', auth, getUserMetrics);

module.exports = router;
