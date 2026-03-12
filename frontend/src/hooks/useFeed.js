import { useSelector, useDispatch } from 'react-redux';
import { useCallback } from 'react';
import { fetchFeedThunk, submitVoteThunk, optimisticVote, resetFeed } from '../store/slices/feedSlice';

export default function useFeed() {
  const dispatch = useDispatch();
  const feed = useSelector((state) => state.feed);

  const loadFeed = useCallback(
    (page) => dispatch(fetchFeedThunk(page)),
    [dispatch]
  );

  const refresh = useCallback(() => {
    dispatch(resetFeed());
    dispatch(fetchFeedThunk(1));
  }, [dispatch]);

  const vote = useCallback(
    (articleId, voteVal) => {
      dispatch(optimisticVote({ articleId, vote: voteVal }));
      dispatch(submitVoteThunk({ articleId, vote: voteVal }));
    },
    [dispatch]
  );

  return {
    articles: feed.articles,
    page: feed.page,
    hasMore: feed.hasMore,
    loading: feed.loading,
    error: feed.error,
    diversityScore: feed.diversityScore,
    ndcgScore: feed.ndcgScore,
    coldStart: feed.coldStart,
    engineWeights: feed.engineWeights,
    loadFeed,
    refresh,
    vote,
  };
}
