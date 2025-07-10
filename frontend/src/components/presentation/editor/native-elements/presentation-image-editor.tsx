import { generateImageAction } from "@/app/_actions/image/generate";
import { Button } from "@/components/ui/button";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";
import { Spinner } from "@/components/ui/spinner";
import { Textarea } from "@/components/ui/textarea";
import { usePresentationState } from "@/states/presentation-state";
import { ImageIcon, RefreshCw, Wand2 } from "lucide-react";
import { useTranslations } from "next-intl";
import Image from "next/image";
import { useState } from "react";
import { toast } from "sonner";

import { ImageModelSelector } from "../../theme/ImageModelSelector";

interface PresentationImageEditorProps {
  children: React.ReactNode;
  imageUrl?: string;
  prompt?: string;
  onImageGenerated: (imageUrl: string, prompt: string) => void;
  onRegenerateWithSamePrompt?: () => void;
}

export const PresentationImageEditor = ({
  children,
  imageUrl,
  prompt: initialPrompt = "",
  onImageGenerated,
  onRegenerateWithSamePrompt,
}: PresentationImageEditorProps) => {
  const t = useTranslations("editor.image");
  const [newPrompt, setNewPrompt] = useState(initialPrompt);
  const [isGenerating, setIsGenerating] = useState(false);

  const { imageModel } = usePresentationState();

  const handleGenerateClick = async () => {
    if (!newPrompt.trim()) {
      toast.error("Please provide a prompt for image generation");
      return;
    }

    setIsGenerating(true);

    try {
      const result = await generateImageAction(newPrompt, imageModel);

      if (result.success && result.image?.url) {
        onImageGenerated(result.image.url, newPrompt);
        toast.success("Image generated successfully!");
      } else {
        const errorMessage = result.success
          ? "Failed to generate image"
          : result.error;
        throw new Error(errorMessage || "Failed to generate image");
      }
    } catch (error) {
      console.error("Image generation failed:", error);
      toast.error("Failed to generate image. Please try again.");
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <Sheet>
      <SheetTrigger asChild>{children}</SheetTrigger>
      <SheetContent side="right" className="w-[400px] sm:w-[540px]">
        <SheetHeader>
          <SheetTitle>Image Generator</SheetTitle>
          <SheetDescription>
            Generate or edit images for your presentation
          </SheetDescription>
        </SheetHeader>

        <div className="mt-6 space-y-6">
          {/* Image Preview */}
          <div className="space-y-2">
            <label className="text-sm font-medium">Current Image</label>
            {imageUrl ? (
              <div className="relative h-60 w-full overflow-hidden rounded-lg border">
                <Image
                  src={imageUrl}
                  alt="Generated image"
                  fill
                  className="object-cover"
                />
              </div>
            ) : (
              <div className="flex h-60 items-center justify-center text-muted-foreground">
                <div className="flex flex-col items-center gap-2">
                  <ImageIcon className="h-10 w-10 opacity-50" />
                  <span>{t("noImageGenerated")}</span>
                </div>
              </div>
            )}
          </div>

          {/* Prompt Input */}
          <div className="space-y-2">
            <label className="text-sm font-medium">{t("imagePrompt")}</label>
            <Textarea
              placeholder={t("imagePromptPlaceholder")}
              className="min-h-[100px]"
              value={newPrompt}
              onChange={(e) => setNewPrompt(e.target.value)}
              disabled={isGenerating}
            />
          </div>

          {/* Image Model Selection */}
          <div className="space-y-2">
            <ImageModelSelector shouldShowLabel={true} />
          </div>

          {/* Action Buttons */}
          <div className="flex items-center gap-3">
            <Button
              variant="default"
              className="flex-1"
              onClick={handleGenerateClick}
              disabled={isGenerating}
            >
              {isGenerating ? (
                <>
                  <Spinner className="mr-2 h-4 w-4" /> {t("generating")}
                </>
              ) : (
                <>
                  <Wand2 className="mr-2 h-4 w-4" /> {t("generateNew")}
                </>
              )}
            </Button>

            {imageUrl && (
              <Button
                variant="outline"
                onClick={onRegenerateWithSamePrompt}
                disabled={isGenerating}
              >
                <RefreshCw className="mr-2 h-4 w-4" />
                {t("regenerate")}
              </Button>
            )}
          </div>
        </div>
      </SheetContent>
    </Sheet>
  );
};
