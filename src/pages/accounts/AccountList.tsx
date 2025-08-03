import React, { useEffect, useState } from 'react'
import { Card, Row, Col, Button, Typography, Empty, Spin, Tooltip, Select, Badge, Modal, Form, Input, message, Space } from 'antd'
import { PlusOutlined, LineChartOutlined, BellOutlined, DeleteOutlined, ArrowUpOutlined, ArrowDownOutlined, UserOutlined } from '@ant-design/icons'
import { useDispatch, useSelector } from 'react-redux'
import { useNavigate } from 'react-router-dom'
import { RootState, AppDispatch } from '../../store'
import { fetchAccountsAsync, addAccountAsync, deleteAccountAsync } from '../../store/slices/accountsSlice'

const { Title, Text } = Typography
const { Option } = Select

interface AddAccountForm {
  account_url: string
  nickname?: string
}

const AccountList: React.FC = () => {
  const dispatch = useDispatch<AppDispatch>()
  const navigate = useNavigate()
  const { accounts, isLoading } = useSelector((state: RootState) => state.accounts)
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [sortBy, setSortBy] = useState('engagement')
  const [addForm] = Form.useForm()

  useEffect(() => {
    dispatch(fetchAccountsAsync())
  }, [dispatch])

  const showModal = () => {
    setIsModalVisible(true)
  }

  const handleSort = (value: string) => {
    setSortBy(value)
  }

  const handleAddAccount = async (values: AddAccountForm) => {
    try {
      await dispatch(addAccountAsync({
        account_url: values.account_url,
        nickname: values.nickname,
      })).unwrap()

      setIsModalVisible(false)
      addForm.resetFields()
    } catch (error) {
      // 错误已在slice中处理
    }
  }

  const handleDeleteAccount = async (accountId: string) => {
    try {
      await dispatch(deleteAccountAsync(accountId)).unwrap()
    } catch (error) {
      // 错误已在slice中处理
    }
  }

  // 根据排序方式对账号排序
  const sortedAccounts = [...accounts].sort((a, b) => {
    if (sortBy === 'engagement') {
      return (b.engagement_rate || 0) - (a.engagement_rate || 0)
    } else if (sortBy === 'followers') {
      return (b.follower_count || 0) - (a.follower_count || 0)
    } else if (sortBy === 'growth') {
      return (b.daily_growth_rate || 0) - (a.daily_growth_rate || 0)
    }
    return 0
  })

  // 格式化数字显示，大于10000显示为xx.xk
  const formatNumber = (num: number) => {
    if (num >= 10000) {
      return (num / 10000).toFixed(1) + 'w'
    }
    return num
  }

  return (
    <div className="account-list-container">
      <div className="account-list-header">
        <Title level={4}>竞品账号监控</Title>
        <div className="account-list-actions">
          <Select 
            defaultValue="engagement" 
            style={{ width: 150, marginRight: 16 }} 
            onChange={handleSort}
          >
            <Option value="engagement">按互动率排序</Option>
            <Option value="followers">按粉丝数排序</Option>
            <Option value="growth">按增长率排序</Option>
          </Select>
          <Button 
            type="primary" 
            icon={<PlusOutlined />} 
            onClick={showModal}
          >
            添加监控账号
          </Button>
        </div>
      </div>

      {isLoading ? (
        <div className="loading-container">
          <Spin size="large" />
        </div>
      ) : sortedAccounts.length > 0 ? (
        <Row gutter={[16, 16]}>
          {sortedAccounts.map((account) => (
            <Col xs={24} sm={24} md={12} lg={8} xl={6} key={account.account_id}>
              <Badge.Ribbon text={account.daily_growth_rate > 0 ? '上涨' : '下降'} color={account.daily_growth_rate > 0 ? 'green' : 'red'}>
                <Card 
                  className="account-card"
                  actions={[
                    <Tooltip title="查看详情">
                      <LineChartOutlined key="detail" />
                    </Tooltip>,
                    <Tooltip title="设置预警">
                      <BellOutlined key="alert" />
                    </Tooltip>,
                    <Tooltip title="移除监控">
                      <DeleteOutlined
                        key="delete"
                        onClick={() => handleDeleteAccount(account.account_id)}
                      />
                    </Tooltip>,
                  ]}
                >
                  <div className="account-card-header">
                    <div className="account-avatar" style={{ backgroundImage: `url(${account.avatar_url || 'https://joeschmoe.io/api/v1/random'})` }} />
                    <div className="account-info">
                      <div className="account-name">{account.nickname}</div>
                      <div className="account-follow">
                        关注 <Text type="secondary">{formatNumber(account.following_count || 0)}</Text>
                      </div>
                    </div>
                    <Button
                      size="small"
                      type="primary"
                      ghost
                      onClick={() => navigate(`/accounts/${account.account_id}`)}
                    >
                      查看详情
                    </Button>
                  </div>
                  
                  <div className="account-stats">
                    <div className="stat-item">
                      <div className="stat-value">
                        {formatNumber(account.follower_count)}
                        {account.daily_growth_rate > 0 ? (
                          <ArrowUpOutlined className="trend-up" />
                        ) : (
                          <ArrowDownOutlined className="trend-down" />
                        )}
                      </div>
                      <div className="stat-label">粉丝数</div>
                    </div>
                    <div className="stat-item">
                      <div className="stat-value">
                        {account.engagement_rate?.toFixed(1)}%
                        {account.weekly_avg_engagement > account.engagement_rate ? (
                          <ArrowDownOutlined className="trend-down" />
                        ) : (
                          <ArrowUpOutlined className="trend-up" />
                        )}
                      </div>
                      <div className="stat-label">互动率</div>
                    </div>
                    <div className="stat-item">
                      <div className="stat-value">{account.content_frequency || 5}</div>
                      <div className="stat-label">发文/周</div>
                    </div>
                  </div>
                  
                  <div className="account-trend">
                    <div style={{
                      height: 60,
                      background: 'linear-gradient(90deg, #f0f0f0 0%, #e6f7ff 100%)',
                      borderRadius: 4,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#999'
                    }}>
                      趋势图表
                    </div>
                    <div className="trend-label">近7天粉丝趋势</div>
                  </div>
                </Card>
              </Badge.Ribbon>
            </Col>
          ))}
        </Row>
      ) : (
        <Empty
          description="暂无监控账号"
          image={Empty.PRESENTED_IMAGE_SIMPLE}
        >
          <Button type="primary" onClick={showModal}>添加监控账号</Button>
        </Empty>
      )}
      
      {/* 添加账号模态框 */}
      <Modal
        title="添加监控账号"
        open={isModalVisible}
        onCancel={() => {
          setIsModalVisible(false)
          addForm.resetFields()
        }}
        footer={null}
        width={600}
      >
        <Form
          form={addForm}
          layout="vertical"
          onFinish={handleAddAccount}
        >
          <Form.Item
            name="account_url"
            label="账号链接"
            rules={[
              { required: true, message: '请输入账号链接' },
              { pattern: /xiaohongshu\.com/, message: '请输入有效的小红书账号链接' }
            ]}
          >
            <Input
              placeholder="https://www.xiaohongshu.com/user/profile/..."
              autoComplete="off"
            />
          </Form.Item>

          <Form.Item
            name="nickname"
            label="账号昵称（可选）"
          >
            <Input placeholder="如不填写将自动获取" />
          </Form.Item>

          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={() => setIsModalVisible(false)}>
                取消
              </Button>
              <Button type="primary" htmlType="submit" loading={isLoading}>
                添加
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default AccountList; 