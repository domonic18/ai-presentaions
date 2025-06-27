"use client";

import { JSONContent } from "@tiptap/react";
import React, { useCallback, useEffect, useRef, useState } from "react";
import useDebounce from "../../hooks/useDebounce";
import EditorToolbar from "./EditorToolbar";
import TiptapEditor, { TiptapEditorRef } from "./TiptapEditor";

interface SlideData {
  id: string;
  slide_index: number;
  layout_type: number;
  content: JSONContent;
  styles: Record<string, unknown>;
}

interface SlideEditorProps {
  slide: SlideData | null;
  onContentChange?: (slideId: string, content: JSONContent) => void;
  isLoading?: boolean;
  className?: string;
}

const SlideEditor: React.FC<SlideEditorProps> = ({
  slide,
  onContentChange,
  isLoading = false,
  className = "",
}) => {
  const editorRef = useRef<TiptapEditorRef>(null);
  const [currentContent, setCurrentContent] = useState<JSONContent | null>(
    null
  );
  const [isFocused, setIsFocused] = useState(false);

  // 防抖的内容更新
  const debouncedContent = useDebounce(currentContent, 1000);

  // 当幻灯片切换时，更新编辑器内容
  useEffect(() => {
    if (slide && editorRef.current) {
      const editor = editorRef.current.getEditor();
      if (editor) {
        const currentEditorContent = editor.getJSON();
        // 避免不必要的更新
        if (
          JSON.stringify(currentEditorContent) !== JSON.stringify(slide.content)
        ) {
          editorRef.current.setContent(slide.content);
          setCurrentContent(slide.content);
        }
      }
    }
  }, [slide?.id, slide?.content]);

  // 防抖保存内容
  useEffect(() => {
    if (debouncedContent && slide && onContentChange) {
      // 只有当内容真正变化时才调用回调
      if (JSON.stringify(debouncedContent) !== JSON.stringify(slide.content)) {
        onContentChange(slide.id, debouncedContent);
      }
    }
  }, [debouncedContent, slide?.id, slide?.content, onContentChange]);

  // 处理内容更新
  const handleContentUpdate = useCallback((content: JSONContent) => {
    setCurrentContent(content);
  }, []);

  // 处理编辑器聚焦
  const handleEditorFocus = useCallback(() => {
    setIsFocused(true);
  }, []);

  // 处理编辑器失焦
  const handleEditorBlur = useCallback(() => {
    setIsFocused(false);
  }, []);

  // 获取编辑器实例（供工具栏使用）
  const getEditor = () => {
    return editorRef.current?.getEditor() || null;
  };

  if (isLoading) {
    return (
      <div className={`slide-editor ${className}`}>
        <div className="animate-pulse space-y-4">
          <div className="h-16 bg-gray-200 rounded"></div>
          <div className="h-64 bg-gray-200 rounded"></div>
        </div>
      </div>
    );
  }

  if (!slide) {
    return (
      <div className={`slide-editor ${className}`}>
        <div className="flex items-center justify-center h-64 bg-gray-50 rounded-lg border-2 border-dashed border-gray-300">
          <div className="text-center">
            <p className="text-gray-500 text-lg mb-2">请选择要编辑的幻灯片</p>
            <p className="text-gray-400 text-sm">
              在左侧选择一个幻灯片开始编辑
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className={`slide-editor ${className}`}>
      {/* 编辑器工具栏 */}
      <EditorToolbar editor={getEditor()} />

      {/* 编辑器主体 */}
      <div
        className={`
        slide-editor-main
        ${isFocused ? "ring-2 ring-blue-500 ring-opacity-50" : ""}
        transition-all duration-200
      `}
      >
        <TiptapEditor
          ref={editorRef}
          content={slide.content}
          placeholder={`编辑幻灯片 ${slide.slide_index + 1} 的内容...`}
          onUpdate={handleContentUpdate}
          onFocus={handleEditorFocus}
          onBlur={handleEditorBlur}
          className="slide-editor-content"
        />
      </div>

      {/* 编辑器状态信息 */}
      <div className="slide-editor-footer p-3 bg-gray-50 border-t border-gray-200">
        <div className="flex justify-between items-center text-xs text-gray-500">
          <div>
            <span>幻灯片 {slide.slide_index + 1}</span>
            <span className="mx-2">•</span>
            <span>布局类型 {slide.layout_type}</span>
          </div>
          <div className="flex items-center gap-4">
            {currentContent !== slide.content && (
              <span className="text-yellow-600 flex items-center gap-1">
                <div className="w-2 h-2 bg-yellow-500 rounded-full animate-pulse"></div>
                正在保存...
              </span>
            )}
            <span>ID: {slide.id.slice(0, 8)}...</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SlideEditor;
