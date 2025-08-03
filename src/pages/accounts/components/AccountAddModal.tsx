import React, { useState } from 'react';
import { Modal, Form, Input, Button, Alert, Typography, Spin } from 'antd';
import { PlusOutlined, LinkOutlined } from '@ant-design/icons';
import { useDispatch } from 'react-redux';
import { addAccount } from '../../../store/slices/accountsSlice';

const { Text, Paragraph } = Typography;

interface AccountAddModalProps {
  visible: boolean;
  onClose: () => void;
}

const AccountAddModal: React.FC<AccountAddModalProps> = ({ visible, onClose }) => {
  const [form] = Form.useForm();
  const dispatch = useDispatch();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // 检查URL是否为有效的小红书账号URL
  const isValidXiaohongshuUrl = (url: string): boolean => {
    const xiaohongshuUrlPattern = /^https?:\/\/(www\.)?xiaohongshu\.com\/user\/profile\/([a-zA-Z0-9]+)/i;
    return xiaohongshuUrlPattern.test(url);
  };
  
  // 从URL提取账号ID
  const extractAccountId = (url: string): string => {
    const matches = url.match(/\/user\/profile\/([a-zA-Z0-9]+)/i);
    return matches ? matches[1] : '';
  };

  const handleSubmit = async () => {
    try {
      // 重置错误状态
      setError(null);
      
      // 表单验证
      const values = await form.validateFields();
      
      // 开始加载
      setLoading(true);
      
      // 处理账号URL，提取ID
      let accountUrl = values.account_url.trim();
      
      // 检查URL格式
      if (!isValidXiaohongshuUrl(accountUrl)) {
        setError('请输入有效的小红书账号链接，格式如: https://www.xiaohongshu.com/user/profile/1234567890');
        setLoading(false);
        return;
      }
      
      // 提取账号ID
      const accountId = extractAccountId(accountUrl);
      
      // 调用添加账号的action
      const result = await dispatch(addAccount({ account_url: accountUrl }));
      
      // 检查结果
      if (result.meta.requestStatus === 'fulfilled') {
        // 成功添加
        onClose();
        form.resetFields();
      } else {
        // 添加失败
        setError('添加账号失败，请稍后重试');
      }
    } catch (error) {
      console.error('添加账号出错:', error);
      setError('添加账号时发生错误，请重试');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      title="添加监控账号"
      open={visible}
      onCancel={onClose}
      footer={null}
      maskClosable={false}
      width={500}
    >
      <Paragraph>
        请输入要监控的小红书账号链接，系统将自动获取该账号的数据。
      </Paragraph>
      
      {error && (
        <Alert
          message={error}
          type="error"
          showIcon
          style={{ marginBottom: 16 }}
          closable
          onClose={() => setError(null)}
        />
      )}
      
      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
      >
        <Form.Item
          name="account_url"
          label="账号链接"
          rules={[
            { required: true, message: '请输入小红书账号链接' },
            { 
              validator: (_, value) => {
                if (!value || isValidXiaohongshuUrl(value)) {
                  return Promise.resolve();
                }
                return Promise.reject(new Error('请输入有效的小红书账号链接'));
              }
            }
          ]}
          extra="例如: https://www.xiaohongshu.com/user/profile/1234567890"
        >
          <Input 
            placeholder="请粘贴小红书账号主页链接" 
            prefix={<LinkOutlined />} 
            allowClear
          />
        </Form.Item>
        
        <div className="modal-footer">
          <Button onClick={onClose}>取消</Button>
          <Button 
            type="primary" 
            htmlType="submit"
            icon={<PlusOutlined />}
            loading={loading}
          >
            添加账号
          </Button>
        </div>
      </Form>
      
      <div className="tips">
        <Text type="secondary" strong>提示：</Text>
        <ul>
          <li>基础版最多可添加5个监控账号</li>
          <li>数据采集可能需要几分钟时间</li>
          <li>请确保账号链接格式正确</li>
        </ul>
      </div>
    </Modal>
  );
};

export default AccountAddModal; 