"use client";

import { API_ENDPOINTS } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";

export type ImageModelList =
  | "dall-e-3"
  | "dall-e-2"
  | "midjourney"
  | "stable-diffusion";

// 定义返回值类型
interface ImageGenerationSuccess {
  success: true;
  image: {
    url: string;
    id: string;
    prompt: string;
  };
}

interface ImageGenerationError {
  success: false;
  error: string;
}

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

    // 调用后端图像生成API
    const response = await fetch(API_ENDPOINTS.IMAGES.GENERATE, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        prompt,
        model,
        size: "1024x768",
        quality: "standard",
      }),
    });

    console.log("🔍 [DEBUG] 后端API响应状态:", response.status);

    if (!response.ok) {
      const errorData = (await response.json()) as { detail?: string };
      console.error("❌ [ERROR] 图像生成失败:", errorData);
      throw new Error(errorData.detail ?? "图像生成失败");
    }

    const result = await response.json();
    console.log("🔍 [DEBUG] 图像生成成功");

    // 直接返回后端的响应，不再包装一层
    return result as ImageGenerationSuccess;
  } catch (error) {
    console.error("❌ [ERROR] 图像生成错误:", error);
    return {
      success: false,
      error: error instanceof Error ? error.message : "图像生成失败",
    };
  }
}
