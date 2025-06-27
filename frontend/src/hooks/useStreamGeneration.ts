import { useCallback, useEffect, useRef, useState } from "react";

interface StreamEvent {
  type: "status" | "chunk" | "complete" | "error";
  status?: string;
  chunk?: string;
  slide_index?: number;
  element_type?: string;
  error?: string;
  presentation?: {
    id: string;
  };
}

interface SlideContent {
  title: string;
  content: string;
  image_url?: string;
}

interface UseStreamGenerationProps {
  presentationId: string;
  sessionToken: string;
  selectedModel?: string;
  initialSlideCount?: number;
}

interface UseStreamGenerationReturn {
  slides: SlideContent[];
  status: string;
  isGenerating: boolean;
  isCompleted: boolean;
  error: string | null;
  currentSlide: number;
  setCurrentSlide: (index: number) => void;
  startGeneration: () => void;
  stopGeneration: () => void;
}

export const useStreamGeneration = ({
  presentationId,
  sessionToken,
  selectedModel,
  initialSlideCount = 8,
}: UseStreamGenerationProps): UseStreamGenerationReturn => {
  const [slides, setSlides] = useState<SlideContent[]>([]);
  const [status, setStatus] = useState<string>("准备开始生成...");
  const [isGenerating, setIsGenerating] = useState(false);
  const [isCompleted, setIsCompleted] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentSlide, setCurrentSlide] = useState(0);
  const eventSourceRef = useRef<EventSource | null>(null);

  // 使用ref来跟踪SSE连接的状态，避免异步回调中的状态同步问题
  const connectionStateRef = useRef<{
    isCompleted: boolean;
    shouldClose: boolean;
    connectionId: string;
  }>({
    isCompleted: false,
    shouldClose: false,
    connectionId: "",
  });

  // 初始化幻灯片
  useEffect(() => {
    const initialSlides: SlideContent[] = Array.from(
      { length: initialSlideCount },
      (_, i) => ({
        title: `幻灯片 ${i + 1}`,
        content: "正在生成内容...",
      })
    );
    setSlides(initialSlides);
    console.log("🎬 初始化幻灯片:", initialSlides.length, "页");
  }, [initialSlideCount]);

  const handleStreamEvent = useCallback((event: StreamEvent) => {
    console.log("📨 收到SSE事件:", event);

    switch (event.type) {
      case "status":
        setStatus(event.status || "处理中...");
        console.log("📊 状态更新:", event.status);
        break;

      case "chunk":
        if (event.slide_index !== undefined && event.chunk) {
          console.log(
            `📝 更新第${event.slide_index + 1}页 ${event.element_type}:`,
            event.chunk.slice(0, 50) + "..."
          );
          setSlides((prevSlides) => {
            const newSlides = [...prevSlides];
            const slideIndex = event.slide_index!;

            // 确保slideIndex在有效范围内
            if (slideIndex >= 0 && slideIndex < newSlides.length) {
              if (event.element_type === "title") {
                // 流式更新标题
                const currentTitle = newSlides[slideIndex].title;
                const isInitialTitle =
                  currentTitle === `幻灯片 ${slideIndex + 1}`;
                newSlides[slideIndex] = {
                  ...newSlides[slideIndex],
                  title: isInitialTitle
                    ? event.chunk!
                    : currentTitle + event.chunk!,
                };
              } else if (event.element_type === "content") {
                // 流式更新内容
                const currentContent = newSlides[slideIndex].content;
                const isInitialContent = currentContent === "正在生成内容...";
                newSlides[slideIndex] = {
                  ...newSlides[slideIndex],
                  content: isInitialContent
                    ? event.chunk!
                    : currentContent + event.chunk!,
                };
              } else if (event.element_type === "image") {
                // 添加图片
                newSlides[slideIndex] = {
                  ...newSlides[slideIndex],
                  image_url: event.chunk!,
                };
              }

              // 自动切换到当前生成的幻灯片
              setCurrentSlide(slideIndex);
            }
            return newSlides;
          });
        }
        break;

      case "complete":
        console.log("✅ 生成完成!");
        setStatus("生成完成！");
        setIsGenerating(false);
        setIsCompleted(true);

        // 立即标记生成完成状态
        connectionStateRef.current.isCompleted = true;
        connectionStateRef.current.shouldClose = true;

        // 延迟关闭连接，确保所有事件都被处理
        setTimeout(() => {
          if (eventSourceRef.current) {
            console.log("🔌 SSE连接正常结束");
            eventSourceRef.current.close();
            eventSourceRef.current = null;
          }
        }, 100);
        break;

      case "error":
        const errorMessage =
          event.error || event.status || "生成过程中出现错误";
        console.error("❌ SSE错误事件:", errorMessage);

        // 检查是否是单页错误（可以继续其他页面的生成）
        const isPartialError =
          event.status && event.status.includes("页生成失败");

        if (isPartialError) {
          // 单页错误，不停止整个生成流程，只显示警告
          console.warn("⚠️ 单页生成失败，继续其他页面:", errorMessage);
          setStatus(errorMessage);
        } else {
          // 严重错误，停止整个生成流程
          setError(errorMessage);
          setIsGenerating(false);
          if (eventSourceRef.current) {
            eventSourceRef.current.close();
            eventSourceRef.current = null;
          }
        }
        break;
    }
  }, []);

  const startGeneration = useCallback(() => {
    console.log("🚀 开始SSE流式生成...");

    if (!sessionToken || !presentationId) {
      console.error("❌ 缺少会话参数:", { sessionToken, presentationId });
      setError("缺少会话参数");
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

    // 构建SSE URL - 修复路径问题，使用正确的后端路由路径
    const baseUrl = "http://localhost:8000/api/v1"; // 开发模式直接连接后端

    const params = new URLSearchParams({
      presentation_id: presentationId,
      access_token: accessToken,
    });

    if (selectedModel) {
      params.append("ai_model_name", selectedModel);
    }

    // 修复：使用正确的路由路径，保持/generate/stream/前缀
    const sseUrl = `${baseUrl}/generate/stream/${sessionToken}?${params.toString()}`;

    console.log("🔗 SSE连接URL:", sseUrl);
    console.log("📋 连接参数:", {
      presentationId,
      sessionToken,
      selectedModel,
      hasAccessToken: !!accessToken,
    });

    try {
      console.log("🎯 创建EventSource实例...");
      const eventSource = new EventSource(sseUrl);
      eventSourceRef.current = eventSource;

      console.log("📡 EventSource已创建，当前状态:", eventSource.readyState);
      console.log("📊 EventSource状态码说明:", {
        CONNECTING: EventSource.CONNECTING,
        OPEN: EventSource.OPEN,
        CLOSED: EventSource.CLOSED,
      });

      eventSource.onopen = () => {
        console.log("✅ SSE连接已建立");
        console.log("📊 连接状态:", eventSource.readyState);
        setStatus("连接成功，开始生成...");
        clearTimeout(timeout);
      };

      eventSource.onmessage = (event) => {
        console.log("📨 收到SSE原始消息:", event.data);
        try {
          const data: StreamEvent = JSON.parse(event.data);
          console.log("✅ 解析后的数据:", data);
          handleStreamEvent(data);
        } catch (err) {
          console.error("❌ 解析SSE事件失败:", err, "原始数据:", event.data);
          setError("数据解析错误");
        }
      };

      eventSource.onerror = () => {
        // 验证连接ID，防止过期连接的错误事件干扰
        if (connectionStateRef.current.connectionId !== connectionId) {
          console.log("⚠️ 过期连接的错误事件，忽略");
          return;
        }

        const currentState = connectionStateRef.current;
        const connectionState = eventSource.readyState;

        console.log("📊 SSE错误事件详情:");
        console.log(
          `   连接状态: ${connectionState} (CONNECTING=${EventSource.CONNECTING}, OPEN=${EventSource.OPEN}, CLOSED=${EventSource.CLOSED})`
        );
        console.log(`   生成完成: ${currentState.isCompleted}`);
        console.log(`   应该关闭: ${currentState.shouldClose}`);

        // 智能判断错误类型
        if (currentState.isCompleted && currentState.shouldClose) {
          // 这是生成完成后的正常关闭
          console.log("ℹ️ SSE连接在生成完成后正常关闭");
          setStatus("生成完成，连接已关闭");
        } else if (connectionState === EventSource.CONNECTING) {
          // 连接中断，可能是网络问题
          console.log("🔄 SSE连接中断，可能正在重连...");
          setStatus("正在重连...");
          setError("连接中断，正在重连...");
        } else if (connectionState === EventSource.CLOSED) {
          // 连接被意外关闭
          if (currentState.shouldClose) {
            console.log("ℹ️ SSE连接按预期关闭");
            setStatus("连接已关闭");
          } else {
            console.log("❌ SSE连接意外关闭");
            setError("连接意外关闭，请重试");
            setIsGenerating(false);
          }
        } else {
          // 其他未知错误
          console.log("❌ SSE连接出现未知错误");
          setError("连接出现问题，请重试");
          setIsGenerating(false);
        }
      };

      // 连接超时检测
      const timeout = setTimeout(() => {
        console.log("⏰ 检查连接超时，当前状态:", eventSource.readyState);
        if (
          eventSourceRef.current &&
          eventSourceRef.current.readyState === EventSource.CONNECTING
        ) {
          console.error("⏱️ SSE连接超时");
          setError("连接超时，请检查网络或后端服务");
          setIsGenerating(false);
          eventSourceRef.current.close();
          eventSourceRef.current = null;
        }
      }, 15000); // 15秒超时
    } catch (err) {
      console.error("❌ 创建SSE连接失败:", err);
      setError("无法建立连接，请重试");
      setIsGenerating(false);
    }
  }, [
    presentationId,
    sessionToken,
    selectedModel,
    handleStreamEvent,
    isCompleted,
  ]);

  const stopGeneration = useCallback(() => {
    console.log("🛑 手动停止SSE连接");

    // 标记为应该关闭
    connectionStateRef.current.shouldClose = true;

    if (eventSourceRef.current) {
      eventSourceRef.current.close();
      eventSourceRef.current = null;
    }
    setIsGenerating(false);
    setStatus("已停止生成");
  }, []);

  // 清理函数
  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        console.log("🧹 清理SSE连接");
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
    setCurrentSlide,
    startGeneration,
    stopGeneration,
  };
};
