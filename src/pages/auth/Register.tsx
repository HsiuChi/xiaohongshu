import React, { useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Form, Input, Button, Typography, Space, Divider } from 'antd'
import { UserOutlined, LockOutlined, MailOutlined } from '@ant-design/icons'
import { useDispatch, useSelector } from 'react-redux'

import { AppDispatch, RootState } from '../../store'
import { registerAsync, clearError } from '../../store/slices/authSlice'

const { Title, Text } = Typography

interface RegisterForm {
  username: string
  email: string
  password: string
  confirmPassword: string
}

const Register: React.FC = () => {
  const [form] = Form.useForm()
  const dispatch = useDispatch<AppDispatch>()
  const navigate = useNavigate()

  const { isLoading, error, isAuthenticated } = useSelector((state: RootState) => state.auth)

  useEffect(() => {
    // 如果已经登录，重定向到首页
    if (isAuthenticated) {
      navigate('/', { replace: true })
    }
  }, [isAuthenticated, navigate])

  useEffect(() => {
    // 清除之前的错误
    return () => {
      dispatch(clearError())
    }
  }, [dispatch])

  const handleSubmit = async (values: RegisterForm) => {
    try {
      await dispatch(registerAsync({
        username: values.username,
        email: values.email,
        password: values.password,
      })).unwrap()

      // 注册成功，跳转到登录页
      navigate('/auth/login', {
        state: { message: '注册成功，请登录' }
      })
    } catch (error) {
      // 错误已经在slice中处理
    }
  }

  return (
    <div className="auth-form">
      <div className="auth-header">
        <Title level={2}>创建账号</Title>
        <Text type="secondary">开始您的数据监控之旅</Text>
      </div>

      <Form
        form={form}
        name="register"
        onFinish={handleSubmit}
        autoComplete="off"
        size="large"
      >
        <Form.Item
          name="username"
          rules={[
            { required: true, message: '请输入用户名' },
            { min: 3, message: '用户名至少3个字符' },
            { max: 20, message: '用户名最多20个字符' },
            { pattern: /^[a-zA-Z0-9_]+$/, message: '用户名只能包含字母、数字和下划线' }
          ]}
        >
          <Input
            prefix={<UserOutlined />}
            placeholder="用户名"
            autoComplete="username"
          />
        </Form.Item>

        <Form.Item
          name="email"
          rules={[
            { required: true, message: '请输入邮箱地址' },
            { type: 'email', message: '请输入有效的邮箱地址' }
          ]}
        >
          <Input
            prefix={<MailOutlined />}
            placeholder="邮箱地址"
            autoComplete="email"
          />
        </Form.Item>

        <Form.Item
          name="password"
          rules={[
            { required: true, message: '请输入密码' },
            { min: 6, message: '密码至少6个字符' },
            { max: 50, message: '密码最多50个字符' }
          ]}
        >
          <Input.Password
            prefix={<LockOutlined />}
            placeholder="密码"
            autoComplete="new-password"
          />
        </Form.Item>

        <Form.Item
          name="confirmPassword"
          dependencies={['password']}
          rules={[
            { required: true, message: '请确认密码' },
            ({ getFieldValue }) => ({
              validator(_, value) {
                if (!value || getFieldValue('password') === value) {
                  return Promise.resolve()
                }
                return Promise.reject(new Error('两次输入的密码不一致'))
              },
            }),
          ]}
        >
          <Input.Password
            prefix={<LockOutlined />}
            placeholder="确认密码"
            autoComplete="new-password"
          />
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
            注册
          </Button>
        </Form.Item>
      </Form>

      <Divider plain>
        <Text type="secondary">已有账号？</Text>
      </Divider>

      <div className="auth-footer">
        <Space direction="vertical" style={{ width: '100%' }}>
          <Button type="link" block>
            <Link to="/auth/login">立即登录</Link>
          </Button>
          <Text type="secondary" style={{ fontSize: 12, textAlign: 'center', display: 'block' }}>
            注册即表示您同意我们的服务条款和隐私政策
          </Text>
        </Space>
      </div>
    </div>
  )
}

export default Register; 