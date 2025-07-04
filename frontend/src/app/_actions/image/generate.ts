"use server";

import { authClient } from "@/lib/auth/auth-client";

export type ImageModelList =
  | "dall-e-3"
  | "dall-e-2"
  | "midjourney"
  | "stable-diffusion";

export async function generateImageAction(
  prompt: string,
  model: ImageModelList = "dall-e-3"
) {
  try {
    // 获取认证token
    const token = authClient.getToken();
    if (!token) {
      throw new Error("请先登录");
    }

    // 调用后端图像生成API
    const apiUrl = "http://localhost:8000"; // 临时硬编码
    const response = await fetch(`${apiUrl}/api/v1/images/generate`, {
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

    if (!response.ok) {
      const errorData = (await response.json()) as { detail?: string };
      throw new Error(errorData.detail ?? "图像生成失败");
    }

    const result = await response.json();

    return {
      success: true,
      image: result,
    };
  } catch (error) {
    console.error("图像生成错误:", error);
    return {
      success: false,
      error: error instanceof Error ? error.message : "图像生成失败",
    };
  }
}
