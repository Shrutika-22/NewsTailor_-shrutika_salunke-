const Article = require('../models/Article');
const apiClient = require('../utils/apiClient');

exports.getFeed = async (req, res, next) => {
  try {
    const userId = req.user.id;
    const limit = parseInt(req.query.limit) || 10;
    const page = parseInt(req.query.page) || 1;
    const skip = (page - 1) * limit;
    const mlLimit = Math.max(50, skip + limit); // Fetch enough to cover the requested page

    let mlResponse;
    try {
      mlResponse = await apiClient.get(`/recommend/${userId}`, {
        params: { limit: mlLimit },
      });
    } catch (mlError) {
      console.error('[Feed] ML Engine error:', mlError.message);
      const trending = await Article.getTrending(limit);
      return res.status(200).json({
        success: true,
        articles: trending.map((a, idx) => ({
          ...a,
          cfScore: 0,
          cbfScore: 0,
          hybridScore: 0,
          rank: idx + 1,
          topicId: 0,
          injected: false,
          diversityContribution: null,
        })),
        diversityScore: 0,
        ndcgScore: 0,
        coldStart: true,
        engineWeights: { cfWeight: 0.7, cbfWeight: 0.3 },
        pagination: { page, limit, hasMore: false },
        fallback: true,
      });
    }

    const mlData = mlResponse.data;
    
    // Apply pagination to the ML results
    const paginatedArticles = mlData.articles.slice(skip, skip + limit);
    const articleIds = paginatedArticles.map((a) => a.articleId);

    const fullArticles = await Article.find({ articleId: { $in: articleIds } }).lean();
    const articleMap = {};
    fullArticles.forEach((a) => {
      articleMap[a.articleId] = a;
    });

    const enrichedArticles = paginatedArticles.map((rec) => {
      const full = articleMap[rec.articleId] || {};
      return {
        _id: full._id,
        articleId: rec.articleId,
        title: full.title || rec.title || '',
        summary: full.summary || (full.body ? full.body.substring(0, 200) : ''),
        body: full.body || '',
        source: full.source || rec.source || '',
        url: full.url || '',
        imageUrl: full.imageUrl || rec.imageUrl || '',
        publishedAt: full.publishedAt || '',
        category: full.category || rec.category || '',
        politicalLean: full.politicalLean || rec.politicalLean || 'center',
        tags: full.tags || rec.tags || [],
        engagementScore: full.engagementScore || 0,
        viewCount: full.viewCount || 0,
        cfScore: rec.cfScore,
        cbfScore: rec.cbfScore,
        hybridScore: rec.hybridScore,
        rank: rec.rank,
        topicId: rec.topicId,
        injected: rec.injected,
        diversityContribution: rec.diversityContribution,
      };
    });

    res.status(200).json({
      success: true,
      articles: enrichedArticles,
      diversityScore: mlData.diversityScore,
      ndcgScore: mlData.ndcgScore,
      coldStart: mlData.coldStart,
      engineWeights: mlData.engineWeights,
      pagination: {
        page,
        limit,
        hasMore: enrichedArticles.length === limit,
      },
    });
  } catch (err) {
    next(err);
  }
};

exports.getArticle = async (req, res, next) => {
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

exports.getTrending = async (req, res, next) => {
  try {
    const limit = parseInt(req.query.limit) || 20;
    const oneWeekAgo = new Date();
    oneWeekAgo.setDate(oneWeekAgo.getDate() - 7);

    let articles = await Article.find({ publishedAt: { $gte: oneWeekAgo } })
      .sort({ engagementScore: -1 })
      .limit(limit)
      .lean();

    if (articles.length < limit) {
      articles = await Article.getTrending(limit);
    }

    res.status(200).json({ success: true, articles });
  } catch (err) {
    next(err);
  }
};
