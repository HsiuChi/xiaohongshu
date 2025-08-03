import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit'
import { message } from 'antd'
import { authAPI } from '../../api/services/authService'

// 类型定义
export interface User {
  id: number
  username: string
  email: string
  plan_type: string
  plan_expires_at?: string
  created_at: string
}

export interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
}

// 初始状态
const initialState: AuthState = {
  user: null,
  token: null,
  isAuthenticated: false,
  isLoading: false,
  error: null,
}

// 异步actions
export const loginAsync = createAsyncThunk(
  'auth/login',
  async (credentials: { username: string; password: string }, { rejectWithValue }) => {
    try {
      const response = await authAPI.login(credentials)
      if (response.status === 'success') {
        return response.data
      } else {
        return rejectWithValue(response.message || '登录失败')
      }
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || '网络错误')
    }
  }
)

export const registerAsync = createAsyncThunk(
  'auth/register',
  async (userData: { username: string; email: string; password: string }, { rejectWithValue }) => {
    try {
      const response = await authAPI.register(userData)
      if (response.status === 'success') {
        return response.data
      } else {
        return rejectWithValue(response.message || '注册失败')
      }
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || '网络错误')
    }
  }
)

export const getUserInfoAsync = createAsyncThunk(
  'auth/getUserInfo',
  async (_, { rejectWithValue }) => {
    try {
      const response = await authAPI.getUserInfo()
      if (response.status === 'success') {
        return response.data
      } else {
        return rejectWithValue(response.message || '获取用户信息失败')
      }
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || '网络错误')
    }
  }
)

// Slice
const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    logout: (state) => {
      state.user = null
      state.token = null
      state.isAuthenticated = false
      state.error = null
      localStorage.removeItem('token')
      message.success('已退出登录')
    },
    clearError: (state) => {
      state.error = null
    },
    setToken: (state, action: PayloadAction<string>) => {
      state.token = action.payload
      state.isAuthenticated = true
      localStorage.setItem('token', action.payload)
    },
  },
  extraReducers: (builder) => {
    // 登录
    builder
      .addCase(loginAsync.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(loginAsync.fulfilled, (state, action) => {
        state.isLoading = false
        state.user = action.payload.user
        state.token = action.payload.access_token
        state.isAuthenticated = true
        state.error = null
        localStorage.setItem('token', action.payload.access_token)
        message.success('登录成功')
      })
      .addCase(loginAsync.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload as string
        message.error(action.payload as string)
      })

    // 注册
    builder
      .addCase(registerAsync.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(registerAsync.fulfilled, (state) => {
        state.isLoading = false
        state.error = null
        message.success('注册成功，请登录')
      })
      .addCase(registerAsync.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload as string
        message.error(action.payload as string)
      })

    // 获取用户信息
    builder
      .addCase(getUserInfoAsync.pending, (state) => {
        state.isLoading = true
      })
      .addCase(getUserInfoAsync.fulfilled, (state, action) => {
        state.isLoading = false
        state.user = action.payload
        state.error = null
      })
      .addCase(getUserInfoAsync.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload as string
        // 如果获取用户信息失败，可能是token过期，清除认证状态
        state.user = null
        state.token = null
        state.isAuthenticated = false
        localStorage.removeItem('token')
      })
  },
})

export const { logout, clearError, setToken } = authSlice.actions
export default authSlice.reducer