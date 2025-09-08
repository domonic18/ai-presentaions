import { authClient } from "@/lib/auth/auth-client";
import { API_ENDPOINTS } from "@/lib/api-config";

export interface ModelConfig {
  name: string;
  description: string;
  provider: string;
  enabled: boolean;
  api_key?: string;
  base_url?: string;
  temperature?: number;
  max_tokens?: number;
  timeout?: number;
  max_retries?: number;
}

export interface ModelsResponse {
  text_models: ModelConfig[];
  image_models: ModelConfig[];
  embedding_models: ModelConfig[];
  defaults: {
    text_model?: string;
    image_model?: string;
    embedding_model?: string;
  };
}

export interface ApiResponse<T = unknown> {
  success: boolean;
  message?: string;
  data?: T;
}

/**
 * 获取所有可用的AI模型
 */
export async function getAvailableModels(): Promise<ApiResponse<ModelsResponse>> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.MODELS.BASE, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("获取模型列表失败:", errorText);
      return {
        success: false,
        message: `获取模型列表失败: ${errorText}`,
      };
    }

    const modelsData: ModelsResponse = await response.json();

    return {
      success: true,
      data: modelsData,
    };
  } catch (error) {
    console.error("getAvailableModels error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "获取模型列表失败",
    };
  }
}

/**
 * 获取指定类型的模型列表
 */
export async function getModelsByType(
  modelType: "text" | "image" | "embedding"
): Promise<ApiResponse<ModelConfig[]>> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(`${API_ENDPOINTS.MODELS.BASE}?model_type=${modelType}`, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error(`获取${modelType}模型列表失败:`, errorText);
      return {
        success: false,
        message: `获取${modelType}模型列表失败: ${errorText}`,
      };
    }

    const result = await response.json();

    return {
      success: true,
      data: result.models || [],
    };
  } catch (error) {
    console.error("getModelsByType error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : `获取${modelType}模型列表失败`,
    };
  }
}
