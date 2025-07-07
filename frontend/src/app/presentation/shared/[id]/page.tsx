"use client";

import { useTheme } from "next-themes";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Loader2 } from "lucide-react";
import Link from "next/link";

import { type ImageModelList } from "@/app/_actions/image/generate";
import {
  getSharedPresentation,
  type PresentationData,
} from "@/app/_actions/presentation/presentationActions";
import { getCustomThemeById } from "@/app/_actions/presentation/theme-actions";
import PresentationEditor from "@/components/presentation/editor/presentation-editor";
import { CustomThemeFontLoader } from "@/components/presentation/presentation-page/FontLoader";
import { SlideContainer } from "@/components/presentation/presentation-page/SlideContainer";
import { SlidePreviewRenderer } from "@/components/presentation/presentation-page/SlidePreviewRenderer";
import { type PlateSlide } from "@/components/presentation/utils/parser";
import { usePresentationSlides } from "@/hooks/presentation/usePresentationSlides";
import {
  setThemeVariables,
  themes,
  type ThemeProperties,
  type Themes,
} from "@/lib/presentation/themes";
import { cn } from "@/lib/utils";
import { usePresentationState } from "@/states/presentation-state";
import { DndContext, closestCenter } from "@dnd-kit/core";
import {
  SortableContext,
  verticalListSortingStrategy,
} from "@dnd-kit/sortable";
import { DndProvider } from "react-dnd";
import { HTML5Backend } from "react-dnd-html5-backend";

// 复制PresentationLayout组件的结构，但移除主题和分享按钮
import { SlidePreview } from "@/components/presentation/presentation-page/SlidePreview";
import { ThemeBackground } from "@/components/presentation/theme/ThemeBackground";
import { GripVertical } from "lucide-react";
import { Resizable } from "re-resizable";
import { useCallback } from "react";

// 为分享页面创建一个复制PresentationSlidesView的组件
function SharedPresentationSlidesView() {
  const {
    currentSlideIndex,
    isPresenting,
    nextSlide,
    previousSlide,
    setShouldShowExitHeader,
  } = usePresentationState();
  const { items, sensors, handleDragEnd } = usePresentationSlides();

  // 分享页面禁用自动保存，但保留键盘导航
  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (!isPresenting) return;
      if (event.key === "ArrowRight" || event.key === "Space") {
        nextSlide();
      } else if (event.key === "ArrowLeft") {
        previousSlide();
      } else if (event.key === "Escape") {
        usePresentationState.getState().setIsPresenting(false);
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [nextSlide, previousSlide, isPresenting]);

  useEffect(() => {
    const handleMouseMove = (event: MouseEvent) => {
      if (event.clientY < 100) {
        setShouldShowExitHeader(true);
      } else {
        setShouldShowExitHeader(false);
      }
    };

    window.addEventListener("mousemove", handleMouseMove);
    return () => window.removeEventListener("mousemove", handleMouseMove);
  }, [setShouldShowExitHeader]);

  return (
    <DndContext
      sensors={sensors}
      collisionDetection={closestCenter}
      onDragEnd={handleDragEnd}
    >
      <SortableContext items={items} strategy={verticalListSortingStrategy}>
        <DndProvider backend={HTML5Backend}>
          {items.map((slide, index) => (
            <div
              key={slide.id}
              className={`slide-wrapper slide-wrapper-${index}`}
            >
              <SlideContainer index={index} id={slide.id}>
                <div
                  className={cn(
                    `slide-container-${index}`,
                    isPresenting && "h-screen w-screen"
                  )}
                >
                  <PresentationEditor
                    initialContent={slide}
                    className={cn(
                      "min-h-[300px] rounded-md border",
                      isPresenting && "h-screen w-screen"
                    )}
                    id={slide.id}
                    autoFocus={index === currentSlideIndex}
                    slideIndex={index}
                    onChange={() => {
                      // 分享页面禁用编辑
                    }}
                    isGenerating={false}
                    readOnly={true} // 强制只读
                  />
                </div>
              </SlideContainer>

              {/* 创建与编辑页面相同的预览组件 */}
              <SlidePreviewRenderer slideIndex={index} slideId={slide.id}>
                <PresentationEditor
                  initialContent={slide}
                  className="min-h-[300px] border"
                  id={`preview-${slide.id}`}
                  isPreview={true}
                  readOnly={true}
                  slideIndex={index}
                  onChange={() => {
                    // 分享页面预览不需要onChange
                  }}
                  isGenerating={false}
                />
              </SlidePreviewRenderer>
            </div>
          ))}
        </DndProvider>
      </SortableContext>
    </DndContext>
  );
}

