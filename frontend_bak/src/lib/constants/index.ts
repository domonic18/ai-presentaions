// API相关常量
export const API_CONSTANTS = {
  MODEL_TYPES: {
    TEXT: "text",
    IMAGE: "image",
    EMBEDDING: "embedding",
  },
  TIMEOUT: {
    DEFAULT: 30000,
    GENERATION: 120000,
    UPLOAD: 60000,
  },
} as const;

// SSE事件类型
export const SSE_EVENT_TYPES = {
  STATUS: "status",
  CHUNK: "chunk",
  COMPLETE: "complete",
  ERROR: "error",
} as const;

// 元素类型
export const ELEMENT_TYPES = {
  TITLE: "title",
  CONTENT: "content",
  IMAGE: "image",
} as const;

// 错误消息
export const ERROR_MESSAGES = {
  AUTH: {
    LOGIN_FAILED: "登录失败",
    REGISTER_FAILED: "注册失败",
    TOKEN_INVALID: "认证信息无效，请重新登录",
    USER_INFO_FAILED: "获取用户信息失败",
  },
  PRESENTATION: {
    LIST_FAILED: "获取演示文稿列表失败",
    DETAIL_FAILED: "获取演示文稿详情失败",
    DELETE_FAILED: "删除演示文稿失败",
    UPDATE_FAILED: "更新演示文稿失败",
    GENERATION_FAILED: "生成失败",
    OUTLINE_FAILED: "生成大纲失败",
    OUTLINE_TIMEOUT: "生成大纲超时，这通常是因为AI处理时间较长，请稍后重试",
  },
  GENERAL: {
    NETWORK_ERROR: "网络错误，请检查网络连接",
    UNKNOWN_ERROR: "未知错误",
    CLIENT_ERROR: "客户端错误",
    MISSING_PARAMS: "缺少必要参数",
    CONNECTION_ERROR: "SSE连接错误",
  },
} as const;

// 状态消息
export const STATUS_MESSAGES = {
  GENERATION: {
    PREPARING: "准备开始生成...",
    CONNECTING: "连接中...",
    PROCESSING: "处理中...",
    GENERATING_CONTENT: "正在生成内容...",
    COMPLETED: "生成完成！",
    LOADING_CONTENT: "正在生成内容...",
  },
} as const;

// 默认值
export const DEFAULT_VALUES = {
  SLIDE_COUNT: 8,
  LANGUAGE: "zh-CN" as const,
  THEME: "default",
  PAGINATION: {
    PAGE: 1,
    LIMIT: 10,
  },
  DEBOUNCE_DELAY: 500,
  CONNECTION_TIMEOUT: 10000,
} as const;

// 表单验证
export const VALIDATION = {
  TITLE: {
    MIN_LENGTH: 1,
    MAX_LENGTH: 200,
  },
  CONTENT: {
    MIN_LENGTH: 10,
    MAX_LENGTH: 50000,
  },
  SLIDE_COUNT: {
    MIN: 3,
    MAX: 20,
  },
} as const;

// 支持的语言
export const SUPPORTED_LANGUAGES = [
  { value: "zh-CN", label: "中文" },
  { value: "en-US", label: "English" },
  { value: "ja-JP", label: "日本語" },
] as const;

// 幻灯片数量选项
export const SLIDE_COUNT_OPTIONS = [
  { value: 5, label: "5张" },
  { value: 8, label: "8张" },
  { value: 10, label: "10张" },
  { value: 15, label: "15张" },
  { value: 20, label: "20张" },
] as const;

// 路由路径
export const ROUTES = {
  HOME: "/",
  LOGIN: "/login",
  REGISTER: "/register",
  DASHBOARD: "/dashboard",
  CREATE: "/create",
  EDITOR: "/editor",
  PLAY: "/play",
  ADMIN: "/admin",
} as const;
