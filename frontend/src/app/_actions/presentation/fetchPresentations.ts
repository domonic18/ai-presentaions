"use client";

import { API_ENDPOINTS } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";

// 定义返回的数据类型
export interface PresentationData {
  id: string;
  title: string;
  user_id: string;
  thumbnail_url?: string;
  is_public: boolean;
  created_at: string;
  updated_at: string;
  content: Record<string, unknown>;
  theme: string;
  image_model?: string;
  presentation_style?: string;
  language: string;
  outline?: string[];
  template_id?: string;
  custom_theme_id?: string;
}

// 前端期望的presentation格式（简化版）
export interface FrontendPresentation {
  id: string;
  title: string;
  description: string;
  content: Record<string, unknown>;
  theme_id?: string;
  created_at: string;
  updated_at: string;
}

export interface PresentationDocument {
  id: string;
  title: string;
  description: string;
  created_at: string;
  updated_at: string;
  user_id: string;
  thumbnail_url?: string;
  is_public: boolean;
  presentation?: FrontendPresentation;
}

export interface PresentationResponse {
  items: PresentationDocument[];
  hasMore: boolean;
}

export interface ApiPresentationResponse {
  data: PresentationData[];
  pagination: {
    current_page: number;
    page_size: number;
    total: number;
    total_pages: number;
  };
}

const ITEMS_PER_PAGE = 10;

// 将后端API数据转换为前端期望的格式
function transformPresentationData(
  apiData: PresentationData[]
): PresentationDocument[] {
  return apiData.map((item) => ({
    id: item.id,
    title: item.title,
    description: item.title, // 使用title作为description
    created_at: item.created_at,
    updated_at: item.updated_at,
    user_id: item.user_id,
    thumbnail_url: item.thumbnail_url,
    is_public: item.is_public,
    presentation: {
      id: item.id,
      title: item.title,
      description: item.title,
      content: item.content,
      theme_id: item.theme,
      created_at: item.created_at,
      updated_at: item.updated_at,
    },
  }));
}

export async function fetchPresentations(
  page = 0
): Promise<PresentationResponse> {
  try {
    if (!authClient.isAuthenticated()) {
      console.warn("用户未登录，返回空列表");
      return {
        items: [],
        hasMore: false,
      };
    }

    const apiPage = page + 1; // 后端API使用1-based页码
    const headers = authClient.getAuthHeaders();

    const url = `${API_ENDPOINTS.PRESENTATIONS.BASE}?page=${apiPage}&limit=${ITEMS_PER_PAGE}`;

    const response = await fetch(url, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("获取演示文稿列表失败:", errorText);
      throw new Error(`HTTP ${response.status}: ${errorText}`);
    }

    const apiResponse: ApiPresentationResponse = await response.json();

    const transformedItems = transformPresentationData(apiResponse.data);
    const hasMore =
      apiResponse.pagination.current_page < apiResponse.pagination.total_pages;

    return {
      items: transformedItems,
      hasMore,
    };
  } catch (error) {
    console.error("fetchPresentations error:", error);
    // 返回空结果而不是抛出错误，避免页面崩溃
    return {
      items: [],
      hasMore: false,
    };
  }
}

export async function fetchUserPresentations(
  userId: string,
  page = 0
): Promise<PresentationResponse> {
  try {
    const apiPage = page + 1;
    const headers = authClient.getAuthHeaders();

    // 使用相同的端点，因为后端会根据当前用户权限过滤
    const url = `${API_ENDPOINTS.PRESENTATIONS.BASE}?page=${apiPage}&limit=${ITEMS_PER_PAGE}`;

    const response = await fetch(url, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("获取用户演示文稿列表失败:", errorText);
      throw new Error(`HTTP ${response.status}: ${errorText}`);
    }

    const apiResponse: ApiPresentationResponse = await response.json();

    const transformedItems = transformPresentationData(apiResponse.data);
    const hasMore =
      apiResponse.pagination.current_page < apiResponse.pagination.total_pages;

    return {
      items: transformedItems,
      hasMore,
    };
  } catch (error) {
    console.error("fetchUserPresentations error:", error);
    return {
      items: [],
      hasMore: false,
    };
  }
}

export async function fetchPublicPresentations(
  page = 0
): Promise<PresentationResponse> {
  try {
    const apiPage = page + 1;

    const url = `${API_ENDPOINTS.PRESENTATIONS.BASE}/public?page=${apiPage}&limit=${ITEMS_PER_PAGE}`;

    const response = await fetch(url, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("获取公开演示文稿列表失败:", errorText);
      throw new Error(`HTTP ${response.status}: ${errorText}`);
    }

    const apiResponse: ApiPresentationResponse = await response.json();

    const transformedItems = transformPresentationData(apiResponse.data);
    const hasMore =
      apiResponse.pagination.current_page < apiResponse.pagination.total_pages;

    return {
      items: transformedItems,
      hasMore,
    };
  } catch (error) {
    console.error("fetchPublicPresentations error:", error);
    return {
      items: [],
      hasMore: false,
    };
  }
}