// 复制PresentationLayout组件，但移除不需要的功能
function SharedPresentationLayout({
  children,
  themeData,
}: {
  children: React.ReactNode;
  themeData?: ThemeProperties;
}) {
  const { currentSlideIndex, setCurrentSlideIndex } = usePresentationState();
  const [sidebarWidth, setSidebarWidth] = useState(150);

  const { scrollToSlide } = usePresentationSlides();

  const handleSlideClick = useCallback(
    (index: number) => {
      setCurrentSlideIndex(index);
      scrollToSlide(index);
    },
    [scrollToSlide, setCurrentSlideIndex]
  );

  const handleResize = useCallback(
    (_e: unknown, _direction: unknown, _ref: unknown, d: { width: number }) => {
      setSidebarWidth((prev) => prev + d.width);
    },
    []
  );

  return (
    <ThemeBackground className="h-full w-full">
      {themeData && <CustomThemeFontLoader themeData={themeData} />}
      <div className="flex h-full">
        <div className="flex h-full items-center">
          <Resizable
            size={{ width: sidebarWidth }}
            minWidth={100}
            maxWidth={300}
            enable={{ right: true }}
            onResizeStop={handleResize}
            handleComponent={{
              right: (
                <div className="group/resize relative flex h-full w-1 cursor-col-resize bg-border">
                  <GripVertical className="absolute left-1/2 top-1/2 h-4 w-4 -translate-x-1/2 -translate-y-1/2 text-muted-foreground opacity-0 group-hover/resize:opacity-100" />
                </div>
              ),
            }}
          >
            <div className="h-max max-h-[90vh] overflow-auto">
              <SlidePreview
                onSlideClick={handleSlideClick}
                currentSlideIndex={currentSlideIndex}
              />
            </div>
          </Resizable>
        </div>

        {/* Main Presentation Content - Scrollable */}
        <div className="presentation-slides max-h-full flex-1 overflow-auto pb-20">
          {children}
        </div>
      </div>
    </ThemeBackground>
  );
}

