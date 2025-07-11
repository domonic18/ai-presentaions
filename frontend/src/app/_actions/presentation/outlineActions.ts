"use client";

import { API_ENDPOINTS } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";

// 定义请求参数类型
export interface OutlineGenerationRequest {
  topic: string;
  language: string;
  selectedTextModel?: string;
  numberOfCards?: number;
}

// 定义返回值类型
interface OutlineGenerationSuccess {
  success: true;
  outline: string;
}

interface OutlineGenerationError {
  success: false;
  error: string;
}

export type OutlineGenerationResult =
  | OutlineGenerationSuccess
  | OutlineGenerationError;

// API错误响应类型
interface ApiErrorResponse {
  detail?: string;
  message?: string;
}

/**
 * 生成演示文稿大纲
 */
export async function generateOutlineAction(
  request: OutlineGenerationRequest
): Promise<OutlineGenerationResult> {
  try {
    console.log("🔍 [DEBUG] generateOutlineAction - 开始生成大纲");
    console.log("🔍 [DEBUG] 请求参数:", request);

    // 从authClient获取认证token
    const token = authClient.getToken();

    if (!token) {
      console.error("❌ [ERROR] 未找到认证token");
      throw new Error("请先登录");
    }

    console.log("🔍 [DEBUG] 找到认证token，准备调用后端API");

    // 构造发送给后端的请求体，匹配后端API期望的格式
    const requestBody = {
      prompt: request.topic,
      numberOfCards: request.numberOfCards ?? 8,
      language: request.language ?? "中文",
      model: request.selectedTextModel,
    };

    console.log("🔍 [DEBUG] 后端请求体:", JSON.stringify(requestBody));

    // 调用后端大纲生成API
    const response = await fetch(
      `${API_ENDPOINTS.MODELS.replace("/models", "")}/generate/outline/markdown`,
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
      const errorData = (await response.json()) as ApiErrorResponse;
      console.error("❌ [ERROR] 大纲生成失败:", errorData);
      throw new Error(errorData.detail ?? errorData.message ?? "大纲生成失败");
    }

    // 处理流式响应
    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error("无法读取响应数据");
    }

    let outline = "";
    const decoder = new TextDecoder();

    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        outline += chunk;
      }
    } finally {
      reader.releaseLock();
    }

    console.log("🔍 [DEBUG] 大纲生成成功，长度:", outline.length);

    return {
      success: true,
      outline,
    };
  } catch (error) {
    console.error("❌ [ERROR] 大纲生成错误:", error);
    return {
      success: false,
      error: error instanceof Error ? error.message : "大纲生成失败",
    };
  }
}

/**
 * 流式生成演示文稿大纲（用于实时显示）
 */
export async function generateOutlineStreamAction(
  request: OutlineGenerationRequest,
  onChunk: (chunk: string) => void
): Promise<OutlineGenerationResult> {
  try {
    console.log("🔍 [DEBUG] generateOutlineStreamAction - 开始流式生成大纲");
    console.log("🔍 [DEBUG] 请求参数:", request);

    // 从authClient获取认证token
    const token = authClient.getToken();

    if (!token) {
      console.error("❌ [ERROR] 未找到认证token");
      throw new Error("请先登录");
    }

    // 构造发送给后端的请求体
    const requestBody = {
      prompt: request.topic,
      numberOfCards: request.numberOfCards ?? 8,
      language: request.language ?? "中文",
      model: request.selectedTextModel,
    };

    console.log("🔍 [DEBUG] 后端请求体:", JSON.stringify(requestBody));

    // 调用后端大纲生成API
    const response = await fetch(
      `${API_ENDPOINTS.MODELS.replace("/models", "")}/generate/outline/markdown`,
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
      const errorData = (await response.json()) as ApiErrorResponse;
      console.error("❌ [ERROR] 流式大纲生成失败:", errorData);
      throw new Error(
        errorData.detail ?? errorData.message ?? "流式大纲生成失败"
      );
    }

    // 处理流式响应
    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error("无法读取响应数据");
    }

    let fullOutline = "";
    const decoder = new TextDecoder();

    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        fullOutline += chunk;

        // 调用回调函数处理每个chunk
        onChunk(chunk);
      }
    } finally {
      reader.releaseLock();
    }

    console.log("🔍 [DEBUG] 流式大纲生成完成，总长度:", fullOutline.length);

    return {
      success: true,
      outline: fullOutline,
    };
  } catch (error) {
    console.error("❌ [ERROR] 流式大纲生成错误:", error);
    return {
      success: false,
      error: error instanceof Error ? error.message : "流式大纲生成失败",
    };
  }
}
