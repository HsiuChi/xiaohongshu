import { describe, test, expect, vi, beforeEach } from 'vitest'
import axios from 'axios'
import { dashboardAPI } from '../api/dashboard'
import { accountsAPI } from '../api/accounts'
import { keywordsAPI } from '../api/keywords'

// Mock axios
vi.mock('axios', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
    create: vi.fn(() => ({
      get: vi.fn(),
      post: vi.fn(),
      put: vi.fn(),
      delete: vi.fn(),
      interceptors: {
        request: { use: vi.fn() },
        response: { use: vi.fn() }
      }
    }))
  }
}))

const mockedAxios = axios as any

describe('Dashboard API', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  test('getOverview returns dashboard data', async () => {
    const mockData = {
      status: 'success',
      data: {
        total_accounts: 5,
        total_keywords: 12,
        total_views: 125680,
        avg_engagement_rate: 4.2
      }
    }

    mockedAxios.get.mockResolvedValue({ data: mockData })

    const result = await dashboardAPI.getOverview()
    
    expect(mockedAxios.get).toHaveBeenCalledWith('/dashboard/overview')
    expect(result).toEqual(mockData)
  })

  test('getRecommendations returns recommendation data', async () => {
    const mockData = {
      status: 'success',
      data: {
        content_suggestions: [
          { title: '秋季护肤指南', category: '美妆', trend_score: 85 }
        ],
        trending_topics: ['护肤', '穿搭'],
        recommended_accounts: []
      }
    }

    mockedAxios.get.mockResolvedValue({ data: mockData })

    const result = await dashboardAPI.getRecommendations()
    
    expect(mockedAxios.get).toHaveBeenCalledWith('/dashboard/recommendations')
    expect(result).toEqual(mockData)
  })

  test('handles API errors gracefully', async () => {
    const errorMessage = 'Network Error'
    mockedAxios.get.mockRejectedValue(new Error(errorMessage))

    await expect(dashboardAPI.getOverview()).rejects.toThrow(errorMessage)
  })
})

describe('Accounts API', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  test('getAccounts returns accounts list', async () => {
    const mockData = {
      status: 'success',
      data: [
        {
          account_id: 'acc_001',
          nickname: '美妆达人小王',
          follower_count: 85000,
          engagement_rate: 8.5
        }
      ]
    }

    mockedAxios.get.mockResolvedValue({ data: mockData })

    const result = await accountsAPI.getAccounts()
    
    expect(mockedAxios.get).toHaveBeenCalledWith('/accounts')
    expect(result).toEqual(mockData)
  })

  test('getAccountDetail returns account detail', async () => {
    const accountId = 'acc_001'
    const mockData = {
      status: 'success',
      data: {
        account_id: accountId,
        nickname: '美妆达人小王',
        follower_count: 85000,
        tags: ['美妆', '护肤']
      }
    }

    mockedAxios.get.mockResolvedValue({ data: mockData })

    const result = await accountsAPI.getAccountDetail(accountId)
    
    expect(mockedAxios.get).toHaveBeenCalledWith(`/accounts/${accountId}`)
    expect(result).toEqual(mockData)
  })

  test('addAccount creates new account', async () => {
    const accountData = {
      account_url: 'https://www.xiaohongshu.com/user/profile/test'
    }
    const mockResponse = {
      status: 'success',
      message: '账号添加成功',
      data: { account_id: 'acc_004' }
    }

    mockedAxios.post.mockResolvedValue({ data: mockResponse })

    const result = await accountsAPI.addAccount(accountData)
    
    expect(mockedAxios.post).toHaveBeenCalledWith('/accounts', accountData)
    expect(result).toEqual(mockResponse)
  })
})

describe('Keywords API', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  test('getKeywords returns keywords list', async () => {
    const mockData = {
      status: 'success',
      data: [
        {
          id: 1,
          keyword: '美妆',
          heat_score: 85,
          trend_direction: 'up',
          notes_count: 1250
        }
      ]
    }

    mockedAxios.get.mockResolvedValue({ data: mockData })

    const result = await keywordsAPI.getKeywords()
    
    expect(mockedAxios.get).toHaveBeenCalledWith('/keywords')
    expect(result).toEqual(mockData)
  })

  test('addKeyword creates new keyword', async () => {
    const keywordData = {
      keyword: '新关键词',
      category: '美妆'
    }
    const mockResponse = {
      status: 'success',
      message: '关键词添加成功',
      data: { keyword_id: 'kw_005' }
    }

    mockedAxios.post.mockResolvedValue({ data: mockResponse })

    const result = await keywordsAPI.addKeyword(keywordData)
    
    expect(mockedAxios.post).toHaveBeenCalledWith('/keywords', keywordData)
    expect(result).toEqual(mockResponse)
  })

  test('handles empty keywords list', async () => {
    const mockData = {
      status: 'success',
      data: []
    }

    mockedAxios.get.mockResolvedValue({ data: mockData })

    const result = await keywordsAPI.getKeywords()
    
    expect(result.data).toEqual([])
    expect(Array.isArray(result.data)).toBe(true)
  })
})
