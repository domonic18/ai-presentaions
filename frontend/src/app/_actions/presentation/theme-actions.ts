"use client";

import { API_ENDPOINTS } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";

// 定义响应类型
export interface ApiResponse<T = unknown> {
  success: boolean;
  message?: string;
  data?: T;
  theme?: T;
}

export interface CustomThemeData {
  id: string;
  name: string;
  description?: string;
  user_id: string;
  user_name?: string;
  logo_url?: string;
  is_public: boolean;
  created_at: string;
  updated_at: string;
  theme_data: Record<string, unknown>;
}

export async function createCustomTheme(data: {
  name: string;
  description?: string;
  theme_data: Record<string, unknown>;
  logo_url?: string;
  is_public?: boolean;
}): Promise<ApiResponse<CustomThemeData>> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.THEMES.CREATE, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
      body: JSON.stringify({
        name: data.name,
        description: data.description,
        theme_data: data.theme_data,
        logo_url: data.logo_url,
        is_public: data.is_public ?? false,
      }),
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("创建自定义主题失败:", errorText);
      return {
        success: false,
        message: `创建失败: ${errorText}`,
      };
    }

    const theme: CustomThemeData = await response.json();

    return {
      success: true,
      theme,
    };
  } catch (error) {
    console.error("createCustomTheme error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "创建自定义主题失败",
    };
  }
}

export async function updateCustomTheme(
  id: string,
  data: Partial<{
    name: string;
    description: string;
    theme_data: Record<string, unknown>;
    logo_url: string;
    is_public: boolean;
  }>
): Promise<ApiResponse<CustomThemeData>> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.THEMES.CUSTOM_BY_ID(id), {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("更新自定义主题失败:", errorText);
      return {
        success: false,
        message: `更新失败: ${errorText}`,
      };
    }

    const theme: CustomThemeData = await response.json();

    return {
      success: true,
      theme,
    };
  } catch (error) {
    console.error("updateCustomTheme error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "更新自定义主题失败",
    };
  }
}

export async function deleteCustomTheme(id: string): Promise<ApiResponse> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.THEMES.CUSTOM_BY_ID(id), {
      method: "DELETE",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("删除自定义主题失败:", errorText);
      return {
        success: false,
        message: `删除失败: ${errorText}`,
      };
    }

    return {
      success: true,
      message: "自定义主题删除成功",
    };
  } catch (error) {
    console.error("deleteCustomTheme error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "删除自定义主题失败",
    };
  }
}

export async function getUserCustomThemes(): Promise<
  ApiResponse<CustomThemeData[]>
> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.THEMES.CUSTOM_LIST, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("获取用户自定义主题失败:", errorText);
      return {
        success: false,
        message: `获取失败: ${errorText}`,
      };
    }

    interface ThemeListResponse {
      themes: CustomThemeData[];
      total: number;
    }

    const result = (await response.json()) as ThemeListResponse;
    const themes = result.themes || [];

    return {
      success: true,
      data: themes,
    };
  } catch (error) {
    console.error("getUserCustomThemes error:", error);
    return {
      success: false,
      message:
        error instanceof Error ? error.message : "获取用户自定义主题失败",
      data: [],
    };
  }
}

export async function getCustomThemeById(
  id: string
): Promise<ApiResponse<CustomThemeData>> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.THEMES.BY_ID(id), {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("获取自定义主题失败:", errorText);
      return {
        success: false,
        message: `获取失败: ${errorText}`,
      };
    }

    const theme: CustomThemeData = await response.json();

    return {
      success: true,
      theme,
    };
  } catch (error) {
    console.error("getCustomThemeById error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "获取自定义主题失败",
    };
  }
}

export async function getPublicCustomThemes(): Promise<
  ApiResponse<CustomThemeData[]>
> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.THEMES.PUBLIC_LIST, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("获取公开自定义主题失败:", errorText);
      return {
        success: false,
        message: `获取失败: ${errorText}`,
      };
    }

    interface ThemeListResponse {
      themes: CustomThemeData[];
      total: number;
    }

    const result = (await response.json()) as ThemeListResponse;
    const themes = result.themes || [];

    return {
      success: true,
      data: themes,
    };
  } catch (error) {
    console.error("getPublicCustomThemes error:", error);
    return {
      success: false,
      message:
        error instanceof Error ? error.message : "获取公开自定义主题失败",
      data: [],
    };
  }
}
