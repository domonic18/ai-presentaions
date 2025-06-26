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
import React, { useState } from "react";

interface ImageGenerationHistory {
  id: string;
  prompt: string;
  imageUrl: string;
  model: string;
  quality: string;
  size: string;
  generatedAt: Date;
  duration: number;
  status: "success" | "error";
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
  // 认证相关
  const [email, setEmail] = useState("debuguser@example.com");
  const [password, setPassword] = useState("password123");
  const [baseUrl, setBaseUrl] = useState("http://localhost:8000/api/v1");
  const [accessToken, setAccessToken] = useState("");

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

  const updateStatus = (
    message: string,
    type: "info" | "success" | "error" = "info"
  ) => {
    setStatus({ message, type });
  };

  const testLogin = async () => {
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

        // 自动获取可用模型
        setTimeout(() => fetchAvailableModels(data.access_token), 500);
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

  const fetchAvailableModels = async (token?: string) => {
    const authToken = token || accessToken;
    if (!authToken) {
      updateStatus("请先登录获取Token", "error");
      return;
    }

    try {
      const response = await fetch(`${baseUrl}/models`, {
        method: "GET",
        headers: {
          Authorization: `Bearer ${authToken}`,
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
        }

        updateStatus(
          `获取到 ${data.image_models.length} 个图像模型`,
          "success"
        );
      } else {
        updateStatus("获取模型列表失败", "error");
      }
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      updateStatus(`获取模型异常: ${errorMessage}`, "error");
    }
  };

  const generateImage = async () => {
    if (!accessToken) {
      updateStatus("请先登录", "error");
      return;
    }

    if (!prompt.trim()) {
      updateStatus("请输入提示词", "error");
      return;
    }

    setIsGenerating(true);
    updateStatus("正在生成图像...", "info");
    const startTime = Date.now();

    try {
      const response = await fetch(`${baseUrl}/generation/image`, {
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

      if (response.ok) {
        const data = await response.json();

        if (data.image_url) {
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
        } else {
          updateStatus("图像生成失败：没有返回图像URL", "error");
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
    } finally {
      setIsGenerating(false);
    }
  };

  const downloadImage = async (imageUrl: string, prompt: string) => {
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
    } catch {
      updateStatus("下载失败", "error");
    }
  };

  const clearHistory = () => {
    setHistory([]);
    updateStatus("历史记录已清空", "info");
  };

  const applyPresetPrompt = (presetPrompt: string) => {
    setPrompt(presetPrompt);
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
              onClick={testLogin}
              className="flex items-center justify-center w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-colors"
            >
              <CheckCircleIcon className="h-4 w-4 mr-2" />
              登录
            </button>
          </div>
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
                    <img
                      src={item.imageUrl}
                      alt={item.prompt}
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
                          : "bg-red-100 text-red-800"
                      }`}
                    >
                      {item.status === "success" ? (
                        <CheckCircleIcon className="h-3 w-3 mr-1" />
                      ) : (
                        <XCircleIcon className="h-3 w-3 mr-1" />
                      )}
                      {item.status === "success" ? "成功" : "失败"}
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
