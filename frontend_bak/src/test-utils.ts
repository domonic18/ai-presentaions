// 测试工具文件 - 提供通用的测试帮助函数

// 模拟API响应的工具函数
export const createMockApiResponse = <T>(data: T, delay = 0): Promise<T> => {
  return new Promise((resolve) => {
    setTimeout(() => resolve(data), delay);
  });
};

export const createMockApiError = (
  message: string,
  delay = 0
): Promise<never> => {
  return new Promise((_, reject) => {
    setTimeout(() => reject(new Error(message)), delay);
  });
};

// 模拟localStorage
export const mockLocalStorage = () => {
  const store: Record<string, string> = {};

  return {
    getItem: jest.fn((key: string) => store[key] || null),
    setItem: jest.fn((key: string, value: string) => {
      store[key] = value;
    }),
    removeItem: jest.fn((key: string) => {
      delete store[key];
    }),
    clear: jest.fn(() => {
      Object.keys(store).forEach((key) => delete store[key]);
    }),
  };
};

// 创建模拟EventSource
export const createMockEventSource = () => {
  const mockEventSource = {
    onopen: jest.fn(),
    onmessage: jest.fn(),
    onerror: jest.fn(),
    close: jest.fn(),
    readyState: 1,
    CONNECTING: 0,
    OPEN: 1,
    CLOSED: 2,
    url: "",
    withCredentials: false,
    addEventListener: jest.fn(),
    removeEventListener: jest.fn(),
    dispatchEvent: jest.fn(),
  };

  // 模拟发送消息的方法
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const sendMessage = (data: any) => {
    const event = {
      data: JSON.stringify(data),
      type: "message",
      target: mockEventSource,
      currentTarget: mockEventSource,
    };
    if (mockEventSource.onmessage) {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      mockEventSource.onmessage(event as any);
    }
  };

  return {
    mockEventSource,
    sendMessage,
  };
};

// 重新导出testing-library的所有内容
export * from "@testing-library/react";
