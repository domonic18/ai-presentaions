import { modelService } from "@/lib/api/services";
import { AIModel, AIModelsResponse } from "@/types";
import { useCallback, useEffect, useState } from "react";

interface UseModelsReturn {
  textModels: AIModel[];
  imageModels: AIModel[];
  allModels: AIModelsResponse | null;
  isLoading: boolean;
  error: string | null;
  refreshModels: () => Promise<void>;
  getDefaultTextModel: () => string;
  getDefaultImageModel: () => string;
}

/**
 * AI模型管理Hook
 * 提供AI模型数据的加载和管理功能
 */
export const useModels = (): UseModelsReturn => {
  const [allModels, setAllModels] = useState<AIModelsResponse | null>(null);
  const [textModels, setTextModels] = useState<AIModel[]>([]);
  const [imageModels, setImageModels] = useState<AIModel[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasLoaded, setHasLoaded] = useState(false);

  const loadModels = useCallback(async () => {
    if (isLoading) return; // 防止重复请求

    setIsLoading(true);
    setError(null);

    try {
      console.log("🤖 开始加载AI模型数据...");

      // 获取所有模型
      const response = await modelService.getModels();
      setAllModels(response);

      // 设置文本模型
      const textModelList = response.text_models || [];
      setTextModels(textModelList);

      // 设置图像模型
      const imageModelList = response.image_models || [];
      setImageModels(imageModelList);

      setHasLoaded(true);
      console.log("✅ AI模型数据加载成功:", {
        textModels: textModelList.length,
        imageModels: imageModelList.length,
      });
    } catch (err) {
      const errorMessage =
        err instanceof Error ? err.message : "加载AI模型失败";
      setError(errorMessage);
      console.error("❌ 加载AI模型失败:", err);
    } finally {
      setIsLoading(false);
    }
  }, [isLoading]);

  const refreshModels = useCallback(async () => {
    setHasLoaded(false); // 重置加载状态
    await loadModels();
  }, [loadModels]);

  const getDefaultTextModel = useCallback((): string => {
    if (allModels?.defaults?.text_model) {
      return allModels.defaults.text_model;
    }

    // 如果没有默认模型，返回第一个可用的文本模型
    const availableModel = textModels.find((m) => m.is_available !== false);
    return availableModel?.name || "qwen/qwen3-32b";
  }, [allModels, textModels]);

  const getDefaultImageModel = useCallback((): string => {
    if (allModels?.defaults?.image_model) {
      return allModels.defaults.image_model;
    }

    // 如果没有默认模型，返回第一个可用的图像模型
    const availableModel = imageModels.find((m) => m.is_available !== false);
    return availableModel?.name || "DALL-E-3";
  }, [allModels, imageModels]);

  useEffect(() => {
    if (!hasLoaded && !isLoading) {
      loadModels();
    }
  }, [hasLoaded, isLoading, loadModels]);

  return {
    textModels,
    imageModels,
    allModels,
    isLoading,
    error,
    refreshModels,
    getDefaultTextModel,
    getDefaultImageModel,
  };
};
