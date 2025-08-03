import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit'
import { message } from 'antd'
import { keywordAPI } from '../../api/services/keywordAPI'

// 类型定义
export interface Keyword {
  id: number
  keyword: string
  heat_score: number
  trend_direction: 'up' | 'down' | 'stable'
  related_notes_count: number
  created_at: string
  updated_at: string
}

export interface KeywordNote {
  note_id: string
  title?: string
  author_nickname: string
  publish_time: string
  engagement_score: number
  content_summary?: string
}

export interface KeywordState {
  keywords: Keyword[]
  currentKeyword: Keyword | null
  keywordNotes: KeywordNote[]
  isLoading: boolean
  error: string | null
  pagination: {
    current: number
    pageSize: number
    total: number
  }
}

// 初始状态
const initialState: KeywordState = {
  keywords: [],
  currentKeyword: null,
  keywordNotes: [],
  isLoading: false,
  error: null,
  pagination: {
    current: 1,
    pageSize: 10,
    total: 0,
  },
}

// 异步actions
export const fetchKeywordsAsync = createAsyncThunk(
  'keywords/fetchKeywords',
  async (params: { skip?: number; limit?: number } = {}, { rejectWithValue }) => {
    try {
      const response = await keywordAPI.getKeywords(params)
      if (response.status === 'success') {
        return response.data
      } else {
        return rejectWithValue(response.message || '获取关键词列表失败')
      }
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || '网络错误')
    }
  }
)

export const addKeywordAsync = createAsyncThunk(
  'keywords/addKeyword',
  async (keywordData: { keyword: string }, { rejectWithValue }) => {
    try {
      const response = await keywordAPI.addKeyword(keywordData)
      if (response.status === 'success') {
        return response.data
      } else {
        return rejectWithValue(response.message || '添加关键词失败')
      }
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || '网络错误')
    }
  }
)

export const fetchKeywordDetailAsync = createAsyncThunk(
  'keywords/fetchKeywordDetail',
  async (keywordId: number, { rejectWithValue }) => {
    try {
      const response = await keywordAPI.getKeywordDetail(keywordId)
      if (response.status === 'success') {
        return response.data
      } else {
        return rejectWithValue(response.message || '获取关键词详情失败')
      }
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || '网络错误')
    }
  }
)

export const deleteKeywordAsync = createAsyncThunk(
  'keywords/deleteKeyword',
  async (keywordId: number, { rejectWithValue }) => {
    try {
      const response = await keywordAPI.deleteKeyword(keywordId)
      if (response.status === 'success') {
        return keywordId
      } else {
        return rejectWithValue(response.message || '删除关键词失败')
      }
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || '网络错误')
    }
  }
)

// Slice
const keywordSlice = createSlice({
  name: 'keywords',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null
    },
    clearCurrentKeyword: (state) => {
      state.currentKeyword = null
      state.keywordNotes = []
    },
    setPagination: (state, action: PayloadAction<{ current: number; pageSize: number; total: number }>) => {
      state.pagination = action.payload
    },
  },
  extraReducers: (builder) => {
    // 获取关键词列表
    builder
      .addCase(fetchKeywordsAsync.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(fetchKeywordsAsync.fulfilled, (state, action) => {
        state.isLoading = false
        state.keywords = action.payload.keywords || action.payload
        if (action.payload.total !== undefined) {
          state.pagination.total = action.payload.total
        }
      })
      .addCase(fetchKeywordsAsync.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload as string
        message.error(action.payload as string)
      })

    // 添加关键词
    builder
      .addCase(addKeywordAsync.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(addKeywordAsync.fulfilled, (state, action) => {
        state.isLoading = false
        if (action.payload.keyword) {
          state.keywords.unshift(action.payload.keyword)
        }
        message.success('关键词添加成功')
      })
      .addCase(addKeywordAsync.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload as string
        message.error(action.payload as string)
      })

    // 获取关键词详情
    builder
      .addCase(fetchKeywordDetailAsync.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(fetchKeywordDetailAsync.fulfilled, (state, action) => {
        state.isLoading = false
        state.currentKeyword = action.payload.keyword
        state.keywordNotes = action.payload.notes || []
      })
      .addCase(fetchKeywordDetailAsync.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload as string
        message.error(action.payload as string)
      })

    // 删除关键词
    builder
      .addCase(deleteKeywordAsync.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(deleteKeywordAsync.fulfilled, (state, action) => {
        state.isLoading = false
        state.keywords = state.keywords.filter(keyword => keyword.id !== action.payload)
        message.success('关键词删除成功')
      })
      .addCase(deleteKeywordAsync.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload as string
        message.error(action.payload as string)
      })
  },
})

export const { clearError, clearCurrentKeyword, setPagination } = keywordSlice.actions
export default keywordSlice.reducer