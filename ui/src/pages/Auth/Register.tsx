import React, { useState } from 'react';
import { Form, Input, Button, Card, Typography, message, Divider, Space } from 'antd';
import { UserOutlined, LockOutlined, MailOutlined, PhoneOutlined, WechatOutlined } from '@ant-design/icons';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import { RegisterRequest } from '@/types/auth';

const { Title, Text } = Typography;

const Register: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (values: RegisterRequest) => {
    try {
      setLoading(true);
      await register(values);
      message.success('注册成功！');
      navigate('/');
    } catch (error: any) {
      const errorMessage = error?.response?.data?.error || error?.message || '注册失败，请重试';
      message.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const handleWeChatRegister = () => {
    message.info('微信注册功能开发中...');
    // TODO: 实现微信注册逻辑
  };

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        <div className="text-center">
          <Title level={2} className="text-gray-900">
            注册 Genie 账号
          </Title>
          <Text type="secondary" className="mt-2 text-sm">
            创建您的专属账号
          </Text>
        </div>

        <Card className="shadow-lg border-0">
          <Form
            form={form}
            name="register"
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
                { max: 20, message: '用户名最多20个字符' },
                { pattern: /^[a-zA-Z0-9_]+$/, message: '用户名只能包含字母、数字和下划线' },
              ]}
            >
              <Input
                prefix={<UserOutlined className="text-gray-400" />}
                placeholder="请输入用户名"
                autoComplete="username"
              />
            </Form.Item>

            <Form.Item
              name="nickname"
              label="昵称"
              rules={[
                { max: 50, message: '昵称最多50个字符' },
              ]}
            >
              <Input
                prefix={<UserOutlined className="text-gray-400" />}
                placeholder="请输入昵称（可选）"
              />
            </Form.Item>

            <Form.Item
              name="email"
              label="邮箱"
              rules={[
                { type: 'email', message: '请输入有效的邮箱地址' },
              ]}
            >
              <Input
                prefix={<MailOutlined className="text-gray-400" />}
                placeholder="请输入邮箱（可选）"
                autoComplete="email"
              />
            </Form.Item>

            <Form.Item
              name="phone"
              label="手机号"
              rules={[
                { pattern: /^1[3-9]\d{9}$/, message: '请输入有效的手机号码' },
              ]}
            >
              <Input
                prefix={<PhoneOutlined className="text-gray-400" />}
                placeholder="请输入手机号（可选）"
                autoComplete="tel"
              />
            </Form.Item>

            <Form.Item
              name="password"
              label="密码"
              rules={[
                { required: true, message: '请输入密码' },
                { min: 6, message: '密码至少6个字符' },
                { max: 20, message: '密码最多20个字符' },
              ]}
            >
              <Input.Password
                prefix={<LockOutlined className="text-gray-400" />}
                placeholder="请输入密码"
                autoComplete="new-password"
              />
            </Form.Item>

            <Form.Item
              name="confirmPassword"
              label="确认密码"
              dependencies={['password']}
              rules={[
                { required: true, message: '请确认密码' },
                ({ getFieldValue }) => ({
                  validator(_, value) {
                    if (!value || getFieldValue('password') === value) {
                      return Promise.resolve();
                    }
                    return Promise.reject(new Error('两次输入的密码不一致'));
                  },
                }),
              ]}
            >
              <Input.Password
                prefix={<LockOutlined className="text-gray-400" />}
                placeholder="请再次输入密码"
                autoComplete="new-password"
              />
            </Form.Item>

            <Form.Item className="mb-4">
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                block
                size="large"
                className="h-12"
              >
                {loading ? '注册中...' : '注册'}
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
                onClick={handleWeChatRegister}
                block
                size="large"
                className="h-12 border-green-400 text-green-600 hover:border-green-500 hover:text-green-700"
              >
                微信注册
              </Button>
            </Form.Item>

            <div className="text-center">
              <Text type="secondary" className="text-sm">
                已有账号？{' '}
                <Link to="/login" className="text-blue-600 hover:text-blue-800">
                  立即登录
                </Link>
              </Text>
            </div>
          </Form>
        </Card>

        <div className="text-center">
          <Text type="secondary" className="text-xs">
            注册即表示您同意我们的{' '}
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

export default Register;