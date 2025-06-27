"use client";

import { modelService, presentationService } from "@/lib/api/services";
import { AIModel } from "@/types";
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

  // 核心状态
  const [slidesData, setSlidesData] = useState<SlideData[]>([]);
  const [selectedSlide, setSelectedSlide] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isMobilePanelOpen, setIsMobilePanelOpen] = useState(false);
  const [autoSaveLoading, setAutoSaveLoading] = useState(false);

  // 模型相关状态
  const [availableModels, setAvailableModels] = useState<AIModel[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>("");
  const [autoStarted, setAutoStarted] = useState(false);
  const [isReadyForGeneration, setIsReadyForGeneration] = useState(false);

  // 使用流式生成Hook（仅在有sessionToken时使用）
  const {
    slides: streamSlides,
    status,
    isGenerating,
    isCompleted,
    error: streamError,
    currentSlide: currentGeneratingSlide,
    startGeneration,
  } = useStreamGeneration({
    presentationId,
    sessionToken: sessionToken || "",
    selectedModel,
    initialSlideCount: 8,
  });

  // 加载现有幻灯片数据
  const fetchPresentationSlides = useCallback(async () => {
    if (!presentationId) return;

    setLoading(true);
    setError(null);

    try {
      console.log("🔍 加载演示文稿数据:", presentationId);
      const presentationDetail = await presentationService.getDetail(
        presentationId
      );

      if (presentationDetail.slides && presentationDetail.slides.length > 0) {
        // 转换slides数据格式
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
        setSelectedSlide(0);
        console.log("✅ 成功加载", convertedSlides.length, "张幻灯片");
      } else {
        console.log("📄 没有找到现有幻灯片数据");
        setSlidesData([]);
      }
    } catch (error) {
      console.error("❌ 加载演示文稿失败:", error);
      setError(error instanceof Error ? error.message : "加载失败");
    } finally {
      setLoading(false);
    }
  }, [presentationId]);

  // 初始化：加载模型列表
  useEffect(() => {
    const fetchModels = async () => {
      try {
        const response = await modelService.getModels("text");
        setAvailableModels(response.models || []);

        // 设置默认模型
        if (response.models && response.models.length > 0) {
          const targetModel = modelFromUrl
            ? response.models.find((model) => model.name === modelFromUrl)
            : response.models[0];

          if (targetModel) {
            setSelectedModel(targetModel.name);
            setIsReadyForGeneration(true);
          }
        }
      } catch (err) {
        console.error("❌ 加载模型列表失败:", err);
        setError("无法加载AI模型列表");
      }
    };
    fetchModels();
  }, [modelFromUrl]);

  // 初始化：根据是否有session决定流程
  useEffect(() => {
    if (sessionToken) {
      // 有session：准备流式生成
      console.log("🤖 检测到session，准备开始生成");
      setLoading(true);
    } else {
      // 无session：加载现有数据
      console.log("📖 无session，加载现有幻灯片数据");
      fetchPresentationSlides();
    }
  }, [sessionToken, fetchPresentationSlides]);

  // 监听流式生成的数据更新
  useEffect(() => {
    if (sessionToken && streamSlides && streamSlides.length > 0) {
      console.log("📊 更新流式生成数据:", streamSlides.length, "张幻灯片");

      // 将流式生成的数据转换为标准格式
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
      setLoading(false);

      // 跟踪当前生成的幻灯片
      if (currentGeneratingSlide !== undefined && currentGeneratingSlide >= 0) {
        setSelectedSlide(
          Math.min(currentGeneratingSlide, convertedSlides.length - 1)
        );
      }
    }
  }, [streamSlides, currentGeneratingSlide, sessionToken, presentationId]);

  // 自动开始生成（仅在有session时）
  useEffect(() => {
    if (
      sessionToken &&
      isReadyForGeneration &&
      selectedModel &&
      !autoStarted &&
      !isGenerating
    ) {
      console.log("🚀 自动开始生成流程");
      setAutoStarted(true);
      startGeneration();
    }
  }, [
    sessionToken,
    isReadyForGeneration,
    selectedModel,
    autoStarted,
    isGenerating,
    startGeneration,
  ]);

  // 生成完成后移除session参数并保存数据
  useEffect(() => {
    if (
      isCompleted &&
      sessionToken &&
      streamSlides &&
      streamSlides.length > 0
    ) {
      console.log("🎉 生成完成，开始保存数据并移除session参数");

      // 保存流式数据到数据库
      const saveGeneratedData = async () => {
        try {
          console.log("💾 开始保存生成的幻灯片数据到数据库...");

          // 逐个创建幻灯片（因为流式数据没有ID，不能用批量更新）
          const savedSlides: SlideData[] = [];

          for (let index = 0; index < streamSlides.length; index++) {
            const slide = streamSlides[index];

            try {
              const savedSlide = await SlidesAPI.createSlide(presentationId, {
                slide_index: index,
                layout_type: 1,
                content: {
                  type: "doc",
                  content: [
                    {
                      type: "heading",
                      attrs: { level: 1 },
                      content: [{ type: "text", text: slide.title }],
                    },
                    {
                      type: "paragraph",
                      content: [{ type: "text", text: slide.content }],
                    },
                    ...(slide.image_url
                      ? [
                          {
                            type: "image",
                            attrs: { src: slide.image_url },
                          },
                        ]
                      : []),
                  ],
                },
                styles: {},
              });

              savedSlides.push(savedSlide);
              console.log(`✅ 第${index + 1}张幻灯片保存成功`);
            } catch (slideError) {
              console.error(`❌ 第${index + 1}张幻灯片保存失败:`, slideError);
            }
          }

          console.log(
            "✅ 生成的幻灯片数据保存完成，共",
            savedSlides.length,
            "张"
          );

          // 更新本地状态为保存的数据
          if (savedSlides.length > 0) {
            setSlidesData(savedSlides);
          }
        } catch (saveError) {
          console.error("❌ 保存生成数据失败:", saveError);
          // 不阻止页面继续，只记录错误
        }
      };

      // 异步保存数据，然后移除URL参数
      saveGeneratedData().finally(() => {
        // 移除URL中的session参数
        const newUrl = new URL(window.location.href);
        newUrl.searchParams.delete("session");
        newUrl.searchParams.delete("model");
        window.history.replaceState({}, "", newUrl.toString());
      });
    }
  }, [isCompleted, sessionToken, streamSlides, presentationId]);

  // 处理幻灯片点击
  const handleSlideClick = (index: number) => {
    if (!isGenerating) {
      setSelectedSlide(index);

      // 滚动到对应幻灯片
      const slideElement = document.getElementById(`slide-${index}`);
      if (slideElement) {
        slideElement.scrollIntoView({
          behavior: "smooth",
          block: "center",
        });
      }
    }
  };

  // 处理幻灯片内容更新
  const handleSlideContentUpdate = useCallback(
    async (field: string, value: string | string[]) => {
      if (!slidesData[selectedSlide] || isGenerating) return;

      const currentSlide = slidesData[selectedSlide];

      try {
        setAutoSaveLoading(true);

        if (field === "images") {
          // 更新图片数组
          await SlidesAPI.updateSlide(currentSlide.id, {
            layout_type: currentSlide.layout_type,
            content: currentSlide.content,
            styles: currentSlide.styles,
          });

          setSlidesData((prevSlides) =>
            prevSlides.map((slide, index) =>
              index === selectedSlide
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

          setSlidesData((prevSlides) =>
            prevSlides.map((slide, index) =>
              index === selectedSlide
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
        setError(error instanceof Error ? error.message : "更新失败");
      } finally {
        setAutoSaveLoading(false);
      }
    },
    [slidesData, selectedSlide, isGenerating]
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
      setSelectedSlide(newSlideIndex);
    } catch (error) {
      console.error("❌ 添加幻灯片失败:", error);
      setError(error instanceof Error ? error.message : "添加失败");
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
      const newSlides = slidesData.filter((slide) => slide.id !== slideId);
      setSlidesData(newSlides);

      if (selectedSlide >= slideIndex && selectedSlide > 0) {
        setSelectedSlide(selectedSlide - 1);
      }
    } catch (error) {
      console.error("❌ 删除幻灯片失败:", error);
      setError(error instanceof Error ? error.message : "删除失败");
    }
  };

  // 处理功能按钮
  const handleBack = () => router.push("/dashboard");
  const handlePreview = () => window.open(`/play/${presentationId}`, "_blank");
  const handleDownload = () => console.log("🔽 导出幻灯片");
  const handleShare = () => console.log("🔗 分享幻灯片");

  const handleRegenerate = async () => {
    if (!selectedModel) return;
    console.log("🔄 重新生成幻灯片");
    setAutoStarted(false);
    setLoading(true);
    setSlidesData([]);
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

  // 统一的界面布局（仿照Presenton的PresentationPage）
  return (
    <div className="h-screen flex overflow-hidden flex-col">
      {/* 自动保存加载状态 */}
      {autoSaveLoading && (
        <div className="fixed right-6 top-[5.2rem] z-50 bg-white bg-opacity-50 flex items-center justify-center">
          <Loader2 className="animate-spin text-primary" />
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
                演示文稿编辑器
              </h1>
              {isGenerating && status && (
                <p className="text-sm text-blue-600">{status}</p>
              )}
              {(error || streamError) && (
                <p className="text-sm text-red-600">{error || streamError}</p>
              )}
            </div>
          </div>

          <div className="flex items-center space-x-2">
            {/* 模型选择（生成时显示） */}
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
              onClick={handlePreview}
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

      {/* 错误处理 */}
      {(error || streamError) && !isGenerating ? (
        <div className="flex flex-col items-center justify-center h-screen bg-gray-100">
          <div className="bg-white border border-red-300 text-red-700 px-6 py-8 rounded-lg shadow-lg flex flex-col items-center">
            <strong className="font-bold text-2xl mb-2">出现错误</strong>
            <p className="block text-lg py-2">{error || streamError}</p>
            <Button
              className="mt-4 bg-red-500 text-white hover:bg-red-600"
              onClick={() => window.location.reload()}
            >
              重试
            </Button>
          </div>
        </div>
      ) : (
        <div
          style={{ background: currentColors.background }}
          className="flex flex-1 relative pt-6"
        >
          {/* 左侧幻灯片导航 */}
          <SidePanel
            slides={slidesData}
            selectedSlide={selectedSlide}
            onSlideClick={handleSlideClick}
            onAddSlide={handleAddSlide}
            onDeleteSlide={handleDeleteSlide}
            isMobilePanelOpen={isMobilePanelOpen}
            setIsMobilePanelOpen={setIsMobilePanelOpen}
            loading={loading}
          />

          {/* 右侧幻灯片内容 */}
          <div className="flex-1 h-[calc(100vh-100px)] overflow-y-auto">
            <div className="mx-auto flex flex-col items-center overflow-hidden justify-center p-2 sm:p-6 pt-0">
              {!slidesData || loading || slidesData.length === 0 ? (
                <div className="relative w-full h-[calc(100vh-120px)] mx-auto">
                  {renderSkeletonSlides()}
                  {/* 生成时显示加载状态 */}
                  {sessionToken && (
                    <div className="absolute inset-0 flex items-center justify-center">
                      <div className="bg-white rounded-lg p-6 shadow-lg text-center">
                        <div className="text-4xl mb-2">🤖</div>
                        <h3 className="text-lg font-semibold mb-2">
                          {isGenerating ? "正在生成演示文稿..." : "准备生成..."}
                        </h3>
                        <p className="text-gray-600">
                          {status || "AI正在为您创建精美的幻灯片"}
                        </p>
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <>
                  {slidesData.map((slide, index) => (
                    <SlideContent
                      key={`slide-${index}-${slide.id}`}
                      slide={slide}
                      slideIndex={index}
                      onContentUpdate={handleSlideContentUpdate}
                      currentColors={currentColors}
                    />
                  ))}
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default EditorPage;
