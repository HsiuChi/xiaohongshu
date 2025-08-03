import React, { useState } from 'react'
import { Modal, Button, Typography, Space, Tag, List, Card, Spin, Alert, Divider } from 'antd'
import { BulbOutlined, StarOutlined, TrophyOutlined, CloseOutlined } from '@ant-design/icons'
import { accountsService } from '../../api/services/accountsService'

const { Title, Text, Paragraph } = Typography

interface AIAnalysisModalProps {
  visible: boolean
  onClose: () => void
  accountId: string
  noteId: string
  noteTitle: string
}

interface AnalysisResult {
  analysis_type: string
  raw_analysis: string
  structured_suggestions: {
    category: string
    suggestion: string
    priority: number
  }[]
  confidence_score: number
  created_at: string
}

const AIAnalysisModal: React.FC<AIAnalysisModalProps> = ({
  visible,
  onClose,
  accountId,
  noteId,
  noteTitle
}) => {
  const [loading, setLoading] = useState(false)
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleAnalyze = async () => {
    setLoading(true)
    setError(null)
    
    try {
      const response = await accountsService.analyzeNote(accountId, noteId)
      if (response.data.status === 'success') {
        setAnalysisResult(response.data.data)
      } else {
        setError(response.data.message || '分析失败')
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || '分析失败，请稍后重试')
    } finally {
      setLoading(false)
    }
  }

  const handleModalClose = () => {
    setAnalysisResult(null)
    setError(null)
    onClose()
  }

  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return '#52c41a'
    if (score >= 0.6) return '#faad14'
    return '#ff4d4f'
  }

  const getConfidenceText = (score: number) => {
    if (score >= 0.8) return '高'
    if (score >= 0.6) return '中'
    return '低'
  }

  return (
    <Modal
      title={
        <Space>
          <BulbOutlined />
          AI内容分析
        </Space>
      }
      open={visible}
      onCancel={handleModalClose}
      width={800}
      footer={[
        <Button key="close" onClick={handleModalClose}>
          关闭
        </Button>,
        !analysisResult && !loading && (
          <Button key="analyze" type="primary" onClick={handleAnalyze}>
            开始分析
          </Button>
        )
      ]}
    >
      <div style={{ maxHeight: '70vh', overflowY: 'auto' }}>
        {/* 笔记信息 */}
        <Card size="small" style={{ marginBottom: 16 }}>
          <Text strong>分析笔记：</Text>
          <br />
          <Text>{noteTitle}</Text>
        </Card>

        {/* 加载状态 */}
        {loading && (
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <Spin size="large" />
            <br />
            <br />
            <Text type="secondary">AI正在分析中，请稍候...</Text>
          </div>
        )}

        {/* 错误信息 */}
        {error && (
          <Alert
            message="分析失败"
            description={error}
            type="error"
            showIcon
            style={{ marginBottom: 16 }}
          />
        )}

        {/* 分析结果 */}
        {analysisResult && (
          <div>
            {/* 置信度 */}
            <Card size="small" style={{ marginBottom: 16 }}>
              <Space>
                <Text strong>分析置信度：</Text>
                <Tag color={getConfidenceColor(analysisResult.confidence_score)}>
                  {getConfidenceText(analysisResult.confidence_score)} 
                  ({(analysisResult.confidence_score * 100).toFixed(0)}%)
                </Tag>
              </Space>
            </Card>

            {/* AI原始分析 */}
            <Card 
              title={
                <Space>
                  <StarOutlined />
                  AI分析洞察
                </Space>
              }
              size="small" 
              style={{ marginBottom: 16 }}
            >
              <Paragraph>
                {analysisResult.raw_analysis}
              </Paragraph>
            </Card>

            {/* 结构化建议 */}
            {analysisResult.structured_suggestions && analysisResult.structured_suggestions.length > 0 && (
              <Card 
                title={
                  <Space>
                    <TrophyOutlined />
                    改进建议
                  </Space>
                }
                size="small"
              >
                <List
                  dataSource={analysisResult.structured_suggestions}
                  renderItem={(suggestion, index) => (
                    <List.Item>
                      <List.Item.Meta
                        avatar={
                          <div style={{
                            width: 24,
                            height: 24,
                            borderRadius: '50%',
                            backgroundColor: '#1890ff',
                            color: 'white',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            fontSize: 12,
                            fontWeight: 'bold'
                          }}>
                            {index + 1}
                          </div>
                        }
                        title={
                          <Space>
                            <Text strong>{suggestion.category}</Text>
                            <Tag color="blue">优先级 {suggestion.priority}</Tag>
                          </Space>
                        }
                        description={suggestion.suggestion}
                      />
                    </List.Item>
                  )}
                />
              </Card>
            )}

            {/* 分析时间 */}
            <div style={{ textAlign: 'center', marginTop: 16 }}>
              <Text type="secondary" style={{ fontSize: 12 }}>
                分析时间：{new Date(analysisResult.created_at).toLocaleString()}
              </Text>
            </div>
          </div>
        )}

        {/* 初始状态 */}
        {!loading && !error && !analysisResult && (
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <BulbOutlined style={{ fontSize: 48, color: '#1890ff', marginBottom: 16 }} />
            <br />
            <Title level={4}>AI内容分析</Title>
            <Paragraph type="secondary">
              使用AI技术深度分析这条笔记的成功要素，
              <br />
              为您提供专业的内容优化建议
            </Paragraph>
            <ul style={{ textAlign: 'left', display: 'inline-block', marginTop: 16 }}>
              <li>分析标题吸引力</li>
              <li>解读内容结构优势</li>
              <li>识别情感触发点</li>
              <li>提供具体改进建议</li>
            </ul>
          </div>
        )}
      </div>
    </Modal>
  )
}

export default AIAnalysisModal
