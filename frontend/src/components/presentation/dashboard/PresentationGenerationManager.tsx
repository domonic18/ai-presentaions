"use client";

import { useEffect, useRef } from "react";
import { toast } from "sonner";

import { updatePresentation } from "@/app/_actions/presentation/presentationActions";
import { SlideParser } from "@/components/presentation/utils/parser";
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
  const slidesBufferRef = useRef<any[]>([]);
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

      try {
        setIsGeneratingOutline(true);

        const response = await fetch("/api/presentation/outline", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...authClient.getAuthHeaders(),
          },
          body: JSON.stringify({
            topic: presentationInput ?? currentPresentationTitle ?? "",
            language,
            selectedTextModel,
          }),
        });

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
              console.log("大纲保存成功");
            }
          } catch (updateError) {
            console.error("更新演示文稿时出错:", updateError);
            toast.error("保存大纲时出错");
          }
        }
      } catch (error) {
        console.error("Outline generation error:", error);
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

      try {
        // Reset the parser before starting a new generation
        streamingParserRef.current.reset();
        setIsGeneratingPresentation(true);

        const response = await fetch("/api/presentation/generate", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...authClient.getAuthHeaders(),
          },
          body: JSON.stringify({
            title: presentationInput ?? currentPresentationTitle ?? "",
            outline,
            language,
            tone: presentationStyle,
            model: selectedTextModel,
          }),
        });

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
              console.log("幻灯片保存成功");
            }
          } catch (updateError) {
            console.error("更新演示文稿时出错:", updateError);
            toast.error("保存幻灯片时出错");
          }
        }
      } catch (error) {
        console.error("Presentation generation error:", error);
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
