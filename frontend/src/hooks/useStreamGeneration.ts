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
  }, [initialSlideCount]);

  const handleStreamEvent = useCallback((event: StreamEvent) => {
    switch (event.type) {
      case "status":
        setStatus(event.status || "处理中...");
        break;

      case "chunk":
        if (event.slide_index !== undefined && event.chunk) {
          setSlides((prevSlides) => {
            const newSlides = [...prevSlides];
            const slideIndex = event.slide_index!;

            if (slideIndex < newSlides.length) {
              if (event.element_type === "title") {
                // 流式更新标题
                newSlides[slideIndex] = {
                  ...newSlides[slideIndex],
                  title:
                    (newSlides[slideIndex].title === `幻灯片 ${slideIndex + 1}`
                      ? ""
                      : newSlides[slideIndex].title) + event.chunk!,
                };
              } else if (event.element_type === "content") {
                // 流式更新内容
                newSlides[slideIndex] = {
                  ...newSlides[slideIndex],
                  content:
                    (newSlides[slideIndex].content === "正在生成内容..."
                      ? ""
                      : newSlides[slideIndex].content) + event.chunk!,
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
        setStatus("生成完成！");
        setIsGenerating(false);
        setIsCompleted(true);
        if (eventSourceRef.current) {
          eventSourceRef.current.close();
        }
        break;

      case "error":
        setError(event.error || "生成过程中出现错误");
        setIsGenerating(false);
        if (eventSourceRef.current) {
          eventSourceRef.current.close();
        }
        break;
    }
  }, []);

  const startGeneration = useCallback(() => {
    if (!sessionToken || !presentationId) {
      setError("缺少会话参数");
      return;
    }

    setIsGenerating(true);
    setError(null);

    // 获取认证token
    const authData = localStorage.getItem("auth_tokens");
    let accessToken = "";

    if (authData) {
      try {
        const tokens = JSON.parse(authData);
        accessToken = tokens.access_token;
      } catch (error) {
        console.error("解析认证信息失败:", error);
      }
    }

    const modelParam = selectedModel
      ? `&ai_model_name=${encodeURIComponent(selectedModel)}`
      : "";

    const authParam = accessToken
      ? `&access_token=${encodeURIComponent(accessToken)}`
      : "";

    const baseUrl =
      process.env.NODE_ENV === "development"
        ? "/api/v1"
        : process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

    const eventSource = new EventSource(
      `${baseUrl}/generate/stream/${sessionToken}?presentation_id=${presentationId}${modelParam}${authParam}`
    );

    eventSourceRef.current = eventSource;

    eventSource.onmessage = (event) => {
      try {
        const data: StreamEvent = JSON.parse(event.data);
        handleStreamEvent(data);
      } catch (err) {
        console.error("解析SSE事件失败:", err);
      }
    };

    eventSource.onerror = (error) => {
      console.error("SSE连接错误:", error);
      setError("连接中断，请重试");
      setIsGenerating(false);
      eventSource.close();
    };
  }, [presentationId, sessionToken, selectedModel, handleStreamEvent]);

  const stopGeneration = useCallback(() => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
    }
    setIsGenerating(false);
  }, []);

  // 清理函数
  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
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
