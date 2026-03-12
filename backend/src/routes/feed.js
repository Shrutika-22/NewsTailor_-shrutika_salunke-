const express = require('express');
const router = express.Router();
const { getFeed, getArticle, getTrending } = require('../controllers/feedController');
const auth = require('../middleware/auth');

router.get('/', auth, getFeed);
router.get('/trending', auth, getTrending);
router.get('/article/:id', auth, getArticle);

module.exports = router;
