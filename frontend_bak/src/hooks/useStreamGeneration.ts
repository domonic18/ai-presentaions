import { useCallback, useEffect, useRef, useState } from "react";
import { API_CONFIG } from "../lib/config/api";

// 统一的幻灯片数据结构，与SlideContent组件匹配
export interface StreamSlideData {
  id: string;
  slide_index: number;
  layout_type: number;
  content: {
    title?: string;
    body?: string;
    [key: string]: unknown;
  };
  styles: Record<string, unknown>;
  images?: string[];
  icons?: string[];
  properties?: {
    design_index?: number;
    image_position?: string;
  };
}

interface UseStreamGenerationProps {
  presentationId: string;
  selectedModel?: string;
  initialSlideCount?: number;
}

interface UseStreamGenerationReturn {
  slides: StreamSlideData[];
  status: string;
  isGenerating: boolean;
  isCompleted: boolean;
  error: string | null;
  currentSlide: number;
  startGeneration: () => void;
  stopGeneration: () => void;
}

export const useStreamGeneration = ({
  presentationId,
  selectedModel,
  initialSlideCount = 8,
}: UseStreamGenerationProps): UseStreamGenerationReturn => {
  const [slides, setSlides] = useState<StreamSlideData[]>([]);
  const [status, setStatus] = useState<string>("准备开始生成...");
  const [isGenerating, setIsGenerating] = useState(false);
  const [isCompleted, setIsCompleted] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentSlide, setCurrentSlide] = useState(0);
  const eventSourceRef = useRef<EventSource | null>(null);

  // 使用ref来跟踪SSE连接的状态
  const connectionStateRef = useRef<{
    isCompleted: boolean;
    shouldClose: boolean;
    connectionId: string;
  }>({
    isCompleted: false,
    shouldClose: false,
    connectionId: "",
  });

  // 初始化幻灯片 - 使用统一的数据结构
  useEffect(() => {
    const initialSlides: StreamSlideData[] = Array.from(
      { length: initialSlideCount },
      (_, i) => ({
        id: `temp-slide-${i}`,
        slide_index: i,
        layout_type: 1, // 默认布局
        content: {
          title: `幻灯片 ${i + 1}`,
          body: "正在生成内容...",
        },
        styles: {},
        images: [],
        icons: [],
        properties: {
          design_index: 0,
          image_position: "right",
        },
      })
    );
    setSlides(initialSlides);
    console.log("🎬 初始化幻灯片:", initialSlides.length, "页");
  }, [initialSlideCount]);

  // 处理SSE消息 - 支持打字机效果
  const handleSSEMessage = useCallback((event: MessageEvent) => {
    const connectionId = connectionStateRef.current.connectionId;
    console.log(`📨 收到SSE事件 [${connectionId}]:`, event.data);

    try {
      const data = JSON.parse(event.data);
      console.log("✅ 解析后的数据:", data);

      if (data.type === "chunk") {
        const { slide_index, element_type, chunk, layout_type } = data;
        console.log(
          `📝 更新第${slide_index + 1}页 ${element_type}: ${chunk.substring(
            0,
            50
          )}...`
        );

        setSlides((prevSlides) => {
          const newSlides = [...prevSlides];
          if (slide_index >= 0 && slide_index < newSlides.length) {
            // 更新布局类型
            if (layout_type !== undefined) {
              newSlides[slide_index] = {
                ...newSlides[slide_index],
                layout_type: layout_type,
              };
            }

            // 更新内容 - 支持打字机效果
            if (element_type === "title") {
              newSlides[slide_index] = {
                ...newSlides[slide_index],
                content: {
                  ...newSlides[slide_index].content,
                  title: chunk,
                },
              };
            } else if (element_type === "content" || element_type === "body") {
              newSlides[slide_index] = {
                ...newSlides[slide_index],
                content: {
                  ...newSlides[slide_index].content,
                  body: chunk,
                },
              };
            } else if (element_type === "image") {
              newSlides[slide_index] = {
                ...newSlides[slide_index],
                images: [chunk],
              };
            }
            setCurrentSlide(slide_index);
          }
          return newSlides;
        });
      } else if (data.type === "slide_start") {
        // 幻灯片开始生成
        const { slide_index, layout_type } = data;
        console.log(
          `🎬 开始生成第${slide_index + 1}页，布局类型：${layout_type}`
        );

        setSlides((prevSlides) => {
          const newSlides = [...prevSlides];
          if (slide_index >= 0 && slide_index < newSlides.length) {
            newSlides[slide_index] = {
              ...newSlides[slide_index],
              layout_type: layout_type || 1,
              content: {
                title: "",
                body: "",
              },
            };
          }
          return newSlides;
        });
        setCurrentSlide(slide_index);
      } else if (data.type === "status") {
        console.log("📊 状态更新:", data.status);
        setStatus(data.status);
      } else if (data.type === "complete") {
        console.log("✅ 生成完成!");
        setStatus("生成完成");
        setIsCompleted(true);
        setIsGenerating(false);

        // 标记连接应该关闭
        connectionStateRef.current.isCompleted = true;
        connectionStateRef.current.shouldClose = true;

        // 关闭SSE连接
        if (eventSourceRef.current) {
          eventSourceRef.current.close();
          eventSourceRef.current = null;
          console.log("🔌 SSE连接正常结束");
        }
      } else if (data.type === "error") {
        console.error("❌ 生成错误:", data.error);
        setError(data.error || "生成过程中出现错误");
        setIsGenerating(false);

        if (eventSourceRef.current) {
          eventSourceRef.current.close();
          eventSourceRef.current = null;
        }
      }
    } catch (parseError) {
      console.error("❌ 解析SSE消息失败:", parseError, "原始数据:", event.data);
    }
  }, []);

  // 处理SSE错误
  const handleSSEError = useCallback((event: Event) => {
    const connectionId = connectionStateRef.current.connectionId;
    console.log(`📊 SSE错误事件详情 [${connectionId}]:`);
    console.log(
      "   连接状态:",
      eventSourceRef.current?.readyState,
      "(CONNECTING=0, OPEN=1, CLOSED=2)"
    );
    console.log("   错误事件:", event);
    console.log("   生成完成:", connectionStateRef.current.isCompleted);
    console.log("   应该关闭:", connectionStateRef.current.shouldClose);

    // 如果是正常完成后的关闭，不报错
    if (
      connectionStateRef.current.isCompleted &&
      connectionStateRef.current.shouldClose
    ) {
      console.log("ℹ️ SSE连接在生成完成后正常关闭");
      return;
    }

    // 其他情况视为错误
    console.error("❌ SSE连接发生错误");
    setError("连接中断，请重试");
    setIsGenerating(false);

    if (eventSourceRef.current) {
      eventSourceRef.current.close();
      eventSourceRef.current = null;
    }
  }, []);

  const startGeneration = useCallback(() => {
    console.log("🚀 开始SSE流式生成...");

    if (!presentationId) {
      console.error("❌ 缺少演示文稿ID:", { presentationId });
      setError("缺少演示文稿ID");
      return;
    }

    // 如果已经在生成中，先停止当前连接
    if (eventSourceRef.current) {
      console.log("🔄 停止现有SSE连接...");
      eventSourceRef.current.close();
      eventSourceRef.current = null;
    }

    setIsGenerating(true);
    setError(null);
    setIsCompleted(false);
    setStatus("连接中...");

    // 生成唯一的连接ID用于追踪
    const connectionId = `conn_${Date.now()}_${Math.random()
      .toString(36)
      .substr(2, 9)}`;

    // 重置连接状态
    connectionStateRef.current = {
      isCompleted: false,
      shouldClose: false,
      connectionId,
    };

    // 获取认证token
    const authData = localStorage.getItem("auth_tokens");
    console.log("🔑 从localStorage获取认证数据:", authData ? "存在" : "不存在");
    let accessToken = "";

    if (authData) {
      try {
        const tokens = JSON.parse(authData);
        accessToken = tokens.access_token;
        console.log(
          "🔑 获取认证令牌成功，token长度:",
          accessToken?.length || 0
        );
      } catch (error) {
        console.error("❌ 解析认证信息失败:", error);
        setError("认证信息无效，请重新登录");
        setIsGenerating(false);
        return;
      }
    } else {
      console.error("❌ 未找到认证信息");
      setError("未找到认证信息，请重新登录");
      setIsGenerating(false);
      return;
    }

    // 构建SSE URL
    const baseUrl = API_CONFIG.API_URL;
    const params = new URLSearchParams({
      presentation_id: presentationId,
      access_token: accessToken,
    });

    if (selectedModel) {
      params.append("ai_model_name", selectedModel);
    }

    const streamUrl = `${baseUrl}/generate/stream?${params.toString()}`;

    console.log(`🌊 开始SSE连接 [${connectionId}]:`, streamUrl);

    try {
      const eventSource = new EventSource(streamUrl);
      eventSourceRef.current = eventSource;

      eventSource.onmessage = handleSSEMessage;
      eventSource.onerror = handleSSEError;

      eventSource.onopen = () => {
        console.log(`✅ SSE连接已建立 [${connectionId}]`);
        setStatus("连接已建立，开始生成...");
      };
    } catch (error) {
      console.error(`❌ 创建SSE连接失败 [${connectionId}]:`, error);
      setError("无法建立连接，请重试");
      setIsGenerating(false);
    }
  }, [presentationId, selectedModel, handleSSEMessage, handleSSEError]);

  const stopGeneration = useCallback(() => {
    console.log("🛑 手动停止生成");

    if (eventSourceRef.current) {
      eventSourceRef.current.close();
      eventSourceRef.current = null;
    }

    setIsGenerating(false);
    setStatus("已停止");
  }, []);

  // 组件卸载时清理
  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        console.log("🧹 组件卸载，清理SSE连接");
        eventSourceRef.current.close();
        eventSourceRef.current = null;
      }
    };
  }, []);

  return {
    slides,
    status,
    isGenerating,
    isCompleted,
    error,
    currentSlide,
    startGeneration,
    stopGeneration,
  };
};
