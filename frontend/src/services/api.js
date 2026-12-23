import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  timeout: 60000,
  headers: {
    Accept: 'application/json'
  }
});

api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  error => Promise.reject(error)
);

api.interceptors.response.use(
  response => response.data,
  error => {
    if (error.response) {
      const { status, data } = error.response;
      if (status === 401) {
        localStorage.removeItem('token');
      }
      return Promise.reject(data || error);
    }
    if (error.request) {
      return Promise.reject({
        message: '无法连接到服务器，请检查后端是否已启动。',
        code: 'NETWORK_ERROR'
      });
    }
    return Promise.reject({
      message: '请求配置错误。'
    });
  }
);

export default api;
