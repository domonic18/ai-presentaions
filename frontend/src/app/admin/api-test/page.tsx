"use client";

import {
  ArrowPathIcon,
  BeakerIcon,
  CheckCircleIcon,
  ClipboardDocumentIcon,
  ClockIcon,
  PlayIcon,
  XCircleIcon,
} from "@heroicons/react/24/outline";
import React, { useState } from "react";

interface ApiTest {
  id: string;
  name: string;
  method: "GET" | "POST" | "PUT" | "DELETE";
  endpoint: string;
  description: string;
  requiresAuth: boolean;
  sampleBody?: Record<string, unknown>;
}

interface TestResult {
  id: string;
  testId: string;
  timestamp: Date;
  status: "success" | "error";
  statusCode: number;
  duration: number;
  response: unknown;
  error?: string;
}

const ApiTestPage: React.FC = () => {
  // 认证相关
  const [email, setEmail] = useState("debuguser@example.com");
  const [password, setPassword] = useState("password123");
  const [baseUrl, setBaseUrl] = useState("http://localhost:8000/api/v1");
  const [accessToken, setAccessToken] = useState("");

  // 测试状态
  const [results, setResults] = useState<TestResult[]>([]);
  const [isRunning, setIsRunning] = useState<string | null>(null);
  const [status, setStatus] = useState({
    message: "准备就绪",
    type: "info" as "info" | "success" | "error",
  });

  // API测试配置
  const apiTests: ApiTest[] = [
    {
      id: "auth-register",
      name: "用户注册",
      method: "POST",
      endpoint: "/auth/register",
      description: "测试用户注册接口",
      requiresAuth: false,
      sampleBody: {
        email: "test@example.com",
        password: "password123",
        full_name: "Test User",
      },
    },
    {
      id: "auth-login",
      name: "用户登录",
      method: "POST",
      endpoint: "/auth/login",
      description: "测试用户登录接口",
      requiresAuth: false,
      sampleBody: {
        username: "debuguser@example.com",
        password: "password123",
      },
    },
    {
      id: "models-list",
      name: "获取模型列表",
      method: "GET",
      endpoint: "/models",
      description: "获取可用的AI模型列表",
      requiresAuth: true,
    },
    {
      id: "user-profile",
      name: "用户信息",
      method: "GET",
      endpoint: "/auth/me",
      description: "获取当前用户信息",
      requiresAuth: true,
    },
    {
      id: "presentation-list",
      name: "演示文稿列表",
      method: "GET",
      endpoint: "/presentations",
      description: "获取用户的演示文稿列表",
      requiresAuth: true,
    },
    {
      id: "generation-outline",
      name: "生成大纲",
      method: "POST",
      endpoint: "/generation/outline",
      description: "测试AI大纲生成接口",
      requiresAuth: true,
      sampleBody: {
        title: "API测试演示文稿",
        input_content: "这是一个用于测试API接口的演示文稿",
        slide_count: 5,
        language: "zh",
        ai_model_name: "qwen/qwen3-32b",
      },
    },
    {
      id: "generation-create",
      name: "创建生成任务",
      method: "POST",
      endpoint: "/generation/create",
      description: "创建AI生成任务",
      requiresAuth: true,
      sampleBody: {
        title: "API测试演示文稿",
        input_content: "这是一个用于测试API接口的演示文稿",
        slide_count: 3,
        language: "zh",
        theme: "default",
        ai_model_name: "qwen/qwen3-32b",
      },
    },
    {
      id: "generation-image",
      name: "生成图片",
      method: "POST",
      endpoint: "/generation/image",
      description: "测试AI图片生成接口",
      requiresAuth: true,
      sampleBody: {
        prompt: "modern business presentation background",
        ai_model_name: "dall-e-3",
        quality: "standard",
        size: "1024x1024",
      },
    },
  ];

  const updateStatus = (
    message: string,
    type: "info" | "success" | "error" = "info"
  ) => {
    setStatus({ message, type });
  };

  const quickLogin = async () => {
    updateStatus("正在登录...", "info");

    try {
      const formData = new URLSearchParams();
      formData.append("username", email);
      formData.append("password", password);

      const response = await fetch(`${baseUrl}/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        setAccessToken(data.access_token);
        updateStatus("登录成功", "success");
      } else {
        const error = await response.text();
        updateStatus(`登录失败: ${error}`, "error");
      }
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      updateStatus(`登录异常: ${errorMessage}`, "error");
    }
  };

  const runTest = async (test: ApiTest) => {
    if (test.requiresAuth && !accessToken) {
      updateStatus("请先登录获取Token", "error");
      return;
    }

    setIsRunning(test.id);
    const startTime = Date.now();

    try {
      const headers: Record<string, string> = {};

      if (test.requiresAuth) {
        headers.Authorization = `Bearer ${accessToken}`;
      }

      let body;
      if (test.method !== "GET" && test.sampleBody) {
        if (test.endpoint === "/auth/login") {
          // 登录接口使用form-data格式
          headers["Content-Type"] = "application/x-www-form-urlencoded";
          const formData = new URLSearchParams();
          Object.entries(test.sampleBody).forEach(([key, value]) => {
            formData.append(key, String(value));
          });
          body = formData;
        } else {
          headers["Content-Type"] = "application/json";
          body = JSON.stringify(test.sampleBody);
        }
      }

      const response = await fetch(`${baseUrl}${test.endpoint}`, {
        method: test.method,
        headers,
        body,
      });

      const duration = Date.now() - startTime;
      const responseData = await response.json().catch(() => response.text());

      const result: TestResult = {
        id: Date.now().toString(),
        testId: test.id,
        timestamp: new Date(),
        status: response.ok ? "success" : "error",
        statusCode: response.status,
        duration,
        response: responseData,
        error: response.ok
          ? undefined
          : `HTTP ${response.status}: ${response.statusText}`,
      };

      setResults((prev) => [result, ...prev]);
      updateStatus(
        `${test.name} ${response.ok ? "成功" : "失败"} (${duration}ms)`,
        response.ok ? "success" : "error"
      );
    } catch (error: unknown) {
      const duration = Date.now() - startTime;
      const errorMessage =
        error instanceof Error ? error.message : String(error);

      const result: TestResult = {
        id: Date.now().toString(),
        testId: test.id,
        timestamp: new Date(),
        status: "error",
        statusCode: 0,
        duration,
        response: null,
        error: errorMessage,
      };

      setResults((prev) => [result, ...prev]);
      updateStatus(`${test.name} 异常: ${errorMessage}`, "error");
    } finally {
      setIsRunning(null);
    }
  };

  const runAllTests = async () => {
    updateStatus("开始批量测试...", "info");

    for (const test of apiTests) {
      if (test.requiresAuth && !accessToken) {
        continue; // 跳过需要认证但未登录的测试
      }
      await runTest(test);
      // 在测试之间添加短暂延迟
      await new Promise((resolve) => setTimeout(resolve, 500));
    }

    updateStatus("批量测试完成", "success");
  };

  const clearResults = () => {
    setResults([]);
    updateStatus("测试结果已清空", "info");
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    updateStatus("已复制到剪贴板", "success");
  };

  const formatJson = (obj: unknown) => {
    try {
      return JSON.stringify(obj, null, 2);
    } catch {
      return String(obj);
    }
  };

  return (
    <div className="space-y-6">
      {/* 页面标题 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">
          API接口测试工具
        </h1>
        <p className="text-gray-600">
          测试后端API接口的功能和性能，支持批量测试和详细结果分析
        </p>
      </div>

      {/* 认证配置 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">认证配置</h2>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              邮箱地址
            </label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
              placeholder="请输入邮箱"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              密码
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
              placeholder="请输入密码"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              API地址
            </label>
            <input
              type="text"
              value={baseUrl}
              onChange={(e) => setBaseUrl(e.target.value)}
              className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
              placeholder="API基础URL"
            />
          </div>
          <div className="flex items-end">
            <button
              onClick={quickLogin}
              className="flex items-center justify-center w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-colors"
            >
              <CheckCircleIcon className="h-4 w-4 mr-2" />
              快速登录
            </button>
          </div>
        </div>

        {/* 状态显示 */}
        <div className="mt-4">
          <div
            className={`flex items-center px-3 py-2 rounded-md text-sm ${
              status.type === "success"
                ? "bg-green-100 text-green-800"
                : status.type === "error"
                ? "bg-red-100 text-red-800"
                : "bg-blue-100 text-blue-800"
            }`}
          >
            {status.type === "success" ? (
              <CheckCircleIcon className="h-4 w-4 mr-2" />
            ) : status.type === "error" ? (
              <XCircleIcon className="h-4 w-4 mr-2" />
            ) : (
              <BeakerIcon className="h-4 w-4 mr-2" />
            )}
            {status.message}
          </div>
          {accessToken && (
            <div className="mt-2 text-sm text-gray-600">
              Token: {accessToken.substring(0, 20)}...
            </div>
          )}
        </div>
      </div>

      {/* 测试操作 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-800">API测试列表</h2>
          <div className="flex space-x-2">
            <button
              onClick={runAllTests}
              disabled={isRunning !== null}
              className="flex items-center px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              <ArrowPathIcon className="h-4 w-4 mr-2" />
              批量测试
            </button>
            <button
              onClick={clearResults}
              disabled={results.length === 0}
              className="flex items-center px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              清空结果
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {apiTests.map((test) => (
            <div
              key={test.id}
              className="border border-gray-200 rounded-lg p-4"
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center space-x-2">
                  <span
                    className={`inline-flex items-center px-2 py-1 rounded text-xs font-medium ${
                      test.method === "GET"
                        ? "bg-blue-100 text-blue-800"
                        : test.method === "POST"
                        ? "bg-green-100 text-green-800"
                        : test.method === "PUT"
                        ? "bg-yellow-100 text-yellow-800"
                        : "bg-red-100 text-red-800"
                    }`}
                  >
                    {test.method}
                  </span>
                  <h3 className="font-medium text-gray-900">{test.name}</h3>
                  {test.requiresAuth && (
                    <span className="inline-flex items-center px-2 py-1 rounded text-xs font-medium bg-purple-100 text-purple-800">
                      需要认证
                    </span>
                  )}
                </div>
                <button
                  onClick={() => runTest(test)}
                  disabled={
                    isRunning === test.id || (test.requiresAuth && !accessToken)
                  }
                  className="flex items-center px-3 py-1 bg-blue-600 text-white text-sm rounded hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
                >
                  {isRunning === test.id ? (
                    <>
                      <ClockIcon className="h-3 w-3 mr-1 animate-spin" />
                      测试中
                    </>
                  ) : (
                    <>
                      <PlayIcon className="h-3 w-3 mr-1" />
                      测试
                    </>
                  )}
                </button>
              </div>

              <p className="text-sm text-gray-600 mb-2">{test.description}</p>
              <p className="text-xs text-gray-500 font-mono">{test.endpoint}</p>

              {test.sampleBody && (
                <details className="mt-2">
                  <summary className="text-xs text-gray-500 cursor-pointer hover:text-gray-700">
                    查看请求体示例
                  </summary>
                  <pre className="mt-1 text-xs bg-gray-100 p-2 rounded overflow-x-auto">
                    {formatJson(test.sampleBody)}
                  </pre>
                </details>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* 测试结果 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">
          测试结果 ({results.length})
        </h2>

        {results.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <BeakerIcon className="h-12 w-12 mx-auto mb-2 text-gray-400" />
            <p>暂无测试结果</p>
          </div>
        ) : (
          <div className="space-y-4">
            {results.map((result) => {
              const test = apiTests.find((t) => t.id === result.testId);
              return (
                <div
                  key={result.id}
                  className={`border rounded-lg p-4 ${
                    result.status === "success"
                      ? "border-green-200"
                      : "border-red-200"
                  }`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center space-x-2">
                      <span
                        className={`inline-flex items-center px-2 py-1 rounded text-xs font-medium ${
                          result.status === "success"
                            ? "bg-green-100 text-green-800"
                            : "bg-red-100 text-red-800"
                        }`}
                      >
                        {result.status === "success" ? (
                          <CheckCircleIcon className="h-3 w-3 mr-1" />
                        ) : (
                          <XCircleIcon className="h-3 w-3 mr-1" />
                        )}
                        {result.statusCode}
                      </span>
                      <span className="font-medium text-gray-900">
                        {test?.name || result.testId}
                      </span>
                      <span className="text-sm text-gray-500">
                        {result.duration}ms
                      </span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <span className="text-xs text-gray-500">
                        {result.timestamp.toLocaleTimeString()}
                      </span>
                      <button
                        onClick={() =>
                          copyToClipboard(formatJson(result.response))
                        }
                        className="text-gray-400 hover:text-gray-600"
                      >
                        <ClipboardDocumentIcon className="h-4 w-4" />
                      </button>
                    </div>
                  </div>

                  {result.error && (
                    <div className="mb-2 text-sm text-red-600">
                      错误: {result.error}
                    </div>
                  )}

                  <details>
                    <summary className="text-sm text-gray-600 cursor-pointer hover:text-gray-800">
                      查看响应数据
                    </summary>
                    <pre className="mt-2 text-xs bg-gray-100 p-3 rounded overflow-x-auto max-h-40">
                      {formatJson(result.response)}
                    </pre>
                  </details>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* 使用说明 */}
      <div className="bg-green-50 border border-green-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-green-800 mb-2">使用说明</h3>
        <div className="text-green-700 space-y-2 text-sm">
          <p>
            <strong>单个测试：</strong>{" "}
            点击每个API测试卡片右上角的&ldquo;测试&rdquo;按钮
          </p>
          <p>
            <strong>批量测试：</strong>{" "}
            点击&ldquo;批量测试&rdquo;按钮，将按顺序执行所有测试
          </p>
          <p>
            <strong>认证测试：</strong>{" "}
            标记为&ldquo;需要认证&rdquo;的API需要先登录获取Token
          </p>
          <p>
            <strong>结果分析：</strong> 查看状态码、响应时间和详细响应数据
          </p>
          <p>
            <strong>数据复制：</strong> 点击剪贴板图标可复制响应数据
          </p>
        </div>
      </div>
    </div>
  );
};

export default ApiTestPage;
