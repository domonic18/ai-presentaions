"use client";

import { modelService, presentationService } from "@/lib/api/services";
import {
  ArrowLeft,
  Download,
  Eye,
  Loader2,
  Plus,
  RefreshCw,
  Settings,
  Share2,
} from "lucide-react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import React, { useCallback, useEffect, useState } from "react";
import SidePanel from "../../../components/slides/SidePanel";
import SlideContent from "../../../components/slides/SlideContent";
import Button from "../../../components/ui/Button";
import {
  StreamSlideData,
  useStreamGeneration,
} from "../../../hooks/useStreamGeneration";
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
  const isGenerateMode = searchParams.get("generate") === "true"; // 使用generate参数判断是否为生成模式
  const modelFromUrl = searchParams.get("model");

  // 核心状态
  const [slidesData, setSlidesData] = useState<SlideData[]>([]);
  const [selectedSlide, setSelectedSlide] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isMobilePanelOpen, setIsMobilePanelOpen] = useState(false);
  const [autoSaveLoading, setAutoSaveLoading] = useState(false);

  // 模型相关状态
  const [selectedModel, setSelectedModel] = useState<string>("");
  const [isReadyForGeneration, setIsReadyForGeneration] = useState(false);

  // 使用流式生成Hook（仅在生成模式时使用）
  const {
    slides: streamSlides,
    status,
    isGenerating,
    isCompleted,
    currentSlide: currentGeneratingSlide,
    startGeneration,
  } = useStreamGeneration({
    presentationId,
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

  // 初始化：根据是否为生成模式决定流程
  useEffect(() => {
    if (isGenerateMode) {
      // 生成模式：准备流式生成
      console.log("🤖 检测到生成模式，准备开始生成");
      setLoading(true);
    } else {
      // 编辑模式：加载现有数据
      console.log("📖 编辑模式，加载现有幻灯片数据");
      fetchPresentationSlides();
    }
  }, [isGenerateMode, fetchPresentationSlides]);

  // 监听流式生成的数据更新
  useEffect(() => {
    if (isGenerateMode && streamSlides && streamSlides.length > 0) {
      console.log("📊 更新流式生成数据:", streamSlides.length, "张幻灯片");

      // 将StreamSlideData转换为SlideData格式
      const convertedSlides: SlideData[] = streamSlides.map(
        (slide: StreamSlideData) => ({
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
      setLoading(false);

      // 跟踪当前生成的幻灯片
      if (currentGeneratingSlide !== undefined && currentGeneratingSlide >= 0) {
        setSelectedSlide(
          Math.min(currentGeneratingSlide, convertedSlides.length - 1)
        );
      }
    }
  }, [streamSlides, currentGeneratingSlide, isGenerateMode, presentationId]);

  // 自动开始生成（仅在生成模式时）
  useEffect(() => {
    if (
      isGenerateMode &&
      isReadyForGeneration &&
      selectedModel &&
      !isGenerating &&
      !isCompleted
    ) {
      console.log("🚀 自动开始生成流程");
      startGeneration();
    }
  }, [
    isGenerateMode,
    isReadyForGeneration,
    selectedModel,
    isGenerating,
    isCompleted,
    startGeneration,
  ]);

  // 生成完成后的处理 - 参考Presenton架构，生成完成后刷新页面加载最新数据
  useEffect(() => {
    if (isCompleted && isGenerateMode) {
      console.log("🎉 生成完成，切换到编辑模式并重新加载数据");

      // 延迟一下确保后端数据保存完成，然后跳转到编辑模式
      setTimeout(() => {
        // 移除generate参数，切换到编辑模式
        const newUrl = `/editor/${presentationId}`;
        router.replace(newUrl);

        // 重新加载数据
        fetchPresentationSlides();
      }, 1000);
    }
  }, [
    isCompleted,
    isGenerateMode,
    presentationId,
    router,
    fetchPresentationSlides,
  ]);

  // 监听滚动，自动更新选中的幻灯片
  useEffect(() => {
    const handleScroll = () => {
      if (!slidesData || slidesData.length === 0) return;

      const scrollContainer = document.querySelector(".overflow-y-auto");
      if (!scrollContainer) return;

      const slides = slidesData
        .map((_, index) => document.getElementById(`slide-${index}`))
        .filter(Boolean);

      const containerRect = scrollContainer.getBoundingClientRect();
      const centerY = containerRect.top + containerRect.height / 2;

      // 找到最接近中心的幻灯片
      let closestSlide = 0;
      let minDistance = Infinity;

      slides.forEach((slide, index) => {
        if (slide) {
          const slideRect = slide.getBoundingClientRect();
          const slideCenter = slideRect.top + slideRect.height / 2;
          const distance = Math.abs(slideCenter - centerY);

          if (distance < minDistance) {
            minDistance = distance;
            closestSlide = index;
          }
        }
      });

      if (closestSlide !== selectedSlide) {
        setSelectedSlide(closestSlide);
      }
    };

    const scrollContainer = document.querySelector(".overflow-y-auto");
    if (scrollContainer) {
      scrollContainer.addEventListener("scroll", handleScroll);
      return () => scrollContainer.removeEventListener("scroll", handleScroll);
    }
  }, [slidesData, selectedSlide]);

  // 处理幻灯片点击
  const handleSlideClick = (index: number) => {
    setSelectedSlide(index);
    // 滚动到对应的幻灯片
    const slideElement = document.getElementById(`slide-${index}`);
    if (slideElement) {
      slideElement.scrollIntoView({
        behavior: "smooth",
        block: "center",
      });
    }
  };

  // 处理幻灯片内容更新
  const handleSlideUpdate = async (
    slideIndex: number,
    updatedContent: Record<string, unknown>
  ) => {
    if (isGenerating) return; // 生成中不允许编辑

    try {
      setAutoSaveLoading(true);

      // 更新本地状态
      setSlidesData((prevSlides) => {
        const newSlides = [...prevSlides];
        if (slideIndex >= 0 && slideIndex < newSlides.length) {
          newSlides[slideIndex] = {
            ...newSlides[slideIndex],
            content: updatedContent,
            updated_at: new Date().toISOString(),
          };
        }
        return newSlides;
      });

      // 保存到后端
      const slideToUpdate = slidesData[slideIndex];
      if (slideToUpdate) {
        await SlidesAPI.updateSlide(slideToUpdate.id, {
          content: updatedContent,
          layout_type: slideToUpdate.layout_type,
          styles: slideToUpdate.styles,
        });
        console.log("✅ 幻灯片内容已保存");
      }
    } catch (error) {
      console.error("❌ 保存幻灯片失败:", error);
      setError("保存失败，请重试");
    } finally {
      setAutoSaveLoading(false);
    }
  };

  // 添加新幻灯片
  const handleAddSlide = async () => {
    if (isGenerating) return;

    try {
      const newSlideIndex = slidesData.length;
      const newSlide = await SlidesAPI.createSlide(presentationId, {
        slide_index: newSlideIndex,
        layout_type: 6, // 默认文本布局
        content: {
          title: `新幻灯片 ${newSlideIndex + 1}`,
          body: "请输入内容...",
        },
        styles: {},
      });

      setSlidesData((prev) => [...prev, newSlide]);
      setSelectedSlide(newSlideIndex);
      console.log("✅ 添加新幻灯片成功");
    } catch (error) {
      console.error("❌ 添加幻灯片失败:", error);
      setError("添加幻灯片失败");
    }
  };

  // 删除幻灯片
  const handleDeleteSlide = async (slideId: string, slideIndex: number) => {
    if (isGenerating || slidesData.length <= 1) return;

    try {
      await SlidesAPI.deleteSlide(slideId);

      setSlidesData((prev) => prev.filter((_, index) => index !== slideIndex));

      // 调整选中的幻灯片索引
      if (selectedSlide >= slideIndex && selectedSlide > 0) {
        setSelectedSlide(selectedSlide - 1);
      }

      console.log("✅ 删除幻灯片成功");
    } catch (error) {
      console.error("❌ 删除幻灯片失败:", error);
      setError("删除幻灯片失败");
    }
  };

  // 导航和操作
  const handleBack = () => router.push("/dashboard");
  const handlePreview = () => window.open(`/play/${presentationId}`, "_blank");
  const handleDownload = () => console.log("🔽 导出幻灯片");
  const handleShare = () => console.log("🔗 分享幻灯片");

  const handleRegenerate = async () => {
    if (isGenerating) return;

    // 跳转到生成模式
    const newUrl = `/editor/${presentationId}?generate=true&model=${selectedModel}`;
    router.push(newUrl);
  };

  // 错误处理
  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="bg-white p-8 rounded-lg shadow-md max-w-md w-full text-center">
          <div className="text-red-500 text-xl mb-4">⚠️</div>
          <h2 className="text-lg font-semibold text-gray-900 mb-2">加载失败</h2>
          <p className="text-gray-600 mb-4">{error}</p>
          <div className="flex gap-2 justify-center">
            <Button variant="outline" onClick={handleBack}>
              返回首页
            </Button>
            <Button onClick={() => window.location.reload()}>重试</Button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* 顶部工具栏 */}
      <header className="bg-white border-b border-gray-200 px-4 py-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Button
              variant="outline"
              size="sm"
              onClick={handleBack}
              className="flex items-center gap-2"
            >
              <ArrowLeft className="w-4 h-4" />
              返回
            </Button>

            <div className="text-lg font-semibold text-gray-900">
              {isGenerating ? "AI生成中..." : "幻灯片编辑器"}
            </div>

            {isGenerating && (
              <div className="flex items-center gap-2 text-sm text-blue-600">
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>{status}</span>
              </div>
            )}

            {autoSaveLoading && (
              <div className="flex items-center gap-2 text-sm text-green-600">
                <Loader2 className="w-3 h-3 animate-spin" />
                <span>保存中...</span>
              </div>
            )}
          </div>

          <div className="flex items-center gap-2">
            {!isGenerating && (
              <>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleRegenerate}
                  className="flex items-center gap-2"
                >
                  <RefreshCw className="w-4 h-4" />
                  重新生成
                </Button>

                <Button
                  variant="outline"
                  size="sm"
                  onClick={handlePreview}
                  className="flex items-center gap-2"
                >
                  <Eye className="w-4 h-4" />
                  预览
                </Button>

                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleDownload}
                  className="flex items-center gap-2"
                >
                  <Download className="w-4 h-4" />
                  导出
                </Button>

                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleShare}
                  className="flex items-center gap-2"
                >
                  <Share2 className="w-4 h-4" />
                  分享
                </Button>
              </>
            )}

            <Button
              variant="outline"
              size="sm"
              className="md:hidden"
              onClick={() => setIsMobilePanelOpen(!isMobilePanelOpen)}
            >
              <Settings className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </header>

      {/* 主要内容区域 */}
      <div className="flex-1 flex overflow-hidden">
        {/* 左侧面板 */}
        <div
          className={`${
            isMobilePanelOpen ? "block" : "hidden"
          } md:block w-80 bg-white border-r border-gray-200 flex flex-col`}
        >
          <SidePanel
            slides={loading && isGenerateMode ? [] : slidesData}
            selectedSlide={selectedSlide}
            onSlideClick={handleSlideClick}
            onAddSlide={handleAddSlide}
            onDeleteSlide={handleDeleteSlide}
            loading={isGenerating || loading}
            isGenerating={isGenerating}
            currentGeneratingSlide={currentGeneratingSlide}
          />
        </div>

        {/* 右侧编辑区域 - 改为滚动显示所有幻灯片 */}
        <div className="flex-1 flex flex-col overflow-hidden bg-gray-100">
          {loading ? (
            <div className="flex-1 flex items-center justify-center">
              <div className="text-center">
                <Loader2 className="w-8 h-8 animate-spin text-blue-500 mx-auto mb-4" />
                <p className="text-gray-600">
                  {isGenerateMode ? "准备生成..." : "加载中..."}
                </p>
              </div>
            </div>
          ) : slidesData && slidesData.length > 0 ? (
            <div className="flex-1 overflow-y-auto">
              <div className="mx-auto flex flex-col items-center p-2 sm:p-6 pt-6">
                {slidesData.map((slide, index) => (
                  <div
                    key={slide.id}
                    id={`slide-${index}`}
                    className="w-full max-w-[1280px] flex items-center justify-center relative mb-8"
                  >
                    {/* 生成状态指示器 */}
                    {isGenerating && index === currentGeneratingSlide && (
                      <Loader2 className="w-8 h-8 absolute right-2 top-2 z-30 text-blue-800 animate-spin" />
                    )}

                    <div className="w-full group">
                      <SlideContent
                        slide={slide}
                        slideIndex={index}
                        onContentUpdate={(
                          field: string,
                          value: string | string[]
                        ) => {
                          const updatedContent = { ...slide.content };
                          updatedContent[field] = value;
                          handleSlideUpdate(index, updatedContent);
                        }}
                        currentColors={currentColors}
                        isGenerating={isGenerating}
                        isCurrentSlide={index === currentGeneratingSlide}
                      />

                      {/* 添加新幻灯片按钮 */}
                      {!isGenerating && (
                        <div className="group-hover:opacity-100 opacity-0 transition-opacity duration-300 my-4">
                          <div
                            onClick={handleAddSlide}
                            className="bg-white shadow-md w-[80px] py-2 border hover:border-blue-500 duration-300 flex items-center justify-center rounded-lg cursor-pointer mx-auto"
                          >
                            <Plus className="text-gray-500 text-base cursor-pointer" />
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="flex-1 flex items-center justify-center">
              <div className="text-center">
                <p className="text-gray-600">暂无幻灯片内容</p>
                <Button onClick={handleAddSlide} className="mt-4">
                  创建第一张幻灯片
                </Button>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* 移动端遮罩 */}
      {isMobilePanelOpen && (
        <div
          className="md:hidden fixed inset-0 bg-black bg-opacity-50 z-40"
          onClick={() => setIsMobilePanelOpen(false)}
        />
      )}
    </div>
  );
};

export default EditorPage;
