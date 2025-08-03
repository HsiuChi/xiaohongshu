import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Row, Col, Statistic, Button, Space, Typography, Avatar, Tag, Spin, Empty, Table, message } from 'antd'
import {
  ArrowLeftOutlined,
  UserOutlined,
  HeartOutlined,
  EyeOutlined,
  MessageOutlined,
  ShareAltOutlined,
  BulbOutlined,
  ReloadOutlined,
} from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'

import { RootState, AppDispatch } from '../../store'
import { fetchAccountDetailAsync } from '../../store/slices/accountsSlice'
import { accountsService } from '../../api/services/accountsService'
import AIAnalysisModal from '../../components/analysis/AIAnalysisModal'

const { Title, Text } = Typography

const AccountDetail: React.FC = () => {
  const { accountId } = useParams<{ accountId: string }>()
  const navigate = useNavigate()
  const dispatch = useDispatch<AppDispatch>()

  const { currentAccount, isLoading } = useSelector((state: RootState) => state.accounts)
  const [notes, setNotes] = useState<any[]>([])
  const [notesLoading, setNotesLoading] = useState(false)
  const [refreshing, setRefreshing] = useState(false)
  const [analysisModalVisible, setAnalysisModalVisible] = useState(false)
  const [selectedNote, setSelectedNote] = useState<{ noteId: string, title: string } | null>(null)

  const loadAccountNotes = async () => {
    if (!accountId) return

    setNotesLoading(true)
    try {
      const response = await accountsService.getAccountNotes(accountId, { limit: 20, sort_by: 'engagement_rate' })
      setNotes(response.data.data || [])
    } catch (error) {
      console.error('加载笔记失败:', error)
      message.error('加载笔记失败')
    } finally {
      setNotesLoading(false)
    }
  }

  const handleRefreshAccount = async () => {
    if (!accountId) return

    setRefreshing(true)
    try {
      await accountsService.refreshAccount(accountId)
      message.success('数据刷新成功')
      dispatch(fetchAccountDetailAsync(accountId))
    } catch (error) {
      console.error('刷新失败:', error)
      message.error('刷新失败')
    } finally {
      setRefreshing(false)
    }
  }

  const handleAnalyzeNote = (noteId: string, title: string) => {
    setSelectedNote({ noteId, title })
    setAnalysisModalVisible(true)
  }

  useEffect(() => {
    if (accountId) {
      dispatch(fetchAccountDetailAsync(accountId))
      loadAccountNotes()
    }
  }, [dispatch, accountId])

  if (isLoading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: 400 }}>
        <Spin size="large" />
      </div>
    )
  }

  if (!currentAccount) {
    return (
      <Empty
        description="账号不存在或已被删除"
        image={Empty.PRESENTED_IMAGE_SIMPLE}
      >
        <Button type="primary" onClick={() => navigate('/accounts')}>
          返回账号列表
        </Button>
      </Empty>
    )
  }

  return (
    <div>
      {/* 页面标题 */}
      <div style={{ marginBottom: 24 }}>
        <Space>
          <Button
            icon={<ArrowLeftOutlined />}
            onClick={() => navigate('/accounts')}
          >
            返回
          </Button>
          <Title level={2} style={{ margin: 0 }}>
            账号详情
          </Title>
        </Space>
      </div>

      {/* 账号基本信息 */}
      <Card style={{ marginBottom: 24 }}>
        <Row gutter={24} align="middle">
          <Col>
            <Avatar
              size={80}
              src={currentAccount.avatar_url}
              icon={<UserOutlined />}
            />
          </Col>
          <Col flex={1}>
            <Space direction="vertical" size="small">
              <Title level={3} style={{ margin: 0 }}>
                {currentAccount.nickname}
              </Title>
              <Text type="secondary">
                账号ID: {currentAccount.account_id}
              </Text>
              <Space>
                <Tag color={currentAccount.crawl_status === 'success' ? 'green' : 'orange'}>
                  {currentAccount.crawl_status === 'success' ? '数据正常' : '更新中'}
                </Tag>
                <Text type="secondary">
                  最后更新: {currentAccount.last_crawl_at ? new Date(currentAccount.last_crawl_at).toLocaleString() : '暂无'}
                </Text>
              </Space>
            </Space>
          </Col>
          <Col>
            <Space>
              <Button
                type="primary"
                icon={<ReloadOutlined />}
                loading={refreshing}
                onClick={handleRefreshAccount}
              >
                刷新数据
              </Button>
              <Button>
                设置预警
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 数据统计 */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="粉丝数"
              value={currentAccount.follower_count || 0}
              prefix={<UserOutlined />}
              formatter={(value) => `${Number(value).toLocaleString()}`}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="关注数"
              value={currentAccount.following_count || 0}
              formatter={(value) => `${Number(value).toLocaleString()}`}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="笔记数"
              value={currentAccount.notes_count || 0}
              formatter={(value) => `${Number(value).toLocaleString()}`}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="总点赞"
              value={currentAccount.total_likes || 0}
              prefix={<HeartOutlined />}
              formatter={(value) => `${Number(value).toLocaleString()}`}
            />
          </Card>
        </Col>
      </Row>

      {/* 笔记列表 */}
      <Card title="最新笔记" style={{ marginTop: 24 }}>
        <Table
          loading={notesLoading}
          dataSource={notes}
          rowKey="note_id"
          columns={[
            {
              title: '标题',
              dataIndex: 'title',
              key: 'title',
              ellipsis: true,
              render: (text: string) => (
                <Text style={{ maxWidth: 300 }} ellipsis={{ tooltip: text }}>
                  {text}
                </Text>
              )
            },
            {
              title: '类型',
              dataIndex: 'content_type',
              key: 'content_type',
              width: 80,
              render: (type: string) => (
                <Tag color={type === '视频' ? 'red' : type === '图文' ? 'blue' : 'green'}>
                  {type}
                </Tag>
              )
            },
            {
              title: '发布时间',
              dataIndex: 'publish_time',
              key: 'publish_time',
              width: 120,
              render: (time: string) => time ? new Date(time).toLocaleDateString() : '-'
            },
            {
              title: '浏览量',
              dataIndex: 'view_count',
              key: 'view_count',
              width: 100,
              render: (count: number) => count?.toLocaleString() || 0
            },
            {
              title: '点赞数',
              dataIndex: 'like_count',
              key: 'like_count',
              width: 100,
              render: (count: number) => count?.toLocaleString() || 0
            },
            {
              title: '评论数',
              dataIndex: 'comment_count',
              key: 'comment_count',
              width: 100,
              render: (count: number) => count?.toLocaleString() || 0
            },
            {
              title: '互动率',
              dataIndex: 'engagement_rate',
              key: 'engagement_rate',
              width: 100,
              sorter: (a: any, b: any) => (a.engagement_rate || 0) - (b.engagement_rate || 0),
              render: (rate: number) => (
                <Text style={{
                  color: rate > 0.05 ? '#52c41a' : rate > 0.02 ? '#faad14' : '#8c8c8c'
                }}>
                  {((rate || 0) * 100).toFixed(2)}%
                </Text>
              )
            },
            {
              title: '操作',
              key: 'actions',
              width: 120,
              render: (_, record: any) => (
                <Space>
                  <Button
                    type="primary"
                    size="small"
                    icon={<BulbOutlined />}
                    onClick={() => handleAnalyzeNote(record.note_id, record.title)}
                  >
                    AI分析
                  </Button>
                </Space>
              )
            }
          ]}
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 条记录`
          }}
        />
      </Card>

      {/* AI分析弹窗 */}
      {selectedNote && (
        <AIAnalysisModal
          visible={analysisModalVisible}
          onClose={() => {
            setAnalysisModalVisible(false)
            setSelectedNote(null)
          }}
          accountId={accountId!}
          noteId={selectedNote.noteId}
          noteTitle={selectedNote.title}
        />
      )}
    </div>
  )
}

export default AccountDetail