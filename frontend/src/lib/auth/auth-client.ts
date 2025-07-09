/**
 * JWT认证客户端 - 替换NextAuth
 */

import { API_BASE_URL, API_ENDPOINTS } from "../api-config";

interface LoginCredentials {
  email: string;
  password: string;
}

interface RegisterData {
  name: string;
  email: string;
  password: string;
}

interface AuthResponse {
  access_token: string;
  token_type: string;
}

interface User {
  id: string;
  email: string;
  name: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export class AuthClient {
  private static instance: AuthClient;
  private apiUrl: string;

  constructor() {
    // 使用统一配置的API地址
    this.apiUrl = API_BASE_URL;
  }

  public static getInstance(): AuthClient {
    if (!AuthClient.instance) {
      AuthClient.instance = new AuthClient();
    }
    return AuthClient.instance;
  }

  /**
   * 用户登录
   */
  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    const formData = new FormData();
    formData.append("username", credentials.email);
    formData.append("password", credentials.password);

    const response = await fetch(API_ENDPOINTS.AUTH.LOGIN, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || "登录失败");
    }

    const data = await response.json();

    // 存储Token到localStorage
    this.setToken(data.access_token);

    // 登录成功后立即获取用户信息
    try {
      const user = await this.getCurrentUser();
      this.setUserData(user);
    } catch (error) {
      console.error("获取用户信息失败:", error);
      // 即使获取用户信息失败，也不影响登录成功
    }

    return data;
  }

  /**
   * 用户注册
   */
  async register(userData: RegisterData): Promise<User> {
    const response = await fetch(API_ENDPOINTS.AUTH.REGISTER, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(userData),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || "注册失败");
    }

    return await response.json();
  }

  /**
   * 获取当前用户信息
   */
  async getCurrentUser(): Promise<User> {
    const token = this.getToken();
    if (!token) {
      throw new Error("未登录状态");
    }

    try {
      const response = await fetch(API_ENDPOINTS.AUTH.CURRENT_USER, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (!response.ok) {
        if (response.status === 401) {
          this.logout();
          throw new Error("认证失效，请重新登录");
        }
        throw new Error("获取用户信息失败");
      }

      return await response.json();
    } catch (error) {
      // 如果是网络错误或其他未处理的错误，清除认证状态
      if (!(error instanceof Error && error.message === "未登录状态")) {
        this.logout();
      }
      throw error;
    }
  }

  /**
   * 用户登出
   */
  logout(): void {
    this.removeToken();
    this.removeUserData();
  }

  /**
   * 获取存储的Token
   */
  getToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("access_token");
  }

  /**
   * 存储Token
   */
  private setToken(token: string): void {
    if (typeof window === "undefined") return;
    localStorage.setItem("access_token", token);
  }

  /**
   * 移除Token
   */
  private removeToken(): void {
    if (typeof window === "undefined") return;
    localStorage.removeItem("access_token");
  }

  /**
   * 存储用户数据
   */
  setUserData(user: User): void {
    if (typeof window === "undefined") return;
    localStorage.setItem("user_data", JSON.stringify(user));
  }

  /**
   * 获取用户数据
   */
  getUserData(): User | null {
    if (typeof window === "undefined") return null;
    const userData = localStorage.getItem("user_data");
    if (!userData) return null;

    try {
      return JSON.parse(userData);
    } catch {
      return null;
    }
  }

  /**
   * 移除用户数据
   */
  private removeUserData(): void {
    if (typeof window === "undefined") return;
    localStorage.removeItem("user_data");
  }

  /**
   * 检查是否已认证
   */
  isAuthenticated(): boolean {
    const token = this.getToken();
    // 只有当token存在时才认为是已认证状态
    return !!token;
  }

  /**
   * 获取认证头
   */
  getAuthHeaders(): Record<string, string> {
    const token = this.getToken();
    if (!token) return {};

    return {
      Authorization: `Bearer ${token}`,
    };
  }
}

// 导出单例实例
export const authClient = AuthClient.getInstance();
