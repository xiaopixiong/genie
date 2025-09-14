import React, { useState } from 'react';
import { Form, Input, Button, Card, Typography, message, Divider, Space } from 'antd';
import { UserOutlined, LockOutlined, WechatOutlined } from '@ant-design/icons';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import { LoginRequest } from '@/types/auth';

const { Title, Text } = Typography;

const Login: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  // 获取重定向路径
  const from = (location.state as any)?.from?.pathname || '/';

  const handleSubmit = async (values: LoginRequest) => {
    try {
      setLoading(true);
      await login(values);
      message.success('登录成功！');
      navigate(from, { replace: true });
    } catch (error: any) {
      const errorMessage = error?.response?.data?.error || error?.message || '登录失败，请重试';
      message.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const handleWeChatLogin = () => {
    message.info('微信登录功能开发中...');
    // TODO: 实现微信登录逻辑
  };

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        <div className="text-center">
          <Title level={2} className="text-gray-900">
            登录到 Genie
          </Title>
          <Text type="secondary" className="mt-2 text-sm">
            使用您的账号登录
          </Text>
        </div>

        <Card className="shadow-lg border-0">
          <Form
            form={form}
            name="login"
            onFinish={handleSubmit}
            layout="vertical"
            requiredMark={false}
            size="large"
          >
            <Form.Item
              name="username"
              label="用户名"
              rules={[
                { required: true, message: '请输入用户名' },
                { min: 3, message: '用户名至少3个字符' },
              ]}
            >
              <Input
                prefix={<UserOutlined className="text-gray-400" />}
                placeholder="请输入用户名"
                autoComplete="username"
              />
            </Form.Item>

            <Form.Item
              name="password"
              label="密码"
              rules={[
                { required: true, message: '请输入密码' },
                { min: 6, message: '密码至少6个字符' },
              ]}
            >
              <Input.Password
                prefix={<LockOutlined className="text-gray-400" />}
                placeholder="请输入密码"
                autoComplete="current-password"
              />
            </Form.Item>

            <Form.Item className="mb-4">
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                block
                size="large"
                className="h-22"
              >
                {loading ? '登录中...' : '登录'}
              </Button>
            </Form.Item>

            <Divider>
              <Text type="secondary" className="text-xs">
                或
              </Text>
            </Divider>

            <Form.Item className="mb-4">
              <Button
                icon={<WechatOutlined />}
                onClick={handleWeChatLogin}
                block
                size="large"
                className="h-22 border-green-400 text-green-600 hover:border-green-500 hover:text-green-700"
              >
                微信登录
              </Button>
            </Form.Item>

            <div className="text-center">
              <Space split={<Divider type="vertical" />}>
                <Link to="/forgot-password" className="text-sm text-blue-600 hover:text-blue-800">
                  忘记密码?
                </Link>
                <Link to="/register" className="text-sm text-blue-600 hover:text-blue-800">
                  注册账号
                </Link>
              </Space>
            </div>
          </Form>
        </Card>

        <div className="text-center">
          <Text type="secondary" className="text-xs">
            登录即表示您同意我们的{' '}
            <Link to="/terms" className="text-blue-600 hover:text-blue-800">
              服务条款
            </Link>{' '}
            和{' '}
            <Link to="/privacy" className="text-blue-600 hover:text-blue-800">
              隐私政策
            </Link>
          </Text>
        </div>
      </div>
    </div>
  );
};

export default Login;