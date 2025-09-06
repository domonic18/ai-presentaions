import { updatePresentation } from "@/app/_actions/presentation/presentationActions";
import { usePresentationState } from "@/states/presentation-state";
import debounce from "lodash.debounce";
import { useCallback, useEffect, useRef } from "react";

interface UseDebouncedSaveOptions {
  /**
   * Debounce delay in milliseconds
   * @default 1000
   */
  delay?: number;
}

/**
 * Custom hook for debounced saving of presentation slides
 * Automatically saves when slides are changed after the specified delay
 * Will not save while content is being generated
 */
export const useDebouncedSave = (options: UseDebouncedSaveOptions = {}) => {
  const { delay = 1000 } = options;
  const { setSavingStatus } = usePresentationState();

  // Create debounced save function
  const debouncedSave = useRef(
    debounce(
      async () => {
        // Get the latest state directly from the store
        const {
          slides,
          currentPresentationId,
          currentPresentationTitle,
          theme,
          outline,
          imageModel,
          presentationStyle,
          language,
          isGeneratingPresentation,
          isGeneratingOutline,
        } = usePresentationState.getState();

        // Don't save if we're generating content or if there's no presentation
        if (!currentPresentationId || slides.length === 0 || isGeneratingPresentation || isGeneratingOutline) return;
        try {
          setSavingStatus("saving");

          // 🔍 添加调试信息 - 检查保存的参数
          console.log("🔍 [DEBUG] useDebouncedSave - 准备保存演示文稿");
          console.log("🔍 [DEBUG] Presentation ID:", currentPresentationId);
          console.log("🔍 [DEBUG] Slides数量:", slides.length);
          console.log("🔍 [DEBUG] Theme:", theme);
          console.log("🔍 [DEBUG] ImageModel:", imageModel);
          console.log("🔍 [DEBUG] PresentationStyle:", presentationStyle);
          console.log("🔍 [DEBUG] Language:", language);

          await updatePresentation(currentPresentationId, {
            content: {
              slides,
            },
            title: currentPresentationTitle ?? "",
            outline,
            theme,
            image_model: imageModel,
            presentation_style: presentationStyle,
            language,
          });

          console.log("🔍 [DEBUG] 演示文稿保存成功");
          setSavingStatus("saved");
          // Reset to idle after 2 seconds
          setTimeout(() => {
            setSavingStatus("idle");
          }, 2000);
        } catch (error) {
          console.error("Failed to save presentation:", error);
          setSavingStatus("idle");
        }
      },
      delay,
      { maxWait: delay * 2 }
    )
  ).current;

  // Cleanup debounce on unmount
  useEffect(() => {
    return () => {
      debouncedSave.cancel();
    };
  }, [debouncedSave]);

  // Save slides immediately (useful for manual saves)
  const saveImmediately = useCallback(async () => {
    debouncedSave.cancel();

    // Get the latest state directly from the store
    const {
      slides,
      currentPresentationId,
      currentPresentationTitle,
      theme,
      outline,
      imageModel,
      presentationStyle,
      language,
      isGeneratingPresentation,
      isGeneratingOutline,
    } = usePresentationState.getState();

    // Don't save if there's no presentation or if we're generating content
    if (!currentPresentationId || slides.length === 0 || isGeneratingPresentation || isGeneratingOutline) return;

    try {
      setSavingStatus("saving");

      // 🔍 添加调试信息 - 检查立即保存的参数
      console.log("🔍 [DEBUG] saveImmediately - 准备立即保存演示文稿");
      console.log("🔍 [DEBUG] Presentation ID:", currentPresentationId);
      console.log("🔍 [DEBUG] Slides数量:", slides.length);
      console.log("🔍 [DEBUG] Theme:", theme);
      console.log("🔍 [DEBUG] ImageModel:", imageModel);
      console.log("🔍 [DEBUG] PresentationStyle:", presentationStyle);
      console.log("🔍 [DEBUG] Language:", language);

      await updatePresentation(currentPresentationId, {
        content: {
          slides,
        },
        title: currentPresentationTitle ?? "",
        outline,
        theme,
        image_model: imageModel,
        presentation_style: presentationStyle,
        language,
      });

      console.log("🔍 [DEBUG] 演示文稿立即保存成功");
      setSavingStatus("saved");
      // Reset to idle after 2 seconds
      setTimeout(() => {
        setSavingStatus("idle");
      }, 2000);
    } catch (error) {
      console.error("Failed to save presentation:", error);
      setSavingStatus("idle");
    }
  }, [debouncedSave, setSavingStatus]);

  // Trigger save function
  const save = useCallback(() => {
    setSavingStatus("saving");
    void debouncedSave();
  }, [debouncedSave, setSavingStatus]);

  return {
    save,
    saveImmediately,
  };
};