export default function SharedPresentationPage() {
  const params = useParams();
  const presentationId = params.id as string;
  const { resolvedTheme } = useTheme();

  const [presentation, setPresentation] = useState<PresentationData | null>(
    null
  );
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const {
    setCurrentPresentation,
    setPresentationInput,
    setOutline,
    setSlides,
    setTheme,
    setImageModel,
    setPresentationStyle,
    setLanguage,
    theme,
  } = usePresentationState();

  useEffect(() => {
    if (!presentationId) {
      setError("演示文稿ID无效");
      setLoading(false);
      return;
    }

    const fetchPresentation = async () => {
      try {
        setLoading(true);
        setError(null);

        const result = await getSharedPresentation(presentationId);

        if (!result.success) {
          throw new Error(result.message ?? "获取演示文稿失败");
        }

        if (!result.presentation) {
          throw new Error("演示文稿数据为空");
        }

        const presentationData = result.presentation;
        setPresentation(presentationData);

        // 设置演示文稿状态（只读模式）
        setCurrentPresentation(presentationData.id, presentationData.title);
        setPresentationInput(presentationData.title);

        // 加载内容
        const presentationContent = presentationData.content as {
          slides: PlateSlide[];
        };

        // 设置幻灯片
        if (
          presentationContent?.slides &&
          Array.isArray(presentationContent.slides)
        ) {
          console.log(
            `分享页面加载了 ${presentationContent.slides.length} 张幻灯片`
          );
          setSlides(presentationContent.slides);
        } else {
          console.log("分享页面未找到有效的幻灯片数据");
          setSlides([]);
        }

        // 设置大纲
        if (presentationData.outline) {
          setOutline(presentationData.outline);
        }

        // 设置主题
        if (presentationData.theme) {
          const themeId = presentationData.theme;

          if (themeId in themes) {
            setTheme(themeId as Themes);
          } else {
            // 自定义主题
            void getCustomThemeById(themeId)
              .then((result) => {
                if (result.success && result.theme) {
                  const themeData = result.theme.theme_data;
                  setTheme(themeId, themeData as unknown as ThemeProperties);
                } else {
                  console.warn("自定义主题未找到:", themeId);
                  setTheme("mystique");
                }
              })
              .catch((error) => {
                console.error("加载自定义主题失败:", error);
                setTheme("mystique");
              });
          }
        }

        // 设置其他属性
        if (presentationData.image_model) {
          setImageModel(presentationData.image_model as ImageModelList);
        }

        if (presentationData.presentation_style) {
          setPresentationStyle(presentationData.presentation_style);
        }

        if (presentationData.language) {
          setLanguage(presentationData.language);
        }
      } catch (err) {
        console.error("获取公开演示文稿失败:", err);
        setError(err instanceof Error ? err.message : "获取演示文稿失败");
      } finally {
        setLoading(false);
      }
    };

    void fetchPresentation();
  }, [
    presentationId,
    setCurrentPresentation,
    setPresentationInput,
    setOutline,
    setSlides,
    setTheme,
    setImageModel,
    setPresentationStyle,
    setLanguage,
  ]);

  // 设置主题变量
  useEffect(() => {
    if (theme && resolvedTheme) {
      const state = usePresentationState.getState();

      // 检查是否有自定义主题数据
      if (state.customThemeData) {
        setThemeVariables(state.customThemeData, resolvedTheme === "dark");
      }
      // 否则使用预定义主题
      else if (typeof theme === "string" && theme in themes) {
        const currentTheme = themes[theme as keyof typeof themes];
        if (currentTheme) {
          setThemeVariables(currentTheme, resolvedTheme === "dark");
        }
      }
    }
  }, [theme, resolvedTheme]);

  // 为了确保只读，我们需要让幻灯片组件知道这是分享模式
  useEffect(() => {
    const state = usePresentationState.getState();
    const originalIsPresenting = state.isPresenting;

    // 设置为演示模式以启用只读
    state.setIsPresenting(true);

    return () => {
      // 清理时恢复原始状态
      state.setIsPresenting(originalIsPresenting);
    };
  }, []);

  // 获取当前主题数据
  const currentThemeData = (() => {
    const state = usePresentationState.getState();
    if (state.customThemeData) {
      return state.customThemeData;
    }
    if (typeof theme === "string" && theme in themes) {
      return themes[theme as keyof typeof themes];
    }
    return null;
  })();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4 text-blue-600" />
          <p className="text-gray-600">正在加载演示文稿...</p>
        </div>
      </div>
    );
  }

  if (error ?? !presentation) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 p-4">
        <Card className="w-full max-w-md">
          <CardHeader>
            <CardTitle className="text-center text-red-600">
              无法访问演示文稿
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <Alert>
              <AlertDescription>
                {error ?? "演示文稿不存在或未公开分享"}
              </AlertDescription>
            </Alert>

            <div className="flex flex-col gap-2">
              <Link href="/">
                <Button className="w-full">前往首页</Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  // 检查是否有幻灯片内容
  const hasSlides =
    presentation.content?.slides &&
    Array.isArray(presentation.content.slides) &&
    presentation.content.slides.length > 0;

  if (!hasSlides) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 p-4">
        <Card className="w-full max-w-md">
          <CardHeader>
            <CardTitle className="text-center">{presentation.title}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <Alert>
              <AlertDescription>这个演示文稿还没有生成内容</AlertDescription>
            </Alert>

            <div className="flex flex-col gap-2">
              <Link href="/">
                <Button className="w-full">创建我的演示文稿</Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  // 渲染完整的只读演示文稿，现在DOM结构与编辑页面完全一致
  return (
    <>
      {/* 简化的顶部导航栏 - 移除Theme和Share按钮 */}
      <header className="bg-white border-b border-gray-200 px-4 py-3 flex-shrink-0">
        <div className="max-w-full mx-auto flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="font-medium text-gray-900">
              📢 {presentation.title} (公开分享)
            </span>
          </div>
          <Link href="/">
            <Button variant="outline" size="sm">
              创建我的演示文稿
            </Button>
          </Link>
        </div>
      </header>

      {/* 主要内容区域 - 现在由layout.tsx处理DOM结构 */}
      <SharedPresentationLayout themeData={currentThemeData ?? undefined}>
        <div className="mx-auto max-w-[90%] space-y-8 p-8 pt-16">
          <div className="space-y-8">
            <SharedPresentationSlidesView />
          </div>
        </div>
      </SharedPresentationLayout>
    </>
  );
}
