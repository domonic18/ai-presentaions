"use client";

import { Editor } from "@tiptap/react";
import {
  Bold,
  Heading1,
  Heading2,
  Heading3,
  Italic,
  List,
  ListOrdered,
  Palette,
  Quote,
  Redo,
  Strikethrough,
  Type,
  Underline,
  Undo,
} from "lucide-react";
import React from "react";

interface EditorToolbarProps {
  editor: Editor | null;
}

const EditorToolbar: React.FC<EditorToolbarProps> = ({ editor }) => {
  if (!editor) {
    return null;
  }

  const ToolbarButton: React.FC<{
    onClick: () => void;
    isActive?: boolean;
    icon: React.ReactNode;
    title: string;
    disabled?: boolean;
  }> = ({ onClick, isActive, icon, title, disabled }) => (
    <button
      onClick={onClick}
      disabled={disabled}
      title={title}
      className={`
        p-2 rounded-md border transition-all duration-200
        ${
          isActive
            ? "bg-blue-600 text-white border-blue-600"
            : "bg-white text-gray-700 border-gray-300 hover:bg-gray-50 hover:border-gray-400"
        }
        ${disabled ? "opacity-50 cursor-not-allowed" : "cursor-pointer"}
        flex items-center justify-center
      `}
    >
      {icon}
    </button>
  );

  return (
    <div className="editor-toolbar border-b border-gray-200 p-3 flex flex-wrap gap-2 bg-gray-50">
      {/* 文本格式 */}
      <div className="flex gap-1">
        <ToolbarButton
          onClick={() => editor.chain().focus().toggleBold().run()}
          isActive={editor.isActive("bold")}
          icon={<Bold size={16} />}
          title="加粗"
        />
        <ToolbarButton
          onClick={() => editor.chain().focus().toggleItalic().run()}
          isActive={editor.isActive("italic")}
          icon={<Italic size={16} />}
          title="斜体"
        />
        <ToolbarButton
          onClick={() => editor.chain().focus().toggleUnderline().run()}
          isActive={editor.isActive("underline")}
          icon={<Underline size={16} />}
          title="下划线"
        />
        <ToolbarButton
          onClick={() => editor.chain().focus().toggleStrike().run()}
          isActive={editor.isActive("strike")}
          icon={<Strikethrough size={16} />}
          title="删除线"
        />
      </div>

      <div className="w-px h-6 bg-gray-300" />

      {/* 标题 */}
      <div className="flex gap-1">
        <ToolbarButton
          onClick={() =>
            editor.chain().focus().toggleHeading({ level: 1 }).run()
          }
          isActive={editor.isActive("heading", { level: 1 })}
          icon={<Heading1 size={16} />}
          title="一级标题"
        />
        <ToolbarButton
          onClick={() =>
            editor.chain().focus().toggleHeading({ level: 2 }).run()
          }
          isActive={editor.isActive("heading", { level: 2 })}
          icon={<Heading2 size={16} />}
          title="二级标题"
        />
        <ToolbarButton
          onClick={() =>
            editor.chain().focus().toggleHeading({ level: 3 }).run()
          }
          isActive={editor.isActive("heading", { level: 3 })}
          icon={<Heading3 size={16} />}
          title="三级标题"
        />
        <ToolbarButton
          onClick={() => editor.chain().focus().setParagraph().run()}
          isActive={editor.isActive("paragraph")}
          icon={<Type size={16} />}
          title="正文"
        />
      </div>

      <div className="w-px h-6 bg-gray-300" />

      {/* 列表 */}
      <div className="flex gap-1">
        <ToolbarButton
          onClick={() => editor.chain().focus().toggleBulletList().run()}
          isActive={editor.isActive("bulletList")}
          icon={<List size={16} />}
          title="无序列表"
        />
        <ToolbarButton
          onClick={() => editor.chain().focus().toggleOrderedList().run()}
          isActive={editor.isActive("orderedList")}
          icon={<ListOrdered size={16} />}
          title="有序列表"
        />
        <ToolbarButton
          onClick={() => editor.chain().focus().toggleBlockquote().run()}
          isActive={editor.isActive("blockquote")}
          icon={<Quote size={16} />}
          title="引用"
        />
      </div>

      <div className="w-px h-6 bg-gray-300" />

      {/* 文本颜色 */}
      <div className="flex gap-1">
        <div className="relative">
          <ToolbarButton
            onClick={() => {
              // 简单的颜色选择，实际项目中可以使用颜色选择器
              const color = prompt("请输入颜色值 (如: #ff0000 或 red):");
              if (color) {
                editor.chain().focus().setColor(color).run();
              }
            }}
            icon={<Palette size={16} />}
            title="文字颜色"
          />
        </div>
      </div>

      <div className="w-px h-6 bg-gray-300" />

      {/* 撤销重做 */}
      <div className="flex gap-1">
        <ToolbarButton
          onClick={() => editor.chain().focus().undo().run()}
          disabled={!editor.can().undo()}
          icon={<Undo size={16} />}
          title="撤销"
        />
        <ToolbarButton
          onClick={() => editor.chain().focus().redo().run()}
          disabled={!editor.can().redo()}
          icon={<Redo size={16} />}
          title="重做"
        />
      </div>

      <div className="ml-auto flex items-center">
        <span className="text-xs text-gray-500">
          {editor.storage.characterCount?.characters?.() || 0} 字符
        </span>
      </div>
    </div>
  );
};

export default EditorToolbar;
