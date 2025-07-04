"use client";

import { AdminInput } from "@/components/ui/admin-input";
import { AdminTextarea } from "@/components/ui/admin-textarea";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { API_BASE_URL, API_ENDPOINTS } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";
import { CheckCircle, Clipboard, Play, RefreshCw, XCircle } from "lucide-react";
import { useEffect, useState } from "react";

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

const ApiTestPage = () => {
  // 状态管理
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [results, setResults] = useState<TestResult[]>([]);
  const [isRunning, setIsRunning] = useState<string | null>(null);
  const [selectedTest, setSelectedTest] = useState<string | null>(null);
  const [customEndpoint, setCustomEndpoint] = useState("");
  const [customMethod, setCustomMethod] = useState<
    "GET" | "POST" | "PUT" | "DELETE"
  >("GET");
  const [customBody, setCustomBody] = useState("");

  // 检查认证状态
  useEffect(() => {
    const checkAuth = async () => {
      const isAuth = authClient.isAuthenticated();
      setIsAuthenticated(isAuth);
    };

    void checkAuth();
  }, []);

  // API测试配置
  const apiTests: ApiTest[] = [
    {
      id: "user-profile",
      name: "用户信息",
      method: "GET",
      endpoint: API_ENDPOINTS.AUTH.CURRENT_USER,
      description: "获取当前用户信息",
      requiresAuth: true,
    },
    {
      id: "presentations-list",
      name: "演示文稿列表",
      method: "GET",
      endpoint: API_ENDPOINTS.PRESENTATIONS.BASE,
      description: "获取用户的演示文稿列表",
      requiresAuth: true,
    },
    {
      id: "themes-list",
      name: "主题列表",
      method: "GET",
      endpoint: API_ENDPOINTS.THEMES.BASE,
      description: "获取可用的主题列表",
      requiresAuth: true,
    },
  ];

  // 运行API测试
  const runTest = async (test: ApiTest) => {
    if (test.requiresAuth && !authClient.isAuthenticated()) {
      alert("请先登录以测试需要认证的API");
      return;
    }

    setIsRunning(test.id);
    const startTime = Date.now();

    try {
      const headers: Record<string, string> = {
        "Content-Type": "application/json",
      };

      if (test.requiresAuth) {
        const authHeaders = authClient.getAuthHeaders();
        Object.assign(headers, authHeaders);
      }

      const response = await fetch(test.endpoint, {
        method: test.method,
        headers,
        body:
          test.method !== "GET" && test.sampleBody
            ? JSON.stringify(test.sampleBody)
            : undefined,
      });

      const duration = Date.now() - startTime;

      let responseData;
      try {
        responseData = await response.json();
      } catch (error) {
        responseData = { text: await response.text() };
      }

      const result: TestResult = {
        id: `${test.id}-${Date.now()}`,
        testId: test.id,
        timestamp: new Date(),
        status: response.ok ? "success" : "error",
        statusCode: response.status,
        duration,
        response: responseData,
      };

      setResults((prev) => [result, ...prev].slice(0, 10));
    } catch (error) {
      const result: TestResult = {
        id: `${test.id}-${Date.now()}`,
        testId: test.id,
        timestamp: new Date(),
        status: "error",
        statusCode: 0,
        duration: Date.now() - startTime,
        response: {},
        error: error instanceof Error ? error.message : "未知错误",
      };

      setResults((prev) => [result, ...prev].slice(0, 10));
    } finally {
      setIsRunning(null);
    }
  };

  // 运行自定义API测试
  const runCustomTest = async () => {
    if (!customEndpoint) {
      alert("请输入API端点");
      return;
    }

    let endpoint = customEndpoint;
    if (!endpoint.startsWith("http")) {
      endpoint = `${API_BASE_URL}${endpoint.startsWith("/") ? "" : "/"}${endpoint}`;
    }

    try {
      const parsedBody = customBody ? JSON.parse(customBody) : undefined;

      const test: ApiTest = {
        id: "custom",
        name: "自定义API",
        method: customMethod,
        endpoint,
        description: "自定义API测试",
        requiresAuth: true,
        sampleBody: parsedBody,
      };

      await runTest(test);
    } catch (error) {
      alert(
        "JSON解析错误: " + (error instanceof Error ? error.message : "未知错误")
      );
    }
  };

  // 清除结果
  const clearResults = () => {
    setResults([]);
  };

  // 格式化JSON
  const formatJson = (obj: unknown) => {
    try {
      return JSON.stringify(obj, null, 2);
    } catch (error) {
      return String(obj);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">API测试工具</h1>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={clearResults}
            className="flex items-center gap-2"
          >
            <RefreshCw className="h-4 w-4" />
            清除结果
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* API测试区域 */}
        <Card>
          <CardHeader>
            <CardTitle>API测试</CardTitle>
            <CardDescription>选择预设API或创建自定义请求</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* 预设API测试 */}
            <div className="space-y-4">
              <h3 className="font-medium">预设API</h3>
              <div className="grid grid-cols-1 gap-2">
                {apiTests.map((test) => (
                  <div
                    key={test.id}
                    className={`p-3 border rounded-md hover:bg-accent cursor-pointer ${
                      selectedTest === test.id
                        ? "border-primary bg-primary/10"
                        : "border-input"
                    }`}
                    onClick={() => setSelectedTest(test.id)}
                  >
                    <div className="flex items-center justify-between">
                      <div className="font-medium">{test.name}</div>
                      <div className="text-xs px-2 py-1 bg-background rounded border border-input">
                        {test.method}
                      </div>
                    </div>
                    <div className="text-sm text-muted-foreground mt-1">
                      {test.description}
                    </div>
                    <div className="text-xs text-muted-foreground mt-2 font-mono">
                      {test.endpoint}
                    </div>
                    <div className="mt-2">
                      <Button
                        size="sm"
                        onClick={(e) => {
                          e.stopPropagation();
                          void runTest(test);
                        }}
                        disabled={isRunning === test.id}
                        className="flex items-center gap-2"
                      >
                        <Play className="h-4 w-4" />
                        {isRunning === test.id ? "运行中..." : "运行"}
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* 自定义API测试 */}
            <div className="space-y-4">
              <h3 className="font-medium">自定义API</h3>
              <div className="space-y-4">
                <div className="flex gap-4">
                  <div className="w-1/4">
                    <Label htmlFor="custom-method">方法</Label>
                    <Select
                      value={customMethod}
                      onValueChange={(
                        value: "GET" | "POST" | "PUT" | "DELETE"
                      ) => setCustomMethod(value)}
                    >
                      <SelectTrigger id="custom-method">
                        <SelectValue placeholder="GET" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="GET">GET</SelectItem>
                        <SelectItem value="POST">POST</SelectItem>
                        <SelectItem value="PUT">PUT</SelectItem>
                        <SelectItem value="DELETE">DELETE</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="w-3/4">
                    <Label htmlFor="custom-endpoint">端点</Label>
                    <AdminInput
                      id="custom-endpoint"
                      placeholder="/api/v1/users/me"
                      value={customEndpoint}
                      onChange={(e) => setCustomEndpoint(e.target.value)}
                    />
                  </div>
                </div>

                {(customMethod === "POST" || customMethod === "PUT") && (
                  <div>
                    <Label htmlFor="custom-body">请求体 (JSON)</Label>
                    <AdminTextarea
                      id="custom-body"
                      placeholder='{"key": "value"}'
                      value={customBody}
                      onChange={(e) => setCustomBody(e.target.value)}
                      rows={5}
                      className="font-mono text-sm"
                    />
                  </div>
                )}

                <Button
                  onClick={() => void runCustomTest()}
                  disabled={isRunning === "custom" || !customEndpoint}
                  className="flex items-center gap-2"
                >
                  <Play className="h-4 w-4" />
                  {isRunning === "custom" ? "运行中..." : "运行"}
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* 测试结果 */}
        <Card>
          <CardHeader>
            <CardTitle>测试结果</CardTitle>
            <CardDescription>
              最近的API测试结果 ({results.length})
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4 max-h-[500px] overflow-auto">
            {results.length === 0 ? (
              <div className="text-center py-8 text-muted-foreground">
                暂无测试结果，请运行测试
              </div>
            ) : (
              results.map((result) => (
                <div
                  key={result.id}
                  className="border border-input rounded-md p-4 space-y-3"
                >
                  <div className="flex items-center justify-between">
                    <div className="font-medium">
                      {apiTests.find((t) => t.id === result.testId)?.name ??
                        "自定义API"}
                    </div>
                    <div
                      className={`flex items-center px-2 py-1 rounded text-xs ${
                        result.status === "success"
                          ? "bg-green-900/20 text-green-500"
                          : "bg-red-900/20 text-red-500"
                      }`}
                    >
                      {result.status === "success" ? (
                        <CheckCircle className="h-3 w-3 mr-1" />
                      ) : (
                        <XCircle className="h-3 w-3 mr-1" />
                      )}
                      {result.statusCode}
                    </div>
                  </div>

                  <div className="text-xs text-muted-foreground">
                    {result.timestamp.toLocaleString()} ({result.duration}ms)
                  </div>

                  <div className="space-y-2">
                    <div className="flex items-center justify-between">
                      <div className="text-sm font-medium">响应</div>
                      <Button
                        variant="ghost"
                        size="sm"
                        className="h-6 text-xs"
                        onClick={() => {
                          void navigator.clipboard.writeText(
                            formatJson(result.response)
                          );
                        }}
                      >
                        <Clipboard className="h-3 w-3 mr-1" />
                        复制
                      </Button>
                    </div>
                    <pre className="bg-background border border-input p-3 rounded-md text-xs overflow-auto max-h-60">
                      {formatJson(result.response)}
                    </pre>
                  </div>

                  {result.error && (
                    <div className="text-red-500 text-sm">{result.error}</div>
                  )}
                </div>
              ))
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default ApiTestPage;
