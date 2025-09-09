"use client";

import { Editor } from "@/components/text-editor/plate-ui/editor";
import { withPlaceholders } from "@/components/text-editor/plate-ui/placeholder";
import { cn, withProps } from "@udecode/cn";
import {
  BoldPlugin,
  ItalicPlugin,
  StrikethroughPlugin,
  UnderlinePlugin,
} from "@udecode/plate-basic-marks/react";
import { type Value } from "@udecode/plate-common";
import {
  createPlateEditor,
  ParagraphPlugin,
  Plate,
} from "@udecode/plate-common/react";
import { HEADING_KEYS } from "@udecode/plate-heading";
import { ImagePlugin } from "@udecode/plate-media/react";
import debounce from "lodash.debounce";
import React, { useEffect, useMemo, useRef } from "react";
import { PresentationFloatingToolbar } from "./presentation-floating-toolbar";

import "@/app/presentation.css";
import { BlockSelection } from "@/components/text-editor/plate-ui/block-selection";
import { BlockquoteElement } from "@/components/text-editor/plate-ui/blockquote-element";
import { ColumnElement } from "@/components/text-editor/plate-ui/column-element";
import { ColumnGroupElement } from "@/components/text-editor/plate-ui/column-group-element";
import { FontLoader } from "@/components/text-editor/plate-ui/font-loader";
import ImageGenerationModel from "@/components/text-editor/plate-ui/image-generation-model";
import { SlashInputElement } from "@/components/text-editor/plate-ui/slash-input-element";
import { basicNodesPlugins } from "@/components/text-editor/plugins/basic-nodes-plugins";
import { TooltipProvider } from "@/components/ui/tooltip";
import { BlockquotePlugin } from "@udecode/plate-block-quote/react";
import { ColumnItemPlugin, ColumnPlugin } from "@udecode/plate-layout/react";
import { BlockSelectionPlugin } from "@udecode/plate-selection/react";
import { SlashInputPlugin } from "@udecode/plate-slash-command/react";
import { type PlateSlide } from "../utils/parser";
import LayoutImageDrop from "./dnd/components/LayoutImageDrop";
import {
  PresentationHeadingElement,
  PresentationImageElement,
  PresentationParagraphElement,
} from "./native-elements/index";
import { PresentationLeafElement } from "./native-elements/presentation-leaf-element";
import RootImage from "./native-elements/root-image";
import { presentationPlugins } from "./plugins";

import "@/components/ui/font-picker.css";
import { usePresentationState } from "@/states/presentation-state";
import "react-fontpicker-ts/dist/index.css";
const createEditor = () => {
  const editor = createPlateEditor({
    plugins: [...basicNodesPlugins, ...presentationPlugins],
    override: {
      components: withPlaceholders({
        [ParagraphPlugin.key]: withProps(PresentationParagraphElement, {}),
        [HEADING_KEYS.h1]: withProps(PresentationHeadingElement, {
          as: "h1",
        }),
        [HEADING_KEYS.h2]: withProps(PresentationHeadingElement, {
          as: "h2",
        }),
        [HEADING_KEYS.h3]: withProps(PresentationHeadingElement, {
          as: "h3",
        }),
        [HEADING_KEYS.h4]: withProps(PresentationHeadingElement, {
          as: "h4",
        }),
        [HEADING_KEYS.h5]: withProps(PresentationHeadingElement, {
          as: "h5",
        }),
        [HEADING_KEYS.h6]: withProps(PresentationHeadingElement, {
          as: "h6",
        }),
        [ImagePlugin.key]: withProps(PresentationImageElement, {
          className: "align-middle",
        }),
        [ColumnPlugin.key]: withProps(ColumnGroupElement, {
          className: "flex flex-row gap-4 w-full [&_>_div]:w-full",
        }),
        [ColumnItemPlugin.key]: withProps(ColumnElement, {
          className: "flex-1 flex-row size-full gap-4",
        }),
        [BlockquotePlugin.key]: withProps(BlockquoteElement, {
          className: "pl-4 border-l-2 italic",
        }),
        [BlockSelectionPlugin.key]: BlockSelection,
        [BoldPlugin.key]: withProps(PresentationLeafElement, { as: "strong" }),
        [ItalicPlugin.key]: withProps(PresentationLeafElement, { as: "em" }),
        [UnderlinePlugin.key]: withProps(PresentationLeafElement, { as: "u" }),
        [StrikethroughPlugin.key]: withProps(PresentationLeafElement, { as: "s" }),
        [SlashInputPlugin.key]: SlashInputElement,
      }),
    },
  });

  return editor;
};

export type PresentationEditor = ReturnType<typeof createEditor>;

