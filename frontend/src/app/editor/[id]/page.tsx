"use client";

import { modelService, presentationService } from "@/lib/api/services";
import { AIModel, PresentationDetail } from "@/types";
import {
  ArrowLeft,
  Download,
  Eye,
  Loader2,
  Play,
  RefreshCw,
  Settings,
  Share2,
} from "lucide-react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import React, { useCallback, useEffect, useState } from "react";
import SidePanel from "../../../components/slides/SidePanel";
import SlideContent from "../../../components/slides/SlideContent";
import Button from "../../../components/ui/Button";
import { useStreamGeneration } from "../../../hooks/useStreamGeneration";
import SlidesAPI, { SlideData } from "../../../lib/api/slides";

// 主题颜色配置
const currentColors = {
  fontFamily: "Inter, sans-serif",
  primary: "#3B82F6",
  secondary: "#6B7280",
  background: "#FFFFFF",
};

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

  // 编辑器相关状态
  const [presentationData, setPresentationData] =
    useState<PresentationDetail | null>(null);
  const [slidesData, setSlidesData] = useState<SlideData[]>([]);
  const [currentSlideIndex, setCurrentSlideIndex] = useState(0);
  const [isLoadingSlides, setIsLoadingSlides] = useState(false);
  const [editError, setEditError] = useState<string | null>(null);
  const [isMobilePanelOpen, setIsMobilePanelOpen] = useState(false);
  const [autoSaveLoading, setAutoSaveLoading] = useState(false);

  // 使用流式生成Hook
  const {
    slides: streamSlides,
    status,
    isGenerating,
    isCompleted,
    error,
    currentSlide: currentGeneratingSlide,
    startGeneration,
  } = useStreamGeneration({
    presentationId,
    sessionToken: sessionToken || "",
    selectedModel,
    initialSlideCount: 8,
  });

  // 加载演示文稿数据
  const loadPresentationData = useCallback(async () => {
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
            content: slide.content,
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
  }, [presentationId]);

  // 检查模式：有sessionToken是生成模式，没有是查看/编辑模式
  useEffect(() => {
    if (sessionToken) {
      // 生成模式：等待模型加载完成后开始生成
      console.log("💡 进入生成模式，session:", sessionToken);
    } else {
      // 编辑模式：直接加载现有数据
      console.log("💡 进入编辑模式，presentation ID:", presentationId);
      loadPresentationData();
    }
  }, [sessionToken, presentationId, loadPresentationData]);

  // 监听流式生成的数据更新
  useEffect(() => {
    if (sessionToken && streamSlides && streamSlides.length > 0) {
      // 将流式生成的数据转换为编辑器格式
      const convertedSlides: SlideData[] = streamSlides.map((slide, index) => ({
        id: `stream-${index}`,
        slide_index: index,
        layout_type: 1,
        content: {
          title: slide.title,
          body: slide.content,
        },
        styles: {},
        presentation_id: presentationId,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      }));

      setSlidesData(convertedSlides);
      setIsLoadingSlides(false);

      // 设置当前幻灯片为正在生成的幻灯片
      if (currentGeneratingSlide !== undefined && currentGeneratingSlide >= 0) {
        setCurrentSlideIndex(
          Math.min(currentGeneratingSlide, convertedSlides.length - 1)
        );
      }
    }
  }, [streamSlides, currentGeneratingSlide, sessionToken, presentationId]);

  // 生成完成后移除session参数
  useEffect(() => {
    if (isCompleted && sessionToken) {
      console.log("🎉 生成完成，移除session参数");
      const newUrl = new URL(window.location.href);
      newUrl.searchParams.delete("session");
      newUrl.searchParams.delete("model");
      window.history.replaceState({}, "", newUrl.toString());
    }
  }, [isCompleted, sessionToken]);

  // 处理幻灯片内容更新
  const handleSlideContentUpdate = useCallback(
    async (field: string, value: string | string[]) => {
      if (!slidesData[currentSlideIndex] || isGenerating) return;

      const currentSlide = slidesData[currentSlideIndex];

      try {
        setAutoSaveLoading(true);

        if (field === "images") {
          // 更新整个幻灯片的图片数组
          const updatedSlide = {
            ...currentSlide,
            images: value as string[],
          };

          await SlidesAPI.updateSlide(currentSlide.id, {
            layout_type: updatedSlide.layout_type,
            content: updatedSlide.content,
            styles: updatedSlide.styles,
          });

          // 更新本地状态
          setSlidesData((prevSlides) =>
            prevSlides.map((slide, index) =>
              index === currentSlideIndex
                ? {
                    ...slide,
                    images: value as string[],
                    updated_at: new Date().toISOString(),
                  }
                : slide
            )
          );
        } else {
          // 更新内容字段
          const updatedContent = { ...currentSlide.content };
          updatedContent[field] = value;

          await SlidesAPI.updateSlide(currentSlide.id, {
            layout_type: currentSlide.layout_type,
            content: updatedContent,
            styles: currentSlide.styles,
          });

          // 更新本地状态
          setSlidesData((prevSlides) =>
            prevSlides.map((slide, index) =>
              index === currentSlideIndex
                ? {
                    ...slide,
                    content: updatedContent,
                    updated_at: new Date().toISOString(),
                  }
                : slide
            )
          );
        }
      } catch (error) {
        console.error("❌ 更新幻灯片内容失败:", error);
        setEditError(error instanceof Error ? error.message : "更新失败");
      } finally {
        setAutoSaveLoading(false);
      }
    },
    [slidesData, currentSlideIndex, isGenerating]
  );

  // 处理添加新幻灯片
  const handleAddSlide = async () => {
    if (!presentationId || isGenerating) return;

    try {
      const newSlideIndex = slidesData.length;
      const newSlide = await SlidesAPI.createSlide(presentationId, {
        slide_index: newSlideIndex,
        layout_type: 1,
        content: {
          title: `新幻灯片 ${newSlideIndex + 1}`,
          body: "点击编辑内容...",
        },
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
    if (slidesData.length <= 1 || isGenerating) {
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

  // 处理幻灯片点击
  const handleSlideClick = (index: number) => {
    if (!isGenerating) {
      setCurrentSlideIndex(index);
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
    if (availableModels.length > 0) {
      if (modelFromUrl) {
        const foundModel = availableModels.find(
          (model) => model.name === modelFromUrl
        );
        if (foundModel) {
          setSelectedModel(foundModel.name);
          setIsReadyForGeneration(true);
        }
      } else {
        // 默认选择第一个模型
        setSelectedModel(availableModels[0]?.name || "");
        setIsReadyForGeneration(true);
      }
    }
  }, [availableModels, modelFromUrl]);

  // 3. 当准备好生成且有sessionToken时，自动开始生成（仅一次）
  useEffect(() => {
    if (
      isReadyForGeneration &&
      sessionToken &&
      selectedModel &&
      !autoStarted &&
      !isGenerating
    ) {
      console.log("🤖 自动开始生成流程");
      setAutoStarted(true);
      setIsLoadingSlides(true);
      startGeneration();
    }
  }, [
    isReadyForGeneration,
    sessionToken,
    selectedModel,
    autoStarted,
    isGenerating,
    startGeneration,
  ]);

  // 处理按钮事件
  const handleBack = () => {
    router.push("/dashboard");
  };

  const handlePreview = () => {
    window.open(`/play/${presentationId}`, "_blank");
  };

  const handleDownload = () => {
    console.log("🔽 导出幻灯片");
    // TODO: 实现导出功能
  };

  const handleShare = () => {
    console.log("🔗 分享幻灯片");
    // TODO: 实现分享功能
  };

  const handleRegenerate = async () => {
    if (!selectedModel) return;

    console.log("🔄 重新生成幻灯片");
    setAutoStarted(false);
    setIsLoadingSlides(true);
    setSlidesData([]); // 清空现有数据
    startGeneration();
  };

  // 渲染骨架屏
  const renderSkeletonSlides = () => {
    return Array.from({ length: 3 }).map((_, index) => (
      <div
        key={`skeleton-${index}`}
        className="w-full max-w-[1280px] mx-auto mb-6"
      >
        <div className="aspect-video bg-gray-200 rounded-lg animate-pulse" />
      </div>
    ));
  };

  // 统一的界面布局（生成模式和编辑模式）
  return (
    <div className="min-h-screen bg-gray-100 flex flex-col">
      {/* 自动保存加载状态 */}
      {autoSaveLoading && (
        <div className="fixed right-6 top-20 z-50 bg-white rounded-lg shadow-lg p-2 flex items-center space-x-2">
          <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
          <span className="text-sm text-gray-600">保存中...</span>
        </div>
      )}

      {/* 头部导航 */}
      <header className="bg-white border-b border-gray-200 px-6 py-4 z-10">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Button onClick={handleBack}>
              <ArrowLeft className="w-5 h-5 mr-2" />
              返回
            </Button>
            <div className="flex flex-col">
              <h1 className="text-lg font-semibold text-gray-900">
                {presentationData?.presentation?.title ||
                  (isGenerating ? "正在生成演示文稿..." : "编辑演示文稿")}
              </h1>
              {isGenerating && status && (
                <p className="text-sm text-blue-600">{status}</p>
              )}
              {editError && <p className="text-sm text-red-600">{editError}</p>}
            </div>
          </div>

          <div className="flex items-center space-x-2">
            {/* 生成模式下显示模型选择 */}
            {sessionToken && availableModels.length > 0 && (
              <select
                value={selectedModel}
                onChange={(e) => setSelectedModel(e.target.value)}
                className="px-3 py-1 border border-gray-300 rounded-md text-sm"
                disabled={isGenerating}
              >
                {availableModels.map((model) => (
                  <option key={model.name} value={model.name}>
                    {model.name}
                  </option>
                ))}
              </select>
            )}

            {/* 功能按钮 */}
            <Button
              onClick={handlePreview}
              className="text-gray-700 hover:text-gray-900"
              disabled={isGenerating || slidesData.length === 0}
            >
              <Eye className="w-4 h-4 mr-2" />
              预览
            </Button>
            <Button
              onClick={() => window.open(`/play/${presentationId}`, "_blank")}
              className="text-green-700 hover:text-green-900"
              disabled={isGenerating || slidesData.length === 0}
            >
              <Play className="w-4 h-4 mr-2" />
              演示
            </Button>
            <Button
              onClick={handleDownload}
              className="text-blue-700 hover:text-blue-900"
              disabled={isGenerating || slidesData.length === 0}
            >
              <Download className="w-4 h-4 mr-2" />
              导出
            </Button>
            <Button
              onClick={handleShare}
              className="text-purple-700 hover:text-purple-900"
              disabled={isGenerating || slidesData.length === 0}
            >
              <Share2 className="w-4 h-4 mr-2" />
              分享
            </Button>
            <Button
              className="text-gray-700 hover:text-gray-900"
              disabled={isGenerating}
            >
              <Settings className="w-4 h-4 mr-2" />
              设置
            </Button>

            {/* 重新生成按钮 */}
            <Button
              onClick={handleRegenerate}
              disabled={isGenerating}
              className="bg-blue-600 text-white hover:bg-blue-700"
            >
              <RefreshCw
                className={`w-4 h-4 mr-2 ${isGenerating ? "animate-spin" : ""}`}
              />
              {isGenerating ? "生成中..." : "重新生成"}
            </Button>
          </div>
        </div>
      </header>

      {/* 主要内容区域 */}
      <div
        className="flex-1 flex overflow-hidden"
        style={{ background: currentColors.background }}
      >
        {/* 左侧幻灯片导航 */}
        <SidePanel
          slides={slidesData}
          selectedSlide={currentSlideIndex}
          onSlideClick={handleSlideClick}
          onAddSlide={handleAddSlide}
          onDeleteSlide={handleDeleteSlide}
          isMobilePanelOpen={isMobilePanelOpen}
          setIsMobilePanelOpen={setIsMobilePanelOpen}
          loading={isLoadingSlides}
        />

        {/* 右侧幻灯片编辑区域 */}
        <div className="flex-1 h-[calc(100vh-100px)] overflow-y-auto">
          <div className="mx-auto flex flex-col items-center justify-center p-2 sm:p-6 pt-0">
            {isLoadingSlides || (isGenerating && slidesData.length === 0) ? (
              // 加载状态：显示骨架屏
              <div className="relative w-full h-[calc(100vh-120px)] mx-auto">
                {renderSkeletonSlides()}
                {isGenerating && (
                  <div className="fixed inset-0 bg-black bg-opacity-20 flex items-center justify-center z-20">
                    <div className="bg-white rounded-lg p-6 text-center shadow-xl">
                      <div className="text-6xl mb-4">🤖</div>
                      <h2 className="text-xl font-bold text-gray-900 mb-2">
                        正在生成演示文稿...
                      </h2>
                      <p className="text-gray-600 mb-4">
                        {status || "AI正在为您创建精美的幻灯片"}
                      </p>
                      {currentGeneratingSlide !== undefined && (
                        <p className="text-sm text-blue-600">
                          当前正在生成第 {currentGeneratingSlide + 1} 页
                        </p>
                      )}
                    </div>
                  </div>
                )}
              </div>
            ) : slidesData.length > 0 ? (
              // 有数据：显示幻灯片内容
              slidesData.map((slide, index) => (
                <div key={`slide-${index}-${slide.id}`} className="w-full mb-6">
                  <SlideContent
                    slide={slide}
                    slideIndex={index}
                    onContentUpdate={handleSlideContentUpdate}
                    currentColors={currentColors}
                  />
                </div>
              ))
            ) : (
              // 无数据：显示空状态
              <div className="flex items-center justify-center h-full">
                <div className="text-center">
                  <div className="text-6xl mb-4">📄</div>
                  <h2 className="text-xl font-semibold text-gray-900 mb-2">
                    暂无幻灯片
                  </h2>
                  <p className="text-gray-600 mb-4">开始创建您的第一张幻灯片</p>
                  <Button onClick={handleAddSlide} disabled={isGenerating}>
                    添加幻灯片
                  </Button>
                </div>
              </div>
            )}

            {/* 错误状态 */}
            {error && (
              <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-30">
                <div className="bg-white rounded-lg p-6 max-w-md mx-4">
                  <h3 className="text-lg font-semibold text-red-600 mb-2">
                    生成失败
                  </h3>
                  <p className="text-gray-600 mb-4">{error}</p>
                  <div className="flex space-x-2">
                    <Button onClick={handleRegenerate} className="flex-1">
                      重试
                    </Button>
                    <Button
                      onClick={handleBack}
                      variant="secondary"
                      className="flex-1"
                    >
                      返回
                    </Button>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default EditorPage;
