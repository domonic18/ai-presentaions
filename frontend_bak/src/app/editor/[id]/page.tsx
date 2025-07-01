"use client";

import { AlertCircle, Loader2 } from "lucide-react";
import { useParams, useSearchParams } from "next/navigation";
import React, { useCallback, useEffect, useRef, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import Button from "../../../components/ui/Button";
import { RootState } from "../../../store/store";

// Redux actions
import {
  setPresentationData,
  setSelectedSlide,
  setStreaming,
} from "../../../store/slices/presentationSlice";
import { applyCSSVariables } from "../../../store/slices/themeSlice";

// 类型
import { PresentationData } from "../../../types/slide";

// API客户端
import { apiClient } from "../../../lib/api/client";

const PresentationEditorPage: React.FC = () => {
  const params = useParams();
  const searchParams = useSearchParams();
  const dispatch = useDispatch();

  const presentationId = params.id as string;
  const isGenerateMode = searchParams.get("generate") === "true";
  const aiModel = searchParams.get("model");

  // Redux state
  const { presentationData, isStreaming, selectedSlide } = useSelector(
    (state: RootState) => state.presentation
  );
  const { currentTheme, currentColors } = useSelector(
    (state: RootState) => state.theme
  );

  // Local state
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  // Refs
  const evtSourceRef = useRef<EventSource | null>(null);

  // 日志操作函数
  const logOperation = (message: string) => {
    console.log(`📖 ${message}`);
  };

  // Apply CSS variables when theme changes
  useEffect(() => {
    dispatch(applyCSSVariables());
  }, [currentColors, currentTheme, dispatch]);

  // 设置主题颜色变量
  const setColorsVariables = (colors: any, theme: string) => {
    const root = document.documentElement;
    Object.entries(colors).forEach(([key, value]) => {
      const cssKey = key.replace(/[A-Z]/g, (m) => "-" + m.toLowerCase());
      root.style.setProperty(`--${theme}-${cssKey}`, value as string);
    });
  };

  // 获取现有幻灯片数据
  const fetchUserSlides = useCallback(async () => {
    try {
      logOperation("Fetching user slides");

      const response = await apiClient.get<PresentationData>(
        `/presentations/${presentationId}`
      );

      if (response.data) {
        logOperation("User slides fetched successfully");

        const data = response.data;

        if (data.presentation?.theme) {
          setColorsVariables(
            data.presentation.theme.colors,
            data.presentation.theme.name
          );
        }

        dispatch(setPresentationData(data));
        setLoading(false);
      }
    } catch (err) {
      logOperation(`Error fetching user slides: ${err}`);
      setError(true);
      console.error("Error fetching user slides:", err);
      setLoading(false);
    }
  }, [presentationId, dispatch]);

  // 流式生成函数
  const fetchSlides = useCallback(async () => {
    logOperation("Starting slide streaming");
    dispatch(setStreaming(true));

    try {
      // 创建SSE连接
      const evtSource = apiClient.createSSEConnection("/generate/stream", {
        presentation_id: presentationId,
        ai_model_name: aiModel || "qwen/qwen3-32b",
      });

      evtSourceRef.current = evtSource;

      evtSource.onopen = () => {
        logOperation("Stream connection opened");
        setColorsVariables(currentColors, currentTheme);
      };

      // 监听消息事件 - 修复事件处理
      evtSource.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          logOperation(
            `Received event: ${data.type} - ${JSON.stringify(data).substring(
              0,
              100
            )}`
          );

          if (data.type === "status") {
            // 状态更新事件
            logOperation(`Status update: ${data.status}`);
          } else if (data.type === "chunk") {
            // 内容块事件 - 处理实际的幻灯片内容
            const { chunk, slide_index, element_type } = data;
            logOperation(
              `Content chunk for slide ${slide_index}, element: ${element_type}`
            );

            // 根据元素类型处理内容
            if (element_type === "title" || element_type === "content") {
              // 构建幻灯片数据
              const slideData = {
                id: `slide-${slide_index}`,
                index: slide_index,
                type: 1, // 默认类型
                content: {
                  title: element_type === "title" ? chunk : "",
                  body: element_type === "content" ? chunk : "",
                },
                images: [],
                presentation_id: presentationId,
              };

              // 更新或添加幻灯片到Redux状态
              const currentSlides = presentationData?.slides || [];
              const newSlides = [...currentSlides];

              // 检查是否已存在该幻灯片
              const existingSlideIndex = newSlides.findIndex(
                (s) => s.index === slide_index
              );
              if (existingSlideIndex >= 0) {
                // 更新现有幻灯片
                newSlides[existingSlideIndex] = {
                  ...newSlides[existingSlideIndex],
                  content: {
                    ...newSlides[existingSlideIndex].content,
                    [element_type === "title" ? "title" : "body"]: chunk,
                  },
                };
              } else {
                // 添加新幻灯片
                newSlides.push(slideData);
              }

              // 按索引排序
              newSlides.sort((a, b) => a.index - b.index);

              // 更新Redux状态
              dispatch(
                setPresentationData({
                  presentation: presentationData?.presentation || {
                    id: presentationId,
                    title: "AI生成的演示文稿",
                    description: "",
                    language: "zh-CN",
                    created_at: new Date().toISOString(),
                    updated_at: new Date().toISOString(),
                    user_id: "current-user",
                  },
                  slides: newSlides,
                })
              );

              setLoading(false);
            }
          } else if (data.type === "complete") {
            logOperation("Stream completed successfully");

            // 生成完成
            dispatch(setStreaming(false));
            setLoading(false);
            evtSource.close();

            // 移除URL中的generate参数
            const newUrl = new URL(window.location.href);
            newUrl.searchParams.delete("generate");
            newUrl.searchParams.delete("model");
            window.history.replaceState({}, "", newUrl.toString());
          } else if (data.type === "error") {
            logOperation(`Stream error: ${data.error}`);
            console.error("Stream error:", data.error);

            // 显示错误但不完全终止（可能是单页错误）
            if (data.error && data.error.includes("生成失败")) {
              setError(true);
              dispatch(setStreaming(false));
              setLoading(false);
              evtSource.close();
            } else {
              // 单页错误，继续等待其他页面
              logOperation("Single slide error, continuing...");
            }
          }
        } catch (err) {
          logOperation(`Error parsing event data: ${err}`);
          console.error("Error parsing event data:", err);
        }
      };

      evtSource.onerror = (err) => {
        logOperation(`EventSource error: ${err}`);
        console.error("EventSource failed:", err);

        setLoading(false);
        dispatch(setStreaming(false));
        setError(true);
        evtSource.close();
      };
    } catch (err) {
      logOperation(`Error creating SSE connection: ${err}`);
      console.error("Error creating SSE connection:", err);
      setError(true);
      setLoading(false);
      dispatch(setStreaming(false));
    }
  }, [
    presentationId,
    aiModel,
    dispatch,
    currentColors,
    currentTheme,
    presentationData,
  ]);

  // 主效果 - 根据模式决定获取数据方式
  useEffect(() => {
    if (isGenerateMode) {
      fetchSlides();
    } else {
      fetchUserSlides();
    }

    return () => {
      if (evtSourceRef.current) {
        evtSourceRef.current.close();
      }
    };
  }, [presentationId, isGenerateMode, fetchSlides, fetchUserSlides]);

  // 滚动到指定幻灯片
  const handleSlideClick = (index: number) => {
    const slideElement = document.getElementById(`slide-${index}`);
    if (slideElement) {
      slideElement.scrollIntoView({
        behavior: "smooth",
        block: "center",
      });
      dispatch(setSelectedSlide(index));
    }
  };

  // 错误状态
  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-screen bg-gray-100">
        <div
          className="bg-white border border-red-300 text-red-700 px-6 py-8 rounded-lg shadow-lg flex flex-col items-center"
          role="alert"
        >
          <AlertCircle className="w-16 h-16 mb-4 text-red-500" />
          <strong className="font-bold text-4xl mb-2">出错了!</strong>
          <p className="block text-2xl py-2">
            {isGenerateMode ? "生成演示文稿时" : "加载演示文稿时"}遇到问题。
          </p>
          <p className="text-lg py-2">请检查网络连接或稍后重试。</p>
          <Button
            className="mt-4 bg-red-500 text-white hover:bg-red-600 focus:ring-4 focus:ring-red-300"
            onClick={() => window.location.reload()}
          >
            重试
          </Button>
        </div>
      </div>
    );
  }

  // 加载状态或流式生成状态
  if (loading || !presentationData) {
    return (
      <div className="h-screen flex overflow-hidden flex-col bg-gray-50">
        <div className="h-16 bg-white border-b border-gray-200 flex items-center justify-between px-6">
          <div className="h-8 w-48 bg-gray-200 animate-pulse rounded" />
          <div className="flex items-center space-x-4">
            <div className="h-8 w-24 bg-gray-200 animate-pulse rounded" />
            <div className="h-8 w-24 bg-gray-200 animate-pulse rounded" />
            <div className="h-8 w-24 bg-gray-200 animate-pulse rounded" />
          </div>
        </div>

        <div className="flex flex-1 overflow-hidden">
          <div className="w-80 bg-white border-r border-gray-200 p-4">
            <div className="h-6 w-32 bg-gray-200 animate-pulse rounded mb-4" />
            <div className="space-y-3">
              {[...Array(3)].map((_, i) => (
                <div
                  key={i}
                  className="h-24 w-full bg-gray-200 animate-pulse rounded"
                />
              ))}
            </div>
          </div>

          <div className="flex-1 p-6 bg-gray-50">
            <div className="h-96 w-full max-w-4xl mx-auto bg-gray-200 animate-pulse rounded" />
          </div>
        </div>

        {(isGenerateMode || isStreaming) && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-8 max-w-md w-full mx-4 text-center">
              <Loader2 className="w-12 h-12 animate-spin mx-auto mb-4 text-blue-600" />
              <h3 className="text-lg font-semibold mb-2">
                正在生成演示文稿...
              </h3>
              <p className="text-gray-600">
                AI正在为您创建专业的幻灯片，新的幻灯片将逐一显示
              </p>
              {presentationData?.slides &&
                presentationData.slides.length > 0 && (
                  <p className="text-sm text-gray-500 mt-2">
                    已生成 {presentationData.slides.length} 张幻灯片
                  </p>
                )}
            </div>
          </div>
        )}
      </div>
    );
  }

  // 正常渲染 - 简化版本，不显示实际内容，只显示基本结构
  return (
    <div className="h-screen flex overflow-hidden flex-col">
      {/* Header */}
      <div className="h-16 bg-white border-b border-gray-200 flex items-center justify-between px-6">
        <h1 className="text-xl font-semibold text-gray-900">
          {presentationData.presentation?.title || "演示文稿编辑器"}
        </h1>
        <div className="flex items-center space-x-4">
          <Button variant="outline" size="sm">
            预览
          </Button>
          <Button variant="outline" size="sm">
            导出
          </Button>
          <Button variant="primary" size="sm">
            保存
          </Button>
        </div>
      </div>

      {/* Main content */}
      <div
        className="flex flex-1 overflow-hidden"
        style={{
          background: currentColors.background || "#ffffff",
        }}
      >
        {/* Side panel */}
        <div className="w-80 bg-white border-r border-gray-200 p-4">
          <h2 className="text-lg font-medium text-gray-900 mb-4">
            幻灯片 ({presentationData.slides?.length || 0})
          </h2>
          <div className="space-y-3">
            {presentationData.slides?.map((slide, index) => (
              <div
                key={slide.id}
                className={`p-3 border rounded-lg cursor-pointer transition-all ${
                  selectedSlide === index
                    ? "border-blue-500 bg-blue-50"
                    : "border-gray-200 hover:border-gray-300"
                }`}
                onClick={() => handleSlideClick(index)}
              >
                <div className="text-sm font-medium text-gray-900">
                  {index + 1}. {slide.content?.title || "无标题"}
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  类型 {slide.type}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Slide content */}
        <div className="flex-1 p-6 bg-gray-50 overflow-y-auto">
          <div className="max-w-4xl mx-auto">
            {presentationData.slides && presentationData.slides.length > 0 ? (
              <div className="space-y-8">
                {presentationData.slides.map((slide, index) => (
                  <div
                    key={slide.id}
                    id={`slide-${index}`}
                    className="bg-white rounded-lg shadow-lg p-8 aspect-video border-2 border-gray-200"
                    style={{
                      background: currentColors.background || "#ffffff",
                      color: currentColors.text || "#000000",
                    }}
                  >
                    <div className="h-full flex flex-col">
                      <h2 className="text-2xl font-bold mb-4">
                        {slide.content?.title || `幻灯片 ${index + 1}`}
                      </h2>
                      <div className="flex-1">
                        {typeof slide.content?.body === "string" ? (
                          <p className="text-lg leading-relaxed">
                            {slide.content.body}
                          </p>
                        ) : Array.isArray(slide.content?.body) ? (
                          <ul className="space-y-2">
                            {slide.content.body.map((item, i) => (
                              <li key={i} className="text-lg">
                                •{" "}
                                {typeof item === "string"
                                  ? item
                                  : item.title || item.description}
                              </li>
                            ))}
                          </ul>
                        ) : (
                          <p className="text-gray-500">内容正在生成中...</p>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-16">
                <p className="text-xl text-gray-500">暂无幻灯片内容</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Streaming generation overlay */}
      {isStreaming && (
        <div className="fixed inset-0 bg-black bg-opacity-30 flex items-center justify-center z-40 pointer-events-none">
          <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4 text-center shadow-xl">
            <Loader2 className="w-10 h-10 animate-spin mx-auto mb-4 text-blue-600" />
            <h3 className="text-lg font-semibold mb-2">正在生成幻灯片...</h3>
            <p className="text-gray-600 text-sm">
              AI正在实时创建您的演示文稿，新的幻灯片将逐一显示
            </p>
            {presentationData?.slides && presentationData.slides.length > 0 && (
              <p className="text-sm text-gray-500 mt-2">
                已生成 {presentationData.slides.length} 张幻灯片
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default PresentationEditorPage;
