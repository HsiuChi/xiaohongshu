import React, { useEffect, useState } from 'react'
import { Row, Col, Card, Statistic, Button, Space, Typography, List, Avatar, Tag, Progress, Alert, Spin, Badge, Tooltip } from 'antd'
import {
  UserOutlined,
  TagOutlined,
  EyeOutlined,
  HeartOutlined,
  PlusOutlined,
  RiseOutlined,
  FallOutlined,
  MinusOutlined,
  BulbOutlined,
  RocketOutlined,
  StarOutlined,
  ClockCircleOutlined,
  ReloadOutlined,
  ThunderboltOutlined
} from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { useSelector } from 'react-redux'

import { RootState } from '../../store'
import { dashboardService, DashboardOverview, Recommendation } from '../../api/services/dashboardService'
import ContentSuggestionsModal from '../../components/suggestions/ContentSuggestionsModal'

const { Title, Text } = Typography

const Dashboard: React.FC = () => {
  const navigate = useNavigate()
  const { user } = useSelector((state: RootState) => state.auth)

  const [overview, setOverview] = useState<DashboardOverview | null>(null)
  const [recommendations, setRecommendations] = useState<Recommendation | null>(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [contentSuggestionsVisible, setContentSuggestionsVisible] = useState(false)

  const loadDashboardData = async () => {
    try {
      setLoading(true)
      const [overviewData, recommendationsData] = await Promise.all([
        dashboardService.getOverview(),
        dashboardService.getRecommendations()
      ])
      setOverview(overviewData)
      setRecommendations(recommendationsData)
    } catch (error) {
      console.error('加载仪表盘数据失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleRefresh = async () => {
    setRefreshing(true)
    await loadDashboardData()
    setRefreshing(false)
  }

  useEffect(() => {
    loadDashboardData()
  }, [])

  // 获取优先级颜色
  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high': return '#ff4d4f'
      case 'medium': return '#faad14'
      case 'low': return '#52c41a'
      default: return '#8c8c8c'
    }
  }

  // 获取优先级标签
  const getPriorityTag = (priority: string) => {
    const colors = { high: 'red', medium: 'orange', low: 'green' }
    const labels = { high: '高', medium: '中', low: '低' }
    return <Tag color={colors[priority as keyof typeof colors]}>{labels[priority as keyof typeof labels]}</Tag>
  }

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '60vh' }}>
        <Spin size="large" />
      </div>
    )
  }

  return (
    <div>
      {/* 页面标题 */}
      <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <Title level={2} style={{ margin: 0 }}>
            欢迎回来，{user?.username}
          </Title>
          <Text type="secondary">
            智能数据洞察，助力内容增长
          </Text>
        </div>
        <Space>
          <Button
            icon={<BulbOutlined />}
            onClick={() => setContentSuggestionsVisible(true)}
          >
            AI内容建议
          </Button>
          <Button
            icon={<ReloadOutlined />}
            loading={refreshing}
            onClick={handleRefresh}
          >
            刷新数据
          </Button>
        </Space>
      </div>

      {/* 核心统计卡片 */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="监控账号"
              value={overview?.summary.total_accounts || 0}
              prefix={<UserOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="总粉丝数"
              value={overview?.summary.total_followers || 0}
              prefix={<HeartOutlined />}
              formatter={(value) => `${Number(value).toLocaleString()}`}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="平均互动率"
              value={(overview?.summary.avg_engagement_rate || 0) * 100}
              prefix={<RiseOutlined />}
              suffix="%"
              precision={2}
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="活跃度分数"
              value={overview?.summary.user_activity_score || 0}
              prefix={<ThunderboltOutlined />}
              suffix="/100"
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        {/* 今日行动建议 */}
        <Col xs={24} lg={8}>
          <Card
            title={
              <Space>
                <BulbOutlined />
                今日行动建议
                {recommendations?.action_items && recommendations.action_items.length > 0 && (
                  <Badge count={recommendations.action_items.length} />
                )}
              </Space>
            }
            style={{ height: 400 }}
          >
            <List
              dataSource={recommendations?.action_items || []}
              renderItem={(item) => (
                <List.Item>
                  <List.Item.Meta
                    avatar={
                      <Avatar
                        icon={
                          item.type === 'add_competitors' ? <UserOutlined /> :
                          item.type === 'update_data' ? <ReloadOutlined /> :
                          item.type === 'analyze_viral_content' ? <StarOutlined /> :
                          <ClockCircleOutlined />
                        }
                        style={{
                          backgroundColor: getPriorityColor(item.priority),
                          color: 'white'
                        }}
                      />
                    }
                    title={
                      <Space>
                        <Text strong>{item.title}</Text>
                        {getPriorityTag(item.priority)}
                      </Space>
                    }
                    description={
                      <div>
                        <Text type="secondary">{item.description}</Text>
                        <br />
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          <ClockCircleOutlined /> 预计用时: {item.estimated_time}
                        </Text>
                      </div>
                    }
                  />
                </List.Item>
              )}
            />
            {(!recommendations?.action_items || recommendations.action_items.length === 0) && (
              <div style={{ textAlign: 'center', padding: '40px 0' }}>
                <Text type="secondary">暂无待办事项</Text>
                <br />
                <Text type="secondary" style={{ fontSize: 12 }}>
                  系统会根据您的使用情况智能推荐
                </Text>
              </div>
            )}
          </Card>
        </Col>

        {/* 竞品推荐 */}
        <Col xs={24} lg={8}>
          <Card
            title={
              <Space>
                <RocketOutlined />
                竞品推荐
              </Space>
            }
            style={{ height: 400 }}
            extra={
              <Button
                type="link"
                size="small"
                onClick={() => navigate('/accounts')}
              >
                查看更多
              </Button>
            }
          >
            <List
              dataSource={recommendations?.competitor_suggestions?.slice(0, 3) || []}
              renderItem={(suggestion) => (
                <List.Item
                  actions={[
                    <Button
                      type="primary"
                      size="small"
                      onClick={() => {
                        dashboardService.acceptCompetitorSuggestion(suggestion.account_id)
                        navigate('/accounts')
                      }}
                    >
                      添加监控
                    </Button>
                  ]}
                >
                  <List.Item.Meta
                    avatar={
                      <Avatar
                        src={suggestion.avatar_url}
                        icon={<UserOutlined />}
                      />
                    }
                    title={
                      <Space>
                        <Text strong>{suggestion.nickname}</Text>
                        <Tag color="blue">{suggestion.category}</Tag>
                      </Space>
                    }
                    description={
                      <div>
                        <Text type="secondary">
                          粉丝: {suggestion.follower_count?.toLocaleString()} |
                          互动率: {(suggestion.avg_engagement_rate * 100).toFixed(2)}%
                        </Text>
                        <br />
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          {suggestion.recommendation_reason}
                        </Text>
                      </div>
                    }
                  />
                </List.Item>
              )}
            />
            {(!recommendations?.competitor_suggestions || recommendations.competitor_suggestions.length === 0) && (
              <div style={{ textAlign: 'center', padding: '40px 0' }}>
                <Text type="secondary">暂无推荐</Text>
                <br />
                <Button type="link" onClick={() => navigate('/accounts')}>
                  手动添加账号
                </Button>
              </div>
            )}
          </Card>
        </Col>

        {/* 热门话题 */}
        <Col xs={24} lg={8}>
          <Card
            title={
              <Space>
                <TagOutlined />
                热门话题
              </Space>
            }
            style={{ height: 400 }}
            extra={
              <Button
                type="link"
                size="small"
                onClick={() => navigate('/keywords')}
              >
                查看更多
              </Button>
            }
          >
            <List
              dataSource={recommendations?.trending_topics?.slice(0, 4) || []}
              renderItem={(topic) => (
                <List.Item>
                  <List.Item.Meta
                    title={
                      <Space>
                        <Text strong>{topic.keyword}</Text>
                        <Tag color={
                          topic.trend_direction === '上升' ? 'red' :
                          topic.trend_direction === '下降' ? 'green' : 'default'
                        }>
                          {topic.trend_direction}
                        </Tag>
                      </Space>
                    }
                    description={
                      <div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                          <Text type="secondary">热度分值</Text>
                          <Text strong>{topic.heat_score}</Text>
                        </div>
                        <Progress
                          percent={topic.heat_score}
                          size="small"
                          showInfo={false}
                          strokeColor={topic.heat_score > 70 ? '#ff4d4f' : topic.heat_score > 40 ? '#faad14' : '#52c41a'}
                        />
                        <Tooltip title={topic.suggested_angle}>
                          <Text type="secondary" style={{ fontSize: 12 }}>
                            建议角度: {topic.suggested_angle}
                          </Text>
                        </Tooltip>
                      </div>
                    }
                  />
                </List.Item>
              )}
            />
            {(!recommendations?.trending_topics || recommendations.trending_topics.length === 0) && (
              <div style={{ textAlign: 'center', padding: '40px 0' }}>
                <Text type="secondary">暂无热门话题</Text>
                <br />
                <Button type="link" onClick={() => navigate('/keywords')}>
                  添加关键词监测
                </Button>
              </div>
            )}
          </Card>
        </Col>
      </Row>

      {/* 内容机会提醒 */}
      {recommendations?.content_opportunities && recommendations.content_opportunities.length > 0 && (
        <Row gutter={[16, 16]} style={{ marginTop: 24 }}>
          <Col span={24}>
            <Alert
              message="发现内容机会"
              description={
                <Space direction="vertical" style={{ width: '100%' }}>
                  {recommendations.content_opportunities.slice(0, 2).map((opportunity, index) => (
                    <div key={index}>
                      <Space>
                        <Text strong>{opportunity.title}</Text>
                        {getPriorityTag(opportunity.priority)}
                      </Space>
                      <br />
                      <Text type="secondary">{opportunity.description}</Text>
                    </div>
                  ))}
                </Space>
              }
              type="info"
              showIcon
              action={
                <Button size="small" type="primary">
                  查看详情
                </Button>
              }
            />
          </Col>
        </Row>
      )}

      {/* AI内容建议弹窗 */}
      <ContentSuggestionsModal
        visible={contentSuggestionsVisible}
        onClose={() => setContentSuggestionsVisible(false)}
      />
    </div>
  )
}

export default Dashboard
