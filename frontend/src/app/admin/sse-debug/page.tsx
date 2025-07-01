"use client";

import {
  ArrowPathIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
  PlayIcon,
  StopIcon,
  TrashIcon,
  XCircleIcon,
} from "@heroicons/react/24/outline";
import React, { useRef, useState } from "react";
import { API_CONFIG } from "../../../lib/config/api";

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
  const [baseUrl, setBaseUrl] = useState(API_CONFIG.API_URL);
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

  // 使用ref来跟踪SSE连接的状态，避免异步回调中的状态同步问题
  const connectionStateRef = useRef<{
    isCompleted: boolean;
    shouldClose: boolean;
    connectionId: string;
  }>({
    isCompleted: false,
    shouldClose: false,
    connectionId: "",
  });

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
          title: "SSE调试测试演示文稿",
          input_content:
            "这是一个用于测试SSE流式连接的演示文稿，请生成关于人工智能技术发展趋势的内容。",
          slide_count: 5,
          language: "zh",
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
        updateStatus("生成任务创建成功，可以开始SSE测试", "success");
      } else {
        const error = await response.text();
        addLog(`❌ 创建生成任务失败: ${response.status} ${error}`, "error");
        updateStatus("创建生成任务失败", "error");
      }
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      addLog(`❌ 创建生成任务异常: ${errorMessage}`, "error");
      updateStatus("创建生成任务异常", "error");
    }
  };

  const testSSE = () => {
    if (!accessToken || !sessionToken) {
      addLog("❌ 请先登录并创建生成任务", "error");
      return;
    }

    if (isConnected) {
      addLog("⚠️ SSE连接已存在，请先停止当前连接", "error");
      return;
    }

    addLog("🚀 开始SSE流式连接测试...");
    setIsConnected(true);
    setIsGenerationComplete(false);
    setGenerationStartTime(new Date());
    updateStatus("正在建立SSE连接...", "info");

    // 生成唯一的连接ID用于追踪
    const connectionId = `conn_${Date.now()}_${Math.random()
      .toString(36)
      .substr(2, 9)}`;

    // 重置连接状态
    connectionStateRef.current = {
      isCompleted: false,
      shouldClose: false,
      connectionId,
    };

    // 构建SSE URL，添加access_token参数用于认证
    const sseUrl = `${baseUrl}/generate/stream/${sessionToken}?presentation_id=${presentationId}&ai_model_name=${selectedModel}&access_token=${accessToken}`;

    addLog(`🔗 连接URL: ${sseUrl.replace(accessToken, "***")}`, "info");
    addLog(`🆔 连接ID: ${connectionId}`, "info");

    try {
      const eventSource = new EventSource(sseUrl);
      eventSourceRef.current = eventSource;

      // 设置10分钟超时保护
      connectionTimeoutRef.current = setTimeout(() => {
        addLog("⏰ 连接超时 (10分钟)，自动断开连接", "error");
        if (eventSourceRef.current && eventSourceRef.current === eventSource) {
          connectionStateRef.current.shouldClose = true;
          eventSourceRef.current.close();
          eventSourceRef.current = null;
          setIsConnected(false);
          updateStatus("连接超时", "error");
        }
      }, 10 * 60 * 1000); // 10分钟

      eventSource.onopen = () => {
        // 验证连接ID，确保是当前连接
        if (connectionStateRef.current.connectionId !== connectionId) {
          addLog(`⚠️ 连接ID不匹配，忽略过期连接事件`, "info");
          return;
        }

        addLog("✅ SSE连接已建立!", "success");
        addLog(
          `📊 连接状态: ${eventSource.readyState} (OPEN=${EventSource.OPEN})`,
          "info"
        );
        updateStatus("SSE连接正常，正在接收数据...", "success");
      };

      eventSource.onmessage = (event) => {
        // 验证连接ID
        if (connectionStateRef.current.connectionId !== connectionId) {
          addLog(`⚠️ 收到过期连接的消息，忽略`, "info");
          return;
        }

        try {
          const data = JSON.parse(event.data);
          addLog(`📨 收到事件: ${data.type}`, "info");

          switch (data.type) {
            case "status":
              addLog(`   状态: ${data.status}`, "info");
              updateStatus(`生成中: ${data.status}`, "info");
              break;
            case "outline_generated":
              addLog(
                `   大纲生成完成: ${data.outline?.length || 0} 个页面`,
                "success"
              );
              break;
            case "slide_generated":
              addLog(`   幻灯片生成: 第${data.slide_index + 1}页`, "success");
              addLog(`     标题: ${data.slide?.title || "无标题"}`, "info");
              break;
            case "image_generated":
              addLog(`   图片生成: 第${data.slide_index + 1}页`, "success");
              addLog(
                `     URL: ${data.image_url ? "已生成" : "生成失败"}`,
                data.image_url ? "success" : "error"
              );
              break;
            case "slide_error":
              addLog(
                `   ⚠️ 第${data.slide_index + 1}页生成失败: ${data.error}`,
                "error"
              );
              break;
            case "complete":
              addLog("🎉 生成完成!", "success");
              if (data.total_slides !== undefined) {
                addLog(`   总页数: ${data.total_slides}`, "success");
                addLog(`   成功页数: ${data.successful_slides}`, "success");
                addLog(
                  `   失败页数: ${data.failed_slides}`,
                  data.failed_slides > 0 ? "error" : "success"
                );
              }
              if (data.status) {
                addLog(`   状态: ${data.status}`, "success");
              }

              // 标记生成完成，并准备优雅关闭连接
              connectionStateRef.current.isCompleted = true;
              connectionStateRef.current.shouldClose = true;
              setIsGenerationComplete(true);
              updateStatus("生成完成", "success");

              // 延迟关闭连接，确保所有事件都被处理，参考Presenton的处理方式
              addLog("⏳ 等待100ms后优雅关闭连接...", "info");
              setTimeout(() => {
                if (
                  eventSourceRef.current === eventSource &&
                  connectionStateRef.current.connectionId === connectionId
                ) {
                  addLog("✅ SSE连接正常结束", "success");
                  eventSourceRef.current.close();
                  eventSourceRef.current = null;
                  setIsConnected(false);
                }
              }, 100);
              break;
            case "error":
              addLog(`❌ 生成错误: ${data.error}`, "error");
              updateStatus("生成失败", "error");
              connectionStateRef.current.shouldClose = true;
              setIsConnected(false);
              if (eventSourceRef.current === eventSource) {
                eventSourceRef.current.close();
                eventSourceRef.current = null;
              }
              break;
            default:
              addLog(`   数据: ${JSON.stringify(data)}`, "info");
          }
        } catch (parseError) {
          addLog(`❌ 解析事件数据失败: ${event.data}`, "error");
          console.error("JSON parse error:", parseError);
        }
      };

      // 基于Presenton最佳实践的错误处理器
      eventSource.onerror = () => {
        // 验证连接ID
        if (connectionStateRef.current.connectionId !== connectionId) {
          addLog(`⚠️ 过期连接的错误事件，忽略`, "info");
          return;
        }

        const currentState = connectionStateRef.current;
        const connectionState = eventSource.readyState;

        addLog(`📊 SSE错误事件详情:`, "info");
        addLog(
          `   连接状态: ${connectionState} (CONNECTING=${EventSource.CONNECTING}, OPEN=${EventSource.OPEN}, CLOSED=${EventSource.CLOSED})`,
          "info"
        );
        addLog(`   生成完成: ${currentState.isCompleted}`, "info");
        addLog(`   应该关闭: ${currentState.shouldClose}`, "info");

        // 智能判断错误类型
        if (currentState.isCompleted && currentState.shouldClose) {
          // 这是生成完成后的正常关闭
          addLog("ℹ️ SSE连接在生成完成后正常关闭", "info");
          updateStatus("连接已关闭", "info");
        } else if (connectionState === EventSource.CONNECTING) {
          // 连接中断，可能是网络问题
          addLog("🔄 SSE连接中断，可能正在重连...", "error");
          updateStatus("连接中断，正在重连...", "error");
        } else if (connectionState === EventSource.CLOSED) {
          // 连接被意外关闭
          if (currentState.shouldClose) {
            addLog("ℹ️ SSE连接按预期关闭", "info");
            updateStatus("连接已关闭", "info");
          } else {
            addLog("❌ SSE连接意外关闭", "error");
            updateStatus("连接意外关闭，请重试", "error");
          }
        } else {
          // 其他未知错误
          addLog("❌ SSE连接出现未知错误", "error");
          updateStatus("连接出现问题，请重试", "error");
        }

        // 清理连接资源
        setIsConnected(false);
        if (eventSourceRef.current === eventSource) {
          eventSourceRef.current.close();
          eventSourceRef.current = null;
        }

        // 清理超时定时器
        if (connectionTimeoutRef.current) {
          clearTimeout(connectionTimeoutRef.current);
          connectionTimeoutRef.current = null;
        }
      };
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      addLog(`❌ SSE连接异常: ${errorMessage}`, "error");
      updateStatus("SSE连接异常", "error");
      setIsConnected(false);
      connectionStateRef.current.shouldClose = true;
    }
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
    <div className="space-y-6">
      {/* 页面标题 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">
          SSE流式调试工具
        </h1>
        <p className="text-gray-600">
          测试AI生成的流式连接和数据传输功能，监控生成过程中的各个阶段
        </p>
      </div>

      {/* 配置区域 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">连接配置</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              邮箱地址
            </label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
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
              className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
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
              className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
              placeholder="后端API基础URL"
            />
          </div>
        </div>

        {/* AI模型配置区域 */}
        <div className="border-t border-gray-200 pt-4">
          <h3 className="text-lg font-medium text-gray-800 mb-3">AI模型配置</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                选择文本生成模型
              </label>
              <select
                value={selectedModel}
                onChange={(e) => setSelectedModel(e.target.value)}
                className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
              >
                {availableModels ? (
                  availableModels.text_models.map((model) => (
                    <option key={model.name} value={model.name}>
                      {model.name} - {model.description}
                    </option>
                  ))
                ) : (
                  <option value="qwen/qwen3-32b">qwen/qwen3-32b (默认)</option>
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
                className="flex items-center px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                <ArrowPathIcon className="h-4 w-4 mr-2" />
                获取可用模型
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
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">测试流程</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <button
            onClick={testRegister}
            className="flex items-center justify-center px-4 py-3 bg-green-600 text-white rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 transition-colors"
          >
            <CheckCircleIcon className="h-5 w-5 mr-2" />
            1. 注册用户
          </button>
          <button
            onClick={testLogin}
            className="flex items-center justify-center px-4 py-3 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-colors"
          >
            <CheckCircleIcon className="h-5 w-5 mr-2" />
            2. 登录测试
          </button>
          <button
            onClick={createGeneration}
            disabled={!accessToken}
            className="flex items-center justify-center px-4 py-3 bg-green-600 text-white rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
          >
            <CheckCircleIcon className="h-5 w-5 mr-2" />
            3. 创建生成任务
          </button>
          <button
            onClick={testSSE}
            disabled={!accessToken || !sessionToken || isConnected}
            className="flex items-center justify-center px-4 py-3 bg-purple-600 text-white rounded-md hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-purple-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
          >
            <PlayIcon className="h-5 w-5 mr-2" />
            {isConnected ? "正在连接中..." : "4. 测试SSE连接"}
          </button>
          <button
            onClick={stopSSE}
            disabled={!isConnected}
            className="flex items-center justify-center px-4 py-3 bg-red-600 text-white rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
          >
            <StopIcon className="h-5 w-5 mr-2" />
            停止SSE连接
          </button>
          <button
            onClick={clearLogs}
            className="flex items-center justify-center px-4 py-3 bg-gray-600 text-white rounded-md hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500 transition-colors"
          >
            <TrashIcon className="h-5 w-5 mr-2" />
            清空日志
          </button>
        </div>
      </div>

      {/* 状态显示区域 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">连接状态</h2>
        <div
          className={`p-4 rounded-md flex items-center ${
            status.type === "success"
              ? "bg-green-50 text-green-700 border border-green-200"
              : status.type === "error"
              ? "bg-red-50 text-red-700 border border-red-200"
              : "bg-blue-50 text-blue-700 border border-blue-200"
          }`}
        >
          {status.type === "success" ? (
            <CheckCircleIcon className="h-5 w-5 mr-2 flex-shrink-0" />
          ) : status.type === "error" ? (
            <XCircleIcon className="h-5 w-5 mr-2 flex-shrink-0" />
          ) : (
            <ExclamationTriangleIcon className="h-5 w-5 mr-2 flex-shrink-0" />
          )}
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
              <span className="font-medium text-gray-700">Session Token:</span>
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
              SSE连接详情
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
        <h2 className="text-xl font-semibold text-gray-800 mb-4">实时日志</h2>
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
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-blue-800 mb-2">使用说明</h3>
        <div className="text-blue-700 space-y-2 text-sm">
          <p>
            <strong>步骤1：</strong> 配置正确的邮箱、密码和后端API地址
          </p>
          <p>
            <strong>步骤2：</strong> 点击&ldquo;登录测试&rdquo;验证用户认证
          </p>
          <p>
            <strong>步骤3：</strong>{" "}
            点击&ldquo;获取可用模型&rdquo;加载AI模型列表，选择要测试的模型
          </p>
          <p>
            <strong>步骤4：</strong>{" "}
            点击&ldquo;创建生成任务&rdquo;获取presentation_id和session_token
          </p>
          <p>
            <strong>步骤5：</strong>{" "}
            点击&ldquo;测试SSE连接&rdquo;开始流式生成测试
          </p>
          <p>
            <strong>注意：</strong>{" "}
            请确保后端服务已启动并且AI模型API密钥配置正确
          </p>
        </div>
      </div>
    </div>
  );
};

export default SSEDebugPage;
