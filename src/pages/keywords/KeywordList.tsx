import React, { useEffect, useState } from 'react'
import {
  Card,
  Table,
  Button,
  Space,
  Tag,
  Modal,
  Form,
  Input,
  message,
  Popconfirm,
  Typography,
  Row,
  Col,
  Statistic,
  Progress,
} from 'antd'
import {
  PlusOutlined,
  DeleteOutlined,
  ReloadOutlined,
  RiseOutlined,
  FallOutlined,
  MinusOutlined,
  FireOutlined,
} from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { useSelector, useDispatch } from 'react-redux'
import type { ColumnsType } from 'antd/es/table'

import { RootState, AppDispatch } from '../../store'
import { fetchKeywordsAsync, addKeywordAsync, deleteKeywordAsync } from '../../store/slices/keywordsSlice'
import { Keyword } from '../../store/slices/keywordsSlice'

const { Title, Text } = Typography

interface AddKeywordForm {
  keyword: string
}

const KeywordList: React.FC = () => {
  const navigate = useNavigate()
  const dispatch = useDispatch<AppDispatch>()
  
  const { keywords, isLoading } = useSelector((state: RootState) => state.keywords)
  const [addModalVisible, setAddModalVisible] = useState(false)
  const [addForm] = Form.useForm()

  useEffect(() => {
    dispatch(fetchKeywordsAsync())
  }, [dispatch])

  const handleAddKeyword = async (values: AddKeywordForm) => {
    try {
      await dispatch(addKeywordAsync({
        keyword: values.keyword.trim(),
      })).unwrap()
      
      setAddModalVisible(false)
      addForm.resetFields()
      message.success('关键词添加成功')
      
      // 重新获取关键词列表
      dispatch(fetchKeywordsAsync())
    } catch (error) {
      // 错误已在slice中处理
    }
  }

  const handleDeleteKeyword = async (keywordId: number) => {
    try {
      await dispatch(deleteKeywordAsync(keywordId)).unwrap()
      message.success('关键词删除成功')
    } catch (error) {
      // 错误已在slice中处理
    }
  }

  const handleRefreshKeyword = (keywordId: number) => {
    message.info('正在刷新关键词数据...')
    // TODO: 实现刷新逻辑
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

  const columns: ColumnsType<Keyword> = [
    {
      title: '关键词',
      dataIndex: 'keyword',
      key: 'keyword',
      render: (keyword: string) => (
        <Text strong style={{ fontSize: 16 }}>
          {keyword}
        </Text>
      ),
    },
    {
      title: '热度分值',
      dataIndex: 'heat_score',
      key: 'heat_score',
      render: (score: number) => (
        <Space direction="vertical" style={{ width: '100%' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Text strong style={{ color: getHeatColor(score) }}>
              {score}
            </Text>
            <FireOutlined style={{ color: getHeatColor(score) }} />
          </div>
          <Progress
            percent={score}
            size="small"
            showInfo={false}
            strokeColor={getHeatColor(score)}
          />
        </Space>
      ),
      sorter: (a, b) => a.heat_score - b.heat_score,
    },
    {
      title: '趋势',
      dataIndex: 'trend_direction',
      key: 'trend_direction',
      render: (direction: string) => (
        <Space>
          {getTrendIcon(direction)}
          <Tag color={
            direction === 'up' ? 'red' : 
            direction === 'down' ? 'green' : 'default'
          }>
            {direction === 'up' ? '上升' : 
             direction === 'down' ? '下降' : '稳定'}
          </Tag>
        </Space>
      ),
      filters: [
        { text: '上升', value: 'up' },
        { text: '下降', value: 'down' },
        { text: '稳定', value: 'stable' },
      ],
      onFilter: (value, record) => record.trend_direction === value,
    },
    {
      title: '相关笔记',
      dataIndex: 'related_notes_count',
      key: 'related_notes_count',
      render: (count: number) => `${count?.toLocaleString() || 0} 篇`,
      sorter: (a, b) => a.related_notes_count - b.related_notes_count,
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date: string) => new Date(date).toLocaleDateString(),
    },
    {
      title: '最后更新',
      dataIndex: 'updated_at',
      key: 'updated_at',
      render: (date: string) => new Date(date).toLocaleString(),
    },
    {
      title: '操作',
      key: 'actions',
      render: (_, record) => (
        <Space>
          <Button
            type="text"
            onClick={() => navigate(`/keywords/${record.id}`)}
          >
            查看详情
          </Button>
          <Button
            type="text"
            icon={<ReloadOutlined />}
            onClick={() => handleRefreshKeyword(record.id)}
          >
            刷新
          </Button>
          <Popconfirm
            title="确定要删除这个关键词吗？"
            description="删除后将无法恢复相关数据"
            onConfirm={() => handleDeleteKeyword(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button
              type="text"
              danger
              icon={<DeleteOutlined />}
            >
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  // 计算统计数据
  const totalKeywords = keywords.length
  const hotKeywords = keywords.filter(k => k.heat_score >= 70).length
  const risingKeywords = keywords.filter(k => k.trend_direction === 'up').length
  const avgHeatScore = keywords.length > 0 
    ? keywords.reduce((sum, keyword) => sum + keyword.heat_score, 0) / keywords.length 
    : 0

  return (
    <div>
      {/* 页面标题和操作 */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <Title level={2} style={{ margin: 0 }}>
            关键词监测
          </Title>
          <Text type="secondary">
            监测热门关键词趋势和相关内容
          </Text>
        </div>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => setAddModalVisible(true)}
        >
          添加关键词
        </Button>
      </div>

      {/* 统计卡片 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="监测关键词"
              value={totalKeywords}
              prefix={<FireOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="热门关键词"
              value={hotKeywords}
              valueStyle={{ color: '#ff4d4f' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="上升趋势"
              value={risingKeywords}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="平均热度"
              value={avgHeatScore}
              precision={1}
              suffix="分"
            />
          </Card>
        </Col>
      </Row>

      {/* 关键词列表 */}
      <Card>
        <Table
          columns={columns}
          dataSource={keywords}
          rowKey="id"
          loading={isLoading}
          pagination={{
            total: keywords.length,
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 个关键词`,
          }}
        />
      </Card>

      {/* 添加关键词弹窗 */}
      <Modal
        title="添加关键词监测"
        open={addModalVisible}
        onCancel={() => {
          setAddModalVisible(false)
          addForm.resetFields()
        }}
        footer={null}
        width={500}
      >
        <Form
          form={addForm}
          layout="vertical"
          onFinish={handleAddKeyword}
        >
          <Form.Item
            name="keyword"
            label="关键词"
            rules={[
              { required: true, message: '请输入关键词' },
              { min: 1, max: 50, message: '关键词长度应在1-50个字符之间' }
            ]}
          >
            <Input
              placeholder="请输入要监测的关键词"
              autoComplete="off"
            />
          </Form.Item>

          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={() => setAddModalVisible(false)}>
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

export default KeywordList
