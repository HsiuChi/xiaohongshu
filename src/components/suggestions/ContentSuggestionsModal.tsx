import React, { useState } from 'react'
import { Modal, Button, Typography, Space, Card, List, Tag, Spin, Alert, Divider } from 'antd'
import { BulbOutlined, RocketOutlined, StarOutlined, CopyOutlined } from '@ant-design/icons'
import { dashboardService, ContentSuggestion } from '../../api/services/dashboardService'

const { Title, Text, Paragraph } = Typography

interface ContentSuggestionsModalProps {
  visible: boolean
  onClose: () => void
}

const ContentSuggestionsModal: React.FC<ContentSuggestionsModalProps> = ({
  visible,
  onClose
}) => {
  const [loading, setLoading] = useState(false)
  const [suggestions, setSuggestions] = useState<ContentSuggestion | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleGenerate = async () => {
    setLoading(true)
    setError(null)
    
    try {
      const result = await dashboardService.generateContentSuggestions()
      setSuggestions(result)
    } catch (err: any) {
      setError(err.response?.data?.detail || '生成建议失败，请稍后重试')
    } finally {
      setLoading(false)
    }
  }

  const handleModalClose = () => {
    setSuggestions(null)
    setError(null)
    onClose()
  }

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text).then(() => {
      // 可以添加成功提示
    })
  }

  return (
    <Modal
      title={
        <Space>
          <RocketOutlined />
          AI内容建议
        </Space>
      }
      open={visible}
      onCancel={handleModalClose}
      width={900}
      footer={[
        <Button key="close" onClick={handleModalClose}>
          关闭
        </Button>,
        !suggestions && !loading && (
          <Button key="generate" type="primary" onClick={handleGenerate}>
            生成建议
          </Button>
        ),
        suggestions && (
          <Button key="regenerate" onClick={handleGenerate} loading={loading}>
            重新生成
          </Button>
        )
      ]}
    >
      <div style={{ maxHeight: '70vh', overflowY: 'auto' }}>
        {/* 加载状态 */}
        {loading && (
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <Spin size="large" />
            <br />
            <br />
            <Text type="secondary">AI正在为您生成个性化内容建议...</Text>
          </div>
        )}

        {/* 错误信息 */}
        {error && (
          <Alert
            message="生成失败"
            description={error}
            type="error"
            showIcon
            style={{ marginBottom: 16 }}
          />
        )}

        {/* 建议结果 */}
        {suggestions && (
          <div>
            {/* 使用的热门话题 */}
            <Card size="small" style={{ marginBottom: 16 }}>
              <Text strong>基于热门话题：</Text>
              <br />
              <Space wrap style={{ marginTop: 8 }}>
                {suggestions.trending_topics_used.map((topic, index) => (
                  <Tag key={index} color="blue">{topic}</Tag>
                ))}
              </Space>
            </Card>

            {/* 内容建议列表 */}
            <List
              dataSource={suggestions.suggestions}
              renderItem={(suggestion, index) => (
                <Card 
                  key={index}
                  style={{ marginBottom: 16 }}
                  title={
                    <Space>
                      <StarOutlined />
                      建议 {index + 1}
                    </Space>
                  }
                  extra={
                    <Button 
                      type="text" 
                      icon={<CopyOutlined />}
                      onClick={() => copyToClipboard(`${suggestion.title}\n\n${suggestion.key_points?.join('\n') || ''}`)}
                    >
                      复制
                    </Button>
                  }
                >
                  {/* 主题 */}
                  <div style={{ marginBottom: 12 }}>
                    <Text strong>内容主题：</Text>
                    <br />
                    <Text>{suggestion.theme}</Text>
                  </div>

                  {/* 标题建议 */}
                  {suggestion.title && (
                    <div style={{ marginBottom: 12 }}>
                      <Text strong>标题建议：</Text>
                      <br />
                      <Text copyable>{suggestion.title}</Text>
                    </div>
                  )}

                  {/* 内容要点 */}
                  {suggestion.key_points && suggestion.key_points.length > 0 && (
                    <div style={{ marginBottom: 12 }}>
                      <Text strong>内容要点：</Text>
                      <List
                        size="small"
                        dataSource={suggestion.key_points}
                        renderItem={(point, pointIndex) => (
                          <List.Item>
                            <Text>
                              {pointIndex + 1}. {point}
                            </Text>
                          </List.Item>
                        )}
                      />
                    </div>
                  )}

                  {/* 预期效果 */}
                  {suggestion.expected_result && (
                    <div>
                      <Text strong>预期效果：</Text>
                      <br />
                      <Text type="secondary">{suggestion.expected_result}</Text>
                    </div>
                  )}
                </Card>
              )}
            />

            {/* 生成时间 */}
            <div style={{ textAlign: 'center', marginTop: 16 }}>
              <Text type="secondary" style={{ fontSize: 12 }}>
                生成时间：{new Date(suggestions.generated_at).toLocaleString()}
              </Text>
            </div>
          </div>
        )}

        {/* 初始状态 */}
        {!loading && !error && !suggestions && (
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <RocketOutlined style={{ fontSize: 48, color: '#1890ff', marginBottom: 16 }} />
            <br />
            <Title level={4}>AI内容建议生成器</Title>
            <Paragraph type="secondary">
              基于当前热门话题和您的用户画像，
              <br />
              AI将为您生成5个具体的内容创作建议
            </Paragraph>
            
            <div style={{ textAlign: 'left', display: 'inline-block', marginTop: 16 }}>
              <Title level={5}>包含内容：</Title>
              <ul>
                <li>📝 内容主题定位</li>
                <li>🎯 吸引力标题建议</li>
                <li>📋 详细内容要点</li>
                <li>📈 预期传播效果</li>
                <li>🔥 结合热门话题</li>
              </ul>
            </div>

            <Alert
              message="温馨提示"
              description="AI建议仅供参考，请结合您的实际情况和品牌调性进行调整"
              type="info"
              showIcon
              style={{ marginTop: 24, textAlign: 'left' }}
            />
          </div>
        )}
      </div>
    </Modal>
  )
}

export default ContentSuggestionsModal
