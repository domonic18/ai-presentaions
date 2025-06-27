import { act, renderHook, waitFor } from "@testing-library/react";
import { useApiState } from "../useApiState";

describe("useApiState Hook", () => {
  describe("初始化", () => {
    it("使用默认初始状态", () => {
      const { result } = renderHook(() => useApiState());

      expect(result.current.data).toBeNull();
      expect(result.current.isLoading).toBe(false);
      expect(result.current.error).toBeNull();
    });

    it("使用自定义初始数据", () => {
      const initialData = { id: 1, name: "test" };
      const { result } = renderHook(() => useApiState(initialData));

      expect(result.current.data).toEqual(initialData);
      expect(result.current.isLoading).toBe(false);
      expect(result.current.error).toBeNull();
    });
  });

  describe("execute 方法", () => {
    it("成功执行API调用", async () => {
      const { result } = renderHook(() => useApiState<string>());
      const mockApiCall = jest.fn().mockResolvedValue("success");

      let executeResult: string | null = null;

      await act(async () => {
        executeResult = await result.current.execute(mockApiCall);
      });

      expect(executeResult).toBe("success");
      expect(result.current.data).toBe("success");
      expect(result.current.isLoading).toBe(false);
      expect(result.current.error).toBeNull();
      expect(mockApiCall).toHaveBeenCalledTimes(1);
    });

    it("处理API调用失败", async () => {
      const { result } = renderHook(() => useApiState<string>());
      const mockApiCall = jest.fn().mockRejectedValue(new Error("API错误"));

      let executeResult: string | null = null;

      await act(async () => {
        executeResult = await result.current.execute(mockApiCall);
      });

      expect(executeResult).toBeNull();
      expect(result.current.data).toBeNull();
      expect(result.current.isLoading).toBe(false);
      expect(result.current.error).toBe("API错误");
      expect(mockApiCall).toHaveBeenCalledTimes(1);
    });

    it("加载状态管理", async () => {
      const { result } = renderHook(() => useApiState<string>());
      const mockApiCall = jest
        .fn()
        .mockImplementation(
          () =>
            new Promise((resolve) => setTimeout(() => resolve("delayed"), 100))
        );

      // 开始执行
      act(() => {
        result.current.execute(mockApiCall);
      });

      // 立即检查加载状态
      expect(result.current.isLoading).toBe(true);
      expect(result.current.error).toBeNull();

      // 等待完成
      await waitFor(() => {
        expect(result.current.isLoading).toBe(false);
      });

      expect(result.current.data).toBe("delayed");
    });

    it("处理非Error类型的异常", async () => {
      const { result } = renderHook(() => useApiState<string>());
      const mockApiCall = jest.fn().mockRejectedValue("字符串错误");

      await act(async () => {
        await result.current.execute(mockApiCall);
      });

      expect(result.current.error).toBe("未知错误");
    });

    it("连续调用时清除之前的错误", async () => {
      const { result } = renderHook(() => useApiState<string>());

      // 第一次调用失败
      const failApiCall = jest.fn().mockRejectedValue(new Error("失败"));
      await act(async () => {
        await result.current.execute(failApiCall);
      });

      expect(result.current.error).toBe("失败");

      // 第二次调用成功
      const successApiCall = jest.fn().mockResolvedValue("成功");
      await act(async () => {
        await result.current.execute(successApiCall);
      });

      expect(result.current.error).toBeNull();
      expect(result.current.data).toBe("成功");
    });
  });

  describe("setData 方法", () => {
    it("更新数据", () => {
      const { result } = renderHook(() => useApiState<string>());

      act(() => {
        result.current.setData("新数据");
      });

      expect(result.current.data).toBe("新数据");
      expect(result.current.isLoading).toBe(false);
      expect(result.current.error).toBeNull();
    });

    it("设置为null", () => {
      const { result } = renderHook(() => useApiState("初始数据"));

      act(() => {
        result.current.setData(null);
      });

      expect(result.current.data).toBeNull();
    });
  });

  describe("setError 方法", () => {
    it("设置错误信息", () => {
      const { result } = renderHook(() => useApiState<string>());

      act(() => {
        result.current.setError("自定义错误");
      });

      expect(result.current.error).toBe("自定义错误");
      expect(result.current.data).toBeNull();
      expect(result.current.isLoading).toBe(false);
    });

    it("设置错误为null", () => {
      const { result } = renderHook(() => useApiState<string>());

      // 先设置错误
      act(() => {
        result.current.setError("错误信息");
      });

      // 再清除错误
      act(() => {
        result.current.setError(null);
      });

      expect(result.current.error).toBeNull();
    });
  });

  describe("clearError 方法", () => {
    it("清除错误信息", () => {
      const { result } = renderHook(() => useApiState<string>());

      // 先设置错误
      act(() => {
        result.current.setError("错误信息");
      });

      expect(result.current.error).toBe("错误信息");

      // 清除错误
      act(() => {
        result.current.clearError();
      });

      expect(result.current.error).toBeNull();
    });
  });

  describe("reset 方法", () => {
    it("重置为默认初始状态", () => {
      const { result } = renderHook(() => useApiState<string>());

      // 设置一些状态
      act(() => {
        result.current.setData("测试数据");
        result.current.setError("测试错误");
      });

      // 重置
      act(() => {
        result.current.reset();
      });

      expect(result.current.data).toBeNull();
      expect(result.current.isLoading).toBe(false);
      expect(result.current.error).toBeNull();
    });

    it("重置为自定义初始状态", () => {
      const initialData = { id: 1, name: "initial" };
      const { result } = renderHook(() => useApiState(initialData));

      // 修改状态
      act(() => {
        result.current.setData({ id: 2, name: "modified" });
        result.current.setError("错误");
      });

      // 重置
      act(() => {
        result.current.reset();
      });

      expect(result.current.data).toEqual(initialData);
      expect(result.current.isLoading).toBe(false);
      expect(result.current.error).toBeNull();
    });
  });

  describe("函数稳定性", () => {
    it("execute函数在重新渲染时保持稳定", () => {
      const { result, rerender } = renderHook(() => useApiState<string>());
      const firstExecute = result.current.execute;

      rerender();

      expect(result.current.execute).toBe(firstExecute);
    });

    it("其他方法在重新渲染时保持稳定", () => {
      const { result, rerender } = renderHook(() => useApiState<string>());

      const functions = {
        setData: result.current.setData,
        setError: result.current.setError,
        clearError: result.current.clearError,
        reset: result.current.reset,
      };

      rerender();

      expect(result.current.setData).toBe(functions.setData);
      expect(result.current.setError).toBe(functions.setError);
      expect(result.current.clearError).toBe(functions.clearError);
      expect(result.current.reset).toBe(functions.reset);
    });
  });

  describe("TypeScript类型支持", () => {
    it("支持泛型类型", async () => {
      interface User {
        id: number;
        name: string;
      }

      const { result } = renderHook(() => useApiState<User>());
      const mockApiCall = jest.fn().mockResolvedValue({ id: 1, name: "John" });

      await act(async () => {
        await result.current.execute(mockApiCall);
      });

      expect(result.current.data).toEqual({ id: 1, name: "John" });
    });

    it("支持原始类型", async () => {
      const { result } = renderHook(() => useApiState<number>());
      const mockApiCall = jest.fn().mockResolvedValue(42);

      await act(async () => {
        await result.current.execute(mockApiCall);
      });

      expect(result.current.data).toBe(42);
    });
  });

  describe("实际使用场景", () => {
    it("模拟获取用户列表", async () => {
      interface User {
        id: number;
        name: string;
        email: string;
      }

      const { result } = renderHook(() => useApiState<User[]>());

      const mockUsers: User[] = [
        { id: 1, name: "Alice", email: "alice@example.com" },
        { id: 2, name: "Bob", email: "bob@example.com" },
      ];

      const fetchUsers = jest.fn().mockResolvedValue(mockUsers);

      await act(async () => {
        await result.current.execute(fetchUsers);
      });

      expect(result.current.data).toHaveLength(2);
      expect(result.current.data?.[0]).toEqual(mockUsers[0]);
      expect(result.current.isLoading).toBe(false);
      expect(result.current.error).toBeNull();
    });

    it("模拟表单提交流程", async () => {
      const { result } = renderHook(() => useApiState<{ success: boolean }>());

      // 模拟表单提交
      const submitForm = jest.fn().mockResolvedValue({ success: true });

      await act(async () => {
        await result.current.execute(submitForm);
      });

      expect(result.current.data?.success).toBe(true);

      // 重置表单状态
      act(() => {
        result.current.reset();
      });

      expect(result.current.data).toBeNull();
    });

    it("处理网络错误场景", async () => {
      const { result } = renderHook(() => useApiState<unknown>());

      const networkError = jest
        .fn()
        .mockRejectedValue(new Error("网络连接失败"));

      await act(async () => {
        await result.current.execute(networkError);
      });

      expect(result.current.error).toBe("网络连接失败");
      expect(result.current.data).toBeNull();

      // 手动清除错误
      act(() => {
        result.current.clearError();
      });

      expect(result.current.error).toBeNull();
    });
  });
});
