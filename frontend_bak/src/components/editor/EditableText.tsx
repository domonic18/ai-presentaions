"use client";

import Underline from "@tiptap/extension-underline";
import { BubbleMenu, EditorContent, useEditor } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import {
  Bold,
  Code,
  Italic,
  Strikethrough,
  Underline as UnderlineIcon,
} from "lucide-react";
import React, { useEffect, useRef, useState } from "react";

interface EditableTextProps {
  slideIndex: number;
  elementId: string;
  type:
    | "title"
    | "heading"
    | "description"
    | "description-body"
    | "heading-description"
    | "info-heading"
    | "info-description";
  content: string;
  isAlingCenter?: boolean;
  onUpdate?: (content: string) => void;
  className?: string;
}

const EditableText: React.FC<EditableTextProps> = ({
  slideIndex,
  elementId,
  type,
  content,
  isAlingCenter = false,
  onUpdate,
  className = "",
}) => {
  const [isEditing, setIsEditing] = useState(false);
  const editorRef = useRef<HTMLDivElement>(null);

  const getTextStyle = () => {
    const baseStyle = "outline-none transition-all duration-200 w-full";
    const alignStyle = isAlingCenter ? "text-center" : "text-left";

    switch (type) {
      case "title":
        return `${baseStyle} ${alignStyle} slide-title text-xl sm:text-2xl lg:text-[40px] leading-[36px] lg:leading-[48px] font-bold text-gray-900`;
      case "heading":
      case "info-heading":
        return `${baseStyle} ${alignStyle} slide-heading text-base sm:text-lg lg:text-[24px] leading-[26px] lg:leading-[32px] font-bold text-gray-900`;
      case "description":
      case "info-description":
      case "description-body":
      case "heading-description":
        return `${baseStyle} ${alignStyle} slide-description text-sm sm:text-base lg:text-[20px] leading-[20px] lg:leading-[30px] font-normal text-gray-800`;
      default:
        return `${baseStyle} ${alignStyle} slide-description text-sm sm:text-base lg:text-[20px] leading-[20px] lg:leading-[30px] font-normal text-gray-800`;
    }
  };

  const editor = useEditor({
    extensions: [StarterKit, Underline],
    content: content,
    editorProps: {
      attributes: {
        class: `${getTextStyle()} ${className}`,
        "data-slide-element": "true",
        "data-slide-index": slideIndex.toString(),
        "data-element-type": "text",
        "data-element-id": elementId,
        "data-text-type": type,
      },
    },
    onUpdate: ({ editor }) => {
      const markdown = editor.getHTML();
      if (onUpdate) {
        onUpdate(markdown);
      }
    },
    onFocus: () => {
      setIsEditing(true);
    },
    onBlur: () => {
      setIsEditing(false);
    },
    immediatelyRender: false,
  });

  useEffect(() => {
    if (editor && content !== editor.getHTML()) {
      editor.commands.setContent(content);
    }
  }, [content, editor]);

  if (!editor) {
    return <div className={getTextStyle()}>{content || "点击编辑..."}</div>;
  }

  return (
    <div className="relative group">
      {/* 悬停时显示编辑边框 */}
      {!isEditing && (
        <div className="absolute -inset-1 border-2 border-blue-500 rounded opacity-0 group-hover:opacity-50 transition-opacity pointer-events-none" />
      )}

      {/* 气泡菜单 */}
      <BubbleMenu editor={editor} tippyOptions={{ duration: 100 }}>
        <div className="flex bg-white rounded-lg shadow-lg p-2 gap-1 border">
          <button
            onClick={() => editor.chain().focus().toggleBold().run()}
            className={`p-1 rounded hover:bg-gray-100 ${
              editor.isActive("bold") ? "bg-gray-200" : ""
            }`}
            title="粗体"
          >
            <Bold className="h-4 w-4" />
          </button>
          <button
            onClick={() => editor.chain().focus().toggleItalic().run()}
            className={`p-1 rounded hover:bg-gray-100 ${
              editor.isActive("italic") ? "bg-gray-200" : ""
            }`}
            title="斜体"
          >
            <Italic className="h-4 w-4" />
          </button>
          <button
            onClick={() => editor.chain().focus().toggleUnderline().run()}
            className={`p-1 rounded hover:bg-gray-100 ${
              editor.isActive("underline") ? "bg-gray-200" : ""
            }`}
            title="下划线"
          >
            <UnderlineIcon className="h-4 w-4" />
          </button>
          <button
            onClick={() => editor.chain().focus().toggleStrike().run()}
            className={`p-1 rounded hover:bg-gray-100 ${
              editor.isActive("strike") ? "bg-gray-200" : ""
            }`}
            title="删除线"
          >
            <Strikethrough className="h-4 w-4" />
          </button>
          <button
            onClick={() => editor.chain().focus().toggleCode().run()}
            className={`p-1 rounded hover:bg-gray-100 ${
              editor.isActive("code") ? "bg-gray-200" : ""
            }`}
            title="代码"
          >
            <Code className="h-4 w-4" />
          </button>
        </div>
      </BubbleMenu>

      <EditorContent
        ref={editorRef}
        editor={editor}
        className={`min-w-[100px] w-full ${
          !editor.getText() ? "hover:outline hover:outline-gray-400" : ""
        }`}
      />
    </div>
  );
};

export default EditableText;
