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

export async function generateImageDirectAction(
  prompt: string,
  model: ImageModelList = "dall-e-3",
  width = 1024,
  height = 1024
): Promise<ImageGenerationResult> {
  try {
    // 🔍 添加调试信息 - 直接图像生成开始
    console.log("🔍 [DEBUG] generateImageDirectAction - 开始直接生成图像");
    console.log("🔍 [DEBUG] Prompt:", prompt);
    console.log("🔍 [DEBUG] Model:", model);
    console.log("🔍 [DEBUG] Size:", `${width}x${height}`);

    // 从authClient获取认证token
    const token = authClient.getToken();

    if (!token) {
      console.error("❌ [ERROR] 未找到认证token");
      throw new Error("请先登录");
    }

    console.log("🔍 [DEBUG] 找到认证token，准备调用后端直接生成API");

    // 构建请求参数
    const requestBody = {
      prompt,
      model_name: model,
      width,
      height,
      style: "standard",
    };

    console.log("🔍 [DEBUG] 请求参数:", JSON.stringify(requestBody));

    // 调用后端直接图像生成API
    const response = await fetch(API_ENDPOINTS.IMAGES.GENERATE_DIRECT, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(requestBody),
    });

    console.log("🔍 [DEBUG] 后端直接生成API响应状态:", response.status);

    if (!response.ok) {
      const errorData = (await response.json()) as ApiErrorResponse;
      console.error("❌ [ERROR] 直接图像生成失败:", errorData);
      
      // 根据不同的错误类型提供友好的错误信息
      let userFriendlyError = "直接图像生成失败";
      
      if (errorData.detail) {
        if (errorData.detail.includes("第三方API服务暂时不可用")) {
          userFriendlyError = "图像生成服务暂时不可用，请稍后重试";
        } else if (errorData.detail.includes("API调用频率超限")) {
          userFriendlyError = "请求过于频繁，请稍后重试";
        } else if (errorData.detail.includes("API认证失败")) {
          userFriendlyError = "服务配置错误，请联系管理员";
        } else if (errorData.detail.includes("API请求参数错误")) {
          userFriendlyError = "请求参数错误，请检查输入";
        } else if (errorData.detail.includes("API密钥未配置")) {
          userFriendlyError = "图像生成模型未配置API密钥，请通过管理界面配置";
        } else {
          userFriendlyError = errorData.detail;
        }
      } else if (errorData.message) {
        userFriendlyError = errorData.message;
      }
      
      throw new Error(userFriendlyError);
    }

    const result = (await response.json()) as ApiResponse;
    console.log("🔍 [DEBUG] 直接图像生成成功:", result);

    // 验证返回结果格式
    if (!result || result.success !== true || !result.image?.url) {
      console.error("❌ [ERROR] 返回结果格式不正确:", result);
      console.error("❌ [ERROR] 详细结构检查:", {
        hasResult: !!result,
        success: result?.success,
        hasImage: !!result?.image,
        imageUrl: result?.image?.url,
        imageStructure: result?.image
      });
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
    console.error("❌ [ERROR] 直接图像生成错误:", error);
    return {
      success: false,
      error: error instanceof Error ? error.message : "直接图像生成失败",
    };
  }
}