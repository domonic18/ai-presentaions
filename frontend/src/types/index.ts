// 用户相关类型
export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  preferences: {
    default_theme: string;
    ai_models: {
      text_model: string;
      image_model: string;
    };
  };
  created_at: string;
}

// 认证相关类型
export interface AuthTokens {
  access_token: string;
  token_type: string;
  expires_in: number;
  user_id?: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name: string;
}

// 演示文稿相关类型
export interface Presentation {
  id: string;
  title: string;
  description: string;
  created_at: string;
  updated_at: string;
  slide_count: number;
  is_public: boolean;
  theme_settings?: {
    name: string;
    colors: {
      primary: string;
      secondary: string;
    };
  };
}

export interface PresentationDetail {
  presentation: Presentation;
  slides: Slide[];
}

export interface Slide {
  id: string;
  slide_index: number;
  layout_type: number;
  content: {
    title?: string;
    text?: string;
    items?: string[];
    [key: string]: unknown;
  };
  styles: Record<string, unknown>;
}

// 分页相关类型
export interface PaginationInfo {
  page: number;
  limit: number;
  total: number;
  total_pages: number;
}

export interface PaginatedResponse<T> {
  data: T[];
  pagination: PaginationInfo;
}

// AI模型相关类型
export interface AIModel {
  name: string;
  type: "text" | "image";
  provider: string;
  capabilities: string[];
  cost_per_token?: number;
  cost_per_image?: number;
  max_tokens?: number;
  supported_sizes?: string[];
  is_available: boolean;
}

// 生成相关类型
export interface GenerateRequest {
  title: string;
  description: string;
  input_content: string;
  slide_count: number;
  theme: string;
  language: string;
  generation_options: {
    include_images: boolean;
    include_charts: boolean;
    text_model: string;
    image_model: string;
    custom_model_endpoint?: string;
    temperature: number;
  };
}

export interface GenerateResponse {
  presentation_id: string;
  session_token: string;
  status: string;
}

// SSE流式数据类型
export interface SSEMessage {
  type: "status" | "chunk" | "complete";
  data: StatusMessage | StreamChunk | CompleteMessage;
}

export interface StreamChunk {
  type: "chunk";
  chunk: string;
  slide_index: number;
  element_type: string;
}

export interface StatusMessage {
  type: "status";
  status: string;
}

export interface CompleteMessage {
  type: "complete";
  presentation: PresentationDetail;
}

// 文件上传类型
export interface UploadResponse {
  file_id: string;
  file_url: string;
  file_name: string;
  file_size: number;
  mime_type: string;
  scan_status: string;
  upload_timestamp: string;
}

// 主题相关类型
export interface Theme {
  id: string;
  name: string;
  description: string;
  preview_url: string;
  color_scheme: {
    primary: string;
    secondary: string;
  };
  is_system: boolean;
}

// API响应类型
export interface ApiResponse<T = unknown> {
  data?: T;
  error?: {
    code: string;
    message: string;
    details?: unknown;
  };
  request_id?: string;
  timestamp?: string;
}

// 表单相关类型
export interface FormState {
  isLoading: boolean;
  error: string | null;
  success: boolean;
}
