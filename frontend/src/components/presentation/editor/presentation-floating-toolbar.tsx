"use client";

import { FloatingToolbarButtons } from "@/components/text-editor/plate-ui/floating-toolbar-buttons";
import { Toolbar } from "@/components/text-editor/plate-ui/toolbar";
import { cn, withRef } from "@udecode/cn";
import { AIChatPlugin } from "@udecode/plate-ai/react";
import {
  useComposedRef,
  useEditorId,
  useEditorPlugin,
} from "@udecode/plate-common/react";
import {
  flip,
  offset,
  useFloatingToolbar,
  useFloatingToolbarState,
} from "@udecode/plate-floating";

export const PresentationFloatingToolbar = withRef<typeof Toolbar>(
  ({ children, ...props }, componentRef) => {
    const editorId = useEditorId();
    const { useOption } = useEditorPlugin({ key: "a" });
    const isFloatingLinkOpen = useOption("mode");
    const { useOption: useAiChatOption } = useEditorPlugin(AIChatPlugin);
    const isAIChatOpen = useAiChatOption("open");

    // 使用稳定的状态，避免使用共享的focusedEditorId
    const floatingToolbarState = useFloatingToolbarState({
      editorId,
      // 使用当前编辑器ID作为focusedEditorId，避免多编辑器冲突
      focusedEditorId: editorId,
      hideToolbar: isFloatingLinkOpen ?? isAIChatOpen,
      floatingOptions: {
        middleware: [
          offset(12),
          flip({
            fallbackPlacements: [
              "top-start",
              "top-end",
              "bottom-start",
              "bottom-end",
            ],
            padding: 12,
          }),
        ],
        placement: "top",
      },
    });

    const {
      clickOutsideRef,
      hidden,
      props: rootProps,
      ref: floatingRef,
    } = useFloatingToolbar(floatingToolbarState);

    const ref = useComposedRef<HTMLDivElement>(componentRef, floatingRef);

    if (hidden) return null;

    return (
      <div ref={clickOutsideRef}>
        <Toolbar
          ref={ref}
          className={cn(
            "absolute z-50 overflow-x-auto whitespace-nowrap rounded-md border bg-popover opacity-100 shadow-md scrollbar-hide print:hidden",
            "max-w-[80vw]"
          )}
          {...rootProps}
          {...props}
        >
          {children ?? <FloatingToolbarButtons />}
        </Toolbar>
      </div>
    );
  }
);

PresentationFloatingToolbar.displayName = "PresentationFloatingToolbar";
