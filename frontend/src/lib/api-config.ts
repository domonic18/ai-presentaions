/**
 * API配置文件 - 统一管理后端服务地址
 */

// 从环境变量或默认值获取API基础URL
export const API_BASE_URL = (() => {
  // 优先使用环境变量（本地开发场景）
  if (typeof process !== "undefined" && process.env.NEXT_PUBLIC_API_URL) {
    const envUrl = process.env.NEXT_PUBLIC_API_URL;
    
    // 如果环境变量已经是完整URL（包含http://或https://），直接使用（本地开发）
    if (envUrl.startsWith('http://') || envUrl.startsWith('https://')) {
      return envUrl;
    }
    
    // 如果是相对路径，也支持（备用方案）
    return envUrl;
  }
  
  // 默认使用相对路径（Docker部署场景）- 不需要配置环境变量
  return "/api/v1";
})();

// 构建完整的API端点URL
const buildApiUrl = (path: string) => {
  // 如果base URL已经是完整URL，直接拼接
  if (API_BASE_URL.startsWith('http://') || API_BASE_URL.startsWith('https://')) {
    return `${API_BASE_URL}${path}`;
  }
  
  // 如果是相对路径，确保正确的路径拼接
  const base = API_BASE_URL.endsWith('/') ? API_BASE_URL.slice(0, -1) : API_BASE_URL;
  const cleanPath = path.startsWith('/') ? path : `/${path}`;
  return `${base}${cleanPath}`;
};

// API端点路径
export const API_ENDPOINTS = {
  // 认证相关
  AUTH: {
    LOGIN: buildApiUrl('/auth/login'),
    REGISTER: buildApiUrl('/auth/register'),
    CURRENT_USER: buildApiUrl('/users/me'),
  },

  // 演示文稿相关
  PRESENTATIONS: {
    BASE: buildApiUrl('/presentations'),
    BY_ID: (id: string) => buildApiUrl(`/presentations/${id}`),
    CONTENT: (id: string) => buildApiUrl(`/presentations/${id}/content`),
    DUPLICATE: (id: string) => buildApiUrl(`/presentations/${id}/duplicate`),
    RENAME: (id: string) => buildApiUrl(`/presentations/${id}/rename`),
    SHARE: (id: string) => buildApiUrl(`/presentations/${id}/share`),
    UNSHARE: (id: string) => buildApiUrl(`/presentations/${id}/unshare`),
    SHARED: (id: string) => buildApiUrl(`/presentations/shared/${id}`),
    // 导出相关
    EXPORT: (id: string) => buildApiUrl(`/presentations/${id}/export`),
    EXPORT_STATUS: (id: string, taskId: string) =>
      buildApiUrl(`/presentations/${id}/export/${taskId}/status`),
    // 导出下载现在统一使用文件服务: /api/v1/files/download/{file_id}
  },

  // 文档相关
  DOCUMENTS: {
    BASE: buildApiUrl('/documents'),
    BY_ID: (id: string) => buildApiUrl(`/documents/${id}`),
  },

  // 主题相关
  THEMES: {
    BASE: buildApiUrl('/themes'),
    BY_ID: (id: string) => buildApiUrl(`/themes/${id}`),
    CREATE: buildApiUrl('/themes/custom'),
    CUSTOM_LIST: buildApiUrl('/themes/custom/list'),
    PUBLIC_LIST: buildApiUrl('/themes/public/list'),
    CUSTOM_BY_ID: (id: string) => buildApiUrl(`/themes/custom/${id}`),
  },

  // 图片服务相关（重构后）
  IMAGES: {
    // 图片文件服务（直接访问图片文件）
    FILE: (filePath: string, accessToken?: string) => {
      const baseUrl = buildApiUrl(`/images/${filePath}`);
      return accessToken
        ? `${baseUrl}?access_token=${encodeURIComponent(accessToken)}`
        : baseUrl;
    },
    // 图片信息服务
    INFO: (filePath: string, accessToken?: string) => {
      const baseUrl = buildApiUrl(`/images/info/${filePath}`);
      return accessToken
        ? `${baseUrl}?access_token=${encodeURIComponent(accessToken)}`
        : baseUrl;
    },
    // 图片生成API（带尾斜杠）
    GENERATE: buildApiUrl('/images/generate/'),
    GENERATE_DIRECT: buildApiUrl('/images/generate/direct'),
    // 图片CRUD操作
    LIST: buildApiUrl('/images/'),
    DETAIL: (id: string) => buildApiUrl(`/images/${id}`),
    DELETE: (id: string) => buildApiUrl(`/images/${id}`),
    URL: (id: string) => buildApiUrl(`/images/${id}/url`),
    // 图片上传
    UPLOAD: buildApiUrl('/images/upload/'),
    // 图片搜索（带尾斜杠）
    SEARCH: buildApiUrl('/images/search/'),
    SEARCH_SIMILAR: buildApiUrl('/images/search/similar'),
    SEARCH_STATISTICS: buildApiUrl('/images/search/statistics'),
    // 存储统计
    STORAGE_STATS: buildApiUrl('/images/storage/stats'),
  },

  // 收藏相关
  FAVORITES: {
    ADD: (documentId: string) => buildApiUrl(`/documents/${documentId}/favorite`),
    REMOVE: (documentId: string) => buildApiUrl(`/documents/${documentId}/favorite`),
    STATUS: (documentId: string) => buildApiUrl(`/documents/${documentId}/favorite/status`),
    LIST: buildApiUrl('/documents/favorites/list'),
  },

  // 文件上传相关
  FILES: {
    UPLOAD: buildApiUrl('/files/upload'),
    DOWNLOAD: (fileId: string, accessToken?: string) => {
      const baseUrl = buildApiUrl(`/files/download/${fileId}`);
      return accessToken
        ? `${baseUrl}?access_token=${encodeURIComponent(accessToken)}`
        : baseUrl;
    },
  },

  // AI模型相关
  MODELS: {
    BASE: buildApiUrl('/models'),
    ADMIN: buildApiUrl('/models/admin'),
    TEST: buildApiUrl('/models/test'),
    ADMIN_BY_NAME: (name: string) => buildApiUrl(`/models/admin/${encodeURIComponent(name)}`),
    TEST_BY_NAME: (name: string) => buildApiUrl(`/models/admin/${encodeURIComponent(name)}/test`),
  },

  // 配置相关
  CONFIG: buildApiUrl('/config'),

  // AI生成相关
  GENERATION: {
    SLIDES: buildApiUrl('/generate/slides'),
    OUTLINE: buildApiUrl('/generate/outline/markdown'),
  },

  // 流式生成相关
  STREAM: buildApiUrl('/stream'),
};
