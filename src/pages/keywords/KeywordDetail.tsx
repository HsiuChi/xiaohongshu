import React, { useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Row, Col, Statistic, Button, Space, Typography, Tag, Spin, Empty, Progress } from 'antd'
import {
  ArrowLeftOutlined,
  FireOutlined,
  RiseOutlined,
  FallOutlined,
  MinusOutlined,
  FileTextOutlined,
} from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'

import { RootState, AppDispatch } from '../../store'
import { fetchKeywordDetailAsync } from '../../store/slices/keywordsSlice'

const { Title, Text } = Typography

const KeywordDetail: React.FC = () => {
  const { keywordId } = useParams<{ keywordId: string }>()
  const navigate = useNavigate()
  const dispatch = useDispatch<AppDispatch>()
  
  const { currentKeyword, keywordNotes, isLoading } = useSelector((state: RootState) => state.keywords)

  useEffect(() => {
    if (keywordId) {
      dispatch(fetchKeywordDetailAsync(parseInt(keywordId)))
    }
  }, [dispatch, keywordId])

  if (isLoading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: 400 }}>
        <Spin size="large" />
      </div>
    )
  }

  if (!currentKeyword) {
    return (
      <Empty
        description="关键词不存在或已被删除"
        image={Empty.PRESENTED_IMAGE_SIMPLE}
      >
        <Button type="primary" onClick={() => navigate('/keywords')}>
          返回关键词列表
        </Button>
      </Empty>
    )
  }

  // 获取趋势图标
  const getTrendIcon = (direction: string) => {
    switch (direction) {
      case 'up':
        return <RiseOutlined style={{ color: '#ff4d4f' }} />
      case 'down':
        return <FallOutlined style={{ color: '#52c41a' }} />
      default:
        return <MinusOutlined style={{ color: '#8c8c8c' }} />
    }
  }

  // 获取热度颜色
  const getHeatColor = (score: number) => {
    if (score >= 80) return '#ff4d4f'
    if (score >= 60) return '#faad14'
    if (score >= 40) return '#1890ff'
    return '#52c41a'
  }

  return (
    <div>
      {/* 页面标题 */}
      <div style={{ marginBottom: 24 }}>
        <Space>
          <Button
            icon={<ArrowLeftOutlined />}
            onClick={() => navigate('/keywords')}
          >
            返回
          </Button>
          <Title level={2} style={{ margin: 0 }}>
            关键词详情
          </Title>
        </Space>
      </div>

      {/* 关键词基本信息 */}
      <Card style={{ marginBottom: 24 }}>
        <Row gutter={24} align="middle">
          <Col>
            <div style={{
              width: 80,
              height: 80,
              borderRadius: '50%',
              background: `linear-gradient(135deg, ${getHeatColor(currentKeyword.heat_score)}, ${getHeatColor(currentKeyword.heat_score)}80)`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'white',
              fontSize: 24,
            }}>
              <FireOutlined />
            </div>
          </Col>
          <Col flex={1}>
            <Space direction="vertical" size="small">
              <Title level={3} style={{ margin: 0 }}>
                {currentKeyword.keyword}
              </Title>
              <Space>
                <Tag color={
                  currentKeyword.trend_direction === 'up' ? 'red' : 
                  currentKeyword.trend_direction === 'down' ? 'green' : 'default'
                }>
                  {getTrendIcon(currentKeyword.trend_direction)}
                  {currentKeyword.trend_direction === 'up' ? '上升趋势' : 
                   currentKeyword.trend_direction === 'down' ? '下降趋势' : '稳定'}
                </Tag>
                <Text type="secondary">
                  创建时间: {new Date(currentKeyword.created_at).toLocaleDateString()}
                </Text>
              </Space>
              <Text type="secondary">
                最后更新: {new Date(currentKeyword.updated_at).toLocaleString()}
              </Text>
            </Space>
          </Col>
          <Col>
            <Space>
              <Button type="primary">
                刷新数据
              </Button>
              <Button>
                设置预警
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 热度统计 */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Space direction="vertical" style={{ width: '100%' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Text>热度分值</Text>
                <FireOutlined style={{ color: getHeatColor(currentKeyword.heat_score) }} />
              </div>
              <div>
                <Text strong style={{ fontSize: 24, color: getHeatColor(currentKeyword.heat_score) }}>
                  {currentKeyword.heat_score}
                </Text>
                <Text type="secondary" style={{ marginLeft: 8 }}>/ 100</Text>
              </div>
              <Progress
                percent={currentKeyword.heat_score}
                size="small"
                showInfo={false}
                strokeColor={getHeatColor(currentKeyword.heat_score)}
              />
            </Space>
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="相关笔记数"
              value={currentKeyword.related_notes_count || 0}
              prefix={<FileTextOutlined />}
              formatter={(value) => `${Number(value).toLocaleString()}`}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="趋势方向"
              value={
                currentKeyword.trend_direction === 'up' ? '上升' : 
                currentKeyword.trend_direction === 'down' ? '下降' : '稳定'
              }
              prefix={getTrendIcon(currentKeyword.trend_direction)}
              valueStyle={{
                color: currentKeyword.trend_direction === 'up' ? '#ff4d4f' : 
                       currentKeyword.trend_direction === 'down' ? '#52c41a' : '#8c8c8c'
              }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="监测天数"
              value={Math.ceil((new Date().getTime() - new Date(currentKeyword.created_at).getTime()) / (1000 * 60 * 60 * 24))}
              suffix="天"
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        {/* 热度趋势 */}
        <Col xs={24} lg={12}>
          <Card title="热度趋势" style={{ height: 400 }}>
            <div style={{
              height: 300,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              background: '#fafafa',
              borderRadius: 4,
              color: '#999'
            }}>
              热度趋势图表（待实现）
            </div>
          </Card>
        </Col>

        {/* 相关热门笔记 */}
        <Col xs={24} lg={12}>
          <Card title="相关热门笔记" style={{ height: 400 }}>
            {keywordNotes.length > 0 ? (
              <div style={{
                height: 300,
                overflowY: 'auto'
              }}>
                {keywordNotes.map((note, index) => (
                  <Card
                    key={note.note_id}
                    size="small"
                    style={{ marginBottom: 8 }}
                    hoverable
                  >
                    <Space direction="vertical" style={{ width: '100%' }}>
                      <Text strong ellipsis>
                        {note.title || '无标题'}
                      </Text>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          {note.author_nickname}
                        </Text>
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          热度: {note.engagement_score}
                        </Text>
                      </div>
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        {new Date(note.publish_time).toLocaleDateString()}
                      </Text>
                    </Space>
                  </Card>
                ))}
              </div>
            ) : (
              <div style={{
                height: 300,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: '#fafafa',
                borderRadius: 4,
                color: '#999'
              }}>
                暂无相关笔记数据
              </div>
            )}
          </Card>
        </Col>
      </Row>

      {/* 数据分析 */}
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24}>
          <Card title="数据分析">
            <Row gutter={[16, 16]}>
              <Col xs={24} md={8}>
                <Card size="small">
                  <Statistic
                    title="热度等级"
                    value={
                      currentKeyword.heat_score >= 80 ? '极热' :
                      currentKeyword.heat_score >= 60 ? '很热' :
                      currentKeyword.heat_score >= 40 ? '较热' : '一般'
                    }
                    valueStyle={{ color: getHeatColor(currentKeyword.heat_score) }}
                  />
                </Card>
              </Col>
              <Col xs={24} md={8}>
                <Card size="small">
                  <Statistic
                    title="竞争激烈程度"
                    value={
                      currentKeyword.related_notes_count > 1000 ? '激烈' :
                      currentKeyword.related_notes_count > 500 ? '中等' : '较低'
                    }
                  />
                </Card>
              </Col>
              <Col xs={24} md={8}>
                <Card size="small">
                  <Statistic
                    title="推荐指数"
                    value={Math.min(5, Math.ceil(currentKeyword.heat_score / 20))}
                    suffix="/ 5"
                  />
                </Card>
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default KeywordDetail
