/**
 * JWT认证客户端 - 替换NextAuth
 */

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
    // 在浏览器环境中从window获取配置，在服务端使用默认值
    if (typeof window !== "undefined") {
      // 从全局配置或localStorage获取API URL
      this.apiUrl =
        window.localStorage.getItem("API_URL") || "http://localhost:8000";
    } else {
      this.apiUrl = "http://localhost:8000";
    }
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

    const response = await fetch(`${this.apiUrl}/api/v1/auth/login`, {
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

    return data;
  }

  /**
   * 用户注册
   */
  async register(userData: RegisterData): Promise<User> {
    const response = await fetch(`${this.apiUrl}/api/v1/auth/register`, {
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
      throw new Error("未登录");
    }

    const response = await fetch(`${this.apiUrl}/api/v1/users/me`, {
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
    return !!this.getToken();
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
