"use client";

import { API_ENDPOINTS } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";

export type ImageModelList = "dall-e-3" | "Kwai-Kolors/Kolors";

// 定义返回值类型
interface ImageGenerationSuccess {
  success: true;
  image: {
    url: string;
    id?: string;
    prompt: string;
  };
  warning?: string;
}

interface ImageGenerationError {
  success: false;
  error: string;
}

// API错误响应类型
interface ApiErrorResponse {
  detail?: string;
  message?: string;
}

// API响应类型
type ApiResponse = {
  success?: boolean;
  image?: {
    url?: string;
    id?: string;
    prompt?: string;
  };
  warning?: string;
  error?: string;
};

export type ImageGenerationResult =
  | ImageGenerationSuccess
  | ImageGenerationError;

export async function generateImageAction(
  prompt: string,
  model: ImageModelList = "dall-e-3"
): Promise<ImageGenerationResult> {
  try {
    // 🔍 添加调试信息 - 图像生成开始
    console.log("🔍 [DEBUG] generateImageAction - 开始生成图像");
    console.log("🔍 [DEBUG] Prompt:", prompt);
    console.log("🔍 [DEBUG] Model:", model);

    // 从authClient获取认证token
    const token = authClient.getToken();

    if (!token) {
      console.error("❌ [ERROR] 未找到认证token");
      throw new Error("请先登录");
    }

    console.log("🔍 [DEBUG] 找到认证token，准备调用后端API");

    // 构建请求参数
    const requestBody = {
      prompt,
      model_name: model,
      width: 1024,
      height: 768,
      style: "standard",
    };

    console.log("🔍 [DEBUG] 请求参数:", JSON.stringify(requestBody));

    // 调用后端图像生成API
    const response = await fetch(API_ENDPOINTS.IMAGES.GENERATE, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(requestBody),
    });

    console.log("🔍 [DEBUG] 后端API响应状态:", response.status);

    if (!response.ok) {
      const errorData = (await response.json()) as ApiErrorResponse;
      console.error("❌ [ERROR] 图像生成失败:", errorData);
      throw new Error(errorData.detail ?? errorData.message ?? "图像生成失败");
    }

    const result = (await response.json()) as ApiResponse;
    console.log("🔍 [DEBUG] 图像生成成功:", result);

    // 验证返回结果格式
    if (!result || result.success !== true || !result.image?.url) {
      console.error("❌ [ERROR] 返回结果格式不正确:", result);
      throw new Error("返回结果格式不正确");
    }

    // 如果有警告信息，记录日志
    if (result.warning) {
      console.warn("⚠️ [WARNING]", result.warning);
    }

    return {
      success: true,
      image: {
        url: result.image.url,
        id: result.image.id,
        prompt: result.image.prompt ?? prompt,
      },
      warning: result.warning,
    };
  } catch (error) {
    console.error("❌ [ERROR] 图像生成错误:", error);
    return {
      success: false,
      error: error instanceof Error ? error.message : "图像生成失败",
    };
  }
}
