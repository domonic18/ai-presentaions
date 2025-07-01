import { themeService } from "@/lib/api/services";
import { ThemesResponse } from "@/types";
import { useCallback, useEffect, useState } from "react";

interface UseThemesReturn {
  themes: ThemesResponse["themes"] | null;
  isLoading: boolean;
  error: string | null;
  refreshThemes: () => Promise<void>;
}

/**
 * 主题管理Hook
 * 提供主题数据的加载和管理功能
 */
export const useThemes = (): UseThemesReturn => {
  const [themes, setThemes] = useState<ThemesResponse["themes"] | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasLoaded, setHasLoaded] = useState(false);

  const loadThemes = useCallback(async () => {
    if (isLoading) return; // 防止重复请求

    setIsLoading(true);
    setError(null);

    try {
      console.log("🎨 开始加载主题数据...");
      const response = await themeService.getThemes();
      setThemes(response.themes);
      setHasLoaded(true);
      console.log("✅ 主题数据加载成功:", response.themes);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "加载主题失败";
      setError(errorMessage);
      console.error("❌ 加载主题失败:", err);
    } finally {
      setIsLoading(false);
    }
  }, [isLoading]);

  const refreshThemes = useCallback(async () => {
    setHasLoaded(false); // 重置加载状态
    await loadThemes();
  }, [loadThemes]);

  useEffect(() => {
    if (!hasLoaded && !isLoading) {
      loadThemes();
    }
  }, [hasLoaded, isLoading, loadThemes]);

  return {
    themes,
    isLoading,
    error,
    refreshThemes,
  };
};
