"use client";

import {
  ArrowDownTrayIcon,
  CheckCircleIcon,
  ClockIcon,
  CogIcon,
  PhotoIcon,
  PlayIcon,
  TrashIcon,
  XCircleIcon,
} from "@heroicons/react/24/outline";
import Image from "next/image";
import React, { useCallback, useEffect, useRef, useState } from "react";
import { useAppDispatch, useAppSelector } from "../../../hooks/redux";
import { API_CONFIG } from "../../../lib/config/api";
import { fetchCurrentUser } from "../../../store/slices/authSlice";

interface LogEntry {
  timestamp: string;
  message: string;
  type: "info" | "success" | "error";
}

interface ImageGenerationHistory {
  id: string;
  prompt: string;
  imageUrl: string;
  model: string;
  quality: string;
  size: string;
  generatedAt: Date;
  duration: number;
  status: "success" | "error" | "no_result";
  error?: string;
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

const ImageDebugPage: React.FC = () => {
  // 从Redux获取当前用户认证信息
  const dispatch = useAppDispatch();
  const { tokens, user, isAuthenticated } = useAppSelector(
    (state) => state.auth
  );

  // 简化的状态管理
  const [baseUrl, setBaseUrl] = useState(API_CONFIG.API_URL);

  // 获取访问令牌
  const accessToken = tokens?.access_token || "";

  // 日志功能
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const logsContainerRef = useRef<HTMLDivElement>(null);

  // 模型配置
  const [availableModels, setAvailableModels] =
    useState<AvailableModels | null>(null);
  const [selectedModel, setSelectedModel] = useState("dall-e-3");

  // 图像生成配置
  const [prompt, setPrompt] = useState("");
  const [quality, setQuality] = useState("standard");
  const [size, setSize] = useState("1024x1024");
  const [themePrompt, setThemePrompt] = useState("");

  // 状态管理
  const [isGenerating, setIsGenerating] = useState(false);
  const [history, setHistory] = useState<ImageGenerationHistory[]>([]);
  const [status, setStatus] = useState({
    message: "准备就绪",
    type: "info" as "info" | "success" | "error",
  });

  // 预设的测试提示词
  const presetPrompts = [
    {
      name: "商务演示背景",
      prompt:
        "modern professional business presentation background, clean minimalist design, blue gradient, corporate style",
    },
    {
      name: "科技主题图片",
      prompt:
        "futuristic technology concept, AI neural network visualization, blue and purple colors, modern digital art",
    },
    {
      name: "教育培训场景",
      prompt:
        "modern classroom with students learning, bright lighting, educational technology, inspiring atmosphere",
    },
    {
      name: "数据可视化",
      prompt:
        "beautiful data visualization chart, colorful graphs and analytics, modern dashboard design",
    },
    {
      name: "团队协作",
      prompt:
        "diverse team working together in modern office, collaboration, productivity, professional environment",
    },
  ];

  // 先定义回调函数
  const addLog = useCallback(
    (message: string, type: LogEntry["type"] = "info") => {
      const timestamp = new Date().toLocaleTimeString();
      setLogs((prev) => [...prev, { timestamp, message, type }]);
    },
    [setLogs]
  );

  const updateStatus = useCallback(
    (message: string, type: "info" | "success" | "error" = "info") => {
      setStatus({ message, type });
    },
    [setStatus]
  );

  const fetchAvailableModels = useCallback(async () => {
    if (!accessToken) {
      updateStatus("请先登录获取Token", "error");
      addLog("获取模型失败：未登录", "error");
      return;
    }

    addLog("开始获取可用模型列表...", "info");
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

        // 自动选择默认图像模型
        if (data.image_models.length > 0) {
          const defaultModel =
            data.defaults.image_model || data.image_models[0].name;
          setSelectedModel(defaultModel);
          addLog(
            `找到 ${data.image_models.length} 个图像模型，已选择：${defaultModel}`,
            "success"
          );
        }

        updateStatus(
          `获取到 ${data.image_models.length} 个图像模型`,
          "success"
        );
        addLog(`✅ 成功获取 ${data.image_models.length} 个图像模型`, "success");
      } else {
        updateStatus("获取模型列表失败", "error");
        addLog(`❌ 获取模型列表失败，状态码：${response.status}`, "error");
      }
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      updateStatus(`获取模型异常: ${errorMessage}`, "error");
      addLog(`❌ 获取模型异常：${errorMessage}`, "error");
    }
  }, [
    accessToken,
    baseUrl,
    addLog,
    updateStatus,
    setAvailableModels,
    setSelectedModel,
  ]);

  // 当认证状态变化时更新状态信息和获取用户信息
  useEffect(() => {
    if (isAuthenticated && user) {
      updateStatus(`已登录用户：${user.email}`, "success");
      addLog(`用户认证成功：${user.email}`, "success");
      // 自动获取可用模型
      setTimeout(() => fetchAvailableModels(), 500);
    } else if (isAuthenticated && !user && accessToken) {
      // 已认证但没有用户信息，自动获取
      dispatch(fetchCurrentUser());
      updateStatus("正在获取用户信息...", "info");
      addLog("正在获取用户信息...", "info");
    } else {
      updateStatus("请先登录系统以使用文生图功能", "error");
      addLog("未登录状态，请先登录", "error");
    }
  }, [
    isAuthenticated,
    user,
    accessToken,
    dispatch,
    addLog,
    updateStatus,
    fetchAvailableModels,
  ]);

  // 自动滚动日志到底部
  useEffect(() => {
    if (logsContainerRef.current) {
      logsContainerRef.current.scrollTop =
        logsContainerRef.current.scrollHeight;
    }
  }, [logs]);

  const clearLogs = () => {
    setLogs([]);
    addLog("日志已清空", "info");
  };

  const generateImage = async () => {
    if (!accessToken) {
      updateStatus("请先登录", "error");
      addLog("❌ 生成失败：未登录", "error");
      return;
    }

    if (!prompt.trim()) {
      updateStatus("请输入提示词", "error");
      addLog("❌ 生成失败：提示词为空", "error");
      return;
    }

    setIsGenerating(true);
    updateStatus("正在生成图像...", "info");
    addLog(
      `🎨 开始生成图像：${prompt.slice(0, 50)}${
        prompt.length > 50 ? "..." : ""
      }`,
      "info"
    );
    addLog(
      `📋 使用模型：${selectedModel}，质量：${quality}，尺寸：${size}`,
      "info"
    );

    const startTime = Date.now();

    try {
      const response = await fetch(`${baseUrl}/generate/image`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${accessToken}`,
        },
        body: JSON.stringify({
          prompt,
          ai_model_name: selectedModel,
          quality,
          size,
          theme_prompt: themePrompt,
        }),
      });

      const duration = Date.now() - startTime;
      addLog(`⏱️ 请求完成，耗时：${duration}ms`, "info");

      if (response.ok) {
        const data = await response.json();
        addLog(`📥 收到响应：${JSON.stringify(data)}`, "info");

        if (data.image_url && data.status === "success") {
          const newHistoryItem: ImageGenerationHistory = {
            id: Date.now().toString(),
            prompt,
            imageUrl: data.image_url,
            model: selectedModel,
            quality,
            size,
            generatedAt: new Date(),
            duration,
            status: "success",
          };

          setHistory((prev) => [newHistoryItem, ...prev]);
          updateStatus(`图像生成成功 (${duration}ms)`, "success");
          addLog(`✅ 图像生成成功！URL：${data.image_url}`, "success");
        } else if (data.status === "no_result") {
          // 后端配置问题，没有可用的图像生成模型
          const newHistoryItem: ImageGenerationHistory = {
            id: Date.now().toString(),
            prompt,
            imageUrl: "",
            model: selectedModel,
            quality,
            size,
            generatedAt: new Date(),
            duration,
            status: "no_result",
            error: "后端没有配置可用的图像生成模型",
          };

          setHistory((prev) => [newHistoryItem, ...prev]);
          updateStatus("图像生成失败：后端没有配置可用的图像生成模型", "error");
          addLog("⚠️ 后端警告：没有可用的图像生成模型配置", "error");
          addLog("💡 请检查后端AI模型配置文件", "info");
        } else {
          updateStatus("图像生成失败：没有返回图像URL", "error");
          addLog("❌ 图像生成失败：响应中没有图像URL", "error");
        }
      } else {
        const error = await response.text();
        const newHistoryItem: ImageGenerationHistory = {
          id: Date.now().toString(),
          prompt,
          imageUrl: "",
          model: selectedModel,
          quality,
          size,
          generatedAt: new Date(),
          duration,
          status: "error",
          error,
        };

        setHistory((prev) => [newHistoryItem, ...prev]);
        updateStatus(`图像生成失败: ${error}`, "error");
        addLog(`❌ 图像生成失败：${error}`, "error");
      }
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      const duration = Date.now() - startTime;

      const newHistoryItem: ImageGenerationHistory = {
        id: Date.now().toString(),
        prompt,
        imageUrl: "",
        model: selectedModel,
        quality,
        size,
        generatedAt: new Date(),
        duration,
        status: "error",
        error: errorMessage,
      };

      setHistory((prev) => [newHistoryItem, ...prev]);
      updateStatus(`生成异常: ${errorMessage}`, "error");
      addLog(`❌ 生成异常：${errorMessage}`, "error");
    } finally {
      setIsGenerating(false);
      addLog("🏁 图像生成流程结束", "info");
    }
  };

  const downloadImage = async (imageUrl: string, prompt: string) => {
    addLog(`📥 开始下载图像：${prompt.slice(0, 30)}...`, "info");
    try {
      const response = await fetch(imageUrl);
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `ai-image-${prompt
        .slice(0, 20)
        .replace(/[^a-zA-Z0-9]/g, "_")}.png`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      addLog("✅ 图像下载成功", "success");
    } catch {
      updateStatus("下载失败", "error");
      addLog("❌ 图像下载失败", "error");
    }
  };

  const clearHistory = () => {
    setHistory([]);
    updateStatus("历史记录已清空", "info");
    addLog("🗑️ 历史记录已清空", "info");
  };

  const applyPresetPrompt = (presetPrompt: string) => {
    setPrompt(presetPrompt);
    addLog(`📝 应用预设提示词：${presetPrompt.slice(0, 50)}...`, "info");
  };

  return (
    <div className="space-y-6">
      {/* 页面标题 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">
          AI文生图调试工具
        </h1>
        <p className="text-gray-600">
          测试AI图像生成功能，支持多种模型和参数配置，实时预览生成效果
        </p>
      </div>

      {/* 简化的配置区域 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">测试配置</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              API基础地址
            </label>
            <input
              type="text"
              value={baseUrl}
              onChange={(e) => setBaseUrl(e.target.value)}
              className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
              placeholder="API基础URL"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              当前登录用户
            </label>
            <div className="flex items-center justify-between px-3 py-2 bg-gray-50 border border-gray-300 rounded-md">
              <span className="text-gray-900">
                {user ? user.email : "未登录"}
              </span>
              {isAuthenticated && (
                <span className="text-xs text-green-600 bg-green-100 px-2 py-1 rounded">
                  已认证
                </span>
              )}
            </div>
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
              <CogIcon className="h-4 w-4 mr-2" />
            )}
            {status.message}
          </div>
          {accessToken && (
            <div className="mt-2 text-sm text-gray-600">
              Token: {accessToken.substring(0, 20)}...
              <span className="text-xs text-gray-500 ml-2">
                (自动从当前登录会话获取)
              </span>
            </div>
          )}
        </div>

        {/* 提示信息 */}
        {!isAuthenticated && (
          <div className="mt-4 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
            <div className="flex">
              <div className="flex-shrink-0">
                <XCircleIcon className="h-5 w-5 text-yellow-400" />
              </div>
              <div className="ml-3">
                <h3 className="text-sm font-medium text-yellow-800">
                  需要登录认证
                </h3>
                <p className="mt-1 text-sm text-yellow-700">
                  文生图功能需要您先登录系统。请前往{" "}
                  <a href="/login" className="underline">
                    登录页面
                  </a>{" "}
                  完成登录。
                </p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* 实时日志显示区域 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-800">实时日志</h2>
          <button
            onClick={clearLogs}
            className="flex items-center px-3 py-1 bg-gray-600 text-white text-sm rounded hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500 transition-colors"
          >
            <TrashIcon className="h-4 w-4 mr-1" />
            清空日志
          </button>
        </div>
        <div
          ref={logsContainerRef}
          className="bg-gray-900 text-green-400 p-4 rounded-md h-64 overflow-y-auto font-mono text-sm"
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

      {/* 模型和参数配置 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">生成配置</h2>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* 模型选择 */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              AI模型选择
            </label>
            <select
              value={selectedModel}
              onChange={(e) => setSelectedModel(e.target.value)}
              disabled={!availableModels}
              className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400 disabled:bg-gray-50 disabled:text-gray-500"
            >
              {availableModels ? (
                availableModels.image_models.map((model) => (
                  <option key={model.name} value={model.name}>
                    {model.name} - {model.description}
                  </option>
                ))
              ) : (
                <option value="dall-e-3">dall-e-3 (默认)</option>
              )}
            </select>
            {availableModels && (
              <p className="text-xs text-gray-500 mt-1">
                可用模型: {availableModels.image_models.length} 个
              </p>
            )}
          </div>

          {/* 参数配置 */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                图像质量
              </label>
              <select
                value={quality}
                onChange={(e) => setQuality(e.target.value)}
                className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
              >
                <option value="standard">标准</option>
                <option value="hd">高清</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                图像尺寸
              </label>
              <select
                value={size}
                onChange={(e) => setSize(e.target.value)}
                className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
              >
                <option value="1024x1024">1024x1024 (正方形)</option>
                <option value="1792x1024">1792x1024 (横向)</option>
                <option value="1024x1792">1024x1792 (纵向)</option>
              </select>
            </div>
          </div>
        </div>

        {/* 主题提示词 */}
        <div className="mt-4">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            主题提示词 (可选)
          </label>
          <input
            type="text"
            value={themePrompt}
            onChange={(e) => setThemePrompt(e.target.value)}
            className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
            placeholder="例如: modern, professional, colorful..."
          />
          <p className="text-xs text-gray-500 mt-1">
            主题提示词会与主要提示词组合，影响图像的整体风格
          </p>
        </div>
      </div>

      {/* 提示词输入 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">提示词配置</h2>

        {/* 预设提示词 */}
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            预设提示词
          </label>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
            {presetPrompts.map((preset, index) => (
              <button
                key={index}
                onClick={() => applyPresetPrompt(preset.prompt)}
                className="text-left p-3 border border-gray-200 rounded-md hover:border-blue-300 hover:bg-blue-50 transition-colors"
              >
                <div className="font-medium text-sm text-gray-900">
                  {preset.name}
                </div>
                <div className="text-xs text-gray-500 mt-1 truncate">
                  {preset.prompt}
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* 自定义提示词 */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            自定义提示词 *
          </label>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            rows={4}
            className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
            placeholder="请输入详细的图像描述，支持英文效果更佳..."
          />
          <p className="text-xs text-gray-500 mt-1">
            建议使用英文描述，包含风格、色彩、构图等要素。字符数:{" "}
            {prompt.length}
          </p>
        </div>

        {/* 生成按钮 */}
        <div className="mt-4 flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <button
              onClick={generateImage}
              disabled={!accessToken || !prompt.trim() || isGenerating}
              className="flex items-center px-6 py-2 bg-purple-600 text-white rounded-md hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-purple-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              {isGenerating ? (
                <>
                  <ClockIcon className="h-5 w-5 mr-2 animate-spin" />
                  生成中...
                </>
              ) : (
                <>
                  <PlayIcon className="h-5 w-5 mr-2" />
                  生成图像
                </>
              )}
            </button>

            <button
              onClick={clearHistory}
              disabled={history.length === 0}
              className="flex items-center px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              <TrashIcon className="h-4 w-4 mr-2" />
              清空历史
            </button>
          </div>

          {/* 状态显示 */}
          <div
            className={`flex items-center px-3 py-1 rounded-md text-sm ${
              status.type === "success"
                ? "bg-green-100 text-green-800"
                : status.type === "error"
                ? "bg-red-100 text-red-800"
                : "bg-blue-100 text-blue-800"
            }`}
          >
            {status.type === "success" ? (
              <CheckCircleIcon className="h-4 w-4 mr-1" />
            ) : status.type === "error" ? (
              <XCircleIcon className="h-4 w-4 mr-1" />
            ) : (
              <CogIcon className="h-4 w-4 mr-1" />
            )}
            {status.message}
          </div>
        </div>
      </div>

      {/* 生成历史 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">
          生成历史 ({history.length})
        </h2>

        {history.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <PhotoIcon className="h-12 w-12 mx-auto mb-2 text-gray-400" />
            <p>暂无生成历史</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {history.map((item) => (
              <div
                key={item.id}
                className="border border-gray-200 rounded-lg overflow-hidden"
              >
                {item.status === "success" ? (
                  <div className="aspect-square bg-gray-100">
                    <Image
                      src={item.imageUrl}
                      alt={item.prompt}
                      width={400}
                      height={400}
                      className="w-full h-full object-cover"
                    />
                  </div>
                ) : (
                  <div className="aspect-square bg-gray-100 flex items-center justify-center">
                    <div className="text-center">
                      <XCircleIcon className="h-12 w-12 text-red-400 mx-auto mb-2" />
                      <p className="text-sm text-gray-600">生成失败</p>
                    </div>
                  </div>
                )}

                <div className="p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span
                      className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                        item.status === "success"
                          ? "bg-green-100 text-green-800"
                          : item.status === "no_result"
                          ? "bg-yellow-100 text-yellow-800"
                          : "bg-red-100 text-red-800"
                      }`}
                    >
                      {item.status === "success" ? (
                        <CheckCircleIcon className="h-3 w-3 mr-1" />
                      ) : (
                        <XCircleIcon className="h-3 w-3 mr-1" />
                      )}
                      {item.status === "success"
                        ? "成功"
                        : item.status === "no_result"
                        ? "无模型"
                        : "失败"}
                    </span>
                    <span className="text-xs text-gray-500">
                      {item.duration}ms
                    </span>
                  </div>

                  <p className="text-sm text-gray-900 mb-2 line-clamp-2">
                    {item.prompt}
                  </p>

                  <div className="text-xs text-gray-500 space-y-1">
                    <div>模型: {item.model}</div>
                    <div>
                      {item.quality} · {item.size}
                    </div>
                    <div>{item.generatedAt.toLocaleString()}</div>
                    {item.error && (
                      <div className="text-red-600">错误: {item.error}</div>
                    )}
                  </div>

                  {item.status === "success" && (
                    <button
                      onClick={() => downloadImage(item.imageUrl, item.prompt)}
                      className="mt-3 w-full flex items-center justify-center px-3 py-1 border border-gray-300 rounded-md text-sm text-gray-700 hover:bg-gray-50 transition-colors"
                    >
                      <ArrowDownTrayIcon className="h-4 w-4 mr-1" />
                      下载
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* 使用提示 */}
      <div className="bg-purple-50 border border-purple-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-purple-800 mb-2">使用提示</h3>
        <div className="text-purple-700 space-y-2 text-sm">
          <p>
            <strong>提示词建议：</strong>{" "}
            使用具体、详细的英文描述，包含风格、色彩、构图等要素
          </p>
          <p>
            <strong>模型选择：</strong> DALL-E
            3适合高质量创意图像，其他模型各有特色
          </p>
          <p>
            <strong>参数优化：</strong>{" "}
            高清质量生成时间更长，根据需要选择合适的尺寸
          </p>
          <p>
            <strong>调试技巧：</strong>{" "}
            观察生成时间和错误信息，优化提示词和参数设置
          </p>
        </div>
      </div>
    </div>
  );
};

export default ImageDebugPage;
