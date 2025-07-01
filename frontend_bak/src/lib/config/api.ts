/**
 * API配置管理
 * 统一管理所有API相关的配置信息
 */

// 后端服务配置
export const API_CONFIG = {
  // 后端服务端口
  BACKEND_PORT: 8080,

  // 前端服务端口
  FRONTEND_PORT: 3005,

  // 基础URL配置
  get BASE_URL() {
    if (typeof window === "undefined") {
      // 服务端渲染环境
      return `http://localhost:${this.BACKEND_PORT}`;
    }

    // 客户端环境
    return process.env.NODE_ENV === "development"
      ? `/api/v1` // 开发模式使用相对路径，由Next.js代理
      : process.env.NEXT_PUBLIC_API_URL ||
          `http://localhost:${this.BACKEND_PORT}/api/v1`;
  },

  // 完整的后端URL（用于管理页面等直接访问场景）
  get BACKEND_URL() {
    return `http://localhost:${this.BACKEND_PORT}`;
  },

  // API端点URL
  get API_URL() {
    return `${this.BACKEND_URL}/api/v1`;
  },

  // 文档URL
  get DOCS_URL() {
    return `${this.BACKEND_URL}/docs`;
  },

  // Redoc URL
  get REDOC_URL() {
    return `${this.BACKEND_URL}/redoc`;
  },

  // 上传文件URL前缀
  get UPLOADS_URL() {
    return `${this.BACKEND_URL}/uploads`;
  },

  // SSE连接超时时间
  SSE_TIMEOUT: 30000,

  // 请求超时时间
  REQUEST_TIMEOUT: 30000,
} as const;

// 导出类型定义
export type ApiConfig = typeof API_CONFIG;

// 开发环境验证
if (process.env.NODE_ENV === "development") {
  console.log("API配置已加载:", {
    BACKEND_PORT: API_CONFIG.BACKEND_PORT,
    FRONTEND_PORT: API_CONFIG.FRONTEND_PORT,
    BASE_URL: API_CONFIG.BASE_URL,
    API_URL: API_CONFIG.API_URL,
    DOCS_URL: API_CONFIG.DOCS_URL,
  });
}
