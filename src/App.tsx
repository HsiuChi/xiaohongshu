import React from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { useSelector } from 'react-redux'
import { Spin } from 'antd'

import { RootState } from './store'
import AuthGuard from './components/guards/AuthGuard'
import MainLayout from './components/layouts/MainLayout'
import AuthLayout from './components/layouts/AuthLayout'

// 页面组件
import Login from './pages/auth/Login'
import Register from './pages/auth/Register'
import Dashboard from './pages/dashboard/Dashboard'
import AccountList from './pages/accounts/AccountList'
import AccountDetail from './pages/accounts/AccountDetail'
import KeywordList from './pages/keywords/KeywordList'
import KeywordDetail from './pages/keywords/KeywordDetail'

const App: React.FC = () => {
  const { isLoading } = useSelector((state: RootState) => state.auth)

  if (isLoading) {
    return (
      <div style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        height: '100vh'
      }}>
        <Spin size="large" />
      </div>
    )
  }

  return (
    <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <Routes>
        {/* 测试路由 */}
        <Route path="/test" element={
          <div style={{ padding: '20px', textAlign: 'center' }}>
            <h1>小红书监控系统</h1>
            <p>系统正在运行中...</p>
          </div>
        } />

        {/* 认证相关路由 */}
        <Route path="/auth" element={<AuthLayout />}>
          <Route path="login" element={<Login />} />
          <Route path="register" element={<Register />} />
        </Route>

        {/* 主应用路由 */}
        <Route path="/" element={
          <AuthGuard>
            <MainLayout />
          </AuthGuard>
        }>
          <Route index element={<Dashboard />} />
          <Route path="accounts" element={<AccountList />} />
          <Route path="accounts/:accountId" element={<AccountDetail />} />
          <Route path="keywords" element={<KeywordList />} />
          <Route path="keywords/:keywordId" element={<KeywordDetail />} />
        </Route>

        {/* 默认重定向 */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Router>
  )
}

export default App