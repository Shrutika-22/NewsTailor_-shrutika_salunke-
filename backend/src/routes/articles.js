const express = require('express');
const router = express.Router();
const { getArticles, getArticleById, getByCategory } = require('../controllers/articleController');
const auth = require('../middleware/auth');

router.get('/', auth, getArticles);
router.get('/category/:category', auth, getByCategory);
router.get('/:id', auth, getArticleById);

module.exports = router;
