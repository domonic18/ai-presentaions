import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from "axios";
import { ApiResponse } from "../../types";

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    // 开发模式下使用相对路径，利用Next.js的rewrites代理
    const baseURL =
      process.env.NODE_ENV === "development"
        ? "/api/v1" // 开发模式使用相对路径，由Next.js代理到后端
        : process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080/api/v1";

    this.client = axios.create({
      baseURL,
      timeout: 30000,
      headers: {
        "Content-Type": "application/json",
      },
    });

    this.setupInterceptors();
  }

  private setupInterceptors() {
    // 请求拦截器
    this.client.interceptors.request.use(
      (config) => {
        // 从localStorage获取token
        const authData = localStorage.getItem("auth_tokens");
        if (authData) {
          try {
            const tokens = JSON.parse(authData);
            config.headers.Authorization = `Bearer ${tokens.access_token}`;
          } catch (error) {
            console.error("解析认证信息失败:", error);
          }
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // 响应拦截器
    this.client.interceptors.response.use(
      (response: AxiosResponse) => {
        return response;
      },
      (error) => {
        if (error.response?.status === 401) {
          // Token过期，清除本地存储并重定向到登录页
          localStorage.removeItem("auth_tokens");
          window.location.href = "/login";
        }
        return Promise.reject(error);
      }
    );
  }

  // 通用GET请求
  async get<T>(
    url: string,
    config?: AxiosRequestConfig
  ): Promise<ApiResponse<T>> {
    try {
      const response = await this.client.get(url, config);
      return { data: response.data };
    } catch (error) {
      return this.handleError(error);
    }
  }

  // 通用POST请求
  async post<T>(
    url: string,
    data?: unknown,
    config?: AxiosRequestConfig
  ): Promise<ApiResponse<T>> {
    try {
      const response = await this.client.post(url, data, config);
      return { data: response.data };
    } catch (error) {
      return this.handleError(error);
    }
  }

  // Form-data POST请求 (用于OAuth2登录)
  async postForm<T>(
    url: string,
    data: Record<string, string>,
    config?: AxiosRequestConfig
  ): Promise<ApiResponse<T>> {
    try {
      const formData = new URLSearchParams();
      Object.entries(data).forEach(([key, value]) => {
        formData.append(key, value);
      });

      const response = await this.client.post(url, formData, {
        ...config,
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
          ...config?.headers,
        },
      });
      return { data: response.data };
    } catch (error) {
      return this.handleError(error);
    }
  }

  // 通用PUT请求
  async put<T>(
    url: string,
    data?: unknown,
    config?: AxiosRequestConfig
  ): Promise<ApiResponse<T>> {
    try {
      const response = await this.client.put(url, data, config);
      return { data: response.data };
    } catch (error) {
      return this.handleError(error);
    }
  }

  // 通用DELETE请求
  async delete<T>(
    url: string,
    config?: AxiosRequestConfig
  ): Promise<ApiResponse<T>> {
    try {
      const response = await this.client.delete(url, config);
      return { data: response.data };
    } catch (error) {
      return this.handleError(error);
    }
  }

  // 文件上传
  async upload<T>(url: string, formData: FormData): Promise<ApiResponse<T>> {
    try {
      const response = await this.client.post(url, formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });
      return { data: response.data };
    } catch (error) {
      return this.handleError(error);
    }
  }

  // SSE流式请求
  createSSEConnection(
    url: string,
    params?: Record<string, string>
  ): EventSource {
    const searchParams = new URLSearchParams(params);
    const authData = localStorage.getItem("auth_tokens");

    if (authData) {
      try {
        const tokens = JSON.parse(authData);
        searchParams.append("access_token", tokens.access_token);
      } catch (error) {
        console.error("解析认证信息失败:", error);
      }
    }

    const fullUrl = `${this.client.defaults.baseURL}${url}?${searchParams}`;
    return new EventSource(fullUrl);
  }

  // 错误处理
  private handleError<T>(error: unknown): ApiResponse<T> {
    if (axios.isAxiosError(error)) {
      const apiError = {
        code: error.response?.data?.error?.code || "UNKNOWN_ERROR",
        message:
          error.response?.data?.error?.message || error.message || "请求失败",
        details: error.response?.data?.error?.details,
      };

      return {
        error: apiError,
        request_id: error.response?.data?.request_id,
        timestamp: error.response?.data?.timestamp,
      };
    }

    return {
      error: {
        code: "CLIENT_ERROR",
        message: "客户端错误",
        details: error,
      },
    };
  }

  // 获取原始axios实例
  getClient(): AxiosInstance {
    return this.client;
  }
}

// 导出单例实例
export const apiClient = new ApiClient();
export default apiClient;
