"use client";

import { usePathname } from "next/navigation";
import { useEffect, useRef } from "react";
import { toast } from "sonner";

import { generateOutlineStreamAction } from "@/app/_actions/presentation/outlineActions";
import {
  generatePresentationStreamAction,
  updatePresentation,
  type PresentationGenerationRequest,
} from "@/app/_actions/presentation/presentationActions";
import {
  SlideParser,
  type PlateSlide,
} from "@/components/presentation/utils/parser";
import { usePresentationState } from "@/states/presentation-state";

export function PresentationGenerationManager() {
  const {
    shouldStartOutlineGeneration,
    shouldStartPresentationGeneration,
    setShouldStartOutlineGeneration,
    setShouldStartPresentationGeneration,
    setOutline,
    setSlides,
    setIsGeneratingOutline,
    setIsGeneratingPresentation,
    resetGeneration,
  } = usePresentationState();

  // 基于当前路由控制在哪个页面触发何种流式逻辑
  const pathname = usePathname();
  const isOnGeneratePage =
    !!pathname && pathname.includes("/presentation/generate/");
  const isOnPresentationPage =
    !!pathname && pathname.includes("/presentation/") && !isOnGeneratePage;

  // Parser instance and RAF references
  const streamingParserRef = useRef(new SlideParser());
  const slidesBufferRef = useRef<PlateSlide[]>([]);
  // 原始XML累加缓冲，确保解析器拿到“累积内容”，便于增量抽取完整SECTION
  const slidesXmlBufferRef = useRef<string>("");
  const outlineBufferRef = useRef<string[]>([]);
  const slidesRafIdRef = useRef<number | null>(null);
  const outlineRafIdRef = useRef<number | null>(null);

  // Optimized updates using requestAnimationFrame
  const updateSlidesWithRAF = (): void => {
    setSlides(slidesBufferRef.current);
    slidesRafIdRef.current = null;
  };

  const updateOutlineWithRAF = (): void => {
    setOutline(outlineBufferRef.current);
    outlineRafIdRef.current = null;
  };

  // Watch for outline generation start
  useEffect(() => {
    const startOutlineGeneration = async (): Promise<void> => {
      // 仅在大纲生成页面触发流式大纲
      if (!shouldStartOutlineGeneration || !isOnGeneratePage) return;

      const {
        presentationInput,
        language,
        currentPresentationTitle,
        selectedTextModel,
      } = usePresentationState.getState();

      // 🔍 添加调试信息 - 检查大纲生成的模型参数
      console.log("🔍 [DEBUG] Outline Generation - 开始生成大纲");
      console.log("🔍 [DEBUG] 当前选择的模型:", selectedTextModel);
      console.log(
        "🔍 [DEBUG] 演示文稿主题:",
        presentationInput ?? currentPresentationTitle
      );
      console.log("🔍 [DEBUG] 语言设置:", language);

      try {
        setIsGeneratingOutline(true);

        const requestData = {
          topic: presentationInput ?? currentPresentationTitle ?? "",
          language,
          selectedTextModel,
          numberOfCards: 8,
        };

        // 🔍 添加调试信息 - 检查发送到大纲API的请求体
        console.log(
          "🔍 [DEBUG] 发送到大纲API的请求体:",
          JSON.stringify(requestData, null, 2)
        );

        // 使用新的 _actions 方式进行流式生成
        const result = await generateOutlineStreamAction(
          requestData,
          (chunk: string) => {
            // 处理每个chunk
            const sections = chunk.split(/^# /gm).filter(Boolean);
            const outlineItems: string[] =
              sections.length > 0
                ? sections.map((section) => `# ${section}`.trim())
                : [chunk];

            // Store the latest outline in the buffer
            outlineBufferRef.current = [
              ...outlineBufferRef.current,
              ...outlineItems,
            ];

            // Only schedule a new frame if one isn't already pending
            if (outlineRafIdRef.current === null) {
              outlineRafIdRef.current =
                requestAnimationFrame(updateOutlineWithRAF);
            }
          }
        );

        if (!result.success) {
          throw new Error(result.error ?? "大纲生成失败");
        }

        // Parse the final outline
        const finalOutlineContent = result.outline ?? "";
        const finalSections = finalOutlineContent
          .split(/^# /gm)
          .filter(Boolean);
        const finalOutlineItems: string[] =
          finalSections.length > 0
            ? finalSections.map((section) => `# ${section}`.trim())
            : [finalOutlineContent];

        setOutline(finalOutlineItems);

        // 🔍 添加调试信息 - 大纲生成完成
        console.log(
          "🔍 [DEBUG] 大纲生成完成，生成的大纲项数量:",
          finalOutlineItems.length
        );
        console.log("🔍 [DEBUG] 生成的大纲内容:", finalOutlineItems);

        // Save outline to presentation
        const { currentPresentationId } = usePresentationState.getState();
        if (currentPresentationId) {
          try {
            const updateResult = await updatePresentation(
              currentPresentationId,
              {
                outline: finalOutlineItems,
              }
            );

            if (!updateResult.success) {
              console.error("保存大纲失败:", updateResult.message);
              toast.error("保存大纲失败: " + updateResult.message);
            } else {
              console.log("🔍 [DEBUG] 大纲保存成功");
            }
          } catch (updateError) {
            console.error("更新演示文稿时出错:", updateError);
            toast.error("保存大纲时出错");
          }
        }
      } catch (error) {
        console.error("❌ [ERROR] Outline generation error:", error);
        toast.error("Failed to generate outline: " + (error as Error).message);
        resetGeneration();
      } finally {
        setIsGeneratingOutline(false);
        setShouldStartOutlineGeneration(false);

        // Cancel any pending outline animation frame
        if (outlineRafIdRef.current !== null) {
          cancelAnimationFrame(outlineRafIdRef.current);
          outlineRafIdRef.current = null;
        }
      }
    };

    void startOutlineGeneration();
  }, [shouldStartOutlineGeneration, isOnGeneratePage]);

  // Watch for presentation generation start
  useEffect(() => {
    const startPresentationGeneration = async (): Promise<void> => {
      // 仅在演示文稿页面触发流式生成
      if (!shouldStartPresentationGeneration || !isOnPresentationPage) return;

      const {
        outline,
        presentationInput,
        language,
        presentationStyle,
        currentPresentationTitle,
        selectedTextModel,
      } = usePresentationState.getState();

      // 🔍 添加调试信息 - 检查获取到的模型参数
      console.log("🔍 [DEBUG] Presentation Generation - 开始生成演示文稿");
      console.log("🔍 [DEBUG] 当前选择的模型:", selectedTextModel);
      console.log(
        "🔍 [DEBUG] 演示文稿标题:",
        presentationInput ?? currentPresentationTitle
      );
      console.log("🔍 [DEBUG] 语言设置:", language);
      console.log("🔍 [DEBUG] 演示风格:", presentationStyle);
      console.log("🔍 [DEBUG] 大纲数量:", outline?.length);

      try {
        // Reset the parser before starting a new generation
        streamingParserRef.current.reset();
        slidesXmlBufferRef.current = "";
        setIsGeneratingPresentation(true);
        
        // Pre-initialize with empty slides for skeleton loading
        const { outline } = usePresentationState.getState();
        const initialSlides: PlateSlide[] = outline.map((_, index) => ({
          id: `skeleton-${index}-${Date.now()}`,
          content: [],
          alignment: "center" as const,
        }));
        setSlides(initialSlides);

        const requestData: PresentationGenerationRequest = {
          title: presentationInput ?? currentPresentationTitle ?? "",
          outline,
          language,
          tone: presentationStyle,
          model: selectedTextModel,
        };

        // 🔍 添加调试信息 - 检查发送到后端的请求体
        console.log(
          "🔍 [DEBUG] 发送到后端的请求体:",
          JSON.stringify(requestData, null, 2)
        );

        // 使用新的 _actions 方式进行流式生成
        const result = await generatePresentationStreamAction(
          requestData,
          (chunk: string) => {
            // 将本次chunk追加到XML累加缓冲，再交给解析器做“增量解析”
            slidesXmlBufferRef.current += chunk;
            streamingParserRef.current.parseChunk(slidesXmlBufferRef.current);

            // Update slides in buffer
            slidesBufferRef.current = streamingParserRef.current.getAllSlides();

            // Only schedule a new frame if one isn't already pending
            if (slidesRafIdRef.current === null) {
              slidesRafIdRef.current =
                requestAnimationFrame(updateSlidesWithRAF);
            }
          }
        );

        if (!result.success) {
          throw new Error(result.error ?? "演示文稿生成失败");
        }

        // Final processing
        streamingParserRef.current.finalize();
        streamingParserRef.current.clearAllGeneratingMarks();
        const finalSlides = streamingParserRef.current.getAllSlides();
        setSlides(finalSlides);

        // 🔍 添加调试信息 - 演示文稿生成完成
        console.log(
          "🔍 [DEBUG] 演示文稿生成完成，生成的幻灯片数量:",
          finalSlides.length
        );

        // Save slides to presentation
        const { currentPresentationId } = usePresentationState.getState();
        if (currentPresentationId) {
          try {
            const updateResult = await updatePresentation(
              currentPresentationId,
              {
                content: { slides: finalSlides },
              }
            );

            if (!updateResult.success) {
              console.error("保存幻灯片失败:", updateResult.message);
              toast.error("保存幻灯片失败: " + updateResult.message);
            } else {
              console.log("🔍 [DEBUG] 幻灯片保存成功");
            }
          } catch (updateError) {
            console.error("更新演示文稿时出错:", updateError);
            toast.error("保存幻灯片时出错");
          }
        }
      } catch (error) {
        console.error("❌ [ERROR] Presentation generation error:", error);
        toast.error(
          "Failed to generate presentation: " + (error as Error).message
        );
        resetGeneration();
      } finally {
        setIsGeneratingPresentation(false);
        setShouldStartPresentationGeneration(false);

        // Cancel any pending slides animation frame
        if (slidesRafIdRef.current !== null) {
          cancelAnimationFrame(slidesRafIdRef.current);
          slidesRafIdRef.current = null;
        }
      }
    };

    void startPresentationGeneration();
  }, [shouldStartPresentationGeneration, isOnPresentationPage]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (slidesRafIdRef.current !== null) {
        cancelAnimationFrame(slidesRafIdRef.current);
      }
      if (outlineRafIdRef.current !== null) {
        cancelAnimationFrame(outlineRafIdRef.current);
      }
    };
  }, []);

  return null;
}
