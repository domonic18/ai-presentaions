"use client";

import { type ImageModelList } from "@/app/_actions/image/generate";
import { getPresentation } from "@/app/_actions/presentation/presentationActions";
import { getCustomThemeById } from "@/app/_actions/presentation/theme-actions";
import { PresentationGenerationManager } from "@/components/presentation/dashboard/PresentationGenerationManager";
import { OutlineList } from "@/components/presentation/outline/OutlineList";
import { PromptInput } from "@/components/presentation/outline/PromptInput";
import { ThemeBackground } from "@/components/presentation/theme/ThemeBackground";
import { ThemeSettings } from "@/components/presentation/theme/ThemeSettings";
import { ImageModelSelector } from "@/components/presentation/theme/ImageModelSelector";
import { ModelSelector } from "@/components/presentation/outline/ModelSelector";
import { PresentationControls } from "@/components/presentation/dashboard/PresentationControls";
import { Button } from "@/components/ui/button";
import { Spinner } from "@/components/ui/spinner";
import {
  themes,
  type ThemeProperties,
  type Themes,
} from "@/lib/presentation/themes";
import { usePresentationState } from "@/states/presentation-state";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, Wand2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useRef } from "react";

export default function PresentationGenerateWithIdPage() {
  const router = useRouter();
  const params = useParams();
  const id = params.id as string;
  const t = useTranslations("dashboard.buttons");
  const tCommon = useTranslations("common");
  const tTheme = useTranslations("theme");
  const {
    setCurrentPresentation,
    setPresentationInput,
    startPresentationGeneration,
    isGeneratingPresentation,
    isGeneratingOutline,
    setOutline,
    setShouldStartOutlineGeneration,
    setTheme,
    setImageModel,
    setPresentationStyle,
    setLanguage,
  } = usePresentationState();

  // Track if this is a fresh navigation or a revisit
  const initialLoadComplete = useRef(false);
  const generationStarted = useRef(false);

  // Use React Query to fetch presentation data
  const { data: presentationData, isLoading: isLoadingPresentation } = useQuery(
    {
      queryKey: ["presentation", id],
      queryFn: async () => {
        const result = await getPresentation(id);
        if (!result.success) {
          throw new Error(result.message ?? "Failed to load presentation");
        }
        return result.presentation;
      },
      enabled: !!id,
    }
  );

  // This effect handles the immediate startup of generation upon first mount
  // only if we're coming fresh from the dashboard (isGeneratingOutline === true)
  useEffect(() => {
    // Only run once on initial page load
    if (initialLoadComplete.current) return;
    initialLoadComplete.current = true;

    // If isGeneratingOutline is true but generation hasn't been started yet,
    // this indicates we just came from the dashboard and should start generation
    if (isGeneratingOutline && !generationStarted.current) {
      console.log("Starting outline generation after navigation");
      generationStarted.current = true;

      // Give the component time to fully mount and establish connections
      // before starting the generation process
      setTimeout(() => {
        setShouldStartOutlineGeneration(true);
      }, 100);
    }
  }, [isGeneratingOutline, setShouldStartOutlineGeneration]);

  // Update presentation state when data is fetched
  useEffect(() => {
    if (presentationData && !isLoadingPresentation) {
      setCurrentPresentation(presentationData.id, presentationData.title);
      setPresentationInput(presentationData.title);

      // Only load existing outline if we're not generating a new one
      if (presentationData.outline && !isGeneratingOutline) {
        setOutline(presentationData.outline);
      }

      // Set theme if available
      if (presentationData.theme) {
        const themeId = presentationData.theme;

        // Check if this is a predefined theme
        if (themeId in themes) {
          // Use predefined theme
          setTheme(themeId as Themes);
        } else {
          // If not in predefined themes, treat as custom theme
          void getCustomThemeById(themeId)
            .then((result) => {
              if (result.success && result.theme) {
                // Set the theme with the custom theme data
                const themeData = result.theme
                  .theme_data as unknown as ThemeProperties;
                setTheme(themeId, themeData);
              } else {
                // Fallback to default theme if custom theme not found
                console.warn("Custom theme not found:", themeId);
                setTheme("mystique");
              }
            })
            .catch((error) => {
              console.error("Failed to load custom theme:", error);
              // Fallback to default theme on error
              setTheme("mystique");
            });
        }
      }

      // Set imageModel if available
      if (presentationData.image_model) {
        setImageModel(presentationData.image_model as ImageModelList);
      }

      // Set presentationStyle if available
      if (presentationData.presentation_style) {
        setPresentationStyle(presentationData.presentation_style);
      }

      // Set language if available
      if (presentationData.language) {
        setLanguage(presentationData.language);
      }
    }
  }, [
    presentationData,
    isLoadingPresentation,
    isGeneratingOutline,
    setCurrentPresentation,
    setPresentationInput,
    setOutline,
    setTheme,
    setImageModel,
    setPresentationStyle,
    setLanguage,
  ]);

  const handleGenerate = () => {
    // 先设置生成状态，然后跳转页面
    startPresentationGeneration();
    // 使用 setTimeout 确保状态更新完成后再跳转
    setTimeout(() => {
      router.push(`/presentation/${id}`);
    }, 50);
  };

  if (isLoadingPresentation) {
    return (
      <ThemeBackground>
        <div className="flex h-[calc(100vh-8rem)] flex-col items-center justify-center">
          <div className="relative">
            <Spinner className="h-10 w-10 text-primary" />
          </div>
          <div className="space-y-2 text-center">
            <h2 className="text-2xl font-bold">Loading Presentation Outline</h2>
            <p className="text-muted-foreground">Please wait a moment...</p>
          </div>
        </div>
      </ThemeBackground>
    );
  }

  return (
    <>
      {/* 添加 PresentationGenerationManager 组件 */}
      <PresentationGenerationManager />

      <ThemeBackground>
        <Button
          variant="ghost"
          className="absolute left-4 top-4 flex items-center gap-2 text-muted-foreground hover:text-foreground"
          onClick={() => router.back()}
        >
          <ArrowLeft className="h-4 w-4" />
          {tCommon("back")}
        </Button>

        <div className="mx-auto max-w-4xl space-y-8 p-8 pt-6 pb-24">
          <div className="space-y-8">
            
            {/* 演示文稿主题卡片 */}
            <div className="space-y-4 rounded-lg border bg-muted/30 p-6">
              <h2 className="text-lg font-semibold">演示文稿主题</h2>
              <PromptInput />
            </div>
            
            {/* 模型控制卡片 */}
            <div className="space-y-4 rounded-lg border bg-muted/30 p-6">
              <h2 className="text-lg font-semibold">模型设置</h2>
              <div className="space-y-4">
                <div className="grid grid-cols-1 gap-4">
                  <div className="flex items-center gap-4">
                    <label className="w-20 text-sm font-medium text-gray-700 dark:text-gray-300">
                      文本模型
                    </label>
                    <div className="flex-1 pr-4">
                      <ModelSelector shouldShowLabel={false} />
                    </div>
                    <div className="flex-1 pr-4">
                      <PresentationControls shouldShowLabel={false} />
                    </div>
                  </div>
                </div>
                <div className="grid grid-cols-1 gap-4">
                  <div className="flex items-center gap-4">
                    <label className="w-20 text-sm font-medium text-gray-700 dark:text-gray-300">
                      图片模型
                    </label>
                    <div className="flex-1 pr-4">
                      <ImageModelSelector shouldShowLabel={false} />
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <OutlineList />

            <div className="!mb-32 space-y-4 rounded-lg border bg-muted/30 p-6">
              <h2 className="text-lg font-semibold">{tTheme("customize")}</h2>
              <ThemeSettings />
            </div>
          </div>
        </div>

        <div className="fixed bottom-0 left-0 right-0 flex justify-center border-t bg-background/80 p-4 backdrop-blur-sm z-10">
          <Button
            size="lg"
            className="gap-2 px-8"
            onClick={handleGenerate}
            disabled={isGeneratingPresentation || isGeneratingOutline}
          >
            <Wand2 className="h-5 w-5" />
            {isGeneratingPresentation || isGeneratingOutline ? t("generating") : t("generate")}
          </Button>
        </div>
      </ThemeBackground>
    </>
  );
}
