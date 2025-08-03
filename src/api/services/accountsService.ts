import { apiClient } from '../axios';

// 请求参数类型
interface GetAccountsParams {
  page?: number;
  limit?: number;
  search?: string;
}

// 添加账号参数类型
interface AddAccountParams {
  account_url: string;
}

/**
 * 账号相关服务
 */
export const accountsService = {
  /**
   * 获取监控账号列表
   */
  getAccounts: (params?: GetAccountsParams) => {
    return apiClient.get('/accounts', { params });
  },

  /**
   * 添加监控账号
   */
  addAccount: (data: AddAccountParams) => {
    return apiClient.post('/accounts', data);
  },

  /**
   * 获取账号详情
   */
  getAccountDetail: (accountId: string) => {
    return apiClient.get(`/accounts/${accountId}`);
  },

  /**
   * 删除监控账号
   */
  deleteAccount: (accountId: string) => {
    return apiClient.delete(`/accounts/${accountId}`);
  },

  /**
   * 获取账号的笔记列表
   */
  getAccountNotes: (accountId: string, params?: { page?: number; limit?: number; sort_by?: string }) => {
    return apiClient.get(`/accounts/${accountId}/notes`, { params });
  },

  /**
   * 获取账号的数据分析
   */
  getAccountAnalytics: (accountId: string, params?: { start_date?: string; end_date?: string }) => {
    return apiClient.get(`/accounts/${accountId}/analytics`, { params });
  },
  
  /**
   * 比较多个账号
   */
  compareAccounts: (accountIds: string[]) => {
    return apiClient.post('/accounts/compare', { account_ids: accountIds });
  },
  
  /**
   * 刷新账号数据
   */
  refreshAccount: (accountId: string) => {
    return apiClient.post(`/accounts/${accountId}/refresh`);
  },
  
  /**
   * 批量导入账号
   */
  batchImport: (accountUrls: string[]) => {
    return apiClient.post('/accounts/batch', { account_urls: accountUrls });
  },

  /**
   * AI分析笔记
   */
  analyzeNote: (accountId: string, noteId: string) => {
    return apiClient.get(`/accounts/${accountId}/notes/${noteId}/analyze`);
  }
};