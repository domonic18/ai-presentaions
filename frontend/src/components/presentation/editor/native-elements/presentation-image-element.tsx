"use client";

// import { generateImageAction } from "@/app/_actions/image/generate";
import { MediaPopover } from "@/components/text-editor/plate-ui/media-popover";
import { PlateElement } from "@/components/text-editor/plate-ui/plate-element";
import {
  Resizable,
  ResizeHandle,
  mediaResizeHandleVariants,
} from "@/components/text-editor/plate-ui/resizable";
import { Button } from "@/components/ui/button";
import { Spinner } from "@/components/ui/spinner";
import { useDebouncedSave } from "@/hooks/presentation/useDebouncedSave";
import { usePresentationState } from "@/states/presentation-state";
import { cn, withRef } from "@udecode/cn";
import { setNode, useEditorRef, withHOC } from "@udecode/plate-common/react";
import { type TImageElement } from "@udecode/plate-media";
import { Image, ImagePlugin, useMediaState } from "@udecode/plate-media/react";
import { ResizableProvider } from "@udecode/plate-resizable";
import { Edit2 } from "lucide-react";
import React, { useEffect, useRef, useState } from "react";
import { useDraggable } from "../dnd/hooks/useDraggable";
import { PresentationImageEditor } from "./presentation-image-editor";

export interface PresentationImageElementProps {
  className?: string;
  children?: React.ReactNode;
  nodeProps?: Record<string, unknown>;
  element: TImageElement & {
    query?: string;
  };
}

