"use client";

import { ArrowLeft, Download, Eye, RefreshCw, Share2 } from "lucide-react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import React, { useEffect, useState } from "react";
import Button from "../../../components/ui/Button";
import { useStreamGeneration } from "../../../hooks/useStreamGeneration";
import { modelService } from "../../../lib/api/services";
import { AIModel } from "../../../types";

const EditorPage: React.FC = () => {
  const params = useParams();
  const router = useRouter();
  const searchParams = useSearchParams();
  const presentationId = params.id as string;
  const sessionToken = searchParams.get("session");
  const modelFromUrl = searchParams.get("model");

  const [availableModels, setAvailableModels] = useState<AIModel[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>(
    modelFromUrl || ""
  );
  const [autoStarted, setAutoStarted] = useState(false);

  // 使用流式生成Hook
  const {
    slides,
    status,
    isGenerating,
    isCompleted,
    error,
    currentSlide,
    setCurrentSlide,
    startGeneration,
    stopGeneration,
  } = useStreamGeneration({
    presentationId,
    sessionToken: sessionToken || "",
    selectedModel,
    initialSlideCount: 8,
  });

  // 获取可用模型列表
  useEffect(() => {
    const fetchModels = async () => {
      try {
        console.log("🔄 正在获取模型列表...");
        const response = await modelService.getModels("text");
        const models = response.models || [];
        console.log("📋 获取到模型列表:", models);
        console.log(
          "📋 模型详细信息:",
          models.map((m) => ({
            name: m.name,
            is_available: m.is_available,
            provider: m.provider,
          }))
        );
        setAvailableModels(models);

        // 只有在URL中没有指定模型时才自动选择
        if (!modelFromUrl) {
          // 选择第一个可用的文本模型，如果没有可用的，选择第一个模型
          const firstAvailableModel = models.find((m) => m.is_available);
          const firstModel = models[0];

          if (firstAvailableModel) {
            console.log("✅ 选择可用模型:", firstAvailableModel.name);
            setSelectedModel(firstAvailableModel.name);
          } else if (firstModel) {
            console.log("⚠️ 没有可用模型，选择第一个模型:", firstModel.name);
            setSelectedModel(firstModel.name);
          } else {
            console.log("❌ 没有找到任何模型");
          }
        } else {
          console.log("📋 使用URL中指定的模型:", modelFromUrl);
        }
      } catch (error) {
        console.error("❌ 获取模型列表失败:", error);
      }
    };

    fetchModels();
  }, [modelFromUrl]);

  // 自动开始生成（只执行一次）
  useEffect(() => {
    console.log("🔍 检查自动开始生成条件:", {
      sessionToken: !!sessionToken,
      presentationId: !!presentationId,
      selectedModel: selectedModel,
      autoStarted,
      isGenerating,
      isCompleted,
    });

    if (
      sessionToken &&
      presentationId &&
      selectedModel &&
      !autoStarted &&
      !isGenerating &&
      !isCompleted
    ) {
      console.log("✅ 满足自动开始生成条件，开始生成:", {
        sessionToken,
        presentationId,
        selectedModel,
      });
      setAutoStarted(true);
      // 延迟一秒开始生成，让用户看到界面
      const timer = setTimeout(() => {
        console.log("🚀 调用startGeneration");
        console.log("🚀 startGeneration函数类型:", typeof startGeneration);
        try {
          startGeneration();
          console.log("✅ startGeneration调用成功");
        } catch (error) {
          console.error("❌ startGeneration调用失败:", error);
        }
      }, 1000);

      return () => clearTimeout(timer);
    } else {
      console.log("❌ 不满足自动开始生成条件");
    }
  }, [
    sessionToken,
    presentationId,
    selectedModel,
    autoStarted,
    isGenerating,
    isCompleted,
    startGeneration,
  ]);

  const handleBack = () => {
    stopGeneration();
    router.push("/dashboard");
  };

  const handlePreview = () => {
    // TODO: 实现预览功能
    console.log("预览演示文稿");
  };

  const handleDownload = () => {
    // TODO: 实现下载功能
    console.log("下载演示文稿");
  };

  const handleShare = () => {
    // TODO: 实现分享功能
    console.log("分享演示文稿");
  };

  const handleRegenerate = () => {
    if (sessionToken && presentationId) {
      startGeneration();
    }
  };

  const handleModelChange = (newModel: string) => {
    setSelectedModel(newModel);
    // 如果正在生成，停止当前生成
    if (isGenerating) {
      stopGeneration();
    }
  };

  if (!sessionToken || !presentationId) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md mx-auto p-8">
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <h2 className="text-xl font-semibold text-red-600 mb-2">
              参数错误
            </h2>
            <p className="text-gray-600 mb-4">
              缺少必要的会话参数，无法开始生成
            </p>
            <Button onClick={handleBack} variant="primary">
              返回控制台
            </Button>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md mx-auto p-8">
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <h2 className="text-xl font-semibold text-red-600 mb-2">
              生成失败
            </h2>
            <p className="text-gray-600 mb-4">{error}</p>
            <div className="space-x-4">
              <Button onClick={handleBack} variant="outline">
                返回控制台
              </Button>
              <Button
                onClick={handleRegenerate}
                variant="primary"
                disabled={isGenerating}
                icon={RefreshCw}
              >
                重新生成
              </Button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between py-4">
            <div className="flex items-center space-x-4">
              <Button variant="ghost" icon={ArrowLeft} onClick={handleBack}>
                返回
              </Button>
              <div>
                <h1 className="text-xl font-semibold text-gray-900">
                  演示文稿编辑器
                </h1>
                <div className="flex items-center mt-1">
                  <div
                    className={`w-2 h-2 rounded-full mr-2 ${
                      isGenerating
                        ? "bg-orange-400 animate-pulse"
                        : isCompleted
                        ? "bg-green-400"
                        : error
                        ? "bg-red-400"
                        : "bg-gray-400"
                    }`}
                  ></div>
                  <span className="text-sm text-gray-600">{status}</span>
                </div>
              </div>
            </div>

            <div className="flex items-center space-x-3">
              {/* AI模型选择 */}
              {availableModels.length > 0 && (
                <div className="flex items-center space-x-2 mr-4">
                  <label className="text-sm text-gray-600">模型：</label>
                  <select
                    value={selectedModel}
                    onChange={(e) => handleModelChange(e.target.value)}
                    disabled={isGenerating}
                    className="px-3 py-1.5 text-sm border border-gray-300 rounded-md bg-white text-gray-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none disabled:bg-gray-50 disabled:text-gray-500 disabled:cursor-not-allowed"
                  >
                    {availableModels.map((model) => (
                      <option key={model.name} value={model.name}>
                        {model.name} - {model.provider}
                      </option>
                    ))}
                  </select>
                </div>
              )}

              {/* 重新生成按钮 */}
              <Button
                variant="outline"
                icon={RefreshCw}
                onClick={handleRegenerate}
                disabled={isGenerating}
                className="hover:border-blue-500 hover:text-blue-600"
              >
                {isGenerating ? "生成中..." : "重新生成"}
              </Button>

              <Button
                variant="outline"
                icon={Eye}
                onClick={handlePreview}
                disabled={isGenerating || slides.length === 0}
              >
                预览
              </Button>
              <Button
                variant="outline"
                icon={Download}
                onClick={handleDownload}
                disabled={isGenerating || slides.length === 0}
              >
                下载
              </Button>
              <Button
                variant="outline"
                icon={Share2}
                onClick={handleShare}
                disabled={isGenerating || slides.length === 0}
              >
                分享
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* 幻灯片缩略图列表 */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-900">
                  幻灯片 ({slides.length})
                </h3>
                {isGenerating && (
                  <div className="text-xs text-blue-600 animate-pulse">
                    生成中...
                  </div>
                )}
              </div>
              <div className="space-y-3">
                {slides.map((slide, index) => (
                  <div
                    key={index}
                    className={`p-3 rounded-lg cursor-pointer transition-all duration-200 ${
                      currentSlide === index
                        ? "bg-blue-50 border-2 border-blue-200"
                        : "bg-gray-50 border border-gray-200 hover:bg-gray-100"
                    }`}
                    onClick={() => setCurrentSlide(index)}
                  >
                    <div className="flex items-center justify-between mb-1">
                      <div className="text-xs font-medium text-gray-600">
                        {index + 1}
                      </div>
                      {isGenerating && currentSlide === index && (
                        <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse"></div>
                      )}
                    </div>
                    <div className="text-sm font-medium text-gray-900 truncate">
                      {slide.title}
                    </div>
                    <div className="text-xs text-gray-500 mt-1 line-clamp-2">
                      {slide.content.substring(0, 50)}...
                    </div>
                    {slide.image_url && (
                      <div className="mt-2">
                        <div className="w-full h-12 bg-gradient-to-r from-blue-100 to-purple-100 rounded flex items-center justify-center text-xs text-gray-600">
                          图片
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* 主编辑区域 */}
          <div className="lg:col-span-3">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="mb-4 flex items-center justify-between">
                <h2 className="text-lg font-semibold text-gray-900">
                  幻灯片 {currentSlide + 1}
                </h2>
                <div className="text-sm text-gray-500">
                  {currentSlide + 1} / {slides.length}
                </div>
              </div>

              {/* 幻灯片内容 */}
              <div className="bg-gray-50 rounded-lg p-8 min-h-[500px]">
                <div className="text-center">
                  {/* 标题 */}
                  <h1 className="text-2xl font-bold text-gray-900 mb-8">
                    {slides[currentSlide]?.title}
                    {isGenerating && currentSlide < slides.length && (
                      <span className="animate-pulse">|</span>
                    )}
                  </h1>

                  {/* 内容 */}
                  <div className="text-left max-w-2xl mx-auto">
                    <div className="text-gray-700 leading-relaxed whitespace-pre-wrap">
                      {slides[currentSlide]?.content}
                      {isGenerating && currentSlide < slides.length && (
                        <span className="animate-pulse">|</span>
                      )}
                    </div>

                    {/* 图片 */}
                    {slides[currentSlide]?.image_url && (
                      <div className="mt-8">
                        <img
                          src={slides[currentSlide].image_url}
                          alt="生成的图片"
                          className="w-full max-w-md mx-auto rounded-lg shadow-sm"
                          onError={(e) => {
                            const target = e.target as HTMLImageElement;
                            target.src =
                              "https://via.placeholder.com/400x300/f3f4f6/9ca3af?text=图片加载中";
                          }}
                        />
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {/* 生成状态栏 */}
              {(isGenerating || error) && (
                <div className="bg-white border border-gray-200 rounded-lg p-4 mb-6">
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center space-x-3">
                      <div
                        className={`w-3 h-3 rounded-full ${
                          isGenerating
                            ? "bg-blue-500 animate-pulse"
                            : error
                            ? "bg-red-500"
                            : "bg-green-500"
                        }`}
                      />
                      <span className="text-sm font-medium text-gray-900">
                        {isGenerating
                          ? "正在生成内容..."
                          : error
                          ? "生成出错"
                          : "生成完成"}
                      </span>
                    </div>
                    {isGenerating && (
                      <Button
                        onClick={stopGeneration}
                        variant="outline"
                        size="sm"
                        className="text-red-600 border-red-200 hover:bg-red-50"
                      >
                        停止生成
                      </Button>
                    )}
                  </div>

                  {/* 状态信息 */}
                  <div className="mb-3">
                    <p className="text-sm text-gray-600">{status}</p>
                  </div>

                  {/* 进度条 */}
                  {isGenerating && (
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-blue-600 h-2 rounded-full transition-all duration-500"
                        style={{
                          width: `${Math.min(
                            ((currentSlide + 1) / slides.length) * 100,
                            100
                          )}%`,
                        }}
                      />
                    </div>
                  )}

                  {/* 错误信息 */}
                  {error && (
                    <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-md">
                      <p className="text-sm text-red-600">{error}</p>
                      <div className="mt-2 flex space-x-2">
                        <Button
                          onClick={handleRegenerate}
                          variant="outline"
                          size="sm"
                          className="text-red-600 border-red-200 hover:bg-red-50"
                        >
                          重新生成
                        </Button>
                        <Button
                          onClick={() => window.location.reload()}
                          variant="ghost"
                          size="sm"
                          className="text-gray-600"
                        >
                          刷新页面
                        </Button>
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* 导航按钮 */}
              <div className="flex justify-between items-center mt-6">
                <Button
                  variant="outline"
                  onClick={() => setCurrentSlide(Math.max(0, currentSlide - 1))}
                  disabled={currentSlide === 0}
                >
                  上一页
                </Button>
                <div className="flex space-x-2">
                  {slides.map((_, index) => (
                    <button
                      key={index}
                      className={`w-3 h-3 rounded-full transition-colors ${
                        currentSlide === index ? "bg-blue-600" : "bg-gray-300"
                      }`}
                      onClick={() => setCurrentSlide(index)}
                    />
                  ))}
                </div>
                <Button
                  variant="outline"
                  onClick={() =>
                    setCurrentSlide(
                      Math.min(slides.length - 1, currentSlide + 1)
                    )
                  }
                  disabled={currentSlide === slides.length - 1}
                >
                  下一页
                </Button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default EditorPage;
