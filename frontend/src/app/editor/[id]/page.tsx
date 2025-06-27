"use client";

import { modelService } from "@/lib/api/services";
import { AIModel } from "@/types";
import { ArrowLeft, Download, Eye, RefreshCw, Share2 } from "lucide-react";
import Image from "next/image";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import React, { useEffect, useState } from "react";
import Button from "../../../components/ui/Button";
import { useStreamGeneration } from "../../../hooks/useStreamGeneration";

const EditorPage: React.FC = () => {
  const params = useParams();
  const router = useRouter();
  const searchParams = useSearchParams();
  const presentationId = params.id as string;
  const sessionToken = searchParams.get("session");
  const modelFromUrl = searchParams.get("model");

  const [availableModels, setAvailableModels] = useState<AIModel[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>("");
  const [autoStarted, setAutoStarted] = useState(false);
  const [isReadyForGeneration, setIsReadyForGeneration] = useState(false);
  const [isViewMode, setIsViewMode] = useState(false); // 查看模式标识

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

  // 检查模式：有sessionToken是生成模式，没有是查看模式
  useEffect(() => {
    if (!sessionToken && presentationId) {
      setIsViewMode(true);
      console.log("💡 进入查看模式，presentation ID:", presentationId);
      // TODO: 在这里应该调用API加载现有幻灯片内容
      // 目前先显示占位内容
    }
  }, [sessionToken, presentationId]);

  // 1. 获取模型列表
  useEffect(() => {
    const fetchAndSetModels = async () => {
      try {
        const response = await modelService.getModels("text");
        setAvailableModels(response.models || []);
      } catch (err) {
        console.error("Failed to fetch models:", err);
      }
    };
    fetchAndSetModels();
  }, []);

  // 2. 当模型加载后，设置选中的模型
  useEffect(() => {
    if (modelFromUrl) {
      setSelectedModel(modelFromUrl);
    } else if (availableModels.length > 0) {
      const firstAvailableModel = availableModels.find((m) => m.is_available);
      if (firstAvailableModel) {
        setSelectedModel(firstAvailableModel.name);
      } else if (availableModels[0]) {
        setSelectedModel(availableModels[0].name);
      }
    }
  }, [availableModels, modelFromUrl]);

  // 3. 检查是否所有条件都满足以开始生成（仅在生成模式下）
  useEffect(() => {
    if (
      !isViewMode &&
      sessionToken &&
      presentationId &&
      selectedModel &&
      !autoStarted &&
      !isGenerating
    ) {
      setIsReadyForGeneration(true);
    }
  }, [
    isViewMode,
    sessionToken,
    presentationId,
    selectedModel,
    autoStarted,
    isGenerating,
  ]);

  // 4. 当准备好后，触发自动生成（仅在生成模式下）
  useEffect(() => {
    if (isReadyForGeneration && !isViewMode) {
      console.log("✅ 所有条件满足，开始生成:", {
        sessionToken,
        presentationId,
        selectedModel,
      });
      startGeneration();
      setAutoStarted(true);
      setIsReadyForGeneration(false); // 重置以防重复
    }
  }, [
    isReadyForGeneration,
    isViewMode,
    startGeneration,
    sessionToken,
    presentationId,
    selectedModel,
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

  const handleRegenerate = async () => {
    if (sessionToken && presentationId) {
      // 生成模式：直接重新开始生成
      console.log("🔄 重新生成（生成模式）");
      startGeneration();
    } else if (isViewMode && presentationId) {
      // 查看模式：需要创建新的生成任务
      console.log("🔄 重新生成（查看模式）");
      try {
        // TODO: 这里应该调用API创建新的生成任务
        // 暂时提示功能开发中
        alert(
          "功能开发中：将创建新的生成会话来重新生成内容\n\n当前可以通过返回创建页面来重新生成"
        );
      } catch (error) {
        console.error("❌ 创建重新生成任务失败:", error);
        alert("创建重新生成任务失败，请稍后重试");
      }
    }
  };

  const handleModelChange = (newModel: string) => {
    setSelectedModel(newModel);
    // 如果正在生成，停止当前生成
    if (isGenerating) {
      stopGeneration();
    }
  };

  // 如果既没有sessionToken也没有presentationId，才显示错误
  if (!presentationId) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md mx-auto p-8">
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <h2 className="text-xl font-semibold text-red-600 mb-2">
              参数错误
            </h2>
            <p className="text-gray-600 mb-4">缺少演示文稿ID参数</p>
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
              {isViewMode ? "加载失败" : "生成失败"}
            </h2>
            <p className="text-gray-600 mb-4">{error}</p>
            <div className="space-x-4">
              <Button onClick={handleBack} variant="outline">
                返回控制台
              </Button>
              {!isViewMode && (
                <Button
                  onClick={handleRegenerate}
                  variant="primary"
                  disabled={isGenerating}
                  icon={RefreshCw}
                >
                  重新生成
                </Button>
              )}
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
                        : isViewMode
                        ? "bg-blue-400"
                        : "bg-gray-400"
                    }`}
                  ></div>
                  <span className="text-sm text-gray-600">
                    {isViewMode ? "查看模式" : status || "准备中"}
                  </span>
                  {isViewMode && (
                    <span className="ml-2 text-xs bg-blue-100 text-blue-600 px-2 py-1 rounded">
                      已存在的幻灯片
                    </span>
                  )}
                </div>
              </div>
            </div>

            <div className="flex items-center space-x-3">
              {/* AI模型选择 */}
              {availableModels.length > 0 && !isViewMode && (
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
                {isViewMode && slides.length === 0 && (
                  <div className="text-xs text-gray-500">暂无内容</div>
                )}
              </div>
              {/* 如果是查看模式且没有幻灯片，显示提示信息 */}
              {isViewMode && slides.length === 0 ? (
                <div className="text-center py-8">
                  <div className="text-gray-400 text-sm mb-4">
                    该演示文稿暂无幻灯片内容
                  </div>
                  <Button
                    onClick={handleRegenerate}
                    variant="primary"
                    size="sm"
                    className="text-xs"
                  >
                    生成内容
                  </Button>
                </div>
              ) : (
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
              )}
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
                        <Image
                          src={slides[currentSlide].image_url}
                          alt="生成的图片"
                          width={400}
                          height={300}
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
