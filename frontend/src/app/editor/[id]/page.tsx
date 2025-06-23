"use client";

import { ArrowLeft, Download, Eye, Share2 } from "lucide-react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import React, { useEffect, useRef, useState } from "react";
import Button from "../../../components/ui/Button";

interface StreamEvent {
  type: "status" | "chunk" | "complete" | "error";
  status?: string;
  chunk?: string;
  slide_index?: number;
  element_type?: string;
  error?: string;
  presentation?: {
    id: string;
  };
}

interface SlideContent {
  title: string;
  content: string;
  image_url?: string;
}

interface ModelInfo {
  name: string;
  provider: string;
  description: string;
  enabled: boolean;
}

const EditorPage: React.FC = () => {
  const params = useParams();
  const router = useRouter();
  const searchParams = useSearchParams();
  const presentationId = params.id as string;
  const sessionToken = searchParams.get("session");

  const [slides, setSlides] = useState<SlideContent[]>([]);
  const [currentSlide, setCurrentSlide] = useState(0);
  const [status, setStatus] = useState<string>("准备开始生成...");
  const [isGenerating, setIsGenerating] = useState(false);
  const [isCompleted, setIsCompleted] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [availableModels, setAvailableModels] = useState<{
    text_models: Array<ModelInfo>;
    image_models: Array<ModelInfo>;
    embedding_models: Array<ModelInfo>;
    defaults?: {
      text_model?: string;
      image_model?: string;
      embedding_model?: string;
    };
  } | null>(null);
  const [selectedModel, setSelectedModel] = useState<string | null>(null);
  const eventSourceRef = useRef<EventSource | null>(null);

  // 初始化幻灯片数组和获取模型列表
  useEffect(() => {
    // 初始化8张空白幻灯片
    const initialSlides: SlideContent[] = Array.from({ length: 8 }, (_, i) => ({
      title: `幻灯片 ${i + 1}`,
      content: "正在生成内容...",
    }));
    setSlides(initialSlides);

    // 获取可用的模型列表
    const fetchModels = async () => {
      try {
        const response = await fetch(
          `${
            process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
          }/api/v1/presentations/models`,
          {
            credentials: "include",
          }
        );
        if (response.ok) {
          const models = await response.json();
          setAvailableModels(models);

          // 智能选择默认模型
          if (models.text_models && models.text_models.length > 0) {
            // 首先尝试使用配置的默认模型
            const defaultModelName = models.defaults?.text_model;
            const defaultModel = defaultModelName
              ? models.text_models.find(
                  (m: ModelInfo) => m.name === defaultModelName && m.enabled
                )
              : null;

            if (defaultModel) {
              setSelectedModel(defaultModel.name);
            } else {
              // 如果没有配置默认模型或默认模型不可用，选择第一个启用的模型
              const firstEnabledModel = models.text_models.find(
                (m: ModelInfo) => m.enabled
              );
              if (firstEnabledModel) {
                setSelectedModel(firstEnabledModel.name);
              }
            }
          }
        }
      } catch (error) {
        console.error("获取模型列表失败:", error);
      }
    };

    fetchModels();
  }, []);

  // 开始流式生成
  useEffect(() => {
    if (!sessionToken || !presentationId) {
      setError("缺少会话参数");
      return;
    }

    const startStreaming = () => {
      setIsGenerating(true);
      setError(null);

      const modelParam = selectedModel
        ? `&model_name=${encodeURIComponent(selectedModel)}`
        : "";
      const eventSource = new EventSource(
        `${
          process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
        }/api/v1/presentations/generate/stream?presentation_id=${presentationId}&session_token=${sessionToken}${modelParam}`,
        {
          withCredentials: true,
        }
      );

      eventSourceRef.current = eventSource;

      eventSource.onmessage = (event) => {
        try {
          const data: StreamEvent = JSON.parse(event.data);
          handleStreamEvent(data);
        } catch (err) {
          console.error("解析SSE事件失败:", err);
        }
      };

      eventSource.onerror = (error) => {
        console.error("SSE连接错误:", error);
        setError("连接中断，请重试");
        setIsGenerating(false);
        eventSource.close();
      };
    };

    // 延迟一秒开始生成，让用户看到界面
    const timer = setTimeout(startStreaming, 1000);

    return () => {
      clearTimeout(timer);
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }
    };
  }, [presentationId, sessionToken, selectedModel]);

  const handleStreamEvent = (event: StreamEvent) => {
    switch (event.type) {
      case "status":
        setStatus(event.status || "处理中...");
        break;

      case "chunk":
        if (event.slide_index !== undefined && event.chunk) {
          setSlides((prevSlides) => {
            const newSlides = [...prevSlides];
            const slideIndex = event.slide_index!;

            if (slideIndex < newSlides.length) {
              if (event.element_type === "title") {
                // 流式更新标题
                newSlides[slideIndex] = {
                  ...newSlides[slideIndex],
                  title:
                    (newSlides[slideIndex].title === `幻灯片 ${slideIndex + 1}`
                      ? ""
                      : newSlides[slideIndex].title) + event.chunk!,
                };
              } else if (event.element_type === "content") {
                // 流式更新内容
                newSlides[slideIndex] = {
                  ...newSlides[slideIndex],
                  content:
                    (newSlides[slideIndex].content === "正在生成内容..."
                      ? ""
                      : newSlides[slideIndex].content) + event.chunk!,
                };
              } else if (event.element_type === "image") {
                // 添加图片
                newSlides[slideIndex] = {
                  ...newSlides[slideIndex],
                  image_url: event.chunk!,
                };
              }

              // 自动切换到当前生成的幻灯片
              setCurrentSlide(slideIndex);
            }
            return newSlides;
          });
        }
        break;

      case "complete":
        setStatus("生成完成！");
        setIsGenerating(false);
        setIsCompleted(true);
        if (eventSourceRef.current) {
          eventSourceRef.current.close();
        }
        break;

      case "error":
        setError(event.error || "生成过程中出现错误");
        setIsGenerating(false);
        if (eventSourceRef.current) {
          eventSourceRef.current.close();
        }
        break;
    }
  };

  const handleBack = () => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
    }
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

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-red-600 mb-2">生成失败</h2>
          <p className="text-gray-600 mb-4">{error}</p>
          <Button onClick={handleBack} variant="primary">
            返回控制台
          </Button>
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
              {availableModels && availableModels.text_models.length > 0 && (
                <div className="flex items-center space-x-2 mr-4">
                  <label className="text-sm text-gray-600">模型：</label>
                  <select
                    value={selectedModel || ""}
                    onChange={(e) => setSelectedModel(e.target.value)}
                    disabled={isGenerating}
                    className="px-3 py-1.5 text-sm border border-gray-300 rounded-md bg-white text-gray-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none disabled:bg-gray-50 disabled:text-gray-500 disabled:cursor-not-allowed"
                  >
                    {availableModels.text_models.map((model) => (
                      <option key={model.name} value={model.name}>
                        {model.name} ({model.provider})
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