export const PresentationImageElement = withHOC(
  ResizableProvider,
  withRef<typeof PlateElement, PresentationImageElementProps>(
    ({ children, className, nodeProps, ...props }, ref) => {
      const { align = "center", focused, readOnly, selected } = useMediaState();
      const { isDragging, handleRef } = useDraggable({
        element: props.element,
      });
      const imageRef = useRef<HTMLDivElement | null>(null);
      const editor = useEditorRef();
      const { saveImmediately } = useDebouncedSave();
      const [isSheetOpen, setIsSheetOpen] = useState(false);
      const [isGenerating, setIsGenerating] = useState(false);
      const [error, setError] = useState<string | undefined>(undefined);
      const [imageUrl, setImageUrl] = useState<string | undefined>(
        props.element.url
      );
      const [isHovered, setIsHovered] = useState(false);
      const { imageModel } = usePresentationState();
      const hasHandledGenerationRef = useRef(false);

      // 检查是否为只读模式
      const isReadOnlyMode = (() => {
        if (typeof window !== "undefined") {
          return window.location.pathname.includes("/shared/");
        }
        return false;
      })();

      const generateImage = async (prompt: string) => {
        const container = document.querySelector(".presentation-slides");
        const isEditorReadOnly = !container?.contains(imageRef?.current);
        // Prevent image generation in read-only mode
        console.log(isEditorReadOnly, hasHandledGenerationRef.current);
        if (isEditorReadOnly || isReadOnlyMode) {
          return;
        }
        setIsGenerating(true);
        setError(undefined);
        try {
          hasHandledGenerationRef.current = true;
          const result = await generateImageAction(prompt, imageModel);
          if (result.success && result.image?.url) {
            const newImageUrl = result.image.url;
            setImageUrl(newImageUrl);

            // Update the element's URL and query in the editor
            setNode(editor, props.element, {
              url: newImageUrl,
              query: prompt,
            });

            // Force an immediate save to ensure the image URL is persisted
            setTimeout(() => {
              void saveImmediately();
            }, 500);
          }
        } catch (error) {
          console.error("Error generating image:", error);
          setError("Failed to generate image. Please try again.");
        } finally {
          setIsGenerating(false);
        }
      };

      // Generate image if query is provided but no URL exists
      // 注释掉前端自动生成逻辑，图片生成完全由后端SSE流控制
      // useEffect(() => {
      //   // Skip if in read-only mode, we've already handled this element, or if there's no query or if URL already exists
      //   if (
      //     hasHandledGenerationRef.current ||
      //     !props.element.query ||
      //     props.element.url ||
      //     imageUrl ||
      //     isReadOnlyMode
      //   ) {
      //     return;
      //   }

      //   // Use the same generateImage function we defined above
      //   if (props.element.query) {
      //     void generateImage(props.element.query);
      //   }
      // }, [
      //   props.element.query,
      //   props.element.url,
      //   imageUrl,
      //   props.element.setNodeValue,
      // ]);

      const handleImageDoubleClick = () => {
        // 在编辑模式且非只读状态下才打开图片编辑器
        if (!readOnly && !isReadOnlyMode) {
          setIsSheetOpen(true);
        }
      };

      const handleEditButtonClick = (e: React.MouseEvent) => {
        e.stopPropagation();
        e.preventDefault();
        setIsSheetOpen(true);
      };

      return (
        <>
          <MediaPopover plugin={ImagePlugin}>
            <PlateElement
              ref={ref}
              className={cn(className, "py-2.5")}
              {...props}
            >
              <div className="group relative m-0" contentEditable={false}>
                <Resizable
                  align={align}
                  options={{
                    align,
                    readOnly,
                  }}
                >
                  <ResizeHandle
                    className={mediaResizeHandleVariants({
                      direction: "left",
                    })}
                    options={{ direction: "left" }}
                  />
                  {isGenerating ? (
                    <div className="flex h-60 items-center justify-center bg-muted/30 p-4">
                      <div className="flex flex-col items-center gap-2">
                        <Spinner className="h-8 w-8" />
                        <p className="text-sm text-muted-foreground">
                          Generating image...
                        </p>
                      </div>
                    </div>
                  ) : (
                    <div
                      className="presentation-image-container relative"
                      onDoubleClick={handleImageDoubleClick}
                      onMouseEnter={() => setIsHovered(true)}
                      onMouseLeave={() => setIsHovered(false)}
                    >
                      <Image
                        ref={handleRef}
                        className={cn(
                          "presentation-image",
                          "cursor-pointer",
                          focused &&
                            selected &&
                            "ring-2 ring-ring ring-offset-2",
                          isDragging && "opacity-50"
                        )}
                        alt={props.element.query ?? ""}
                        src={imageUrl}
                        onError={(e) => {
                          console.error(
                            "Presentation image failed to load:",
                            e,
                            imageUrl
                          );
                        }}
                        {...nodeProps}
                      />

                      {/* 悬浮工具栏 */}
                      {!readOnly && !isReadOnlyMode && isHovered && (
                        <div className="absolute inset-0 flex items-center justify-center bg-black/20 backdrop-blur-sm transition-all duration-200">
                          <div className="flex gap-2">
                            <Button
                              size="sm"
                              variant="secondary"
                              className="h-8 px-3 text-xs shadow-lg"
                              onClick={handleEditButtonClick}
                            >
                              <Edit2 className="mr-1 h-3 w-3" />
                              Edit Image
                            </Button>
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                  <ResizeHandle
                    className={mediaResizeHandleVariants({
                      direction: "right",
                    })}
                    options={{ direction: "right" }}
                  />
                  {children}
                </Resizable>
              </div>
            </PlateElement>
          </MediaPopover>

          {/* Image Editor Sheet */}
          {!isReadOnlyMode && (
            <PresentationImageEditor
              open={isSheetOpen}
              onOpenChange={setIsSheetOpen}
              imageUrl={imageUrl}
              prompt={props.element.query}
              isGenerating={isGenerating}
              error={error}
              onRegenerateWithSamePrompt={() => {
                if (props.element.query) {
                  void generateImageAction(props.element.query, imageModel, 1024, 1024, false);
                }
              }}
              onGenerateWithNewPrompt={(newPrompt) => {
                void generateImageAction(newPrompt, imageModel, 1024, 1024, false);
              }}
              onImageSelect={(selectedImageUrl) => {
                setImageUrl(selectedImageUrl);
                // Update the element's URL in the editor
                setNode(editor, props.element, { url: selectedImageUrl });
                saveImmediately();
              }}
            />
          )}
        </>
      );
    }
  )
);
