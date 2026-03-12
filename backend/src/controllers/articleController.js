const Article = require('../models/Article');

exports.getArticles = async (req, res, next) => {
  try {
    const { category, search, page = 1, limit = 20 } = req.query;
    const skip = (parseInt(page) - 1) * parseInt(limit);
    const filter = {};

    if (category) {
      filter.category = category;
    }

    let query;
    if (search) {
      filter.$text = { $search: search };
      query = Article.find(filter, { score: { $meta: 'textScore' } })
        .sort({ score: { $meta: 'textScore' } });
    } else {
      query = Article.find(filter).sort({ publishedAt: -1 });
    }

    const [articles, total] = await Promise.all([
      query.skip(skip).limit(parseInt(limit)).lean(),
      Article.countDocuments(filter),
    ]);

    res.status(200).json({
      success: true,
      articles,
      pagination: {
        page: parseInt(page),
        limit: parseInt(limit),
        total,
        pages: Math.ceil(total / parseInt(limit)),
      },
    });
  } catch (err) {
    next(err);
  }
};

exports.getArticleById = async (req, res, next) => {
  try {
    const article = await Article.findOne({ articleId: req.params.id }).lean();
    if (!article) {
      return res.status(404).json({ success: false, message: 'Article not found' });
    }

    await Article.updateOne({ articleId: req.params.id }, { $inc: { viewCount: 1 } });

    res.status(200).json({ success: true, article });
  } catch (err) {
    next(err);
  }
};

exports.getByCategory = async (req, res, next) => {
  try {
    const { category } = req.params;
    const limit = parseInt(req.query.limit) || 50;
    const articles = await Article.findByCategory(category, limit);
    res.status(200).json({ success: true, articles });
  } catch (err) {
    next(err);
  }
};
