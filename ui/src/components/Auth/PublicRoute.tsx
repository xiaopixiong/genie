import React from 'react';
import { Navigate } from 'react-router-dom';
import { Spin } from 'antd';
import { useAuth } from '@/contexts/AuthContext';

interface PublicRouteProps {
  children: React.ReactNode;
}

const PublicRoute: React.FC<PublicRouteProps> = ({ children }) => {
  const { authState } = useAuth();

  // 显示加载中状态
  if (authState.loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <Spin size="large" tip="加载中..." />
      </div>
    );
  }

  // 已登录时重定向到首页
  if (authState.isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  // 未登录，渲染子组件（登录/注册页面）
  return <>{children}</>;
};

export default PublicRoute;