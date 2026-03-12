const Joi = require('joi');
const Interaction = require('../models/Interaction');
const Article = require('../models/Article');
const User = require('../models/User');
const apiClient = require('../utils/apiClient');

const feedbackSchema = Joi.object({
  articleId: Joi.string().required(),
  vote: Joi.number().valid(-1, 0, 1).required(),
  readDuration: Joi.number().min(0).default(0),
  sessionId: Joi.string().allow('').default(''),
});

exports.submitVote = async (req, res, next) => {
  try {
    const { error, value } = feedbackSchema.validate(req.body);
    if (error) {
      return res.status(400).json({ success: false, message: error.details[0].message });
    }

    const userId = req.user.id;
    const { articleId, vote, readDuration, sessionId } = value;

    const article = await Article.findOne({ articleId });
    if (!article) {
      return res.status(404).json({ success: false, message: 'Article not found' });
    }

    const interaction = await Interaction.findOneAndUpdate(
      { userId, articleId: article._id },
      {
        userId,
        articleId: article._id,
        vote,
        timestamp: new Date(),
        sessionId,
        readDuration,
        source: 'feed',
      },
      { upsert: true, new: true, setDefaultsOnInsert: true }
    );

    if (vote !== 0) {
      await Article.updateOne(
        { _id: article._id },
        { $inc: { engagementScore: vote } }
      );
    }

    const user = await User.findByIdAndUpdate(
      userId,
      {
        $inc: { interactionCount: 1 },
        $set: { lastActive: new Date() },
      },
      { new: true }
    );

    if (user.interactionCount >= 20 && !user.coldStartComplete) {
      user.coldStartComplete = true;
      await user.save();
    }

    let newWeights = { cfWeight: user.weights.cfWeight, cbfWeight: user.weights.cbfWeight };
    try {
      const mlResponse = await apiClient.post('/feedback', {
        userId: userId.toString(),
        articleId,
        vote,
        readDuration,
        sessionId,
      });
      if (mlResponse.data && mlResponse.data.newWeights) {
        newWeights = mlResponse.data.newWeights;
        await User.updateOne(
          { _id: userId },
          {
            $set: {
              'weights.cfWeight': newWeights.cfWeight,
              'weights.cbfWeight': newWeights.cbfWeight,
            },
          }
        );
      }
    } catch (mlError) {
      console.error('[Feedback] ML Engine sync error:', mlError.message);
    }

    const articleStats = await Interaction.getArticleStats(article._id);

    res.status(200).json({
      success: true,
      message: 'Vote recorded successfully',
      interaction: {
        articleId,
        vote,
        timestamp: interaction.timestamp,
      },
      articleStats,
      newWeights,
      interactionCount: user.interactionCount,
      coldStartComplete: user.coldStartComplete,
    });
  } catch (err) {
    if (err.code === 11000) {
      return res.status(409).json({ success: false, message: 'Duplicate interaction' });
    }
    next(err);
  }
};

exports.getUserInteractions = async (req, res, next) => {
  try {
    const userId = req.user.id;
    const limit = parseInt(req.query.limit) || 50;
    const history = await Interaction.getUserHistory(userId, limit);

    res.status(200).json({
      success: true,
      interactions: history,
      total: history.length,
    });
  } catch (err) {
    next(err);
  }
};
