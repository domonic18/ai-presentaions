"use client";

import { createEmptyPresentation } from "@/app/_actions/presentation/presentationActions";
import { Button } from "@/components/ui/button";
import { SharedLayout } from "@/components/ui/shared-layout";
import { useRouter } from "@/i18n/navigation";
import { usePresentationState } from "@/states/presentation-state";
import { Plus, Wand2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { useEffect } from "react";
import { toast } from "sonner";

import { ModelSelector } from "../outline/ModelSelector";
import { PresentationControls } from "./PresentationControls";
import { PresentationExamples } from "./PresentationExamples";
import { PresentationHeader } from "./PresentationHeader";
import { PresentationInput } from "./PresentationInput";
import { PresentationsSidebar } from "./PresentationsSidebar";
import { PresentationTemplates } from "./PresentationTemplates";
import { RecentPresentations } from "./RecentPresentations";

export function PresentationDashboard() {
  const router = useRouter();
  const t = useTranslations("dashboard.buttons");
  const {
    presentationInput,
    isGeneratingOutline,
    setCurrentPresentation,
    setIsGeneratingOutline,
    // We'll use these instead of directly calling startOutlineGeneration
    setShouldStartOutlineGeneration,
    setIsSheetOpen,
  } = usePresentationState();

  useEffect(() => {
    setCurrentPresentation("", "");
    // Make sure to reset any generation flags when landing on dashboard
    setIsGeneratingOutline(false);
    setShouldStartOutlineGeneration(false);
  }, []);

  const handleGenerate = async () => {
    if (!presentationInput.trim()) {
      toast.error("Please enter a topic for your presentation");
      return;
    }

    // Set UI loading state
    setIsGeneratingOutline(true);

    try {
      const result = await createEmptyPresentation(
        presentationInput.substring(0, 50) ?? "Untitled Presentation"
      );

      if (result.success && result.presentation) {
        // Set the current presentation
        setCurrentPresentation(
          result.presentation.id,
          result.presentation.title
        );
        router.push(`/presentation/generate/${result.presentation.id}`);
      } else {
        setIsGeneratingOutline(false);
        toast.error(result.message ?? "Failed to create presentation");
      }
    } catch (error) {
      setIsGeneratingOutline(false);
      console.error("Error creating presentation:", error);
      toast.error("Failed to create presentation");
    }
  };

  const handleCreateBlank = async () => {
    try {
      setIsGeneratingOutline(true);
      const result = await createEmptyPresentation("Untitled Presentation");
      if (result.success && result.presentation) {
        setCurrentPresentation(
          result.presentation.id,
          result.presentation.title
        );
        router.push(`/presentation/generate/${result.presentation.id}`);
      } else {
        setIsGeneratingOutline(false);
        toast.error(result.message ?? "Failed to create presentation");
      }
    } catch (error) {
      setIsGeneratingOutline(false);
      console.error("Error creating presentation:", error);
      toast.error("Failed to create presentation");
    }
  };

  return (
    <SharedLayout showHeader={true} title="AI幻灯片助手">
      <div className="notebook-section relative w-full">
        <PresentationsSidebar />
        <div className="mx-auto w-full max-w-4xl space-y-12 px-6 py-12">
          <PresentationHeader />

          <div className="space-y-8">
            <PresentationInput />

            {/* 模型选择器和控件组 */}
            <div className="flex items-center gap-4">
              <ModelSelector shouldShowLabel={false} />
              <div className="flex items-center gap-4">
                <PresentationControls shouldShowLabel={false} />
              </div>
            </div>

            <div className="flex items-center justify-end">
              <div className="flex items-center gap-2">
                <Button
                  onClick={handleGenerate}
                  disabled={!presentationInput.trim() || isGeneratingOutline}
                  variant={isGeneratingOutline ? "loading" : "default"}
                  className="gap-2"
                >
                  <Wand2 className="h-4 w-4" />
                  {t("generate")}
                </Button>
                <Button
                  variant="outline"
                  onClick={handleCreateBlank}
                  className="gap-2"
                >
                  <Plus className="h-4 w-4" />
                  {t("createBlank")}
                </Button>
              </div>
            </div>
          </div>

          <PresentationExamples />
          <RecentPresentations />
          <PresentationTemplates />
        </div>
      </div>
    </SharedLayout>
  );
}
