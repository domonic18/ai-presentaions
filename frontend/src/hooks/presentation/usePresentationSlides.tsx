"use client";

import { type PlateSlide } from "@/components/presentation/utils/parser";
import { usePresentationState } from "@/states/presentation-state";
import {
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
  type DragEndEvent,
} from "@dnd-kit/core";
import { arrayMove, sortableKeyboardCoordinates } from "@dnd-kit/sortable";
import { nanoid } from "nanoid";
import { useCallback, useMemo } from "react";

interface SlideWithId extends PlateSlide {
  id: string;
}

export function usePresentationSlides() {
  const { slides, setSlides, isPresenting } = usePresentationState();

  // Configure DnD sensors
  const sensors = useSensors(
    useSensor(PointerSensor, {
      activationConstraint: {
        distance: 8, // 8px
      },
    }),
    useSensor(KeyboardSensor, {
      coordinateGetter: sortableKeyboardCoordinates,
    })
  );

  // Ensure all slides have IDs
  const items = useMemo(() => {
    // 确保每个 slide 都有稳定且唯一的 id
    const seen = new Set<string>();
    return slides.map((slide, idx) => {
      let id = slide?.id || "";
      if (!id) {
        id = nanoid();
      }
      // 如果发生重复，附加索引后缀保证唯一
      if (seen.has(id)) {
        id = `${id}-${idx}`;
      }
      seen.add(id);
      return { ...slide, id };
    });
  }, [slides]);

  // Handle drag end
  const handleDragEnd = useCallback(
    (event: DragEndEvent) => {
      if (isPresenting) return; // Prevent drag when presenting

      const { active, over } = event;

      if (over && active.id !== over.id) {
        const oldIndex = items.findIndex(
          (item: SlideWithId) => item.id === active.id
        );
        const newIndex = items.findIndex(
          (item: SlideWithId) => item.id === over.id
        );
        const newArray = arrayMove(items, oldIndex, newIndex);
        setSlides([...newArray]);
      }
    },
    [items, isPresenting, setSlides]
  );

  // Scroll to a slide by index
  const scrollToSlide = useCallback((index: number) => {
    // Target the slide wrapper instead of slide container
    const slideElement = document.querySelector(`.slide-wrapper-${index}`);

    if (slideElement) {
      // Find the scrollable container
      const scrollContainer = document.querySelector(".presentation-slides");

      if (scrollContainer) {
        // Calculate the scroll position
        scrollContainer.scrollTo({
          top: (slideElement as HTMLElement).offsetTop - 30, // Add a small offset for better visibility
          behavior: "smooth",
        });

        setTimeout(() => {
          // Focus the editor after scrolling
          // Try to find and focus the editor within the slide container
          const editorElement = slideElement.querySelector(
            "[contenteditable=true]"
          );
          if (editorElement instanceof HTMLElement) {
            editorElement.focus();
          }
        }, 500);
      }
    }
  }, []);

  return {
    items,
    sensors,
    isPresenting,
    handleDragEnd,
    scrollToSlide,
  };
}
