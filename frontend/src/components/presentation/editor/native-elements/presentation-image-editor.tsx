import { generateImageAction } from "@/app/_actions/image/generate";
import { Button } from "@/components/ui/button";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
} from "@/components/ui/sheet";
import { Spinner } from "@/components/ui/spinner";
import { Textarea } from "@/components/ui/textarea";
import { usePresentationState } from "@/states/presentation-state";
import { ImageIcon, Wand2, ImageUp } from "lucide-react";
import { useTranslations } from "next-intl";
import Image from "next/image";
import { useEffect, useState } from "react";
import { toast } from "sonner";

import { ImageModelSelector } from "../../theme/ImageModelSelector";
import { ImageSelectionModal } from "./ImageSelectionModal";

interface PresentationImageEditorProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  imageUrl?: string;
  prompt?: string;
  isGenerating?: boolean;
  error?: string;
  onRegenerateWithSamePrompt?: () => void;
  onGenerateWithNewPrompt?: (newPrompt: string) => void;
  onImageSelect?: (imageUrl: string) => void;
}

export const PresentationImageEditor = ({
  open,
  onOpenChange,
  imageUrl,
  prompt: initialPrompt = "",
  isGenerating: externalIsGenerating = false,
  error,
  onGenerateWithNewPrompt,
  onImageSelect,
}: PresentationImageEditorProps) => {
  const t = useTranslations("editor.image");
  const [newPrompt, setNewPrompt] = useState(initialPrompt);
  const [internalIsGenerating, setInternalIsGenerating] = useState(false);
  const [selectionModalOpen, setSelectionModalOpen] = useState(false);

  const { imageModel } = usePresentationState();

  // 使用外部传入的isGenerating状态或内部状态
  const isGenerating = externalIsGenerating || internalIsGenerating;

  // 同步外部prompt到内部状态
  useEffect(() => {
    setNewPrompt(initialPrompt);
  }, [initialPrompt]);

  const handleGenerateClick = async () => {
    if (!newPrompt.trim()) {
      toast.error("Please provide a prompt for image generation");
      return;
    }

    // 如果有外部的生成函数，使用它
    if (onGenerateWithNewPrompt) {
      onGenerateWithNewPrompt(newPrompt);
      return;
    }

    // 否则使用内部的生成逻辑
    setInternalIsGenerating(true);

    try {
      const result = await generateImageAction(newPrompt, imageModel, 1024, 1024, false);

      if (result.success && result.image?.url) {
        toast.success("Image generated successfully!");
        onOpenChange(false); // 生成成功后关闭对话框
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
      setInternalIsGenerating(false);
    }
  };

  const handleImageSelect = (selectedImageUrl: string) => {
    // 调用父组件的回调函数来处理选择的图片
    if (onImageSelect) {
      onImageSelect(selectedImageUrl);
    } else {
      console.log("Selected image:", selectedImageUrl);
    }
  };

  return (
    <>
      <Sheet open={open} onOpenChange={onOpenChange}>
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
                  <span>
                    {t("noImageGenerated") || "No image generated yet"}
                  </span>
                </div>
              </div>
            )}
          </div>

          {/* Error Display */}
          {error && (
            <div className="rounded-md bg-red-50 p-3 text-sm text-red-700">
              {error}
            </div>
          )}

          {/* Prompt Input */}
          <div className="space-y-2">
            <label className="text-sm font-medium">
              {t("imagePrompt") || "Image Prompt"}
            </label>
            <Textarea
              placeholder={
                t("imagePromptPlaceholder") ||
                "Describe the image you want to generate..."
              }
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
          <div className="flex flex-col gap-3">
            <div className="flex items-center gap-3">
              <Button
                variant="default"
                className="flex-1"
                onClick={handleGenerateClick}
                disabled={isGenerating || !newPrompt.trim()}
              >
                {isGenerating ? (
                  <>
                    <Spinner className="mr-2 h-4 w-4" />{" "}
                    {t("generating") || "Generating..."}
                  </>
                ) : (
                  <>
                    <Wand2 className="mr-2 h-4 w-4" />{" "}
                    {t("generateNew") || "Generate New"}
                  </>
                )}
              </Button>
            </div>

            <div className="relative">
              <div className="absolute inset-0 flex items-center">
                <span className="w-full border-t" />
              </div>
              <div className="relative flex justify-center text-xs uppercase">
                <span className="bg-background px-2 text-muted-foreground">
                  或者
                </span>
              </div>
            </div>

            <Button
              variant="outline"
              onClick={() => setSelectionModalOpen(true)}
              className="w-full"
            >
              <ImageUp className="mr-2 h-4 w-4" />
              选择现有图片
            </Button>
          </div>
        </div>
      </SheetContent>
    </Sheet>

    <ImageSelectionModal
      open={selectionModalOpen}
      onOpenChange={setSelectionModalOpen}
      onImageSelect={handleImageSelect}
    />
    </>
  );
};
