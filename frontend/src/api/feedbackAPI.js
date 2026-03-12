import axiosInstance from './axiosInstance';

export const submitFeedbackAPI = (articleId, vote, readDuration = 0, sessionId = '') => {
  return axiosInstance.post('/feedback', { articleId, vote, readDuration, sessionId });
};

export const getUserInteractionsAPI = (limit = 50) => {
  return axiosInstance.get('/feedback/history', { params: { limit } });
};
