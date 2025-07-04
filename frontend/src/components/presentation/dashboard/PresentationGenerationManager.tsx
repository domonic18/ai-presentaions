"use client";

import { updatePresentation } from "@/app/_actions/presentation/presentationActions";
import { authClient } from "@/lib/auth/auth-client";
import { usePresentationState } from "@/states/presentation-state";
import { useEffect, useRef } from "react";
import { toast } from "sonner";
import { SlideParser } from "../utils/parser";

export function PresentationGenerationManager() {
  const {
    numSlides,
    language,
    presentationInput,
    shouldStartOutlineGeneration,
    shouldStartPresentationGeneration,
    setIsGeneratingOutline,
    setShouldStartOutlineGeneration,
    setShouldStartPresentationGeneration,
    resetGeneration,
    setOutline,
    setSlides,
    setIsGeneratingPresentation,
  } = usePresentationState();

  // Create a ref for the streaming parser to persist between renders
  const streamingParserRef = useRef<SlideParser>(new SlideParser());

  // Add refs to track the animation frame IDs
  const slidesRafIdRef = useRef<number | null>(null);
  const outlineRafIdRef = useRef<number | null>(null);

  // Create buffer refs to store the latest content
  const slidesBufferRef = useRef<ReturnType<
    SlideParser["getAllSlides"]
  > | null>(null);
  const outlineBufferRef = useRef<string[] | null>(null);

  // Function to update slides using requestAnimationFrame
  const updateSlidesWithRAF = (): void => {
    if (slidesBufferRef.current !== null) {
      setSlides(slidesBufferRef.current);
      slidesBufferRef.current = null;
    }
    slidesRafIdRef.current = null;
  };

  // Function to update outline using requestAnimationFrame
  const updateOutlineWithRAF = (): void => {
    if (outlineBufferRef.current !== null) {
      setOutline(outlineBufferRef.current);
      outlineBufferRef.current = null;
    }
    outlineRafIdRef.current = null;
  };

  // Watch for outline generation start
  useEffect(() => {
    const startOutlineGeneration = async (): Promise<void> => {
      if (!shouldStartOutlineGeneration) return;

      const { presentationInput, numSlides, language } =
        usePresentationState.getState();

      try {
        setIsGeneratingOutline(true);

        const response = await fetch("/api/presentation/outline", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...authClient.getAuthHeaders(),
          },
          body: JSON.stringify({
            prompt: presentationInput ?? "",
            numberOfCards: numSlides,
            language,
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

        const { currentPresentationId, currentPresentationTitle, theme } =
          usePresentationState.getState();

        if (currentPresentationId) {
          void updatePresentation({
            id: currentPresentationId,
            outline: finalOutlineItems,
            title: currentPresentationTitle ?? "",
            theme,
          });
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

        const { currentPresentationId, currentPresentationTitle, theme } =
          usePresentationState.getState();

        if (currentPresentationId) {
          void updatePresentation({
            id: currentPresentationId,
            content: { slides: finalSlides },
            title: currentPresentationTitle ?? "",
            theme,
          });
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
