import axiosInstance from './axiosInstance';

export const getFeedAPI = (page = 1, limit = 10) => {
  return axiosInstance.get('/feed', { params: { page, limit } });
};

export const getArticleAPI = (articleId) => {
  return axiosInstance.get(`/feed/article/${articleId}`);
};

export const getTrendingAPI = (limit = 20) => {
  return axiosInstance.get('/feed/trending', { params: { limit } });
};

export const getMetricsAPI = (days = 30) => {
  return axiosInstance.get('/metrics', { params: { days } });
};
