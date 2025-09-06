"use client";

import { usePathname } from "next/navigation";
import { useEffect, useRef } from "react";
import { toast } from "sonner";

import { generateOutlineStreamAction } from "@/app/_actions/presentation/outlineActions";
import {
  type PresentationGenerationRequest,
} from "@/app/_actions/presentation/presentationActions";
import {
  SlideParser,
  type PlateSlide,
  type PlateNode,
  type ImageElement,
} from "@/components/presentation/utils/parser";
import { usePresentationState } from "@/states/presentation-state";
import { usePresentationStream, type StreamEvent } from "@/hooks/usePresentationStream";
import { API_ENDPOINTS } from "@/lib/api-config";

export function PresentationGenerationManager() {
  const {
    shouldStartOutlineGeneration,
    shouldStartPresentationGeneration,
    setShouldStartOutlineGeneration,
    setShouldStartPresentationGeneration,
    setOutline,
    setSlides,
    setIsGeneratingOutline,
    setIsGeneratingPresentation,
    resetGeneration,
    currentPresentationId,
    setConnectionState,
    setStreamProgress,
    imageModel,
  } = usePresentationState();

  // 基于当前路由控制在哪个页面触发何种流式逻辑
  const pathname = usePathname();
  const isOnGeneratePage =
    !!pathname && pathname.includes("/presentation/generate/");
  const isOnPresentationPage =
    !!pathname && pathname.includes("/presentation/") && !isOnGeneratePage;

  // SSE流式生成Hook
  const { connectionState, progress, startGeneration, stopGeneration, error } = 
    usePresentationStream();
  
  // 使用ref存储startGeneration函数引用，避免useEffect依赖问题
  const startGenerationRef = useRef(startGeneration);
  startGenerationRef.current = startGeneration;
  
  // 添加执行状态标志，防止重复执行
  const isExecutingGenerationRef = useRef(false);
  
  // Update global state with connection state and progress
  useEffect(() => {
    setConnectionState(connectionState);
    setStreamProgress(progress);
  }, [connectionState, progress, setConnectionState, setStreamProgress]);

  // Parser instance and RAF references
  const streamingParserRef = useRef(new SlideParser());
  const slidesBufferRef = useRef<PlateSlide[]>([]);
  // 原始XML累加缓冲，确保解析器拿到"累积内容"，便于增量抽取完整SECTION
  const slidesXmlBufferRef = useRef<string>("");
  const outlineBufferRef = useRef<string[]>([]);
  const slidesRafIdRef = useRef<number | null>(null);
  const outlineRafIdRef = useRef<number | null>(null);
  const requestIdRef = useRef<string>("");

  // Optimized updates using requestAnimationFrame
  const updateSlidesWithRAF = (): void => {
    setSlides(slidesBufferRef.current);
    slidesRafIdRef.current = null;
  };

  const updateOutlineWithRAF = (): void => {
    setOutline(outlineBufferRef.current);
    outlineRafIdRef.current = null;
  };

  // 处理图片就绪事件
  const handleImageReadyEvent = useRef((slideIndex: number, imageInfo: {
    id?: string;
    url?: string;
    cos_key?: string;
    model_name?: string;
    width?: number;
    height?: number;
    storage_type?: string;
    is_cos_stored?: boolean;
  }) => {
    console.log("🔍 [DEBUG] 处理图片就绪事件，幻灯片索引:", slideIndex, "图片信息:", imageInfo);
    
    // 更新对应幻灯片的图片信息
    const updatedSlides = [...slidesBufferRef.current];
    if (slideIndex < updatedSlides.length) {
      const slide = updatedSlides[slideIndex];
      if (!slide) return;
      
      // 检查是否已经有图片元素，如果没有则创建
      const hasImage = slide.content.some((node: PlateNode) => "type" in node && node.type === "img");
      
      if (!hasImage) {
        // 创建图片元素 - 如果URL不存在，使用图片ID构造访问URL
        const imageUrl = imageInfo.url ?? (imageInfo.id ? API_ENDPOINTS.IMAGES.URL(imageInfo.id) : "");
        const imageElement: ImageElement = {
          type: "img",
          url: imageUrl,
          query: imageInfo.cos_key ?? "", // 使用cos_key作为query
          children: [{ text: "" }]
        };
        
        // 将图片元素添加到幻灯片内容中
        slide.content = [...slide.content, imageElement];
        
        // 更新缓冲区
        slidesBufferRef.current = updatedSlides;
        
        // 触发UI更新
        if (slidesRafIdRef.current === null) {
          slidesRafIdRef.current = requestAnimationFrame(updateSlidesWithRAF);
        }
        
        console.log("🔍 [DEBUG] 已为幻灯片", slideIndex, "添加图片元素");
      } else {
        console.log("🔍 [DEBUG] 幻灯片", slideIndex, "已有图片元素，跳过更新");
      }
    }
  });

  // 处理SSE事件
  const handleStreamEvent = useRef((event: StreamEvent) => {
    console.log("🔍 [DEBUG] 收到SSE事件:", event.event, event.data);
    
    switch (event.event) {
      case 'slide_content':
        console.log("🔍 [DEBUG] 收到幻灯片内容事件，类型:", event.data.content_type);
        
        // 处理XML内容 - 支持多种内容类型
        let xmlContentToParse = '';
        
        if (event.data.content_type === 'xml' && event.data.content) {
          xmlContentToParse = event.data.content;
          console.log("🔍 [DEBUG] 收到XML内容，长度:", xmlContentToParse.length);
        } 
        else if (event.data.content_type === 'title' && event.data.xml_content) {
          xmlContentToParse = event.data.xml_content;
          console.log("🔍 [DEBUG] 从title事件收到XML内容，长度:", xmlContentToParse.length);
        }
        else if (event.data.content_type === 'content' && event.data.content) {
          xmlContentToParse = event.data.content;
          console.log("🔍 [DEBUG] 从content事件收到XML内容，长度:", xmlContentToParse.length);
        }
        
        if (xmlContentToParse) {
          // 将XML内容传递给现有的SlideParser保持兼容性
          slidesXmlBufferRef.current += xmlContentToParse;
          streamingParserRef.current.parseChunk(slidesXmlBufferRef.current);
          
          // Update slides in buffer
          slidesBufferRef.current = streamingParserRef.current.getAllSlides();
          console.log("🔍 [DEBUG] 解析后幻灯片数量:", slidesBufferRef.current.length);
          
          // Only schedule a new frame if one isn't already pending
          if (slidesRafIdRef.current === null) {
            slidesRafIdRef.current =
              requestAnimationFrame(updateSlidesWithRAF);
          }
        }
        break;
        
      case 'progress':
        console.log("🔍 [DEBUG] 进度更新:", event.data.progress, event.data);
        // 进度更新已经在hook中处理
        break;
        
      case 'complete':
        console.log("🔍 [DEBUG] 生成完成事件，幻灯片总数:", event.data.total_slides);
        // 生成完成，清理状态
        streamingParserRef.current.finalize();
        streamingParserRef.current.clearAllGeneratingMarks();
        const finalSlides = streamingParserRef.current.getAllSlides();
        setSlides(finalSlides);
        
        // 重置生成状态
        setShouldStartPresentationGeneration(false);
        
        console.log("🔍 [DEBUG] 演示文稿生成完成，后端已自动保存到数据库，最终幻灯片:", finalSlides.length);
        break;
        
      case 'error':
        console.error("❌ [ERROR] 流式生成错误:", event.data.content);
        toast.error("演示文稿生成失败: " + (event.data.content ?? "未知错误"));
        resetGeneration();
        break;
        
      case 'image_ready':
        console.log("🔍 [DEBUG] 图片就绪事件，幻灯片索引:", event.data.slide_index, "图片信息:", event.data.image_info);
        
        // 更新对应幻灯片的图片信息
        if (event.data.slide_index !== undefined && event.data.image_info) {
          handleImageReadyEvent.current(event.data.slide_index, event.data.image_info);
        }
        break;
        
      case 'heartbeat':
        console.log("🔍 [DEBUG] 心跳事件，时间戳:", event.data.timestamp);
        break;
        
      default:
        console.log("🔍 [DEBUG] 未知事件类型:", event.event);
    }
  });

  // Watch for outline generation start
  useEffect(() => {
    const startOutlineGeneration = async (): Promise<void> => {
      // 仅在大纲生成页面触发流式大纲
      if (!shouldStartOutlineGeneration || !isOnGeneratePage) return;

      const {
        presentationInput,
        language,
        currentPresentationTitle,
        selectedTextModel,
      } = usePresentationState.getState();

      // 🔍 添加调试信息 - 检查大纲生成的模型参数
      console.log("🔍 [DEBUG] Outline Generation - 开始生成大纲");
      console.log("🔍 [DEBUG] 当前选择的模型:", selectedTextModel);
      console.log(
        "🔍 [DEBUG] 演示文稿主题:",
        presentationInput ?? currentPresentationTitle
      );
      console.log("🔍 [DEBUG] 语言设置:", language);

      try {
        setIsGeneratingOutline(true);

        const requestData = {
          topic: presentationInput ?? currentPresentationTitle ?? "",
          language,
          selectedTextModel,
          numberOfCards: 8,
        };

        // 🔍 添加调试信息 - 检查发送到大纲API的请求体
        console.log(
          "🔍 [DEBUG] 发送到大纲API的请求体:",
          JSON.stringify(requestData, null, 2)
        );

        // 使用新的 _actions 方式进行流式生成
        const result = await generateOutlineStreamAction(
          requestData,
          (chunk: string) => {
            // 处理每个chunk
            const sections = chunk.split(/^# /gm).filter(Boolean);
            const outlineItems: string[] =
              sections.length > 0
                ? sections.map((section) => `# ${section}`.trim())
                : [chunk];

            // Store the latest outline in the buffer
            outlineBufferRef.current = [
              ...outlineBufferRef.current,
              ...outlineItems,
            ];

            // Only schedule a new frame if one isn't already pending
            if (outlineRafIdRef.current === null) {
              outlineRafIdRef.current =
                requestAnimationFrame(updateOutlineWithRAF);
            }
          }
        );

        if (!result.success) {
          throw new Error(result.error ?? "大纲生成失败");
        }

        // Parse the final outline
        const finalOutlineContent = result.outline ?? "";
        const finalSections = finalOutlineContent
          .split(/^# /gm)
          .filter(Boolean);
        const finalOutlineItems: string[] =
          finalSections.length > 0
            ? finalSections.map((section) => `# ${section}`.trim())
            : [finalOutlineContent];

        setOutline(finalOutlineItems);

        // 🔍 添加调试信息 - 大纲生成完成
        console.log(
          "🔍 [DEBUG] 大纲生成完成，生成的大纲项数量:",
          finalOutlineItems.length
        );
        console.log("🔍 [DEBUG] 生成的大纲内容:", finalOutlineItems);

        // 大纲保存现在由后端在生成完成后统一处理
        console.log("🔍 [DEBUG] 大纲生成完成，等待后端统一保存");
      } catch (error) {
        console.error("❌ [ERROR] Outline generation error:", error);
        toast.error("Failed to generate outline: " + (error as Error).message);
        resetGeneration();
      } finally {
        setIsGeneratingOutline(false);
        setShouldStartOutlineGeneration(false);

        // Cancel any pending outline animation frame
        if (outlineRafIdRef.current !== null) {
          cancelAnimationFrame(outlineRafIdRef.current);
          outlineRafIdRef.current = null;
        }
      }
    };

    void startOutlineGeneration();
  }, [shouldStartOutlineGeneration, isOnGeneratePage]);

  // 🔍 调试依赖项变化
  useEffect(() => {
    console.log("🔍 [DEBUG] Presentation Generation useEffect 依赖项变化:", {
      shouldStartPresentationGeneration,
      isOnPresentationPage,
      currentPresentationId,
      timestamp: Date.now()
    });
  }, [shouldStartPresentationGeneration, isOnPresentationPage, currentPresentationId]);

  // Watch for presentation generation start
  useEffect(() => {
    const startPresentationGeneration = async (): Promise<void> => {
      // 仅在演示文稿页面触发流式生成
      if (!shouldStartPresentationGeneration || !isOnPresentationPage) {
        console.log("🔍 [DEBUG] Presentation Generation - 跳过执行，条件不满足", {
          shouldStartPresentationGeneration,
          isOnPresentationPage
        });
        return;
      }

      // 🔍 防重复执行检查
      if (isExecutingGenerationRef.current) {
        console.log("❌ [WARNING] Presentation Generation - 检测到重复执行，跳过");
        return;
      }
      
      // 设置执行标志
      isExecutingGenerationRef.current = true;
      console.log("🔍 [DEBUG] Presentation Generation - 设置执行标志，开始生成");

      const {
        outline,
        presentationInput,
        language,
        presentationStyle,
        currentPresentationTitle,
        selectedTextModel,
      } = usePresentationState.getState();

      // 🔍 添加调试信息 - 检查获取到的模型参数
      console.log("🔍 [DEBUG] Presentation Generation - 开始生成演示文稿（SSE）");
      console.log("🔍 [DEBUG] 当前选择的模型:", selectedTextModel);
      console.log(
        "🔍 [DEBUG] 演示文稿标题:",
        presentationInput ?? currentPresentationTitle
      );
      console.log("🔍 [DEBUG] 语言设置:", language);
      console.log("🔍 [DEBUG] 演示风格:", presentationStyle);
      console.log("🔍 [DEBUG] 大纲数量:", outline?.length);

      try {
        // Reset the parser before starting a new generation
        streamingParserRef.current.reset();
        slidesXmlBufferRef.current = "";
        setIsGeneratingPresentation(true);
        
        // Pre-initialize with empty slides for skeleton loading
        const { outline, theme } = usePresentationState.getState();
        const initialSlides: PlateSlide[] = outline.map((_, index) => ({
          id: `skeleton-${index}-${Date.now()}`,
          content: [],
          alignment: "center" as const,
        }));
        setSlides(initialSlides);

        const requestData: PresentationGenerationRequest = {
          title: presentationInput ?? currentPresentationTitle ?? "",
          outline,
          slide_count: outline?.length || 8, // 使用大纲长度作为幻灯片数量
          language,
          tone: presentationStyle,
          theme: typeof theme === "string" ? theme : "default", // 添加主题
          model: selectedTextModel,
          image_model: imageModel, // 添加图像模型
        };

        // 🔍 添加调试信息 - 检查发送到后端的请求体
        console.log(
          "🔍 [DEBUG] 发送到后端的请求体:",
          JSON.stringify(requestData, null, 2)
        );

        // 生成唯一的请求ID
        requestIdRef.current = `req_${Date.now()}_${Math.random().toString(36).slice(2, 11)}`;
        
        if (!currentPresentationId) {
          throw new Error("当前演示文稿ID不存在");
        }

        // 启动SSE流式生成（一次请求同时启动生成和建立连接）
        await startGenerationRef.current(requestData, requestIdRef.current, handleStreamEvent.current);
        
        // 生成启动成功，立即重置状态防止重复触发
        setShouldStartPresentationGeneration(false);
        console.log("🔍 [DEBUG] 生成启动成功，重置shouldStartPresentationGeneration状态");

      } catch (error) {
        console.error("❌ [ERROR] Presentation generation error:", error);
        toast.error(
          "Failed to generate presentation: " + (error as Error).message
        );
        resetGeneration();
        setIsGeneratingPresentation(false);
        setShouldStartPresentationGeneration(false);
      } finally {
        // 清理执行标志，允许下次执行
        isExecutingGenerationRef.current = false;
        console.log("🔍 [DEBUG] Presentation Generation - 清理执行标志");
      }
    };

    void startPresentationGeneration();
  }, [shouldStartPresentationGeneration, isOnPresentationPage, currentPresentationId]);

  // 监听SSE连接状态变化
  useEffect(() => {
    if (connectionState === 'disconnected' && error) {
      toast.error("生成连接断开: " + error);
      setIsGeneratingPresentation(false);
      setShouldStartPresentationGeneration(false);
    }
  }, [connectionState, error, setIsGeneratingPresentation, setShouldStartPresentationGeneration]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (slidesRafIdRef.current !== null) {
        cancelAnimationFrame(slidesRafIdRef.current);
      }
      if (outlineRafIdRef.current !== null) {
        cancelAnimationFrame(outlineRafIdRef.current);
      }
      // 清理SSE连接
      stopGeneration();
    };
  }, [stopGeneration]);

  return null;
}
