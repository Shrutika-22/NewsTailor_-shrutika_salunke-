import axiosInstance from './axiosInstance';

export const loginAPI = (email, password) => {
  return axiosInstance.post('/auth/login', { email, password });
};

export const registerAPI = (username, email, password, preferences) => {
  return axiosInstance.post('/auth/register', { username, email, password, preferences });
};

export const getMeAPI = () => {
  return axiosInstance.get('/auth/me');
};

export const refreshTokenAPI = () => {
  return axiosInstance.post('/auth/refresh-token');
};
