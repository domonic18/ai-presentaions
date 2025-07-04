"use client";

import { API_ENDPOINTS } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";

// 定义响应类型
export interface FavoriteResponse {
  success: boolean;
  message?: string;
  isFavorited?: boolean;
}

export async function addToFavorites(
  documentId: string
): Promise<FavoriteResponse> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.FAVORITES.ADD(documentId), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("添加收藏失败:", errorText);
      return {
        success: false,
        message: `添加收藏失败: ${errorText}`,
      };
    }

    return {
      success: true,
      message: "添加收藏成功",
      isFavorited: true,
    };
  } catch (error) {
    console.error("addToFavorites error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "添加收藏失败",
    };
  }
}

export async function removeFromFavorites(
  documentId: string
): Promise<FavoriteResponse> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.FAVORITES.REMOVE(documentId), {
      method: "DELETE",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("移除收藏失败:", errorText);
      return {
        success: false,
        message: `移除收藏失败: ${errorText}`,
      };
    }

    return {
      success: true,
      message: "移除收藏成功",
      isFavorited: false,
    };
  } catch (error) {
    console.error("removeFromFavorites error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "移除收藏失败",
    };
  }
}

// 检查收藏状态
export async function checkFavoriteStatus(
  documentId: string
): Promise<FavoriteResponse & { isFavorited: boolean }> {
  try {
    if (!authClient.isAuthenticated()) {
      return {
        success: false,
        message: "用户未登录",
        isFavorited: false,
      };
    }

    const headers = authClient.getAuthHeaders();

    const response = await fetch(API_ENDPOINTS.FAVORITES.STATUS(documentId), {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
        ...headers,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("检查收藏状态失败:", errorText);
      return {
        success: false,
        message: `检查收藏状态失败: ${errorText}`,
        isFavorited: false,
      };
    }

    const result = (await response.json()) as { is_favorited: boolean };

    return {
      success: true,
      isFavorited: result.is_favorited,
    };
  } catch (error) {
    console.error("checkFavoriteStatus error:", error);
    return {
      success: false,
      message: error instanceof Error ? error.message : "检查收藏状态失败",
      isFavorited: false,
    };
  }
}
