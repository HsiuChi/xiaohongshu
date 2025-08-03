import { apiClient } from '../axios'

// 认证相关API
export const authAPI = {
  // 用户登录
  login: async (credentials: { username: string; password: string }) => {
    return apiClient.post('/auth/login', credentials, {
      headers: {
        'Content-Type': 'application/json',
      },
    })
  },

  // 用户注册
  register: async (userData: { username: string; email: string; password: string }) => {
    return apiClient.post('/auth/register', userData)
  },

  // 获取用户信息
  getUserInfo: async () => {
    return apiClient.get('/auth/me')
  },

  // 获取用户配额信息
  getUserQuota: async () => {
    return apiClient.get('/auth/quota')
  },

  // 刷新token
  refreshToken: async (refreshToken: string) => {
    return apiClient.post('/auth/refresh', { refresh_token: refreshToken })
  },

  // 退出登录
  logout: async () => {
    return apiClient.post('/auth/logout')
  },
}