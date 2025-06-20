"use client";

import { ArrowLeft, Download, Play, Save, Settings } from "lucide-react";
import { useParams, useSearchParams } from "next/navigation";
import React, { useEffect, useState } from "react";
import Button from "../../../components/ui/Button";
import { PresentationDetail } from "../../../types";

const EditorPage: React.FC = () => {
  const params = useParams();
  const searchParams = useSearchParams();
  const presentationId = params.id as string;
  const sessionToken = searchParams.get("session");

  const [presentation, setPresentation] = useState<PresentationDetail | null>(
    null
  );
  const [isLoading, setIsLoading] = useState(true);
  const [isGenerating, setIsGenerating] = useState(!!sessionToken);
  const [generationStatus, setGenerationStatus] = useState("");

  useEffect(() => {
    const loadPresentation = async () => {
      try {
        const response = await fetch(`/api/v1/presentations/${presentationId}`);
        if (response.ok) {
          const data = await response.json();
          setPresentation(data);
        }
      } catch (error) {
        console.error("加载演示文稿失败:", error);
      } finally {
        setIsLoading(false);
      }
    };

    const startStreamGeneration = async () => {
      try {
        setGenerationStatus("正在初始化生成流程...");

        // 这里将实现SSE流式生成监听
        const eventSource = new EventSource(
          `/api/v1/presentations/generate/stream?presentation_id=${presentationId}&session_token=${sessionToken}`
        );

        eventSource.onmessage = (event) => {
          const data = JSON.parse(event.data);

          switch (data.type) {
            case "status":
              setGenerationStatus(data.status);
              break;
            case "chunk":
              // 处理生成的内容块
              updateSlideContent(data);
              break;
            case "complete":
              setPresentation(data.presentation);
              setIsGenerating(false);
              eventSource.close();
              break;
          }
        };

        eventSource.onerror = () => {
          setGenerationStatus("生成过程中出现错误");
          setIsGenerating(false);
          eventSource.close();
          loadPresentation(); // 回退到加载现有数据
        };
      } catch (error) {
        console.error("流式生成失败:", error);
        setIsGenerating(false);
        loadPresentation();
      }
    };

    if (sessionToken) {
      // 如果有session token，说明是新创建的，开始流式生成
      startStreamGeneration();
    } else {
      // 否则加载现有的演示文稿
      loadPresentation();
    }
  }, [presentationId, sessionToken]);

  const updateSlideContent = (data: {
    slide_index: number;
    chunk: string;
    element_type: string;
  }) => {
    // 这里将实现实时更新幻灯片内容的逻辑
    console.log("收到内容块:", data);
  };

  const handleSave = async () => {
    // 实现保存逻辑
    console.log("保存演示文稿");
  };

  const handlePreview = () => {
    // 实现预览逻辑
    window.open(`/play/${presentationId}`, "_blank");
  };

  const handleExport = () => {
    // 实现导出逻辑
    console.log("导出演示文稿");
  };

  if (isLoading && !isGenerating) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-3">
            <div className="flex items-center space-x-4">
              <Button
                variant="ghost"
                icon={ArrowLeft}
                onClick={() => (window.location.href = "/dashboard")}
              >
                返回
              </Button>
              <div>
                <h1 className="text-lg font-semibold text-gray-900">
                  {presentation?.presentation.title || "正在生成..."}
                </h1>
                {isGenerating && (
                  <p className="text-sm text-gray-500">{generationStatus}</p>
                )}
              </div>
            </div>

            <div className="flex items-center space-x-2">
              <Button variant="outline" icon={Settings}>
                设置
              </Button>
              <Button variant="outline" icon={Play} onClick={handlePreview}>
                预览
              </Button>
              <Button variant="outline" icon={Download} onClick={handleExport}>
                导出
              </Button>
              <Button variant="primary" icon={Save} onClick={handleSave}>
                保存
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Editor Area */}
      <div className="flex h-screen pt-16">
        {/* Slides Navigation */}
        <div className="w-64 bg-white border-r border-gray-200 overflow-y-auto">
          <div className="p-4">
            <h3 className="text-sm font-medium text-gray-900 mb-3">
              幻灯片 ({presentation?.slides.length || 0})
            </h3>
            <div className="space-y-2">
              {presentation?.slides.map((slide, index) => (
                <div
                  key={slide.id}
                  className="group relative bg-gray-50 rounded-lg p-3 cursor-pointer hover:bg-gray-100 border-2 border-transparent hover:border-blue-200"
                >
                  <div className="aspect-w-16 aspect-h-9 bg-white rounded border mb-2">
                    <div className="flex items-center justify-center text-xs text-gray-400">
                      幻灯片 {index + 1}
                    </div>
                  </div>
                  <div className="text-xs text-gray-600 truncate">
                    {slide.content.title || `幻灯片 ${index + 1}`}
                  </div>
                </div>
              )) ||
                // 生成中的占位符
                (isGenerating &&
                  Array.from({ length: 5 }, (_, index) => (
                    <div
                      key={index}
                      className="bg-gray-50 rounded-lg p-3 animate-pulse"
                    >
                      <div className="aspect-w-16 aspect-h-9 bg-gray-200 rounded mb-2"></div>
                      <div className="h-3 bg-gray-200 rounded"></div>
                    </div>
                  )))}
            </div>
          </div>
        </div>

        {/* Main Canvas */}
        <div className="flex-1 flex flex-col">
          {/* Canvas */}
          <div className="flex-1 p-8 overflow-auto">
            <div className="max-w-4xl mx-auto">
              {isGenerating ? (
                <div className="bg-white rounded-lg shadow-lg p-8 text-center">
                  <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 mx-auto mb-4"></div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">
                    AI正在生成您的幻灯片
                  </h3>
                  <p className="text-gray-600">{generationStatus}</p>
                </div>
              ) : presentation ? (
                <div className="bg-white rounded-lg shadow-lg aspect-w-16 aspect-h-9 min-h-96">
                  <div className="p-8">
                    <h2 className="text-2xl font-bold text-gray-900 mb-4">
                      {presentation.slides[0]?.content.title || "标题"}
                    </h2>
                    <div className="text-gray-700">
                      {presentation.slides[0]?.content.text || "内容"}
                    </div>
                  </div>
                </div>
              ) : (
                <div className="bg-white rounded-lg shadow-lg p-8 text-center">
                  <p className="text-gray-500">无法加载演示文稿内容</p>
                </div>
              )}
            </div>
          </div>

          {/* Bottom Toolbar */}
          <div className="bg-white border-t border-gray-200 px-6 py-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <span className="text-sm text-gray-500">
                  1 / {presentation?.slides.length || 0}
                </span>
              </div>
              <div className="flex items-center space-x-2">
                <Button variant="outline" size="sm">
                  上一页
                </Button>
                <Button variant="outline" size="sm">
                  下一页
                </Button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default EditorPage;
