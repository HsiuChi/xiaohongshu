import { apiClient } from '../axios'

// 关键词相关API
export const keywordAPI = {
  // 获取关键词列表
  getKeywords: async (params: { skip?: number; limit?: number } = {}) => {
    return apiClient.get('/keywords', { params })
  },

  // 添加关键词
  addKeyword: async (keywordData: { keyword: string }) => {
    return apiClient.post('/keywords', keywordData)
  },

  // 获取关键词详情
  getKeywordDetail: async (keywordId: number) => {
    return apiClient.get(`/keywords/${keywordId}`)
  },

  // 删除关键词
  deleteKeyword: async (keywordId: number) => {
    return apiClient.delete(`/keywords/${keywordId}`)
  },

  // 获取关键词相关笔记
  getKeywordNotes: async (keywordId: number, params: { skip?: number; limit?: number; sort_by?: string } = {}) => {
    return apiClient.get(`/keywords/${keywordId}/notes`, { params })
  },

  // 获取关键词分析数据
  getKeywordAnalytics: async (keywordId: number, params: { start_date?: string; end_date?: string } = {}) => {
    return apiClient.get(`/keywords/${keywordId}/analytics`, { params })
  },

  // 刷新关键词数据
  refreshKeyword: async (keywordId: number) => {
    return apiClient.post(`/keywords/${keywordId}/refresh`)
  },

  // 获取热门关键词
  getHotKeywords: async (params: { limit?: number } = {}) => {
    return apiClient.get('/keywords/hot', { params })
  },

  // 批量添加关键词
  batchAdd: async (keywords: string[]) => {
    return apiClient.post('/keywords/batch', { keywords })
  },
}
