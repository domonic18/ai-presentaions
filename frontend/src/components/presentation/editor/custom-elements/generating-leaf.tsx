"use client";

import { useEffect, useMemo, useState } from "react";

import { usePresentationState } from "@/states/presentation-state";
import { withRef } from "@udecode/cn";
import { createSlatePlugin } from "@udecode/plate-common";
import { PlateLeaf } from "@udecode/plate-common/react";

export const GeneratingLeaf = withRef<typeof PlateLeaf>(
  ({ children, ...props }, ref) => {
    const { leaf } = props;
    const { isGeneratingPresentation } = usePresentationState();
    const isGenerating =
      // eslint-disable-next-line @typescript-eslint/no-unsafe-member-access
      isGeneratingPresentation && Boolean(leaf?.generating);

    // 取出该叶子节点文本用于打字机效果
    const fullText: string = useMemo(() => {
      // eslint-disable-next-line @typescript-eslint/no-unsafe-member-access
      return typeof leaf?.text === "string" ? leaf.text : "";
    }, [leaf]);

    const [typedText, setTypedText] = useState<string>("");

    // 当标记为生成中时，按字符逐步展示；否则直接显示完整 children
    useEffect(() => {
      if (!isGenerating || !fullText) {
        setTypedText("");
        return;
      }

      setTypedText("");
      let index = 0;
      let isCancelled = false;

      const step = () => {
        if (isCancelled) return;
        index = Math.min(index + 1, fullText.length);
        setTypedText(fullText.slice(0, index));
        if (index < fullText.length) {
          // 速度：更自然的 12~22ms 之间轻微抖动
          const delay = 12 + Math.floor(Math.random() * 10);
          setTimeout(step, delay);
        }
      };

      const startDelay = 0;
      const id = setTimeout(step, startDelay);
      return () => {
        isCancelled = true;
        clearTimeout(id);
      };
    }, [isGenerating, fullText]);

    return (
      <PlateLeaf ref={ref} {...props}>
        <span className="flex items-end gap-1">
          {isGenerating && fullText ? typedText : children}
          {isGenerating && (
            <div
              style={{
                color: "var(--presentation-text , black) !important",
                backgroundColor: "var(--presentation-text , black) !important",
              }}
              className="animate-blink z-[1000] max-h-8"
            >
              |
            </div>
          )}
        </span>
      </PlateLeaf>
    );
  }
);

/** Enables support for bold formatting */
export const GeneratingPlugin = createSlatePlugin({
  key: "generating",
  node: { isLeaf: true, component: GeneratingLeaf },
});
