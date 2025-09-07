"use client";

import { usePresentationSlides } from "@/hooks/presentation/usePresentationSlides";
import { useSlideChangeWatcher } from "@/hooks/presentation/useSlideChangeWatcher";
import { cn } from "@/lib/utils";
import { usePresentationState } from "@/states/presentation-state";
import { DndContext, closestCenter } from "@dnd-kit/core";
import {
  SortableContext,
  verticalListSortingStrategy,
} from "@dnd-kit/sortable";
import { type TElement } from "@udecode/plate-common";
import { useEffect } from "react";
import { DndProvider } from "react-dnd";
import { HTML5Backend } from "react-dnd-html5-backend";
import PresentationEditor from "../editor/presentation-editor";
import { SlideContainer } from "./SlideContainer";
import { SlidePreviewRenderer } from "./SlidePreviewRenderer";
import { SlideSkeleton } from "./SlideSkeleton";

interface PresentationSlidesViewProps {
  handleSlideChange: (value: TElement[], index: number) => void;
  isGeneratingPresentation: boolean;
}

export const PresentationSlidesView = ({
  handleSlideChange,
  isGeneratingPresentation,
}: PresentationSlidesViewProps) => {
  const {
    currentSlideIndex,
    isPresenting,
    nextSlide,
    previousSlide,
    setShouldShowExitHeader,
  } = usePresentationState();
  const { items, sensors, handleDragEnd } = usePresentationSlides();
  // Use the slide change watcher to automatically save changes
  useSlideChangeWatcher({ debounceDelay: 600 });
  // Handle keyboard navigation in presentation mode
  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (!isPresenting) return;
      if (event.key === "ArrowRight" || event.key === "Space") {
        nextSlide();
      } else if (event.key === "ArrowLeft") {
        previousSlide();
      } else if (event.key === "Escape") {
        usePresentationState.getState().setIsPresenting(false);
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [nextSlide, previousSlide, isPresenting]);

  // Handle showing header on mouse move
  useEffect(() => {
    if (!isPresenting) return;

    let lastShowState: boolean | undefined;

    const handleMouseMove = (event: MouseEvent) => {
      const shouldShow = event.clientY < 100;
      // 只在状态需要改变时才更新
      if (lastShowState !== shouldShow) {
        lastShowState = shouldShow;
        setShouldShowExitHeader(shouldShow);
      }
    };

    window.addEventListener("mousemove", handleMouseMove);
    return () => window.removeEventListener("mousemove", handleMouseMove);
  }, [setShouldShowExitHeader, isPresenting]);

  return (
    <DndContext
      sensors={sensors}
      collisionDetection={closestCenter}
      onDragEnd={handleDragEnd}
    >
      <SortableContext items={items} strategy={verticalListSortingStrategy}>
        <DndProvider backend={HTML5Backend}>
          {items.map((slide, index) => (
            <div
              key={slide.id}
              className={`slide-wrapper slide-wrapper-${index} mb-6`}
            >
              <SlideContainer index={index} id={slide.id}>
                <div
                  className={cn(
                    `slide-container-${index}`,
                    isPresenting && "h-screen w-screen"
                  )}
                >
                  {isGeneratingPresentation && (slide.content.length === 0 || slide.id.startsWith('skeleton-')) ? (
                    <SlideSkeleton
                      className={cn(
                        "h-[500px] w-full",
                        isPresenting && "h-screen w-screen"
                      )}
                    />
                  ) : (
                    <PresentationEditor
                      initialContent={slide}
                      className={cn(
                        "h-[500px] rounded-md border overflow-hidden",
                        isPresenting && "h-screen w-screen"
                      )}
                      id={slide.id}
                      autoFocus={index === currentSlideIndex}
                      slideIndex={index}
                      onChange={(value) => handleSlideChange(value, index)}
                      isGenerating={isGeneratingPresentation}
                      readOnly={isPresenting}
                    />
                  )}
                </div>
              </SlideContainer>

              {/* Create preview directly in the markup */}
              <SlidePreviewRenderer slideIndex={index} slideId={slide.id}>
                {isGeneratingPresentation && (slide.content.length === 0 || slide.id.startsWith('skeleton-')) ? (
                  <div className="h-[350px] border">
                    <SlideSkeleton className="h-full w-full" />
                  </div>
                ) : (
                  <PresentationEditor
                    initialContent={slide}
                    className="h-[350px] border overflow-hidden"
                    id={`preview-${slide.id}`}
                    isPreview={true}
                    readOnly={true}
                    slideIndex={index}
                    onChange={() => {
                      // Test
                    }}
                    isGenerating={isGeneratingPresentation}
                  />
                )}
              </SlidePreviewRenderer>
            </div>
          ))}
        </DndProvider>
      </SortableContext>
    </DndContext>
  );
};
