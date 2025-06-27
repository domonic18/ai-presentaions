"use client";

import { modelService, presentationService } from "@/lib/api/services";
import { AIModel, PresentationDetail } from "@/types";
import { JSONContent } from "@tiptap/react";
import {
  ArrowLeft,
  Download,
  Eye,
  Plus,
  RefreshCw,
  Share2,
  Trash2,
} from "lucide-react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import React, { useCallback, useEffect, useState } from "react";
import SlideEditor from "../../../components/editor/SlideEditor";
import Button from "../../../components/ui/Button";
import { useStreamGeneration } from "../../../hooks/useStreamGeneration";
import SlidesAPI, { SlideData } from "../../../lib/api/slides";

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
  const [isViewMode, setIsViewMode] = useState(false);

  // 编辑器相关状态
  const [presentationData, setPresentationData] =
    useState<PresentationDetail | null>(null);
  const [slidesData, setSlidesData] = useState<SlideData[]>([]);
  const [currentSlideIndex, setCurrentSlideIndex] = useState(0);
  const [isLoadingSlides, setIsLoadingSlides] = useState(false);
  const [editError, setEditError] = useState<string | null>(null);

  // 使用流式生成Hook
  const {
    slides,
    status,
    isGenerating,
    isCompleted,
    error,
    currentSlide,
    startGeneration,
    stopGeneration,
  } = useStreamGeneration({
    presentationId,
    sessionToken: sessionToken || "",
    selectedModel,
    initialSlideCount: 8,
  });

  // 检查模式：有sessionToken是生成模式，没有是查看/编辑模式
  useEffect(() => {
    if (!sessionToken && presentationId) {
      setIsViewMode(true);
      console.log("💡 进入编辑模式，presentation ID:", presentationId);
      loadPresentationData();
    }
  }, [sessionToken, presentationId]);

  // 加载演示文稿数据
  const loadPresentationData = async () => {
    if (!presentationId) return;

    setIsLoadingSlides(true);
    setEditError(null);

    try {
      // 加载演示文稿详情
      const presentationDetail = await presentationService.getDetail(
        presentationId
      );
      setPresentationData(presentationDetail);

      // 转换slides数据格式
      if (presentationDetail.slides) {
        const convertedSlides: SlideData[] = presentationDetail.slides.map(
          (slide: {
            id: string;
            slide_index: number;
            layout_type: number;
            content: Record<string, unknown>;
            styles: Record<string, unknown>;
          }) => ({
            id: slide.id,
            slide_index: slide.slide_index,
            layout_type: slide.layout_type,
            content: slide.content as JSONContent,
            styles: slide.styles,
            presentation_id: presentationId,
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString(),
          })
        );

        setSlidesData(convertedSlides);

        // 设置当前幻灯片为第一张
        if (convertedSlides.length > 0) {
          setCurrentSlideIndex(0);
        }
      }
    } catch (error) {
      console.error("❌ 加载演示文稿失败:", error);
      setEditError(error instanceof Error ? error.message : "加载失败");
    } finally {
      setIsLoadingSlides(false);
    }
  };

  // 处理幻灯片内容更新
  const handleSlideContentChange = useCallback(
    async (slideId: string, content: JSONContent) => {
      try {
        await SlidesAPI.updateSlideContent(slideId, content);

        // 更新本地状态
        setSlidesData((prevSlides) =>
          prevSlides.map((slide) =>
            slide.id === slideId
              ? { ...slide, content, updated_at: new Date().toISOString() }
              : slide
          )
        );
      } catch (error) {
        console.error("❌ 更新幻灯片内容失败:", error);
        setEditError(error instanceof Error ? error.message : "更新失败");
      }
    },
    []
  );

  // 处理添加新幻灯片
  const handleAddSlide = async () => {
    if (!presentationId) return;

    try {
      const newSlideIndex = slidesData.length;
      const newSlide = await SlidesAPI.createSlide(presentationId, {
        slide_index: newSlideIndex,
        layout_type: 1,
        content: { type: "doc", content: [] },
        styles: {},
      });

      setSlidesData((prevSlides) => [...prevSlides, newSlide]);
      setCurrentSlideIndex(newSlideIndex);
    } catch (error) {
      console.error("❌ 添加幻灯片失败:", error);
      setEditError(error instanceof Error ? error.message : "添加失败");
    }
  };

  // 处理删除幻灯片
  const handleDeleteSlide = async (slideId: string, slideIndex: number) => {
    if (slidesData.length <= 1) {
      alert("至少需要保留一张幻灯片");
      return;
    }

    try {
      await SlidesAPI.deleteSlide(slideId);

      // 更新本地状态
      const newSlides = slidesData.filter((slide) => slide.id !== slideId);
      setSlidesData(newSlides);

      // 调整当前幻灯片索引
      if (currentSlideIndex >= slideIndex && currentSlideIndex > 0) {
        setCurrentSlideIndex(currentSlideIndex - 1);
      }
    } catch (error) {
      console.error("❌ 删除幻灯片失败:", error);
      setEditError(error instanceof Error ? error.message : "删除失败");
    }
  };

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
      // 编辑模式：需要创建新的生成任务
      console.log("🔄 重新生成（编辑模式）");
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

  // 错误处理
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

  if (error || editError) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md mx-auto p-8">
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <h2 className="text-xl font-semibold text-red-600 mb-2">
              {isViewMode ? "加载失败" : "生成失败"}
            </h2>
            <p className="text-gray-600 mb-4">{error || editError}</p>
            <div className="space-x-4">
              <Button onClick={handleBack} variant="secondary">
                返回控制台
              </Button>
              {isViewMode && (
                <Button onClick={loadPresentationData} variant="primary">
                  重试
                </Button>
              )}
            </div>
          </div>
        </div>
      </div>
    );
  }

  // 编辑模式的UI
  if (isViewMode) {
    const currentSlide = slidesData[currentSlideIndex] || null;

    return (
      <div className="min-h-screen bg-gray-50">
        {/* 顶部工具栏 */}
        <div className="bg-white border-b border-gray-200 px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Button
                variant="secondary"
                size="sm"
                onClick={handleBack}
                icon={ArrowLeft}
                iconPosition="left"
              >
                返回
              </Button>
              <div>
                <h1 className="text-xl font-semibold text-gray-900">
                  {presentationData?.presentation.title || "编辑演示文稿"}
                </h1>
                <p className="text-sm text-gray-500">
                  {slidesData.length} 张幻灯片
                </p>
              </div>
            </div>

            <div className="flex items-center space-x-2">
              <Button
                variant="secondary"
                size="sm"
                onClick={handleAddSlide}
                icon={Plus}
                iconPosition="left"
              >
                添加幻灯片
              </Button>
              <Button
                variant="secondary"
                size="sm"
                onClick={handlePreview}
                icon={Eye}
                iconPosition="left"
              >
                预览
              </Button>
              <Button
                variant="secondary"
                size="sm"
                onClick={handleDownload}
                icon={Download}
                iconPosition="left"
              >
                导出
              </Button>
              <Button
                variant="secondary"
                size="sm"
                onClick={handleShare}
                icon={Share2}
                iconPosition="left"
              >
                分享
              </Button>
            </div>
          </div>
        </div>

        <div className="flex h-[calc(100vh-80px)]">
          {/* 左侧幻灯片缩略图 */}
          <div className="w-64 bg-white border-r border-gray-200 overflow-y-auto">
            <div className="p-4">
              <h3 className="text-sm font-medium text-gray-900 mb-3">幻灯片</h3>
              <div className="space-y-2">
                {slidesData.map((slide, index) => (
                  <div
                    key={slide.id}
                    className={`
                      p-3 border rounded-lg cursor-pointer transition-all duration-200 group
                      ${
                        index === currentSlideIndex
                          ? "border-blue-500 bg-blue-50"
                          : "border-gray-200 hover:border-gray-300 bg-white"
                      }
                    `}
                    onClick={() => setCurrentSlideIndex(index)}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <div className="text-xs text-gray-500 mb-1">
                          幻灯片 {index + 1}
                        </div>
                        <div className="text-sm text-gray-900 line-clamp-2">
                          {slide.content?.content?.[0]?.content?.[0]?.text ||
                            "空白幻灯片"}
                        </div>
                      </div>
                      <Button
                        variant="secondary"
                        size="sm"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDeleteSlide(slide.id, index);
                        }}
                        icon={Trash2}
                        iconPosition="left"
                        className="ml-2 opacity-0 group-hover:opacity-100 transition-opacity"
                      >
                        删除
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* 右侧编辑器 */}
          <div className="flex-1 flex flex-col">
            <SlideEditor
              slide={currentSlide}
              onContentChange={handleSlideContentChange}
              isLoading={isLoadingSlides}
              className="flex-1"
            />
          </div>
        </div>
      </div>
    );
  }

  // 生成模式的UI（保持原有逻辑）
  return (
    <div className="min-h-screen bg-gray-50">
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Button
              variant="secondary"
              size="sm"
              onClick={handleBack}
              icon={ArrowLeft}
              iconPosition="left"
            >
              返回
            </Button>
            <div>
              <h1 className="text-xl font-semibold text-gray-900">
                AI生成中...
              </h1>
              <p className="text-sm text-gray-500">
                {status || "准备开始生成"}
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="p-6">
        <div className="max-w-6xl mx-auto">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-lg font-semibold">生成进度</h2>
              <div className="flex space-x-2">
                {isGenerating && (
                  <Button
                    variant="secondary"
                    size="sm"
                    onClick={stopGeneration}
                  >
                    停止生成
                  </Button>
                )}
                {(isCompleted || error) && (
                  <Button
                    variant="primary"
                    size="sm"
                    onClick={handleRegenerate}
                    icon={RefreshCw}
                    iconPosition="left"
                  >
                    重新生成
                  </Button>
                )}
              </div>
            </div>

            {/* 生成状态显示 */}
            <div className="space-y-4">
              <div className="text-sm text-gray-600">当前状态: {status}</div>

              {slides.length > 0 && (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {slides.map((slide, index) => (
                    <div
                      key={index}
                      className={`
                        border rounded-lg p-4 transition-all duration-200
                        ${
                          index === currentSlide
                            ? "border-blue-500 bg-blue-50"
                            : "border-gray-200"
                        }
                      `}
                    >
                      <div className="text-sm font-medium text-gray-900 mb-2">
                        幻灯片 {index + 1}
                      </div>
                      <div className="text-xs text-gray-600">
                        {slide.title || "生成中..."}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default EditorPage;
