import React, { useEffect } from 'react'
import { useSelector, useDispatch } from 'react-redux'
import { Navigate, useLocation, Outlet } from 'react-router-dom'
import { Spin } from 'antd'

import { RootState, AppDispatch } from '../../store'
import { getUserInfoAsync, setToken } from '../../store/slices/authSlice'

interface AuthGuardProps {
  children?: React.ReactNode
}

const AuthGuard: React.FC<AuthGuardProps> = ({ children }) => {
  const dispatch = useDispatch<AppDispatch>()
  const location = useLocation()
  const { isAuthenticated, isLoading, user } = useSelector((state: RootState) => state.auth)

  useEffect(() => {
    const token = localStorage.getItem('token')

    if (token && !isAuthenticated) {
      // 如果有token但未认证，设置token并获取用户信息
      dispatch(setToken(token))
      // 暂时注释掉自动获取用户信息，避免循环请求
      // dispatch(getUserInfoAsync())
    }
  }, [dispatch, isAuthenticated])

  // 如果正在加载，显示加载状态
  if (isLoading) {
    return (
      <div style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        height: '100vh',
        background: '#f0f2f5'
      }}>
        <Spin size="large" tip="加载中...">
          <div style={{ minHeight: '200px' }} />
        </Spin>
      </div>
    )
  }

  // 临时禁用认证检查，直接允许访问所有功能
  // if (!isAuthenticated) {
  //   return <Navigate to="/auth/login" state={{ from: location }} replace />
  // }

  // 直接渲染子组件或Outlet，跳过认证
  return children ? <>{children}</> : <Outlet />
}

export default AuthGuard; 