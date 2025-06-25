"use client";

import { ArrowLeft, Download, Eye, Share2 } from "lucide-react";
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

  const [availableModels, setAvailableModels] = useState<AIModel[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>("");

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
        const response = await modelService.getModels("text");
        const models = response.models || [];
        setAvailableModels(models);

        // 选择第一个可用的文本模型
        const firstAvailableModel = models.find((m) => m.is_available);
        if (firstAvailableModel) {
          setSelectedModel(firstAvailableModel.name);
        }
      } catch (error) {
        console.error("获取模型列表失败:", error);
      }
    };

    fetchModels();
  }, []);

  // 自动开始生成
  useEffect(() => {
    if (sessionToken && presentationId && selectedModel) {
      // 延迟一秒开始生成，让用户看到界面
      const timer = setTimeout(() => {
        startGeneration();
      }, 1000);

      return () => clearTimeout(timer);
    }
  }, [sessionToken, presentationId, selectedModel, startGeneration]);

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

  if (!sessionToken || !presentationId) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-red-600 mb-2">参数错误</h2>
          <p className="text-gray-600 mb-4">缺少必要的会话参数</p>
          <Button onClick={handleBack} variant="primary">
            返回控制台
          </Button>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-red-600 mb-2">生成失败</h2>
          <p className="text-gray-600 mb-4">{error}</p>
          <div className="space-x-4">
            <Button onClick={handleBack} variant="outline">
              返回控制台
            </Button>
            <Button
              onClick={startGeneration}
              variant="primary"
              disabled={isGenerating}
            >
              重新生成
            </Button>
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
                        : "bg-gray-400"
                    }`}
                  ></div>
                  <span className="text-sm text-gray-600">{status}</span>
                </div>
              </div>
            </div>

            <div className="flex items-center space-x-3">
              {availableModels.length > 0 && (
                <div className="flex items-center space-x-2 mr-4">
                  <label className="text-sm text-gray-600">模型：</label>
                  <select
                    value={selectedModel}
                    onChange={(e) => setSelectedModel(e.target.value)}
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
              <Button
                variant="outline"
                icon={Eye}
                onClick={handlePreview}
                disabled={isGenerating}
              >
                预览
              </Button>
              <Button
                variant="outline"
                icon={Download}
                onClick={handleDownload}
                disabled={isGenerating}
              >
                下载
              </Button>
              <Button
                variant="outline"
                icon={Share2}
                onClick={handleShare}
                disabled={isGenerating}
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
              <h3 className="text-sm font-medium text-gray-900 mb-4">
                幻灯片 ({slides.length})
              </h3>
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
                    <div className="text-xs font-medium text-gray-600 mb-1">
                      {index + 1}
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
