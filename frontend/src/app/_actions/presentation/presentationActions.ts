"use client";

import { API_ENDPOINTS } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";

// 定义响应类型
export interface ApiResponse<T = unknown> {
  success: boolean;
  message?: string;
  data?: T;
  presentation?: T;
  partialSuccess?: boolean;
}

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

export async function createPresentation(data: {
  title: string;
  content?: Record<string, unknown>;
  theme?: string;
  image_model?: string;
  presentation_style?: string;
  language?: string;
}): Promise<ApiResponse<PresentationData>> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.PRESENTATIONS.BASE, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
      body: JSON.stringify({
        title: data.title,
        content: data.content ?? {},
        theme: data.theme ?? "default",
        image_model: data.image_model,
        presentation_style: data.presentation_style,
        language: data.language ?? "zh-CN",
        is_public: false,
      }),
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("创建演示文稿失败:", errorText);
      return {
        success: false,
        message: `创建失败: ${errorText}`,
      };
    }

    const presentation: PresentationData = await response.json();

    return {
      success: true,
      presentation,
    };
  } catch (error) {
    console.error("createPresentation error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "创建演示文稿失败",
    };
  }
}

export async function createEmptyPresentation(
  title?: string
): Promise<ApiResponse<PresentationData>> {
  const presentationTitle =
    title ?? `新演示文稿 ${new Date().toLocaleDateString()}`;

  // 从presentation state获取当前的theme设置
  const { theme, imageModel, presentationStyle, language } = await import(
    "@/states/presentation-state"
  ).then((module) => module.usePresentationState.getState());

  return createPresentation({
    title: presentationTitle,
    content: { slides: [] },
    theme: typeof theme === "string" ? theme : "default",
    image_model: imageModel,
    presentation_style: presentationStyle,
    language: language || "zh-CN",
  });
}

export async function updatePresentation(
  id: string,
  data: Partial<{
    title: string;
    content: Record<string, unknown>;
    theme: string;
    image_model: string;
    presentation_style: string;
    language: string;
    outline: string[];
    is_public: boolean;
  }>
): Promise<ApiResponse<PresentationData>> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.PRESENTATIONS.BY_ID(id), {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("更新演示文稿失败:", errorText);
      return {
        success: false,
        message: `更新失败: ${errorText}`,
      };
    }

    const presentation: PresentationData = await response.json();

    return {
      success: true,
      presentation,
    };
  } catch (error) {
    console.error("updatePresentation error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "更新演示文稿失败",
    };
  }
}

export async function updatePresentationTitle(
  id: string,
  title: string
): Promise<ApiResponse<PresentationData>> {
  return updatePresentation(id, { title });
}

export async function deletePresentation(id: string): Promise<ApiResponse> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.PRESENTATIONS.BY_ID(id), {
      method: "DELETE",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("删除演示文稿失败:", errorText);
      return {
        success: false,
        message: `删除失败: ${errorText}`,
      };
    }

    return {
      success: true,
      message: "演示文稿删除成功",
    };
  } catch (error) {
    console.error("deletePresentation error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "删除演示文稿失败",
    };
  }
}

export async function deletePresentations(ids: string[]): Promise<ApiResponse> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    if (ids.length === 0) {
      return {
        success: true,
        message: "没有要删除的演示文稿",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(`${API_ENDPOINTS.PRESENTATIONS.BASE}/batch`, {
      method: "DELETE",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
      body: JSON.stringify(ids),
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("批量删除演示文稿失败:", errorText);
      return {
        success: false,
        message: `批量删除失败: ${errorText}`,
      };
    }

    const result = (await response.json()) as {
      message?: string;
      partial_success?: boolean;
    };

    return {
      success: true,
      message: result.message ?? "演示文稿删除成功",
      partialSuccess: result.partial_success,
    };
  } catch (error) {
    console.error("deletePresentations error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "批量删除演示文稿失败",
    };
  }
}

export async function getPresentation(
  id: string
): Promise<ApiResponse<PresentationData>> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.PRESENTATIONS.BY_ID(id), {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("获取演示文稿失败:", errorText);
      return {
        success: false,
        message: `获取失败: ${errorText}`,
      };
    }

    const presentation: PresentationData = await response.json();

    return {
      success: true,
      presentation,
    };
  } catch (error) {
    console.error("getPresentation error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "获取演示文稿失败",
    };
  }
}

export async function getPresentationContent(
  id: string
): Promise<ApiResponse<PresentationData>> {
  return getPresentation(id);
}

export async function updatePresentationTheme(
  id: string,
  theme: string
): Promise<ApiResponse<PresentationData>> {
  return updatePresentation(id, { theme });
}

export async function duplicatePresentation(
  id: string
): Promise<ApiResponse<PresentationData>> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.PRESENTATIONS.DUPLICATE(id), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("复制演示文稿失败:", errorText);
      return {
        success: false,
        message: `复制失败: ${errorText}`,
      };
    }

    const presentation: PresentationData = await response.json();

    return {
      success: true,
      presentation,
    };
  } catch (error) {
    console.error("duplicatePresentation error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "复制演示文稿失败",
    };
  }
}

// 分享演示文稿（设置为公开）
export async function sharePresentation(
  id: string
): Promise<ApiResponse<PresentationData>> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.PRESENTATIONS.SHARE(id), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("分享演示文稿失败:", errorText);
      return {
        success: false,
        message: `分享失败: ${errorText}`,
      };
    }

    const presentation: PresentationData = await response.json();

    return {
      success: true,
      presentation,
    };
  } catch (error) {
    console.error("sharePresentation error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "分享演示文稿失败",
    };
  }
}

// 取消分享演示文稿（设置为私有）
export async function unsharePresentation(
  id: string
): Promise<ApiResponse<PresentationData>> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.PRESENTATIONS.UNSHARE(id), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("取消分享演示文稿失败:", errorText);
      return {
        success: false,
        message: `取消分享失败: ${errorText}`,
      };
    }

    const presentation: PresentationData = await response.json();

    return {
      success: true,
      presentation,
    };
  } catch (error) {
    console.error("unsharePresentation error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "取消分享演示文稿失败",
    };
  }
}

// 获取公开分享的演示文稿（无需登录）
export async function getSharedPresentation(
  id: string
): Promise<ApiResponse<PresentationData>> {
  try {
    const response = await fetch(API_ENDPOINTS.PRESENTATIONS.SHARED(id), {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("获取公开分享演示文稿失败:", errorText);
      return {
        success: false,
        message: `获取失败: ${errorText}`,
      };
    }

    const presentation: PresentationData = await response.json();

    return {
      success: true,
      presentation,
    };
  } catch (error) {
    console.error("getSharedPresentation error:", error);
    return {
      success: false,
      message:
        error instanceof Error ? error.message : "获取公开分享演示文稿失败",
    };
  }
}
