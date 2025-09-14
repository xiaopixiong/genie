import request from '@/utils/request';
import { LoginRequest, RegisterRequest, AuthResponse, User } from '@/types/auth';

// Token 存储 key
const TOKEN_KEY = 'genie_token';
const USER_KEY = 'genie_user';

export const authService = {
  // 登录
  async login(credentials: LoginRequest): Promise<AuthResponse> {
    const response = await request.post<AuthResponse>('/api/auth/login', credentials);
    const data = response as unknown as AuthResponse;
    if (data.token) {
      this.setToken(data.token);
      this.setUser(data.user);
    }
    return data;
  },

  // 注册
  async register(userData: RegisterRequest): Promise<AuthResponse> {
    const response = await request.post<AuthResponse>('/api/auth/register', userData);
    const data = response as unknown as AuthResponse;
    if (data.token) {
      this.setToken(data.token);
      this.setUser(data.user);
    }
    return data;
  },

  // 退出登录
  async logout(): Promise<void> {
    try {
      await request.post('/api/auth/logout');
    } catch (error) {
      console.warn('Logout request failed:', error);
    } finally {
      this.clearAuth();
    }
  },

  // 获取当前用户信息
  async getCurrentUser(): Promise<User> {
    const response = await request.get<User>('/api/auth/me');
    return response as unknown as User;
  },

  // Token 操作
  setToken(token: string): void {
    localStorage.setItem(TOKEN_KEY, token);
  },

  getToken(): string | null {
    return localStorage.getItem(TOKEN_KEY);
  },

  removeToken(): void {
    localStorage.removeItem(TOKEN_KEY);
  },

  // 用户信息操作
  setUser(user: User): void {
    localStorage.setItem(USER_KEY, JSON.stringify(user));
  },

  getUser(): User | null {
    const userStr = localStorage.getItem(USER_KEY);
    return userStr ? JSON.parse(userStr) : null;
  },

  removeUser(): void {
    localStorage.removeItem(USER_KEY);
  },

  // 清除所有认证信息
  clearAuth(): void {
    this.removeToken();
    this.removeUser();
  },

  // 检查是否已认证
  isAuthenticated(): boolean {
    const token = this.getToken();
    return !!token;
  },

  // 获取认证头部
  getAuthHeader(): Record<string, string> {
    const token = this.getToken();
    return token ? { Authorization: `Bearer ${token}` } : {};
  },
};

export default authService;