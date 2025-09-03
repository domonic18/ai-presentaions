export interface ImageItem {
  id: string;
  prompt?: string;
  image_url: string;
  model_name?: string;
  width?: number;
  height?: number;
  file_size?: number;
  mime_type?: string;
  source_type: "generated" | "uploaded";
  created_at: string;
  cos_key?: string;
}

export interface ApiResponse<T = any> {
  status: string;
  data?: T;
  message?: string;
}

export interface ImageListResponse {
  items: ImageItem[];
  pagination: {
    total: number;
    skip: number;
    limit: number;
    has_next: boolean;
    has_prev: boolean;
  };
}

export interface UploadResult {
  filename: string;
  success: boolean;
  message: string;
  image_id?: string;
  image_url?: string;
  error_details?: any;
}

export interface BatchUploadResponse {
  success: boolean;
  message: string;
  total_files: number;
  successful_uploads: number;
  failed_uploads: number;
  results: UploadResult[];
}

export interface ImageFilters {
  search?: string;
  source_type?: "all" | "generated" | "uploaded";
  model_name?: string;
  start_date?: string;
  end_date?: string;
  limit?: number;
  skip?: number;
}

// Search related interfaces
export interface ImageSearchResult {
  id: string;
  prompt: string;
  prompt_hash?: string;
  model_name: string;
  width?: number;
  height?: number;
  file_size?: number;
  mime_type?: string;
  created_at?: string;
  cos_key?: string;
  cos_bucket?: string;
  cos_region?: string;
  url?: string;
  match_type: string;
  confidence: number;
}

export interface ImageSearchResponse {
  success: boolean;
  results: ImageSearchResult[];
  total: number;
  error?: string;
}