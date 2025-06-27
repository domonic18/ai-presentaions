import { useCallback, useRef, useState } from "react";

interface ApiState<T = unknown> {
  data: T | null;
  isLoading: boolean;
  error: string | null;
}

interface UseApiStateReturn<T> extends ApiState<T> {
  execute: (apiCall: () => Promise<T>) => Promise<T | null>;
  setData: (data: T | null) => void;
  setError: (error: string | null) => void;
  clearError: () => void;
  reset: () => void;
}

/**
 * 通用的API状态管理Hook
 * 用于简化异步操作的状态管理
 */
export const useApiState = <T = unknown>(
  initialData: T | null = null
): UseApiStateReturn<T> => {
  const [state, setState] = useState<ApiState<T>>({
    data: initialData,
    isLoading: false,
    error: null,
  });

  // 使用useRef来存储初始数据，避免依赖数组变化
  const initialDataRef = useRef(initialData);

  const execute = useCallback(
    async (apiCall: () => Promise<T>): Promise<T | null> => {
      setState((prev) => ({ ...prev, isLoading: true, error: null }));

      try {
        const result = await apiCall();
        setState((prev) => ({ ...prev, data: result, isLoading: false }));
        return result;
      } catch (error) {
        const errorMessage =
          error instanceof Error ? error.message : "未知错误";
        setState((prev) => ({
          ...prev,
          error: errorMessage,
          isLoading: false,
        }));
        return null;
      }
    },
    [] // 移除依赖，execute函数保持稳定
  );

  const setData = useCallback((data: T | null) => {
    setState((prev) => ({ ...prev, data }));
  }, []);

  const setError = useCallback((error: string | null) => {
    setState((prev) => ({ ...prev, error }));
  }, []);

  const clearError = useCallback(() => {
    setState((prev) => ({ ...prev, error: null }));
  }, []);

  const reset = useCallback(() => {
    setState({
      data: initialDataRef.current,
      isLoading: false,
      error: null,
    });
  }, []); // 使用ref中的值，避免依赖变化

  return {
    ...state,
    execute,
    setData,
    setError,
    clearError,
    reset,
  };
};
