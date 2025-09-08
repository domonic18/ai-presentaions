"use client";

import { generateImageAction } from "@/app/_actions/image/generate";
import { Button } from "@/components/ui/button";
import { Spinner } from "@/components/ui/spinner";
import { useDebouncedSave } from "@/hooks/presentation/useDebouncedSave";
import { usePresentationState } from "@/states/presentation-state";
import { cn } from "@udecode/cn";
import { useEditorRef } from "@udecode/plate-core/react";
import { DndPlugin, type DragItemNode } from "@udecode/plate-dnd";
import { ImagePlugin } from "@udecode/plate-media/react";
import { Edit2, Trash2 } from "lucide-react";
import { useEffect, useId, useRef, useState } from "react";
import { type DragSourceMonitor } from "react-dnd";
import { useDraggable } from "../dnd/hooks/useDraggable";
import { PresentationImageEditor } from "./presentation-image-editor";

export default function RootImage({
  image,
  slideIndex,
  layoutType,
  shouldGenerate = true,
}: {
  image: { query: string; url?: string };
  slideIndex: number;
  layoutType?: string;
  shouldGenerate?: boolean;
}) {
  const { setSlides, imageModel } = usePresentationState();
  const { saveImmediately } = useDebouncedSave();
  const id = useId();
  const [imageUrl, setImageUrl] = useState<string | undefined>(image.url);
  const [isGenerating, setIsGenerating] = useState(!image.url);
  // Use a ref to track if we've already handled image generation
  const hasHandledGenerationRef = useRef(false);
  // State for image editor sheet
  const [isSheetOpen, setIsSheetOpen] = useState(false);
  // State for error handling
  const [error, setError] = useState<string | undefined>();
  // State for showing delete popover
  const [showDeletePopover, setShowDeletePopover] = useState(false);
  // State for hover effect
  const [isHovered, setIsHovered] = useState(false);
  // State for image generation timeout
  const [hasGenerationTimedOut, setHasGenerationTimedOut] = useState(false);
  const editor = useEditorRef();

  // 检查是否为只读模式（分享页面）
  const isReadOnlyMode = (() => {
    if (typeof window !== "undefined") {
      return window.location.pathname.includes("/shared/");
    }
    return false;
  })();

  // Create a fake element for dragging - with a unique ID
  const element = {
    id: id, // Unique ID to differentiate from editor nodes
    type: ImagePlugin.key,
    url: imageUrl,
    query: image.query,
    children: [{ text: "" }],
  };

  const generateImage = async (prompt: string) => {
    setIsGenerating(true);
    setError(undefined);

    try {
      // 恢复手动图片生成功能
      const result = await generateImageAction(prompt, imageModel, 1024, 1024, false);
      if (result.success && result.image?.url) {
        const newImageUrl = result.image.url;
        setImageUrl(newImageUrl);

        // Update the slide with the new image URL
        const { slides } = usePresentationState.getState();
        const updatedSlides = slides.map((slide, index) => {
          if (index === slideIndex && slide.rootImage) {
            return {
              ...slide,
              rootImage: {
                ...slide.rootImage,
                url: newImageUrl,
                query: prompt,
              },
            };
          }
          return slide;
        });

        setSlides(updatedSlides);

        // Force an immediate save
        setTimeout(() => {
          void saveImmediately();
        }, 500);
      } else {
        setError("Failed to generate image. Please try again.");
      }
    } catch (error) {
      console.error("Error generating image:", error);
      setError("Failed to generate image. Please try again.");
    } finally {
      setIsGenerating(false);
    }
  };

  // 监听image.url变化并同步到imageUrl状态，同时更新isGenerating状态
  useEffect(() => {
    if (image.url && image.url !== imageUrl) {
      console.log("🖼️ [DEBUG] 检测到image.url变化，同步到imageUrl状态:", image.url);
      setImageUrl(image.url);
    }
    
    // 当image.url有值时，停止生成状态
    if (image.url && isGenerating) {
      console.log("🖼️ [DEBUG] 检测到image.url有值，停止生成状态");
      setIsGenerating(false);
    }
  }, [image.url, imageUrl, isGenerating]);

  // Generate image if query is provided but no URL exists
  // 注释掉前端自动生成逻辑，图片生成完全由后端SSE流控制
  // useEffect(() => {
  //   // Skip if we've already handled this element or if there's no query or if URL already exists
  //   if (
  //     hasHandledGenerationRef.current ||
  //     !image.query ||
  //     // eslint-disable-next-line @typescript-eslint/prefer-nullish-coalescing
  //     image.url ||
  //     imageUrl ||
  //     isReadOnlyMode
  //   ) {
  //     return;
  //   }

  //   // Mark as handled immediately to prevent duplicate requests
  //   hasHandledGenerationRef.current = true;

  //   // Use the generateImage function we defined above
  //   void generateImage(image.query);
  // }, [image.query, image.url, imageUrl, slideIndex]);

  // 图片生成超时检测 - 如果30秒内没有收到图片就绪事件，显示错误状态
  useEffect(() => {
    if (isGenerating && !imageUrl && !isReadOnlyMode) {
      const timeoutId = setTimeout(() => {
        console.log("🖼️ [DEBUG] 图片生成超时，显示错误状态");
        setHasGenerationTimedOut(true);
        setIsGenerating(false);
        setError("图片生成超时，请重试或选择其他图片");
      }, 30000); // 30秒超时

      return () => clearTimeout(timeoutId);
    }
  }, [isGenerating, imageUrl, isReadOnlyMode]);

  // 重置超时状态当图片URL更新时
  useEffect(() => {
    if (imageUrl) {
      setHasGenerationTimedOut(false);
    }
  }, [imageUrl]);

  // Handle successful drops
  const onDragEnd = (item: DragItemNode, monitor: DragSourceMonitor) => {
    console.log(item, monitor.didDrop());
    const dropResult: { droppedInLayoutZone: boolean } =
      monitor.getDropResult()!;
    // Only remove if it was dropped (didDrop) but NOT in a layout zone
    if (monitor.didDrop() && !dropResult?.droppedInLayoutZone) {
      removeRootImageFromSlide();
    }
    editor.setOption(DndPlugin, "isDragging", false);
  };

  // Use the draggable hook
  const { isDragging, handleRef } = useDraggable({
    element: element,
    drag: {
      end: onDragEnd,
    },
  });

  // Function to remove the root image from the slide after successful drop
  const removeRootImageFromSlide = () => {
    const { slides } = usePresentationState.getState();
    const updatedSlides = slides.map((slide, index) => {
      if (
        index === slideIndex &&
        slide.rootImage &&
        [image.url, imageUrl].includes(slide.rootImage.url ?? "")
      ) {
        // Create a new slide object without the rootImage property
        // eslint-disable-next-line @typescript-eslint/no-unused-vars
        const { rootImage, ...rest } = slide;
        return rest;
      }
      return slide;
    });

    setSlides(updatedSlides);
    // Close popover if open
    setShowDeletePopover(false);
  };

  // Function to retry image generation
  const handleRetryGeneration = () => {
    if (image.query) {
      console.log("🖼️ [DEBUG] 用户点击重试图片生成");
      setHasGenerationTimedOut(false);
      setError(undefined);
      setIsGenerating(true);
      void generateImage(image.query);
    }
  };

  // Double-click handler for the image
  const handleImageDoubleClick = (e: React.MouseEvent) => {
    e.stopPropagation();

    // 在只读模式下不打开图片编辑器
    if (isReadOnlyMode) {
      return;
    }

    setIsSheetOpen(true);
  };

  // Edit button click handler
  const handleEditButtonClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    e.preventDefault();
    setIsSheetOpen(true);
  };

  // Delete button click handler
  const handleDeleteButtonClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    e.preventDefault();
    removeRootImageFromSlide();
  };

  return (
    <>
      <div
        className={cn(
          "flex-1 basis-[45%]",
          layoutType === "vertical" && "max-h-96 overflow-hidden"
        )}
      >
        <div
          className={cn(
            "h-full overflow-hidden border bg-background/80 shadow-md backdrop-blur-sm",
            isDragging && "opacity-50"
          )}
        >
          <div
            ref={handleRef}
            className="h-full cursor-grab active:cursor-grabbing"
          >
            {isGenerating ? (
              <div className="flex h-full flex-col items-center justify-center bg-muted/30 p-4">
                <Spinner className="mb-2 h-8 w-8" />
                <p className="text-sm text-muted-foreground">
                  Generating image for &quot;{image.query}&quot;...
                </p>
              </div>
            ) : hasGenerationTimedOut || error ? (
              // 图片生成失败或超时状态
              <div className="flex h-full flex-col items-center justify-center bg-destructive/10 p-4">
                <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-destructive/20">
                  <svg className="h-6 w-6 text-destructive" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </div>
                <p className="mb-2 text-sm font-medium text-destructive">
                  图片生成失败
                </p>
                <p className="mb-4 text-xs text-muted-foreground text-center">
                  {error || "生成过程中出现错误"}
                </p>
                <Button
                  size="sm"
                  variant="outline"
                  className="text-xs"
                  onClick={handleRetryGeneration}
                >
                  重试生成
                </Button>
              </div>
            ) : isReadOnlyMode ? (
              // 在只读模式下，直接显示图片，不包装在Popover中
              <div
                className="relative h-full"
                onDoubleClick={handleImageDoubleClick}
              >
                {/*  eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src={imageUrl ?? image.url}
                  alt={image.query}
                  className="h-full w-full object-cover"
                  onError={(e) => {
                    console.error(
                      "Image failed to load:",
                      e,
                      imageUrl ?? image.url
                    );
                    // Optionally set a fallback image or show an error state
                  }}
                />
              </div>
            ) : (
              // 在编辑模式下，显示悬浮工具栏
              <div
                className="relative h-full"
                onDoubleClick={handleImageDoubleClick}
                onMouseEnter={() => setIsHovered(true)}
                onMouseLeave={() => setIsHovered(false)}
              >
                {/*  eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src={imageUrl ?? image.url}
                  alt={image.query}
                  className="h-full w-full object-cover"
                  onError={(e) => {
                    console.error(
                      "Image failed to load:",
                      e,
                      imageUrl ?? image.url
                    );
                    // Optionally set a fallback image or show an error state
                  }}
                />

                {/* 悬浮工具栏 */}
                {isHovered && (
                  <div className="absolute inset-0 flex items-center justify-center bg-black/20 backdrop-blur-sm transition-all duration-200">
                    <div className="flex gap-2">
                      <Button
                        size="sm"
                        variant="secondary"
                        className="h-8 px-3 text-xs shadow-lg"
                        onClick={handleEditButtonClick}
                      >
                        <Edit2 className="mr-1 h-3 w-3" />
                        Edit
                      </Button>
                      <Button
                        size="sm"
                        variant="destructive"
                        className="h-8 px-3 text-xs shadow-lg"
                        onClick={handleDeleteButtonClick}
                      >
                        <Trash2 className="mr-1 h-3 w-3" />
                        Delete
                      </Button>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Image Editor Sheet - 只在非只读模式下渲染 */}
      {!isReadOnlyMode && (
        <PresentationImageEditor
          open={isSheetOpen}
          onOpenChange={setIsSheetOpen}
          imageUrl={imageUrl ?? image.url}
          prompt={image.query}
          isGenerating={isGenerating}
          error={error}
          onRegenerateWithSamePrompt={() => {
            if (image.query) {
              void generateImage(image.query);
            }
          }}
          onGenerateWithNewPrompt={(newPrompt) => {
            void generateImage(newPrompt);
          }}
          onImageSelect={(selectedImageUrl) => {
            setImageUrl(selectedImageUrl);
            // Update the slide with the new image URL
            const { slides } = usePresentationState.getState();
            const updatedSlides = slides.map((slide, index) => {
              if (index === slideIndex && slide.rootImage) {
                return {
                  ...slide,
                  rootImage: {
                    ...slide.rootImage,
                    url: selectedImageUrl,
                  },
                };
              }
              return slide;
            });
            setSlides(updatedSlides);
            void saveImmediately();
          }}
        />
      )}
    </>
  );
}
