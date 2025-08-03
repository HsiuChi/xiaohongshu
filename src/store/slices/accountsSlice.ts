import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { message } from 'antd'
import { accountAPI } from '../../api/services/accountAPI'

// 账号类型定义
export interface Account {
  id: number
  account_id: string
  nickname: string
  avatar_url?: string
  follower_count: number
  following_count: number
  notes_count: number
  total_likes: number
  engagement_rate?: number
  weekly_avg_engagement?: number
  daily_growth_rate?: number
  content_frequency?: number
  crawl_status: string
  last_crawl_at?: string
  created_at: string
  updated_at: string
}

export interface Note {
  note_id: string
  title?: string
  content_type: string
  view_count: number
  like_count: number
  comment_count: number
  share_count: number
  collect_count: number
  engagement_rate: number
  publish_time: string
}

// State类型定义
interface AccountsState {
  accounts: Account[]
  currentAccount: Account | null
  accountNotes: Note[]
  isLoading: boolean
  error: string | null
  pagination: {
    current: number
    pageSize: number
    total: number
  }
}

// 初始状态
const initialState: AccountsState = {
  accounts: [],
  currentAccount: null,
  accountNotes: [],
  isLoading: false,
  error: null,
  pagination: {
    current: 1,
    pageSize: 10,
    total: 0,
  },
}

// 异步actions
export const fetchAccountsAsync = createAsyncThunk(
  'accounts/fetchAccounts',
  async (params: { skip?: number; limit?: number } = {}, { rejectWithValue }) => {
    try {
      const response = await accountAPI.getAccounts(params)
      if (response.status === 'success') {
        return response.data
      } else {
        return rejectWithValue(response.message || '获取账号列表失败')
      }
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || '网络错误')
    }
  }
)

export const addAccountAsync = createAsyncThunk(
  'accounts/addAccount',
  async (accountData: { account_url: string; nickname?: string; notes_limit?: number }, { rejectWithValue }) => {
    try {
      const response = await accountAPI.addAccount(accountData)
      if (response.status === 'success') {
        return response.data
      } else {
        return rejectWithValue(response.message || '添加账号失败')
      }
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || '网络错误')
    }
  }
)

export const fetchAccountDetailAsync = createAsyncThunk(
  'accounts/fetchAccountDetail',
  async (accountId: string, { rejectWithValue }) => {
    try {
      const response = await accountAPI.getAccountDetail(accountId)
      if (response.status === 'success') {
        return response.data
      } else {
        return rejectWithValue(response.message || '获取账号详情失败')
      }
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || '网络错误')
    }
  }
)

export const deleteAccountAsync = createAsyncThunk(
  'accounts/deleteAccount',
  async (accountId: string, { rejectWithValue }) => {
    try {
      const response = await accountAPI.deleteAccount(accountId)
      if (response.status === 'success') {
        return accountId
      } else {
        return rejectWithValue(response.message || '删除账号失败')
      }
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || '网络错误')
    }
  }
)

// Slice
const accountsSlice = createSlice({
  name: 'accounts',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null
    },
    clearCurrentAccount: (state) => {
      state.currentAccount = null
      state.accountNotes = []
    },
    setPagination: (state, action) => {
      state.pagination = action.payload
    },
  },
  extraReducers: (builder) => {
    // 获取账号列表
    builder
      .addCase(fetchAccountsAsync.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(fetchAccountsAsync.fulfilled, (state, action) => {
        state.isLoading = false
        state.accounts = action.payload.accounts || action.payload
        if (action.payload.total !== undefined) {
          state.pagination.total = action.payload.total
        }
      })
      .addCase(fetchAccountsAsync.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload as string
        message.error(action.payload as string)
      })

    // 添加账号
    builder
      .addCase(addAccountAsync.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(addAccountAsync.fulfilled, (state, action) => {
        state.isLoading = false
        if (action.payload.account) {
          state.accounts.unshift(action.payload.account)
        }
        message.success('账号添加成功')
      })
      .addCase(addAccountAsync.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload as string
        message.error(action.payload as string)
      })

    // 获取账号详情
    builder
      .addCase(fetchAccountDetailAsync.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(fetchAccountDetailAsync.fulfilled, (state, action) => {
        state.isLoading = false
        state.currentAccount = action.payload.account
        state.accountNotes = action.payload.notes || []
      })
      .addCase(fetchAccountDetailAsync.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload as string
        message.error(action.payload as string)
      })

    // 删除账号
    builder
      .addCase(deleteAccountAsync.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(deleteAccountAsync.fulfilled, (state, action) => {
        state.isLoading = false
        state.accounts = state.accounts.filter(
          (account) => account.account_id !== action.payload
        )
        message.success('账号删除成功')
      })
      .addCase(deleteAccountAsync.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload as string
        message.error(action.payload as string)
      })
  },
});

export const { clearError, clearCurrentAccount, setPagination } = accountsSlice.actions

export default accountsSlice.reducer