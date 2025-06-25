"use client";

import React, { useRef, useState } from "react";

interface LogEntry {
  timestamp: string;
  message: string;
  type: "info" | "success" | "error";
}

interface AIModel {
  name: string;
  provider: string;
  description: string;
  enabled: boolean;
}

interface AvailableModels {
  text_models: AIModel[];
  image_models: AIModel[];
  embedding_models: AIModel[];
  defaults: {
    text_model?: string;
    image_model?: string;
    embedding_model?: string;
  };
}

const SSEDebugPage: React.FC = () => {
  const [email, setEmail] = useState("debuguser@example.com");
  const [password, setPassword] = useState("password123");
  const [baseUrl, setBaseUrl] = useState("http://localhost:8000/api/v1");
  const [selectedModel, setSelectedModel] = useState("qwen/qwen3-32b");
  const [availableModels, setAvailableModels] =
    useState<AvailableModels | null>(null);
  const [status, setStatus] = useState<{
    message: string;
    type: "info" | "success" | "error";
  }>({
    message: "准备测试...",
    type: "info",
  });
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [isGenerationComplete, setIsGenerationComplete] = useState(false);
  const [generationStartTime, setGenerationStartTime] = useState<Date | null>(
    null
  );

  const [accessToken, setAccessToken] = useState("");
  const [presentationId, setPresentationId] = useState("");
  const [sessionToken, setSessionToken] = useState("");

  const logsContainerRef = useRef<HTMLDivElement>(null);
  const eventSourceRef = useRef<EventSource | null>(null);
  const connectionTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  const addLog = (message: string, type: LogEntry["type"] = "info") => {
    const timestamp = new Date().toLocaleTimeString();
    const newLog: LogEntry = { timestamp, message, type };

    setLogs((prev) => {
      const newLogs = [...prev, newLog];
      // 保持最多100条日志
      return newLogs.slice(-100);
    });

    // 自动滚动到底部
    setTimeout(() => {
      if (logsContainerRef.current) {
        logsContainerRef.current.scrollTop =
          logsContainerRef.current.scrollHeight;
      }
    }, 100);

    console.log(`[SSE Debug] ${message}`);
  };

  const updateStatus = (
    message: string,
    type: "info" | "success" | "error" = "info"
  ) => {
    setStatus({ message, type });
  };

  const clearLogs = () => {
    setLogs([]);
  };

  const fetchAvailableModels = async () => {
    if (!accessToken) {
      addLog("❌ 请先登录获取Token", "error");
      return;
    }

    addLog("🔍 开始获取可用模型列表...");
    updateStatus("正在获取模型列表...", "info");

    try {
      const response = await fetch(`${baseUrl}/models`, {
        method: "GET",
        headers: {
          Authorization: `Bearer ${accessToken}`,
        },
      });

      if (response.ok) {
        const data: AvailableModels = await response.json();
        setAvailableModels(data);
        addLog(`✅ 获取模型列表成功!`, "success");
        addLog(`   文本模型数量: ${data.text_models.length}`, "success");
        addLog(`   图像模型数量: ${data.image_models.length}`, "success");

        // 如果当前选择的模型不在可用列表中，选择默认模型或第一个可用模型
        const availableTextModelNames = data.text_models.map((m) => m.name);
        if (!availableTextModelNames.includes(selectedModel)) {
          const defaultModel =
            data.defaults.text_model ||
            data.text_models[0]?.name ||
            "qwen/qwen3-32b";
          setSelectedModel(defaultModel);
          addLog(`   自动选择模型: ${defaultModel}`, "info");
        }

        updateStatus("模型列表获取成功", "success");
      } else {
        const error = await response.text();
        addLog(`❌ 获取模型列表失败: ${response.status} ${error}`, "error");
        updateStatus("获取模型列表失败", "error");
      }
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      addLog(`❌ 获取模型列表异常: ${errorMessage}`, "error");
      updateStatus("获取模型列表异常", "error");
    }
  };

  const testRegister = async () => {
    addLog("📝 开始注册测试...");
    updateStatus("正在注册...", "info");

    try {
      const response = await fetch(`${baseUrl}/auth/register`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email,
          password,
          full_name: "SSE调试用户",
        }),
      });

      if (response.ok) {
        const data = await response.json();
        addLog(`✅ 注册成功! 用户ID: ${data.id}`, "success");
        addLog(`   邮箱: ${data.email}`, "success");
        addLog(`   姓名: ${data.full_name}`, "success");
        updateStatus("注册成功，可以进行登录测试", "success");
      } else {
        const error = await response.text();
        addLog(`❌ 注册失败: ${response.status} ${error}`, "error");
        updateStatus("注册失败", "error");
      }
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      addLog(`❌ 注册异常: ${errorMessage}`, "error");
      updateStatus("注册异常", "error");
    }
  };

  const testLogin = async () => {
    addLog("🔑 开始登录测试...");
    updateStatus("正在登录...", "info");

    try {
      // OAuth2PasswordRequestForm需要使用form-data格式
      const formData = new URLSearchParams();
      formData.append("username", email); // OAuth2标准使用username字段，但传email值
      formData.append("password", password);

      addLog(`📝 发送登录请求: username=${email}, password=***`);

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
        addLog(
          `✅ 登录成功! Token: ${data.access_token.substr(0, 20)}...`,
          "success"
        );
        updateStatus("登录成功", "success");

        // 登录成功后自动获取可用模型列表
        setTimeout(async () => {
          try {
            const modelsResponse = await fetch(`${baseUrl}/models`, {
              method: "GET",
              headers: {
                Authorization: `Bearer ${data.access_token}`,
              },
            });

            if (modelsResponse.ok) {
              const modelsData: AvailableModels = await modelsResponse.json();
              setAvailableModels(modelsData);
              addLog(`✅ 自动获取模型列表成功!`, "success");
              addLog(
                `   文本模型数量: ${modelsData.text_models.length}`,
                "success"
              );

              // 如果当前选择的模型不在可用列表中，选择默认模型或第一个可用模型
              const availableTextModelNames = modelsData.text_models.map(
                (m) => m.name
              );
              if (!availableTextModelNames.includes(selectedModel)) {
                const defaultModel =
                  modelsData.defaults.text_model ||
                  modelsData.text_models[0]?.name ||
                  "qwen/qwen3-32b";
                setSelectedModel(defaultModel);
                addLog(`   自动选择模型: ${defaultModel}`, "info");
              }
            } else {
              addLog(`⚠️ 自动获取模型列表失败，请手动点击获取`, "error");
            }
          } catch {
            addLog(`⚠️ 自动获取模型列表异常，请手动点击获取`, "error");
          }
        }, 500);
      } else {
        const error = await response.text();
        addLog(`❌ 登录失败: ${response.status} ${error}`, "error");
        updateStatus("登录失败", "error");
      }
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      addLog(`❌ 登录异常: ${errorMessage}`, "error");
      updateStatus("登录异常", "error");
    }
  };

  const createGeneration = async () => {
    if (!accessToken) {
      addLog("❌ 请先登录获取Token", "error");
      return;
    }

    addLog("📝 开始创建生成任务...");
    updateStatus("正在创建生成任务...", "info");

    try {
      const response = await fetch(`${baseUrl}/generate/create`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${accessToken}`,
        },
        body: JSON.stringify({
          title: "SSE测试演示文稿",
          input_content:
            "这是一个用于测试SSE连接的演示文稿，内容包括人工智能的发展历史、当前应用和未来趋势。",
          slide_count: 5,
          language: "zh-CN",
          theme: "default",
          ai_model_name: selectedModel,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setPresentationId(data.presentation_id);
        setSessionToken(data.session_token);
        addLog(`✅ 生成任务创建成功!`, "success");
        addLog(`   Presentation ID: ${data.presentation_id}`, "success");
        addLog(`   Session Token: ${data.session_token}`, "success");
        updateStatus("生成任务创建成功", "success");
      } else {
        const error = await response.text();
        addLog(`❌ 创建任务失败: ${response.status} ${error}`, "error");
        updateStatus("创建任务失败", "error");
      }
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      addLog(`❌ 创建任务异常: ${errorMessage}`, "error");
      updateStatus("创建任务异常", "error");
    }
  };

  const testSSE = () => {
    if (!accessToken || !sessionToken || !presentationId) {
      addLog("❌ 请先完成登录和创建生成任务", "error");
      return;
    }

    // 如果已有连接，先关闭
    if (eventSourceRef.current) {
      addLog("🔄 关闭现有SSE连接...");
      eventSourceRef.current.close();
      eventSourceRef.current = null;
    }

    // 清理之前的超时定时器
    if (connectionTimeoutRef.current) {
      clearTimeout(connectionTimeoutRef.current);
      connectionTimeoutRef.current = null;
    }

    // 重置状态
    setIsConnected(false);
    setIsGenerationComplete(false);
    setGenerationStartTime(new Date());

    addLog("🚀 开始测试SSE连接...");
    updateStatus("正在建立SSE连接...", "info");

    // 构建SSE URL
    const params = new URLSearchParams({
      presentation_id: presentationId,
      access_token: accessToken,
      ai_model_name: selectedModel,
    });

    const sseUrl = `${baseUrl}/generate/stream/${sessionToken}?${params.toString()}`;
    addLog(`🔗 SSE URL: ${sseUrl}`);

    // 创建EventSource
    const eventSource = new EventSource(sseUrl);
    eventSourceRef.current = eventSource;

    addLog(`📡 EventSource创建完成，状态: ${eventSource.readyState}`);
    addLog(
      `📊 状态码说明: CONNECTING=${EventSource.CONNECTING}, OPEN=${EventSource.OPEN}, CLOSED=${EventSource.CLOSED}`
    );

    eventSource.onopen = function () {
      setIsConnected(true);
      addLog("✅ SSE连接已建立!", "success");
      updateStatus("SSE连接成功，正在等待生成结果...", "success");
      addLog(`   连接状态: ${eventSource.readyState}`, "success");

      // 设置超时保护：如果10分钟内没有完成，自动关闭
      connectionTimeoutRef.current = setTimeout(() => {
        if (
          eventSourceRef.current &&
          eventSourceRef.current.readyState !== EventSource.CLOSED &&
          !isGenerationComplete
        ) {
          addLog("⏱️ 生成超时（10分钟），自动关闭连接", "error");
          eventSourceRef.current.close();
          eventSourceRef.current = null;
          setIsConnected(false);
          updateStatus("生成超时", "error");
        }
      }, 10 * 60 * 1000); // 10分钟
    };

    eventSource.onmessage = function (event) {
      addLog(`📨 收到SSE消息: ${event.data}`, "success");
      try {
        const data = JSON.parse(event.data);
        addLog(`   解析后数据: ${JSON.stringify(data, null, 2)}`, "success");

        // 根据消息类型更新状态
        if (data.type === "status") {
          updateStatus(data.status, "info");
        } else if (data.type === "slide") {
          updateStatus(`正在生成: ${data.title || "幻灯片"}`, "info");
        } else if (data.type === "complete") {
          setIsGenerationComplete(true);
          setIsConnected(false);

          // 计算生成用时
          if (generationStartTime) {
            const duration = Math.round(
              (new Date().getTime() - generationStartTime.getTime()) / 1000
            );
            addLog(`🎉 生成完成！耗时: ${duration}秒`, "success");
          } else {
            addLog("🎉 生成完成！", "success");
          }

          // 清理超时定时器
          if (connectionTimeoutRef.current) {
            clearTimeout(connectionTimeoutRef.current);
            connectionTimeoutRef.current = null;
          }

          eventSource.close();
          updateStatus("生成完成", "success");
        } else if (data.type === "error") {
          addLog(`❌ 生成错误: ${data.error || "未知错误"}`, "error");
          updateStatus("生成失败", "error");

          // 发生错误时也要清理连接
          if (connectionTimeoutRef.current) {
            clearTimeout(connectionTimeoutRef.current);
            connectionTimeoutRef.current = null;
          }

          setIsConnected(false);
          eventSource.close();
        }
      } catch (e: unknown) {
        const errorMessage = e instanceof Error ? e.message : String(e);
        addLog(`   数据解析失败: ${errorMessage}`, "error");
      }
    };

    eventSource.onerror = function () {
      setIsConnected(false);
      addLog(`❌ SSE连接错误!`, "error");
      addLog(`   连接状态: ${eventSource.readyState}`, "error");

      // 检查连接状态
      if (eventSource.readyState === EventSource.CONNECTING) {
        addLog("🔄 正在重连...", "info");
        updateStatus("正在重连...", "info");
      } else if (eventSource.readyState === EventSource.CLOSED) {
        addLog("🔴 连接已关闭", "error");
        updateStatus("SSE连接已关闭", "error");

        // 清理超时定时器
        if (connectionTimeoutRef.current) {
          clearTimeout(connectionTimeoutRef.current);
          connectionTimeoutRef.current = null;
        }
      } else {
        addLog("⚠️ 连接出现其他问题", "error");
        updateStatus("SSE连接错误", "error");
      }
    };
  };

  const stopSSE = () => {
    if (eventSourceRef.current) {
      addLog("🛑 手动停止SSE连接");
      eventSourceRef.current.close();
      eventSourceRef.current = null;
      setIsConnected(false);

      // 清理超时定时器
      if (connectionTimeoutRef.current) {
        clearTimeout(connectionTimeoutRef.current);
        connectionTimeoutRef.current = null;
      }

      updateStatus("已停止连接", "info");
    } else {
      addLog("ℹ️ 没有活跃的SSE连接");
    }
  };

  // 组件卸载时清理连接
  React.useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }
      if (connectionTimeoutRef.current) {
        clearTimeout(connectionTimeoutRef.current);
      }
    };
  }, []);

  return (
    <div className="min-h-screen bg-gray-50 p-4">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-8 text-center">
          SSE流式生成连接调试工具
        </h1>

        {/* 配置区域 */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">配置参数</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                邮箱地址
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900"
                placeholder="请输入邮箱地址"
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
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900"
                placeholder="请输入密码"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                后端API地址
              </label>
              <input
                type="text"
                value={baseUrl}
                onChange={(e) => setBaseUrl(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900"
                placeholder="后端API基础URL"
              />
            </div>
          </div>

          {/* AI模型配置区域 */}
          <div className="border-t border-gray-200 pt-4">
            <h3 className="text-lg font-medium text-gray-800 mb-3">
              AI模型配置
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  选择文本生成模型
                </label>
                <select
                  value={selectedModel}
                  onChange={(e) => setSelectedModel(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900"
                >
                  {availableModels ? (
                    availableModels.text_models.map((model) => (
                      <option key={model.name} value={model.name}>
                        {model.name} - {model.description}
                      </option>
                    ))
                  ) : (
                    <option value="qwen/qwen3-32b">
                      qwen/qwen3-32b (默认)
                    </option>
                  )}
                </select>
                <p className="text-xs text-gray-500 mt-1">
                  当前选择: {selectedModel}
                </p>
              </div>
              <div className="flex items-end">
                <button
                  onClick={fetchAvailableModels}
                  disabled={!accessToken}
                  className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
                >
                  🔍 获取可用模型
                </button>
              </div>
            </div>
            {availableModels && (
              <div className="mt-3 text-sm text-gray-600">
                <span className="font-medium">可用模型:</span>{" "}
                {availableModels.text_models.length} 个文本模型,{" "}
                {availableModels.image_models.length} 个图像模型
                {availableModels.defaults.text_model && (
                  <span className="ml-2">
                    | <span className="font-medium">推荐:</span>{" "}
                    {availableModels.defaults.text_model}
                  </span>
                )}
              </div>
            )}
          </div>
        </div>

        {/* 操作按钮区域 */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">测试操作</h2>
          <div className="flex flex-wrap gap-4">
            <button
              onClick={testRegister}
              className="px-6 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 transition-colors"
            >
              0. 📝 注册用户
            </button>
            <button
              onClick={testLogin}
              className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-colors"
            >
              1. 🔑 登录测试
            </button>
            <button
              onClick={createGeneration}
              disabled={!accessToken}
              className="px-6 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              2. 📝 创建生成任务
            </button>
            <button
              onClick={testSSE}
              disabled={!accessToken || !sessionToken || isConnected}
              className="px-6 py-2 bg-purple-600 text-white rounded-md hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-purple-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              3. 🚀 {isConnected ? "正在连接中..." : "测试SSE连接"}
            </button>
            <button
              onClick={stopSSE}
              disabled={!isConnected}
              className="px-6 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              🛑 停止SSE连接
            </button>
            <button
              onClick={clearLogs}
              className="px-6 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500 transition-colors"
            >
              🧹 清空日志
            </button>
          </div>
        </div>

        {/* 状态显示区域 */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">当前状态</h2>
          <div
            className={`p-4 rounded-md ${
              status.type === "success"
                ? "bg-green-50 text-green-700 border border-green-200"
                : status.type === "error"
                ? "bg-red-50 text-red-700 border border-red-200"
                : "bg-blue-50 text-blue-700 border border-blue-200"
            }`}
          >
            {status.message}
          </div>

          {/* 会话信息 */}
          {(accessToken || presentationId || sessionToken) && (
            <div className="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
              <div>
                <span className="font-medium text-gray-700">Access Token:</span>
                <div className="text-gray-600 break-all">
                  {accessToken ? `${accessToken.substr(0, 20)}...` : "未获取"}
                </div>
              </div>
              <div>
                <span className="font-medium text-gray-700">
                  Presentation ID:
                </span>
                <div className="text-gray-600 break-all">
                  {presentationId || "未创建"}
                </div>
              </div>
              <div>
                <span className="font-medium text-gray-700">
                  Session Token:
                </span>
                <div className="text-gray-600 break-all">
                  {sessionToken || "未创建"}
                </div>
              </div>
            </div>
          )}

          {/* SSE连接状态 */}
          {(isConnected || isGenerationComplete) && (
            <div className="mt-4 p-3 rounded-md border">
              <h4 className="text-sm font-medium text-gray-700 mb-2">
                SSE连接状态
              </h4>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                <div>
                  <span className="font-medium text-gray-600">连接状态:</span>
                  <div
                    className={`${
                      isConnected
                        ? "text-green-600"
                        : isGenerationComplete
                        ? "text-blue-600"
                        : "text-red-600"
                    }`}
                  >
                    {isConnected
                      ? "🟢 已连接"
                      : isGenerationComplete
                      ? "🔵 已完成"
                      : "🔴 已断开"}
                  </div>
                </div>
                <div>
                  <span className="font-medium text-gray-600">开始时间:</span>
                  <div className="text-gray-600">
                    {generationStartTime
                      ? generationStartTime.toLocaleTimeString()
                      : "未开始"}
                  </div>
                </div>
                <div>
                  <span className="font-medium text-gray-600">选择模型:</span>
                  <div className="text-gray-600">{selectedModel}</div>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* 日志显示区域 */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">调试日志</h2>
          <div
            ref={logsContainerRef}
            className="bg-gray-900 text-green-400 p-4 rounded-md h-96 overflow-y-auto font-mono text-sm"
          >
            {logs.length === 0 ? (
              <div className="text-gray-500">等待操作...</div>
            ) : (
              logs.map((log, index) => (
                <div
                  key={index}
                  className={`mb-1 ${
                    log.type === "error"
                      ? "text-red-400"
                      : log.type === "success"
                      ? "text-green-400"
                      : "text-blue-400"
                  }`}
                >
                  <span className="text-gray-500">[{log.timestamp}]</span>{" "}
                  {log.message}
                </div>
              ))
            )}
          </div>
        </div>

        {/* 使用说明 */}
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6 mt-6">
          <h3 className="text-lg font-semibold text-yellow-800 mb-2">
            使用说明
          </h3>
          <div className="text-yellow-700 space-y-2">
            <p>
              <strong>步骤1：</strong> 配置正确的邮箱、密码和后端API地址
            </p>
            <p>
              <strong>步骤2：</strong> 点击&ldquo;登录测试&rdquo;验证用户认证
            </p>
            <p>
              <strong>步骤3：</strong>{" "}
              点击&ldquo;获取可用模型&rdquo;加载AI模型列表，选择要测试的模型（默认：qwen/qwen3-32b）
            </p>
            <p>
              <strong>步骤4：</strong>{" "}
              点击&ldquo;创建生成任务&rdquo;获取presentation_id和session_token
            </p>
            <p>
              <strong>步骤5：</strong>{" "}
              点击&ldquo;测试SSE连接&rdquo;开始流式生成测试，连接将持续到生成完成
            </p>
            <p>
              <strong>注意：</strong>{" "}
              请确保后端服务已启动（http://localhost:8000）并且AI模型API密钥配置正确
            </p>
            <p>
              <strong>改进：</strong>{" "}
              移除了30秒自动断开限制，连接将持续到生成完成或手动停止（最长10分钟保护）
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SSEDebugPage;
