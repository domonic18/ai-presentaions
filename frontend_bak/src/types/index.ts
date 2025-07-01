// 用户相关类型
export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  is_superuser: boolean;
  preferences: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

// 认证相关类型
export interface AuthTokens {
  access_token: string;
  token_type: string;
}

export interface LoginRequest {
  username: string; // OAuth2标准使用username字段，实际传邮箱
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
  theme_id: string;
  user_id: string;
  slide_count: number;
  is_public: boolean;
  created_at: string;
  updated_at: string;
}

export interface PresentationDetail {
  presentation: {
    id: string;
    title: string;
    description: string;
    theme_settings: {
      name: string;
      colors: {
        primary: string;
        secondary: string;
      };
    };
    created_at: string;
    updated_at: string;
  };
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
  type?: "text" | "image" | "embedding";
  provider: string;
  capabilities?: string[];
  cost_per_token?: number;
  cost_per_image?: number;
  max_tokens?: number;
  supported_sizes?: string[];
  is_available?: boolean;
  enabled?: boolean;
}

export interface AIModelsResponse {
  // 当请求特定类型时的响应格式
  models?: AIModel[];
  type?: string;

  // 当请求所有模型时的响应格式
  text_models?: AIModel[];
  image_models?: AIModel[];
  embedding_models?: AIModel[];
  defaults?: {
    text_model?: string;
    image_model?: string;
    embedding_model?: string;
  };
}

// 生成相关类型
export interface GenerateRequest {
  title: string;
  input_content: string;
  slide_count: number;
  theme: string;
  language: string;
  ai_model_name?: string;
  outline?: OutlineItem[];
  generation_options?: {
    include_images: boolean;
    include_charts: boolean;
    text_model: string;
    image_model: string;
    temperature: number;
  };
}

export interface GenerateResponse {
  presentation_id: string;
  session_token: string;
  status: string;
}

export interface GenerationStatus {
  session_token: string;
  status: string;
  progress: number;
  current_step: string;
  estimated_time_remaining: number;
}

// 大纲相关类型
export interface OutlineItem {
  title: string;
  points: string[];
  slide_type: string;
  needs_image: boolean;
}

export interface OutlineResponse {
  outline: OutlineItem[];
  slide_count: number;
  status: string;
}

// SSE流式数据类型
export interface SSEMessage {
  type: "status" | "chunk" | "complete" | "error";
  data: StatusMessage | StreamChunk | CompleteMessage | ErrorMessage;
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

export interface ErrorMessage {
  type: "error";
  error: string;
  status?: string;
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

// 图标相关类型
export interface IconSearchRequest {
  queries: string[];
  limit?: number;
  categories?: string[];
}

export interface Icon {
  path: string;
  name: string;
  category: string;
  similarity_score: number;
  keywords: string[];
}

export interface IconSearchResponse {
  icons: Icon[];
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

export interface ThemesResponse {
  themes: Theme[];
}

// 导出相关类型
export interface ExportRequest {
  format: "pptx" | "pdf";
  quality: "low" | "medium" | "high";
  include_animations: boolean;
  watermark: boolean;
}

export interface ExportTask {
  task_id: string;
  status: "pending" | "processing" | "completed" | "failed";
  progress: number;
  download_url?: string;
  file_size?: number;
  expires_at?: string;
  created_at: string;
  completed_at?: string;
}

// 分享相关类型
export interface ShareRequest {
  permission_level: "view" | "edit";
  expires_in_days: number;
  password?: string;
}

export interface ShareResponse {
  share_id: string;
  share_url: string;
  access_token: string;
  expires_at: string;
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
