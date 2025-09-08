/**
 * API配置文件 - 统一管理后端服务地址
 */

// 从环境变量或默认值获取API基础URL
export const API_BASE_URL = (() => {
  // 优先使用环境变量
  if (typeof process !== "undefined" && process.env.NEXT_PUBLIC_API_URL) {
    const envUrl = process.env.NEXT_PUBLIC_API_URL;
    
    // 如果环境变量已经是完整URL（包含http://或https://），直接使用
    if (envUrl.startsWith('http://') || envUrl.startsWith('https://')) {
      return envUrl;
    }
    
    // 如果是相对路径，构建完整URL（兼容旧配置）
    return `http://localhost:8080${envUrl}`;
  }
  
  // 默认使用localhost:8080
  return "http://localhost:8080";
})();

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
    BASE: `${API_BASE_URL}/documents`,
    BY_ID: (id: string) => `${API_BASE_URL}/documents/${id}`,
  },

  // 主题相关
  THEMES: {
    BASE: `${API_BASE_URL}/themes`,
    BY_ID: (id: string) => `${API_BASE_URL}/themes/${id}`,
    CREATE: `${API_BASE_URL}/themes/custom`,
    CUSTOM_LIST: `${API_BASE_URL}/themes/custom/list`,
    PUBLIC_LIST: `${API_BASE_URL}/themes/public/list`,
    CUSTOM_BY_ID: (id: string) => `${API_BASE_URL}/themes/custom/${id}`,
  },

  // 图片服务相关（重构后）
  IMAGES: {
    // 图片文件服务（直接访问图片文件）
    FILE: (filePath: string, accessToken?: string) => {
      const baseUrl = `${API_BASE_URL}/images/${filePath}`;
      return accessToken
        ? `${baseUrl}?access_token=${encodeURIComponent(accessToken)}`
        : baseUrl;
    },
    // 图片信息服务
    INFO: (filePath: string, accessToken?: string) => {
      const baseUrl = `${API_BASE_URL}/images/info/${filePath}`;
      return accessToken
        ? `${baseUrl}?access_token=${encodeURIComponent(accessToken)}`
        : baseUrl;
    },
    // 图片生成API（带尾斜杠）
    GENERATE: `${API_BASE_URL}/images/generate/`,
    GENERATE_DIRECT: `${API_BASE_URL}/images/generate/direct`,
    // 图片CRUD操作
    LIST: `${API_BASE_URL}/images/`,
    DETAIL: (id: string) => `${API_BASE_URL}/images/${id}`,
    DELETE: (id: string) => `${API_BASE_URL}/images/${id}`,
    URL: (id: string) => `${API_BASE_URL}/images/${id}/url`,
    // 图片上传
    UPLOAD: `${API_BASE_URL}/images/upload/`,
    // 图片搜索（带尾斜杠）
    SEARCH: `${API_BASE_URL}/images/search/`,
    SEARCH_SIMILAR: `${API_BASE_URL}/images/search/similar`,
    SEARCH_STATISTICS: `${API_BASE_URL}/images/search/statistics`,
    // 存储统计
    STORAGE_STATS: `${API_BASE_URL}/images/storage/stats`,
  },

  // 收藏相关
  FAVORITES: {
    ADD: (documentId: string) =>
      `${API_BASE_URL}/documents/${documentId}/favorite`,
    REMOVE: (documentId: string) =>
      `${API_BASE_URL}/documents/${documentId}/favorite`,
    STATUS: (documentId: string) =>
      `${API_BASE_URL}/documents/${documentId}/favorite/status`,
    LIST: `${API_BASE_URL}/documents/favorites/list`,
  },

  // 文件上传相关
  FILES: {
    UPLOAD: `${API_BASE_URL}/files/upload`,
    DOWNLOAD: (fileId: string, accessToken?: string) => {
      const baseUrl = `${API_BASE_URL}/files/download/${fileId}`;
      return accessToken
        ? `${baseUrl}?access_token=${encodeURIComponent(accessToken)}`
        : baseUrl;
    },
  },

  // AI模型相关
  MODELS: `${API_BASE_URL}/models`,

  // 配置相关
  CONFIG: `${API_BASE_URL}/config`,

  // AI生成相关
  GENERATION: {
    SLIDES: `${API_BASE_URL}/generate/slides`,
    OUTLINE: `${API_BASE_URL}/generate/outline/markdown`,
  },

  // 流式生成相关
  STREAM: `${API_BASE_URL}/stream`,
};
