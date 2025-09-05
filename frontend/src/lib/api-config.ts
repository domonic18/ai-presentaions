/**
 * API配置文件 - 统一管理后端服务地址
 */

// 默认API基础URL - 使用http://localhost:8080作为默认值
const DEFAULT_API_URL =
  typeof window !== "undefined"
    ? "http://localhost:8080"
    : "http://localhost:8080";

// 从环境变量或默认值获取API基础URL
export const API_BASE_URL =
  typeof process !== "undefined" && process.env.NEXT_PUBLIC_API_URL
    ? process.env.NEXT_PUBLIC_API_URL
    : DEFAULT_API_URL;

// API端点路径
export const API_ENDPOINTS = {
  // 认证相关
  AUTH: {
    LOGIN: `${API_BASE_URL}/api/v1/auth/login`,
    REGISTER: `${API_BASE_URL}/api/v1/auth/register`,
    CURRENT_USER: `${API_BASE_URL}/api/v1/users/me`,
  },

  // 演示文稿相关
  PRESENTATIONS: {
    BASE: `${API_BASE_URL}/api/v1/presentations`,
    BY_ID: (id: string) => `${API_BASE_URL}/api/v1/presentations/${id}`,
    CONTENT: (id: string) =>
      `${API_BASE_URL}/api/v1/presentations/${id}/content`,
    DUPLICATE: (id: string) =>
      `${API_BASE_URL}/api/v1/presentations/${id}/duplicate`,
    RENAME: (id: string) => `${API_BASE_URL}/api/v1/presentations/${id}/rename`,
    SHARE: (id: string) => `${API_BASE_URL}/api/v1/presentations/${id}/share`,
    UNSHARE: (id: string) =>
      `${API_BASE_URL}/api/v1/presentations/${id}/unshare`,
    SHARED: (id: string) => `${API_BASE_URL}/api/v1/presentations/shared/${id}`,
    // 导出相关
    EXPORT: (id: string) => `${API_BASE_URL}/api/v1/presentations/${id}/export`,
    EXPORT_STATUS: (id: string, taskId: string) =>
      `${API_BASE_URL}/api/v1/presentations/${id}/export/${taskId}/status`,
    // 导出下载现在统一使用文件服务: /api/v1/files/download/{file_id}
  },

  // 文档相关
  DOCUMENTS: {
    BASE: `${API_BASE_URL}/api/v1/documents`,
    BY_ID: (id: string) => `${API_BASE_URL}/api/v1/documents/${id}`,
  },

  // 主题相关
  THEMES: {
    BASE: `${API_BASE_URL}/api/v1/themes`,
    BY_ID: (id: string) => `${API_BASE_URL}/api/v1/themes/${id}`,
    CREATE: `${API_BASE_URL}/api/v1/themes/custom`,
    CUSTOM_LIST: `${API_BASE_URL}/api/v1/themes/custom/list`,
    PUBLIC_LIST: `${API_BASE_URL}/api/v1/themes/public/list`,
    CUSTOM_BY_ID: (id: string) => `${API_BASE_URL}/api/v1/themes/custom/${id}`,
  },

  // 图片服务相关（重构后）
  IMAGES: {
    // 图片文件服务（直接访问图片文件）
    FILE: (filePath: string, accessToken?: string) => {
      const baseUrl = `${API_BASE_URL}/api/v1/images/${filePath}`;
      return accessToken
        ? `${baseUrl}?access_token=${encodeURIComponent(accessToken)}`
        : baseUrl;
    },
    // 图片信息服务
    INFO: (filePath: string, accessToken?: string) => {
      const baseUrl = `${API_BASE_URL}/api/v1/images/info/${filePath}`;
      return accessToken
        ? `${baseUrl}?access_token=${encodeURIComponent(accessToken)}`
        : baseUrl;
    },
    // 图片生成API（带尾斜杠）
    GENERATE: `${API_BASE_URL}/api/v1/images/generate/`,
    GENERATE_DIRECT: `${API_BASE_URL}/api/v1/images/generate/direct`,
    // 图片CRUD操作
    LIST: `${API_BASE_URL}/api/v1/images/`,
    DETAIL: (id: string) => `${API_BASE_URL}/api/v1/images/${id}`,
    DELETE: (id: string) => `${API_BASE_URL}/api/v1/images/${id}`,
    URL: (id: string) => `${API_BASE_URL}/api/v1/images/${id}/url`,
    // 图片上传
    UPLOAD: `${API_BASE_URL}/api/v1/images/upload/`,
    // 图片搜索（带尾斜杠）
    SEARCH: `${API_BASE_URL}/api/v1/images/search/`,
    SEARCH_SIMILAR: `${API_BASE_URL}/api/v1/images/search/similar`,
    SEARCH_STATISTICS: `${API_BASE_URL}/api/v1/images/search/statistics`,
    // 存储统计
    STORAGE_STATS: `${API_BASE_URL}/api/v1/images/storage/stats`,
  },

  // 收藏相关
  FAVORITES: {
    ADD: (documentId: string) =>
      `${API_BASE_URL}/api/v1/documents/${documentId}/favorite`,
    REMOVE: (documentId: string) =>
      `${API_BASE_URL}/api/v1/documents/${documentId}/favorite`,
    STATUS: (documentId: string) =>
      `${API_BASE_URL}/api/v1/documents/${documentId}/favorite/status`,
    LIST: `${API_BASE_URL}/api/v1/documents/favorites/list`,
  },

  // 文件上传相关
  FILES: {
    UPLOAD: `${API_BASE_URL}/api/v1/files/upload`,
    DOWNLOAD: (fileId: string, accessToken?: string) => {
      const baseUrl = `${API_BASE_URL}/api/v1/files/download/${fileId}`;
      return accessToken
        ? `${baseUrl}?access_token=${encodeURIComponent(accessToken)}`
        : baseUrl;
    },
  },

  // AI模型相关
  MODELS: `${API_BASE_URL}/api/v1/models`,

  // 配置相关
  CONFIG: `${API_BASE_URL}/api/v1/config`,

  // AI生成相关
  GENERATION: {
    SLIDES: `${API_BASE_URL}/api/v1/generate/slides`,
    OUTLINE: `${API_BASE_URL}/api/v1/generate/outline/markdown`,
  },

  // 流式生成相关
  STREAM: `${API_BASE_URL}/api/v1/stream`,
};
