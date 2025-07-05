"use client";

import { useEffect, useRef } from "react";
import { toast } from "sonner";

import { updatePresentation } from "@/app/_actions/presentation/presentationActions";
import {
  SlideParser,
  type PlateSlide,
} from "@/components/presentation/utils/parser";
import { authClient } from "@/lib/auth/auth-client";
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

  // Parser instance and RAF references
  const streamingParserRef = useRef(new SlideParser());
  const slidesBufferRef = useRef<PlateSlide[]>([]);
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
      if (!shouldStartOutlineGeneration) return;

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

        const requestBody = {
          topic: presentationInput ?? currentPresentationTitle ?? "",
          language,
          selectedTextModel,
        };

        // 🔍 添加调试信息 - 检查发送到大纲API的请求体
        console.log(
          "🔍 [DEBUG] 发送到大纲API的请求体:",
          JSON.stringify(requestBody, null, 2)
        );

        const response = await fetch("/api/presentation/outline", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...authClient.getAuthHeaders(),
          },
          body: JSON.stringify(requestBody),
        });

        // 🔍 添加调试信息 - 检查大纲API响应
        console.log("🔍 [DEBUG] 大纲API响应状态:", response.status);

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const reader = response.body?.getReader();
        if (!reader) {
          throw new Error("No response body");
        }

        let outlineContent = "";
        const decoder = new TextDecoder();

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          const chunk = decoder.decode(value, { stream: true });
          outlineContent += chunk;

          // Parse the outline into sections
          const sections = outlineContent.split(/^# /gm).filter(Boolean);
          const outlineItems: string[] =
            sections.length > 0
              ? sections.map((section) => `# ${section}`.trim())
              : [outlineContent];

          // Store the latest outline in the buffer
          outlineBufferRef.current = outlineItems;

          // Only schedule a new frame if one isn't already pending
          if (outlineRafIdRef.current === null) {
            outlineRafIdRef.current =
              requestAnimationFrame(updateOutlineWithRAF);
          }
        }

        // Final update
        const finalSections = outlineContent.split(/^# /gm).filter(Boolean);
        const finalOutlineItems: string[] =
          finalSections.length > 0
            ? finalSections.map((section) => `# ${section}`.trim())
            : [outlineContent];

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
  }, [shouldStartOutlineGeneration]);

  // Watch for presentation generation start
  useEffect(() => {
    const startPresentationGeneration = async (): Promise<void> => {
      if (!shouldStartPresentationGeneration) return;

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
        setIsGeneratingPresentation(true);

        const requestBody = {
          title: presentationInput ?? currentPresentationTitle ?? "",
          outline,
          language,
          tone: presentationStyle,
          model: selectedTextModel,
        };

        // 🔍 添加调试信息 - 检查发送到后端的请求体
        console.log(
          "🔍 [DEBUG] 发送到后端的请求体:",
          JSON.stringify(requestBody, null, 2)
        );

        const response = await fetch("/api/presentation/generate", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...authClient.getAuthHeaders(),
          },
          body: JSON.stringify(requestBody),
        });

        // 🔍 添加调试信息 - 检查API响应
        console.log("🔍 [DEBUG] API响应状态:", response.status);
        console.log(
          "🔍 [DEBUG] API响应头:",
          Object.fromEntries(response.headers.entries())
        );

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const reader = response.body?.getReader();
        if (!reader) {
          throw new Error("No response body");
        }

        const decoder = new TextDecoder();

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          const chunk = decoder.decode(value, { stream: true });

          try {
            streamingParserRef.current.parseChunk(chunk);
            const allSlides = streamingParserRef.current.getAllSlides();

            // Store the latest slides in the buffer
            slidesBufferRef.current = allSlides;

            // Only schedule a new frame if one isn't already pending
            if (slidesRafIdRef.current === null) {
              slidesRafIdRef.current =
                requestAnimationFrame(updateSlidesWithRAF);
            }
          } catch (parseError) {
            console.error("Error processing presentation XML:", parseError);
          }
        }

        // Final update
        streamingParserRef.current.finalize();
        streamingParserRef.current.clearAllGeneratingMarks();
        const finalSlides = streamingParserRef.current.getAllSlides();
        setSlides(finalSlides);

        // 🔍 添加调试信息 - 生成完成
        console.log(
          "🔍 [DEBUG] 演示文稿生成完成，生成的幻灯片数量:",
          finalSlides.length
        );

        // Save slides to presentation
        const { currentPresentationId } = usePresentationState.getState();
        if (currentPresentationId) {
          try {
            // 🔍 添加调试信息 - 检查保存参数
            console.log("🔍 [DEBUG] 准备保存生成的幻灯片");
            console.log(
              "🔍 [DEBUG] Current Presentation ID:",
              currentPresentationId
            );
            console.log("🔍 [DEBUG] Final Slides Length:", finalSlides.length);
            console.log(
              "🔍 [DEBUG] Presentation ID Type:",
              typeof currentPresentationId
            );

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
        } else {
          console.error("❌ [ERROR] 没有找到当前演示文稿ID");
        }
      } catch (error) {
        console.error("❌ [ERROR] Presentation generation error:", error);
        toast.error(
          "Failed to generate presentation: " + (error as Error).message
        );
        resetGeneration();
        streamingParserRef.current.reset();
      } finally {
        setIsGeneratingPresentation(false);
        setShouldStartPresentationGeneration(false);

        // Cancel any pending animation frame
        if (slidesRafIdRef.current !== null) {
          cancelAnimationFrame(slidesRafIdRef.current);
          slidesRafIdRef.current = null;
        }
      }
    };

    void startPresentationGeneration();
  }, [shouldStartPresentationGeneration]);

  // Clean up RAF on unmount
  useEffect(() => {
    return () => {
      if (slidesRafIdRef.current !== null) {
        cancelAnimationFrame(slidesRafIdRef.current);
        slidesRafIdRef.current = null;
      }

      if (outlineRafIdRef.current !== null) {
        cancelAnimationFrame(outlineRafIdRef.current);
        outlineRafIdRef.current = null;
      }
    };
  }, []);

  return null;
}
