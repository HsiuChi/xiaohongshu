import React from 'react';
import { Layout } from 'antd';
import { Outlet } from 'react-router-dom';
import './AuthLayout.less';

const { Content } = Layout;

const AuthLayout: React.FC = () => {
  return (
    <Layout className="auth-layout">
      <Content>
        <div className="auth-content">
          <div className="auth-left">
            <div className="brand-showcase">
              <div className="brand-logo">
                <div style={{ fontSize: '48px', marginBottom: '16px' }}>📊</div>
              </div>
              <h1>小红书数据监控平台</h1>
              <p className="slogan">让每个创作者都能看懂数据</p>
              <div className="features">
                <div className="feature">
                  <div className="feature-icon">📊</div>
                  <div className="feature-text">实时监控账号数据变化</div>
                </div>
                <div className="feature">
                  <div className="feature-icon">🔍</div>
                  <div className="feature-text">追踪关键词热度趋势</div>
                </div>
                <div className="feature">
                  <div className="feature-icon">📈</div>
                  <div className="feature-text">智能分析内容表现</div>
                </div>
                <div className="feature">
                  <div className="feature-icon">⚡️</div>
                  <div className="feature-text">快速发现爆款内容</div>
                </div>
              </div>
            </div>
          </div>
          <div className="auth-right">
            <Outlet />
          </div>
        </div>
      </Content>
    </Layout>
  );
};

export default AuthLayout; 