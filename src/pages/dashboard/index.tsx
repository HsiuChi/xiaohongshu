import React from 'react';
import { Card, Row, Col, Statistic, Button, Typography, List, Avatar } from 'antd';
import { ArrowUpOutlined, ArrowDownOutlined, EyeOutlined, LikeOutlined, CommentOutlined } from '@ant-design/icons';
import { TrendChart, PieChart } from '../../components/charts';
import './Dashboard.less';

const { Title, Text } = Typography;

const Dashboard: React.FC = () => {
  // 模拟数据
  const trendData = [
    { date: '周一', value: 8500 },
    { date: '周二', value: 9200 },
    { date: '周三', value: 11000 },
    { date: '周四', value: 10500 },
    { date: '周五', value: 14200 },
    { date: '周六', value: 16800 },
    { date: '周日', value: 18000 },
  ];

  const contentTypeData = [
    { name: '视频', value: 45 },
    { name: '图文', value: 32 },
    { name: '直播', value: 15 },
    { name: '其他', value: 8 },
  ];

  const hotAccounts = [
    { name: '时尚穿搭小红人', followerCount: '120.5w', growth: 2.5 },
    { name: '美食探店达人', followerCount: '89.2w', growth: 1.8 },
    { name: '生活方式博主', followerCount: '67.8w', growth: -0.5 },
    { name: '化妆技巧分享', followerCount: '45.3w', growth: 3.2 },
  ];

  const hotKeywords = [
    { keyword: '穿搭', heatScore: 98, trending: 'up' },
    { keyword: '减脂餐', heatScore: 95, trending: 'up' },
    { keyword: '夏日防晒', heatScore: 92, trending: 'down' },
    { keyword: '咖啡店', heatScore: 88, trending: 'up' },
    { keyword: '小红书种草', heatScore: 85, trending: 'down' },
  ];

  return (
    <div className="dashboard-page">
      <div className="page-header">
        <Title level={4}>仪表板</Title>
        <Button type="primary">刷新数据</Button>
      </div>

      {/* 数据概览卡片 */}
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="监控账号"
              value={12}
              suffix="个"
              valueStyle={{ color: '#1890ff' }}
            />
            <div className="stat-footer">
              <Text type="secondary">较上周增加2个</Text>
            </div>
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="关键词监测"
              value={8}
              suffix="个"
              valueStyle={{ color: '#52c41a' }}
            />
            <div className="stat-footer">
              <Text type="secondary">活跃监控中</Text>
            </div>
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="今日爆文"
              value={3}
              suffix="篇"
              valueStyle={{ color: '#ff4d4f' }}
            />
            <div className="stat-footer">
              <Text type="secondary">互动率超过5%</Text>
            </div>
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="预警提醒"
              value={2}
              suffix="条"
              valueStyle={{ color: '#faad14' }}
            />
            <div className="stat-footer">
              <Text type="secondary">需要关注</Text>
            </div>
          </Card>
        </Col>
      </Row>

      {/* 图表区域 */}
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} lg={16}>
          <Card title="浏览量趋势">
            <TrendChart
              data={trendData}
              height={300}
              title="近7天浏览量趋势"
            />
          </Card>
        </Col>
        <Col xs={24} lg={8}>
          <Card title="内容类型分布">
            <PieChart
              data={contentTypeData}
              height={300}
              doughnut={true}
            />
          </Card>
        </Col>
      </Row>

      {/* 列表区域 */}
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} sm={12}>
          <Card title="热门账号">
            <List
              itemLayout="horizontal"
              dataSource={hotAccounts}
              renderItem={(item) => (
                <List.Item>
                  <List.Item.Meta
                    avatar={<Avatar src={`https://joeschmoe.io/api/v1/${item.name}`} />}
                    title={item.name}
                    description={`粉丝数: ${item.followerCount}`}
                  />
                  <div className="trend-tag">
                    {item.growth > 0 ? (
                      <span className="up"><ArrowUpOutlined /> {item.growth}%</span>
                    ) : (
                      <span className="down"><ArrowDownOutlined /> {Math.abs(item.growth)}%</span>
                    )}
                  </div>
                </List.Item>
              )}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12}>
          <Card title="热门关键词">
            <List
              itemLayout="horizontal"
              dataSource={hotKeywords}
              renderItem={(item) => (
                <List.Item>
                  <List.Item.Meta
                    title={`#${item.keyword}`}
                    description={`热度值: ${item.heatScore}`}
                  />
                  <div className="trend-tag">
                    {item.trending === 'up' ? (
                      <span className="up"><ArrowUpOutlined /> 上升</span>
                    ) : (
                      <span className="down"><ArrowDownOutlined /> 下降</span>
                    )}
                  </div>
                </List.Item>
              )}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard; 