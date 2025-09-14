// 用户信息接口
export interface User {
  id: number;
  username: string;
  email?: string;
  nickname: string;
  avatarUrl?: string;
}

// 登录请求接口
export interface LoginRequest {
  username: string;
  password: string;
}

// 注册请求接口
export interface RegisterRequest {
  username: string;
  password: string;
  email?: string;
  phone?: string;
  nickname?: string;
}

// 认证响应接口
export interface AuthResponse {
  token: string;
  user: User;
}

// 认证状态接口
export interface AuthState {
  isAuthenticated: boolean;
  user: User | null;
  token: string | null;
  loading: boolean;
}

// 认证上下文接口
export interface AuthContextType {
  authState: AuthState;
  login: (credentials: LoginRequest) => Promise<AuthResponse>;
  register: (userData: RegisterRequest) => Promise<AuthResponse>;
  logout: () => void;
  updateUser: (user: User) => void;
}