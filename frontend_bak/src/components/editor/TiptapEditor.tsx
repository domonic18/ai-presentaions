"use client";

import { Blockquote } from "@tiptap/extension-blockquote";
import { Bold } from "@tiptap/extension-bold";
import { BulletList } from "@tiptap/extension-bullet-list";
import { CharacterCount } from "@tiptap/extension-character-count";
import { Color } from "@tiptap/extension-color";
import { FontFamily } from "@tiptap/extension-font-family";
import { Heading } from "@tiptap/extension-heading";
import { Image } from "@tiptap/extension-image";
import { Italic } from "@tiptap/extension-italic";
import { ListItem } from "@tiptap/extension-list-item";
import { OrderedList } from "@tiptap/extension-ordered-list";
import { Placeholder } from "@tiptap/extension-placeholder";
import { Strike } from "@tiptap/extension-strike";
import { TextStyle } from "@tiptap/extension-text-style";
import { Underline } from "@tiptap/extension-underline";
import { Editor, EditorContent, JSONContent, useEditor } from "@tiptap/react";
import { StarterKit } from "@tiptap/starter-kit";
import { forwardRef, useEffect, useImperativeHandle } from "react";

interface TiptapEditorProps {
  content?: JSONContent | string;
  placeholder?: string;
  editable?: boolean;
  className?: string;
  onUpdate?: (content: JSONContent) => void;
  onFocus?: () => void;
  onBlur?: () => void;
}

export interface TiptapEditorRef {
  getEditor: () => Editor | null;
  getContent: () => JSONContent | null;
  setContent: (content: JSONContent | string) => void;
  focus: () => void;
  blur: () => void;
  clearContent: () => void;
}

const TiptapEditor = forwardRef<TiptapEditorRef, TiptapEditorProps>(
  (
    {
      content,
      placeholder = "开始编辑...",
      editable = true,
      className = "",
      onUpdate,
      onFocus,
      onBlur,
    },
    ref
  ) => {
    const editor = useEditor({
      extensions: [
        StarterKit.configure({
          // 禁用默认的一些扩展，因为我们使用自定义配置
          heading: false,
          bold: false,
          italic: false,
          strike: false,
          bulletList: false,
          orderedList: false,
          listItem: false,
          blockquote: false,
        }),
        Heading.configure({
          levels: [1, 2, 3, 4],
        }),
        Bold,
        Italic,
        Underline,
        Strike,
        TextStyle,
        Color,
        FontFamily.configure({
          types: ["textStyle"],
        }),
        BulletList.configure({
          HTMLAttributes: {
            class: "tiptap-bullet-list",
          },
        }),
        OrderedList.configure({
          HTMLAttributes: {
            class: "tiptap-ordered-list",
          },
        }),
        ListItem.configure({
          HTMLAttributes: {
            class: "tiptap-list-item",
          },
        }),
        Blockquote.configure({
          HTMLAttributes: {
            class: "tiptap-blockquote",
          },
        }),
        Image.configure({
          HTMLAttributes: {
            class: "tiptap-image",
          },
        }),
        Placeholder.configure({
          placeholder,
        }),
        CharacterCount,
      ],
      content: content || "",
      editable,
      onUpdate: ({ editor }) => {
        const json = editor.getJSON();
        onUpdate?.(json);
      },
      onFocus: () => {
        onFocus?.();
      },
      onBlur: () => {
        onBlur?.();
      },
    });

    // 暴露方法给父组件
    useImperativeHandle(
      ref,
      () => ({
        getEditor: () => editor,
        getContent: () => editor?.getJSON() || null,
        setContent: (content: JSONContent | string) => {
          editor?.commands.setContent(content);
        },
        focus: () => {
          editor?.commands.focus();
        },
        blur: () => {
          editor?.commands.blur();
        },
        clearContent: () => {
          editor?.commands.clearContent();
        },
      }),
      [editor]
    );

    // 当内容从外部更新时，同步到编辑器
    useEffect(() => {
      if (editor && content !== undefined) {
        const currentContent = editor.getJSON();
        // 只有当内容真正不同时才更新，避免光标跳动
        if (JSON.stringify(currentContent) !== JSON.stringify(content)) {
          editor.commands.setContent(content);
        }
      }
    }, [editor, content]);

    // 当editable状态变化时，更新编辑器
    useEffect(() => {
      if (editor) {
        editor.setEditable(editable);
      }
    }, [editor, editable]);

    // 清理资源
    useEffect(() => {
      return () => {
        editor?.destroy();
      };
    }, [editor]);

    if (!editor) {
      return (
        <div className={`tiptap-editor-loading ${className}`}>
          <div className="animate-pulse bg-gray-100 h-32 rounded"></div>
        </div>
      );
    }

    return (
      <div className={`tiptap-editor-container ${className}`}>
        <EditorContent editor={editor} className="tiptap-editor-content" />
        {editor.isEditable && (
          <div className="tiptap-editor-footer text-xs text-gray-500 mt-2 flex justify-between">
            <span>
              {editor.storage.characterCount.characters()} 字符,{" "}
              {editor.storage.characterCount.words()} 词
            </span>
            {editor.isActive("heading") && (
              <span>标题 {editor.getAttributes("heading").level}</span>
            )}
          </div>
        )}
      </div>
    );
  }
);

TiptapEditor.displayName = "TiptapEditor";

export default TiptapEditor;
