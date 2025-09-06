"use client";

import { API_ENDPOINTS } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";

// 生成唯一的request_id
function generateRequestId(): string {
  return `req_${Date.now()}_${Math.random().toString(36).slice(2, 11)}`;
}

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

// 演示文稿生成请求类型
export interface PresentationGenerationRequest {
  title: string;
  outline: string[];
  slide_count: number;
  language: string;
  tone: string;
  theme: string;
  model: string;
  image_model?: string;
}

// 演示文稿生成结果类型
export interface PresentationGenerationResult {
  success: boolean;
  error?: string;
  request_id?: string;
}

/**
 * 流式生成演示文稿幻灯片 - 旧接口（逐步弃用）
 * @deprecated 使用新的SSE流式接口替代
 */
export async function generatePresentationStreamAction(
  request: PresentationGenerationRequest,
  onChunk: (chunk: string) => void
): Promise<PresentationGenerationResult> {
  try {
    console.log(
      "🔍 [DEBUG] generatePresentationStreamAction - 开始流式生成演示文稿（旧接口）"
    );
    console.log("🔍 [DEBUG] 请求参数:", request);

    // 从authClient获取认证token
    const token = authClient.getToken();

    if (!token) {
      console.error("❌ [ERROR] 未找到认证token");
      throw new Error("请先登录");
    }

    // 构造发送给后端的请求体
    const requestBody = {
      title: request.title,
      outline: request.outline,
      language: request.language,
      tone: request.tone,
      model: request.model,
    };

    console.log("🔍 [DEBUG] 后端请求体:", JSON.stringify(requestBody));

    // 调用后端演示文稿生成API
    const response = await fetch(
      `${API_ENDPOINTS.MODELS.replace("/models", "")}/generate/slides`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(requestBody),
      }
    );

    console.log("🔍 [DEBUG] 后端API响应状态:", response.status);

    if (!response.ok) {
      const errorText = await response.text();
      console.error("❌ [ERROR] 流式演示文稿生成失败:", errorText);
      throw new Error(`演示文稿生成失败: ${errorText}`);
    }

    // 处理流式响应
    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error("无法读取响应数据");
    }

    const decoder = new TextDecoder();

    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });

        // 调用回调函数处理每个chunk
        onChunk(chunk);
      }
    } finally {
      reader.releaseLock();
    }

    console.log("🔍 [DEBUG] 流式演示文稿生成完成");

    return {
      success: true,
    };
  } catch (error) {
    console.error("❌ [ERROR] 流式演示文稿生成错误:", error);
    return {
      success: false,
      error: error instanceof Error ? error.message : "流式演示文稿生成失败",
    };
  }
}

/**
 * 启动SSE流式生成演示文稿 - 新接口
 */
export async function startPresentationStreamGeneration(
  request: PresentationGenerationRequest,
  presentationId: string
): Promise<PresentationGenerationResult> {
  try {
    console.log(
      "🔍 [DEBUG] startPresentationStreamGeneration - 启动SSE流式生成"
    );
    console.log("🔍 [DEBUG] 请求参数:", request);
    console.log("🔍 [DEBUG] 演示文稿ID:", presentationId);

    // 从authClient获取认证token
    const token = authClient.getToken();

    if (!token) {
      console.error("❌ [ERROR] 未找到认证token");
      throw new Error("请先登录");
    }

    // 构造发送给后端的请求体
    // 前端生成request_id
    const request_id = generateRequestId();
    
    const requestBody = {
      title: request.title,
      outline: request.outline,
      slide_count: request.outline.length, // 根据大纲长度计算幻灯片数量
      language: request.language,
      tone: request.tone,
      theme: request.theme,
      model: request.model,
      image_model: request.image_model,
      request_id: request_id, // 前端生成request_id
    };

    console.log("🔍 [DEBUG] 后端请求体:", JSON.stringify(requestBody));

    // 调用后端SSE流式生成API
    const response = await fetch(
      `${API_ENDPOINTS.STREAM}`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(requestBody),
      }
    );

    console.log("🔍 [DEBUG] 后端API响应状态:", response.status);

    if (!response.ok) {
      const errorText = await response.text();
      console.error("❌ [ERROR] 启动SSE流式生成失败:", errorText);
      throw new Error(`启动流式生成失败: ${errorText}`);
    }

    // SSE流式响应，不需要解析JSON
    console.log("🔍 [DEBUG] SSE流式生成启动成功，请求ID:", request_id);

    return {
      success: true,
      request_id: request_id
    };
  } catch (error) {
    console.error("❌ [ERROR] 启动SSE流式生成错误:", error);
    return {
      success: false,
      error: error instanceof Error ? error.message : "启动流式生成失败",
    };
  }
}