interface PresentationEditorProps {
  initialContent?: PlateSlide;
  onChange?: (value: Value, index: number) => void;
  className?: string;
  id?: string;
  autoFocus?: boolean;
  slideIndex: number;
  isGenerating: boolean;
  readOnly?: boolean;
  isPreview?: boolean;
}
// Use React.memo with a custom comparison function to prevent unnecessary re-renders
const PresentationEditor = React.memo(
  ({
    initialContent,
    onChange,
    className,
    id,
    autoFocus = true,
    slideIndex,
    isGenerating = false,
    readOnly = false,
    isPreview = false,
  }: PresentationEditorProps) => {
    const { isPresenting } = usePresentationState();
    // Create a unique editor instance with stable ID
    const editor = useMemo(() => {
      const newEditor = createEditor();
      // Ensure unique editor ID to prevent conflicts
      if (!newEditor.id) {
        newEditor.id = `editor-${slideIndex}-${Math.random().toString(36).substring(2, 9)}`;
      }
      return newEditor;
    }, [slideIndex]);

    useEffect(() => {
      if (initialContent) {
        setTimeout(() => {
          editor.tf.setValue(initialContent.content);
        }, 0);
      }
    }, []);

    useEffect(() => {
      if (isGenerating) {
        setTimeout(() => {
          editor.tf.setValue(initialContent?.content);
        }, 0);
      }
    }, [initialContent, isGenerating]);
    // Ensure incremental refresh during streaming or read-only/preview
    useEffect(() => {
      if (!initialContent) return;
      if (isGenerating || readOnly || isPreview) {
        const id = setTimeout(() => {
          editor.tf.setValue(initialContent.content);
        }, 0);
        return () => clearTimeout(id);
      }
    }, [initialContent, isGenerating, readOnly, isPreview]);

    const debouncedOnChange = useRef(
      debounce(
        (value: Value, index: number) => {
          onChange?.(value, index);
        },
        100,
        { maxWait: 200 }
      )
    ).current;

    // Cleanup debounce on unmount
    useEffect(() => {
      return () => {
        debouncedOnChange.cancel();
      };
    }, [debouncedOnChange]);

    // Stable check for showing floating toolbar
    const shouldShowFloatingToolbar = useMemo(() => {
      return !readOnly && !isPresenting && !isGenerating;
    }, [readOnly, isPresenting, isGenerating]);

    return (
      <TooltipProvider>
        <div
          className={cn(
            "flex min-h-[500px]",
            "overflow-hidden p-0",
            "relative text-foreground",
            "focus-within:ring-2 focus-within:ring-primary focus-within:ring-opacity-50",
            className,
            initialContent?.layoutType === "right" && "flex-row",
            initialContent?.layoutType === "vertical" && "flex-col-reverse",
            initialContent?.layoutType === "left" && "flex-row-reverse",
            "presentation-slide"
          )}
          style={{
            borderRadius: "var(--presentation-border-radius, 0.5rem)",
            backgroundColor: initialContent?.bgColor,
            ...(initialContent?.bgImage && {
              backgroundImage: `url(${initialContent.bgImage})`,
              backgroundSize: "cover",
              backgroundPosition: "center",
              backgroundRepeat: "no-repeat",
            }),
          }}
          ref={(el) => {
            if (el && initialContent?.bgColor) {
              console.log("🖼️ [DEBUG] PresentationEditor rendered:", {
                slideId: initialContent.id,
                bgColor: initialContent.bgColor,
                bgImage: initialContent.bgImage,
                appliedStyles: el.style.backgroundColor,
                computedStyles: window.getComputedStyle(el).backgroundColor
              });
            }
          }}
          data-is-presenting={readOnly ? "true" : "false"}
          data-slide-content="true"
        >
          <FontLoader editor={editor} />

          <Plate
            editor={editor}
            onValueChange={({ value }) => {
              if (readOnly || isGenerating || isPresenting) return;

              debouncedOnChange(value, slideIndex);
            }}
            readOnly={isGenerating || readOnly}
          >
            {!readOnly && (
              <LayoutImageDrop slideIndex={slideIndex}></LayoutImageDrop>
            )}
            <Editor
              className={cn(
                className,
                "flex flex-col border-none !bg-transparent py-8 outline-none min-h-full",
                initialContent?.alignment === "start" && "justify-start",
                initialContent?.alignment === "center" && "justify-center",
                initialContent?.alignment === "end" && "justify-end"
              )}
              id={id}
              autoFocus={autoFocus && !readOnly}
              variant="ghost"
              size="md"
              readOnly={isPreview || isGenerating || readOnly}
            />

            {shouldShowFloatingToolbar && <PresentationFloatingToolbar />}

            {initialContent?.rootImage &&
              initialContent.layoutType !== undefined && (
                <RootImage
                  image={initialContent.rootImage}
                  slideIndex={slideIndex}
                  layoutType={initialContent.layoutType}
                  shouldGenerate={!isPreview}
                />
              )}
            {!readOnly && <ImageGenerationModel></ImageGenerationModel>}
          </Plate>
        </div>
      </TooltipProvider>
    );
  }
);

PresentationEditor.displayName = "PresentationEditor";

export default PresentationEditor;
