import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { getFeedAPI } from '../../api/feedAPI';
import { submitFeedbackAPI } from '../../api/feedbackAPI';

const initialState = {
  articles: [],
  page: 1,
  hasMore: true,
  loading: false,
  error: null,
  diversityScore: 0,
  ndcgScore: 0,
  coldStart: false,
  engineWeights: { cfWeight: 0.7, cbfWeight: 0.3 },
};

export const fetchFeedThunk = createAsyncThunk(
  'feed/fetchFeed',
  async (page, { rejectWithValue }) => {
    try {
      const response = await getFeedAPI(page, 10);
      return { data: response.data, page };
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.message || 'Failed to load feed.'
      );
    }
  }
);

export const submitVoteThunk = createAsyncThunk(
  'feed/submitVote',
  async ({ articleId, vote }, { rejectWithValue }) => {
    try {
      const response = await submitFeedbackAPI(articleId, vote);
      return { articleId, vote, data: response.data };
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.message || 'Failed to submit vote.'
      );
    }
  }
);

const feedSlice = createSlice({
  name: 'feed',
  initialState,
  reducers: {
    resetFeed(state) {
      state.articles = [];
      state.page = 1;
      state.hasMore = true;
      state.loading = false;
      state.error = null;
    },
    optimisticVote(state, action) {
      const { articleId, vote } = action.payload;
      const article = state.articles.find((a) => a.articleId === articleId);
      if (article) {
        article._previousVote = article._userVote || 0;
        article._userVote = vote;
      }
    },
    revertVote(state, action) {
      const { articleId } = action.payload;
      const article = state.articles.find((a) => a.articleId === articleId);
      if (article && article._previousVote !== undefined) {
        article._userVote = article._previousVote;
        delete article._previousVote;
      }
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchFeedThunk.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchFeedThunk.fulfilled, (state, action) => {
        state.loading = false;
        const { data, page } = action.payload;
        const newArticles = data.articles || [];

        if (page === 1) {
          state.articles = newArticles;
        } else {
          const existingIds = new Set(state.articles.map((a) => a.articleId));
          const uniqueNew = newArticles.filter((a) => !existingIds.has(a.articleId));
          state.articles = [...state.articles, ...uniqueNew];
        }

        state.page = page + 1;
        state.hasMore = data.pagination?.hasMore ?? newArticles.length === 10;
        state.diversityScore = data.diversityScore || 0;
        state.ndcgScore = data.ndcgScore || 0;
        state.coldStart = data.coldStart || false;
        state.engineWeights = data.engineWeights || { cfWeight: 0.7, cbfWeight: 0.3 };
      })
      .addCase(fetchFeedThunk.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(submitVoteThunk.fulfilled, (state, action) => {
        const { articleId, vote, data } = action.payload;
        const article = state.articles.find((a) => a.articleId === articleId);
        if (article) {
          article._userVote = vote;
          delete article._previousVote;
          if (data.articleStats) {
            article.likes = data.articleStats.likes;
            article.dislikes = data.articleStats.dislikes;
          }
        }
      })
      .addCase(submitVoteThunk.rejected, (state, action) => {
        const articleId = action.meta?.arg?.articleId;
        if (articleId) {
          const article = state.articles.find((a) => a.articleId === articleId);
          if (article && article._previousVote !== undefined) {
            article._userVote = article._previousVote;
            delete article._previousVote;
          }
        }
      });
  },
});

export const { resetFeed, optimisticVote, revertVote } = feedSlice.actions;
export default feedSlice.reducer;
