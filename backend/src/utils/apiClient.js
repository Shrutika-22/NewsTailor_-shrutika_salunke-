const axios = require('axios');
const { ML_ENGINE_URL } = require('../config/env');

const apiClient = axios.create({
  baseURL: ML_ENGINE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use(
  (config) => {
    console.log(`[ML-API] ${config.method.toUpperCase()} ${config.baseURL}${config.url}`);
    return config;
  },
  (error) => {
    console.error('[ML-API] Request error:', error.message);
    return Promise.reject(error);
  }
);

apiClient.interceptors.response.use(
  (response) => {
    console.log(`[ML-API] Response: ${response.status} (${response.config.url})`);
    return response;
  },
  async (error) => {
    const config = error.config;

    if (!config || !error.response) {
      console.error('[ML-API] Network error:', error.message);
      return Promise.reject(error);
    }

    config.__retryCount = config.__retryCount || 0;
    const maxRetries = 3;

    if (error.response.status >= 500 && config.__retryCount < maxRetries) {
      config.__retryCount += 1;
      const delay = Math.pow(2, config.__retryCount) * 1000;
      console.warn(
        `[ML-API] Retry ${config.__retryCount}/${maxRetries} for ${config.url} after ${delay}ms`
      );
      await new Promise((resolve) => setTimeout(resolve, delay));
      return apiClient(config);
    }

    console.error(`[ML-API] Response error: ${error.response.status} (${config.url})`);
    return Promise.reject(error);
  }
);

module.exports = apiClient;
