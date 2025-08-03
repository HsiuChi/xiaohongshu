import React, { useEffect } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { Form, Input, Button, Checkbox, Divider, Typography, Space } from 'antd'
import { UserOutlined, LockOutlined } from '@ant-design/icons'
import { useDispatch, useSelector } from 'react-redux'
import { AppDispatch, RootState } from '../../store'
import { loginAsync, clearError } from '../../store/slices/authSlice'

const { Title, Text } = Typography

interface LoginFormValues {
  username: string
  password: string
  remember?: boolean
}

const Login: React.FC = () => {
  const [form] = Form.useForm()
  const dispatch = useDispatch<AppDispatch>()
  const navigate = useNavigate()
  const location = useLocation()

  const { isLoading, error, isAuthenticated } = useSelector((state: RootState) => state.auth)

  // Get redirect path from location state or default to dashboard
  const from = (location.state as any)?.from?.pathname || '/'

  useEffect(() => {
    // 如果已经登录，重定向到目标页面
    if (isAuthenticated) {
      navigate(from, { replace: true })
    }
  }, [isAuthenticated, navigate, from])

  useEffect(() => {
    // 清除之前的错误
    return () => {
      dispatch(clearError())
    }
  }, [dispatch])

  const handleLogin = async (values: LoginFormValues) => {
    try {
      await dispatch(loginAsync({
        username: values.username,
        password: values.password,
      })).unwrap()
      // 登录成功后会通过useEffect重定向
    } catch (error) {
      // 错误已经在slice中处理
    }
  }

  return (
    <div className="auth-form">
      <div className="auth-header">
        <Title level={2}>欢迎回来</Title>
        <Text type="secondary">登录您的账号以继续使用</Text>
      </div>

      <Form
        form={form}
        name="login"
        onFinish={handleLogin}
        autoComplete="off"
        size="large"
        initialValues={{ remember: true }}
      >
        <Form.Item
          name="username"
          rules={[
            { required: true, message: '请输入用户名或邮箱' },
            { min: 3, message: '用户名至少3个字符' }
          ]}
        >
          <Input
            prefix={<UserOutlined />}
            placeholder="用户名或邮箱"
            autoComplete="username"
          />
        </Form.Item>

        <Form.Item
          name="password"
          rules={[
            { required: true, message: '请输入密码' },
            { min: 6, message: '密码至少6个字符' }
          ]}
        >
          <Input.Password
            prefix={<LockOutlined />}
            placeholder="密码"
            autoComplete="current-password"
          />
        </Form.Item>

        <Form.Item>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Form.Item name="remember" valuePropName="checked" noStyle>
              <Checkbox>记住我</Checkbox>
            </Form.Item>
            <Link to="/auth/forgot-password">忘记密码？</Link>
          </div>
        </Form.Item>

        {error && (
          <Form.Item>
            <Text type="danger">{error}</Text>
          </Form.Item>
        )}

        <Form.Item>
          <Button
            type="primary"
            htmlType="submit"
            loading={isLoading}
            block
          >
            登录
          </Button>
        </Form.Item>
      </Form>

      <Divider plain>
        <Text type="secondary">还没有账号？</Text>
      </Divider>

      <div className="auth-footer">
        <Space direction="vertical" style={{ width: '100%' }}>
          <Button type="link" block>
            <Link to="/auth/register">立即注册</Link>
          </Button>
          <Text type="secondary" style={{ fontSize: 12, textAlign: 'center', display: 'block' }}>
            登录即表示您同意我们的服务条款和隐私政策
          </Text>
        </Space>
      </div>
    </div>
  )
}

export default Login; 