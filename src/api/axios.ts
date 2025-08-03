import axios from 'axios';
import { message } from 'antd';

// 创建axios实例
export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001/api/v1',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
apiClient.interceptors.request.use(
  (config) => {
    // 从localStorage获取token
    const token = localStorage.getItem('token');

    // 如果token存在，添加到请求头
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }

    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
apiClient.interceptors.response.use(
  (response) => {
    // 请求成功，直接返回数据
    return response.data;
  },
  (error) => {
    // 处理错误响应
    const { response } = error;
    
    if (response) {
      // 有响应，但状态码不是2xx
      const { status, data } = response;
      
      // 根据状态码处理不同的错误
      switch (status) {
        case 401:
          // 未授权，清除token并重定向到登录页
          localStorage.removeItem('token');
          message.error('登录已过期，请重新登录');
          window.location.href = '/auth/login';
          break;
        
        case 403:
          message.error('您没有权限执行此操作');
          break;
          
        case 404:
          message.error('请求的资源不存在');
          break;
          
        case 429:
          message.error('请求过于频繁，请稍后再试');
          break;
          
        case 500:
          message.error('服务器错误，请稍后再试');
          break;
          
        default:
          message.error(data?.message || '请求失败，请稍后再试');
      }
    } else {
      // 没有响应，可能是网络问题
      message.error('网络连接失败，请检查您的网络');
    }
    
    return Promise.reject(error);
  }
); 