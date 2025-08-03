import { apiClient } from '../axios'

// 账号相关API
export const accountAPI = {
  // 获取账号列表
  getAccounts: async (params: { skip?: number; limit?: number } = {}) => {
    return apiClient.get('/accounts', { params })
  },

  // 添加账号
  addAccount: async (accountData: { account_url: string; nickname?: string; notes_limit?: number }) => {
    return apiClient.post('/accounts', accountData)
  },

  // 获取账号详情
  getAccountDetail: async (accountId: string) => {
    return apiClient.get(`/accounts/${accountId}`)
  },

  // 删除账号
  deleteAccount: async (accountId: string) => {
    return apiClient.delete(`/accounts/${accountId}`)
  },

  // 获取账号笔记
  getAccountNotes: async (accountId: string, params: { skip?: number; limit?: number; sort_by?: string } = {}) => {
    return apiClient.get(`/accounts/${accountId}/notes`, { params })
  },

  // 获取账号分析数据
  getAccountAnalytics: async (accountId: string, params: { start_date?: string; end_date?: string } = {}) => {
    return apiClient.get(`/accounts/${accountId}/analytics`, { params })
  },

  // 刷新账号数据
  refreshAccount: async (accountId: string) => {
    return apiClient.post(`/accounts/${accountId}/refresh`)
  },

  // 账号对比
  compareAccounts: async (accountIds: string[]) => {
    return apiClient.post('/accounts/compare', { account_ids: accountIds })
  },

  // 批量导入账号
  batchImport: async (accountUrls: string[]) => {
    return apiClient.post('/accounts/batch', { account_urls: accountUrls })
  },
}
