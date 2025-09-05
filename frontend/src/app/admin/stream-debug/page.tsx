"use client";

import { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Play, Square, Download, ChevronDown, ChevronUp, Trash2 } from "lucide-react";
import { API_ENDPOINTS } from "@/lib/api-config";
import { getAvailableModels } from "@/app/_actions/models/modelActions";

export default function StreamDebugPage() {
  const getToken = () => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem("access_token");
    }
    return null;
  };
  
  const token = getToken();
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamContent, setStreamContent] = useState("");
  const [selectedEndpoint, setSelectedEndpoint] = useState("slides");
  const [selectedModel, setSelectedModel] = useState("");
  const [selectedImageModel, setSelectedImageModel] = useState("");
  const [requestParams, setRequestParams] = useState("");
  const [controller, setController] = useState<AbortController | null>(null);
  const [autoScroll, setAutoScroll] = useState(true);
  const [outputContainer, setOutputContainer] = useState<HTMLDivElement | null>(null);

  // API端点配置
  const API_ENDPOINTS_CONFIG = {
    slides: {
      name: "幻灯片生成",
      endpoint: API_ENDPOINTS.GENERATION.SLIDES,
      method: "POST",
      defaultParams: JSON.stringify({
        title: "可再生能源的重要性",
        outline: [
          "# 可再生能源的重要性\n- 可再生能源是应对气候变化的关键\n- 有助于减少对化石燃料的依赖\n- 促进能源结构的多元化",
          "# 太阳能技术的发展\n- 光伏技术效率不断提高\n- 新型太阳能电池材料的应用\n- 太阳能发电成本持续下降",
          "# 风能技术的进步\n- 风力发电机设计更加高效\n- 海上风电成为新的增长点\n- 智能控制技术提升风能利用率"
        ],
        language: "zh",
        tone: "professional"
      }, null, 2)
    },
    outline: {
      name: "大纲生成", 
      endpoint: API_ENDPOINTS.GENERATION.OUTLINE,
      method: "POST",
      defaultParams: JSON.stringify({
        prompt: "关于可再生能源的重要性和发展趋势",
        numberOfCards: 8,
        language: "zh"
      }, null, 2)
    },
    stream_presentation: {
      name: "流式演示文稿生成",
      endpoint: API_ENDPOINTS.PRESENTATIONS.BASE + "/stream",
      method: "POST",
      defaultParams: JSON.stringify({
        title: "测试演示文稿",
        outline: [
          "# 测试幻灯片 1\n- 这是第一张测试幻灯片\n- 用于验证流式生成功能",
          "# 测试幻灯片 2\n- 这是第二张测试幻灯片\n- 展示流式生成效果",
          "# 测试幻灯片 3\n- 这是第三张测试幻灯片\n- 测试完成状态",
          "# 测试幻灯片 4\n- 这是第四张测试幻灯片\n- 展示更多功能",
          "# 测试幻灯片 5\n- 这是第五张测试幻灯片\n- 测试结束"
        ],
        slide_count: 5,
        language: "zh-CN",
        tone: "professional",
        model: "qwen/qwen3-32b"
      }, null, 2)
    },
    stream_test: {
      name: "流式生成测试",
      endpoint: API_ENDPOINTS.PRESENTATIONS.BASE + "/stream/test",
      method: "POST",
      defaultParams: JSON.stringify({
        request_id: "test_" + Date.now(),
        slide_count: 3,
        theme: "professional",
        language: "zh-CN",
        presentation_style: "default",
        image_model: "dall-e-3"
      }, null, 2)
    }
  };

  // 初始化请求参数
  useEffect(() => {
    setRequestParams(API_ENDPOINTS_CONFIG[selectedEndpoint as keyof typeof API_ENDPOINTS_CONFIG].defaultParams);
  }, [selectedEndpoint]);

  // 处理文本模型选择变化
  useEffect(() => {
    if (selectedModel && requestParams) {
      try {
        const params = JSON.parse(requestParams);
        if (params.model !== selectedModel) {
          const updatedParams = { ...params, model: selectedModel };
          setRequestParams(JSON.stringify(updatedParams, null, 2));
        }
      } catch (e) {
        console.warn("无法解析JSON参数");
      }
    }
  }, [selectedModel, requestParams]);

  // 处理图片模型选择变化
  useEffect(() => {
    if (selectedImageModel && requestParams) {
      try {
        const params = JSON.parse(requestParams);
        if (params.image_model !== selectedImageModel) {
          const updatedParams = { ...params, image_model: selectedImageModel };
          setRequestParams(JSON.stringify(updatedParams, null, 2));
        }
      } catch (e) {
        console.warn("无法解析JSON参数");
      }
    }
  }, [selectedImageModel, requestParams]);

  // 获取模型列表
  const {
    data: modelsResponse,
    isLoading: isLoadingModels,
    isError: isModelsError,
    error: modelsError,
  } = useQuery({
    queryKey: ["models", "all"],
    queryFn: () => getAvailableModels(),
    staleTime: 5 * 60 * 1000,
    retry: 2,
  });

  const textModels = modelsResponse?.data?.text_models ?? [];
  const imageModels = modelsResponse?.data?.image_models ?? [];
  const enabledTextModels = textModels.filter((model) => model.enabled);
  const enabledImageModels = imageModels.filter((model) => model.enabled);
  const defaultTextModel = modelsResponse?.data?.defaults?.text_model;
  const defaultImageModel = modelsResponse?.data?.defaults?.image_model;

  // 初始化文本模型选择
  useEffect(() => {
    if (enabledTextModels.length > 0 && !selectedModel) {
      if (defaultTextModel && enabledTextModels.some(model => model.name === defaultTextModel)) {
        setSelectedModel(defaultTextModel);
      } else if (enabledTextModels.length > 0) {
        const firstModel = enabledTextModels[0];
        if (firstModel) {
          setSelectedModel(firstModel.name);
        }
      }
    }
  }, [enabledTextModels, selectedModel, defaultTextModel]);

  // 初始化图片模型选择
  useEffect(() => {
    if (enabledImageModels.length > 0 && !selectedImageModel) {
      if (defaultImageModel && enabledImageModels.some(model => model.name === defaultImageModel)) {
        setSelectedImageModel(defaultImageModel);
      } else if (enabledImageModels.length > 0) {
        const firstModel = enabledImageModels[0];
        if (firstModel) {
          setSelectedImageModel(firstModel.name);
        }
      }
    }
  }, [enabledImageModels, selectedImageModel, defaultImageModel]);

  // 自动滚动功能
  useEffect(() => {
    if (autoScroll && outputContainer) {
      outputContainer.scrollTop = outputContainer.scrollHeight;
    }
  }, [streamContent, autoScroll, outputContainer]);


  const startStream = async () => {
    if (!requestParams.trim()) {
      alert("请填写请求参数");
      return;
    }

    setIsStreaming(true);
    setStreamContent("");
    
    const abortController = new AbortController();
    setController(abortController);

    try {
      const endpointConfig = API_ENDPOINTS_CONFIG[selectedEndpoint as keyof typeof API_ENDPOINTS_CONFIG];
      const headers: HeadersInit = {};
      
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }

      let requestParamsObj;
      try {
        requestParamsObj = JSON.parse(requestParams);
        // 如果选择了模型，添加到请求参数中
        if (selectedModel) {
          requestParamsObj.model = selectedModel;
        }
      } catch (e) {
        alert("请求参数格式错误，必须是有效的JSON");
        setIsStreaming(false);
        return;
      }

      console.log('🔍 [DEBUG] 开始流式请求');
      console.log('🔍 [DEBUG] 请求URL:', endpointConfig.endpoint);
      console.log('🔍 [DEBUG] 请求头:', headers);
      console.log('🔍 [DEBUG] 请求参数:', requestParamsObj);

      let url = endpointConfig.endpoint;
      let requestOptions: RequestInit = {
        method: endpointConfig.method,
        headers,
        signal: abortController.signal
      };

      // 根据请求方法处理参数
      if (endpointConfig.method === 'GET') {
        // GET请求：将参数添加到URL查询字符串
        const queryParams = new URLSearchParams();
        Object.entries(requestParamsObj).forEach(([key, value]) => {
          if (value !== undefined && value !== null) {
            queryParams.append(key, String(value));
          }
        });
        url += '?' + queryParams.toString();
      } else {
        // POST请求：将参数添加到请求体
        requestOptions.headers = {
          ...requestOptions.headers,
          'Content-Type': 'application/json',
        };
        requestOptions.body = JSON.stringify(requestParamsObj);
      }

      const response = await fetch(url, requestOptions);

      console.log('🔍 [DEBUG] 响应状态:', response.status, response.statusText);
      console.log('🔍 [DEBUG] 响应头:', Object.fromEntries(response.headers.entries()));

      if (!response.ok) {
        const errorText = await response.text();
        console.error('🔍 [DEBUG] HTTP错误详情:', errorText);
        throw new Error(`HTTP error! status: ${response.status}, details: ${errorText}`);
      }

      // 检查是否是SSE响应
      const contentType = response.headers.get('content-type');
      if (contentType && contentType.includes('text/event-stream')) {
        console.log('🔍 [DEBUG] 检测到SSE流式响应');
        await handleSSEStream(response, abortController);
      } else {
        console.log('🔍 [DEBUG] 普通流式响应');
        await handleRegularStream(response, abortController);
      }
    } catch (error: any) {
      if (error.name === 'AbortError') {
        setStreamContent(prev => prev + "\n\n[流式输出已中止]");
      } else {
        setStreamContent(prev => prev + `\n\n[错误: ${error.message}]`);
      }
    } finally {
      setIsStreaming(false);
      setController(null);
    }
  };

  const handleSSEStream = async (response: Response, abortController: AbortController) => {
    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error("无法读取响应流");
    }

    console.log('🔍 [DEBUG] 开始处理SSE流');
    
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      if (abortController.signal.aborted) {
        console.log('🔍 [DEBUG] 流式请求已被中止');
        break;
      }

      const chunk = decoder.decode(value, { stream: true });
      buffer += chunk;

      // 处理SSE事件
      const lines = buffer.split('\n');
      buffer = lines.pop() || ''; // 保留未完成的行

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const eventData = line.slice(6).trim();
          if (eventData) {
            try {
              // 尝试解析JSON事件数据
              const parsedEvent = JSON.parse(eventData);
              console.log('🔍 [DEBUG] SSE事件:', parsedEvent);
              
              // 格式化输出事件信息
              const formattedOutput = `[${new Date().toISOString()}] ${parsedEvent.event}: ${JSON.stringify(parsedEvent.data, null, 2)}\n\n`;
              setStreamContent(prev => prev + formattedOutput);
            } catch (e) {
              // 如果不是JSON，直接显示原始数据
              console.log('🔍 [DEBUG] 原始SSE数据:', eventData);
              setStreamContent(prev => prev + `[${new Date().toISOString()}] DATA: ${eventData}\n\n`);
            }
          }
        } else if (line.startsWith('event: ')) {
          const eventType = line.slice(7).trim();
          console.log('🔍 [DEBUG] SSE事件类型:', eventType);
        } else if (line.startsWith('id: ')) {
          const eventId = line.slice(4).trim();
          console.log('🔍 [DEBUG] SSE事件ID:', eventId);
        } else if (line.startsWith('retry: ')) {
          const retryMs = line.slice(7).trim();
          console.log('🔍 [DEBUG] SSE重试时间:', retryMs);
        }
      }
    }
  };

  const handleRegularStream = async (response: Response, abortController: AbortController) => {
    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error("无法读取响应流");
    }

    console.log('🔍 [DEBUG] 开始处理普通流');

    const decoder = new TextDecoder();

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      if (abortController.signal.aborted) {
        console.log('🔍 [DEBUG] 流式请求已被中止');
        break;
      }

      const chunk = decoder.decode(value, { stream: true });
      console.log('🔍 [DEBUG] 收到流数据块:', chunk);
      
      // 直接添加文本内容到输出
      if (chunk && chunk.trim()) {
        console.log('🔍 [DEBUG] 添加内容:', chunk.length, '字符');
        setStreamContent(prev => prev + chunk);
      }
    }
  };

  const stopStream = () => {
    if (controller) {
      controller.abort();
    }
  };

  const downloadContent = () => {
    const blob = new Blob([streamContent], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `stream-debug-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const clearContent = () => {
    setStreamContent("");
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">流式输出调试</h1>
        <p className="text-muted-foreground">
          测试AI生成API的流式输出，实时查看后端响应内容
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 输入配置区域 */}
        <Card>
          <CardHeader>
            <CardTitle>API调试配置</CardTitle>
            <CardDescription>
              选择API端点并配置请求参数
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="api-endpoint">API端点</Label>
              <Select value={selectedEndpoint} onValueChange={setSelectedEndpoint} disabled={isStreaming}>
                <SelectTrigger>
                  <SelectValue placeholder="选择API端点" />
                </SelectTrigger>
                <SelectContent>
                  {Object.entries(API_ENDPOINTS_CONFIG).map(([key, config]) => (
                    <SelectItem key={key} value={key}>
                      {config.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label htmlFor="model">文本模型</Label>
              {isLoadingModels ? (
                <Skeleton className="h-10 w-full rounded-md" />
              ) : isModelsError ? (
                <div className="flex items-center space-x-2 rounded-md border border-red-300 bg-red-50 p-3">
                  <Badge variant="destructive" className="text-xs">
                    错误
                  </Badge>
                  <span className="text-sm text-red-600">无法加载模型列表</span>
                </div>
              ) : enabledTextModels.length === 0 ? (
                <div className="flex items-center space-x-2 rounded-md border border-yellow-300 bg-yellow-50 p-3">
                  <Badge variant="secondary" className="text-xs">
                    无模型
                  </Badge>
                  <span className="text-sm text-yellow-700">
                    暂无可用的文本生成模型
                  </span>
                </div>
              ) : (
                <Select 
                  value={selectedModel} 
                  onValueChange={setSelectedModel}
                  disabled={isStreaming}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="选择模型（可选）" />
                  </SelectTrigger>
                  <SelectContent>
                    {enabledTextModels.map((model: any) => (
                      <SelectItem key={model.name} value={model.name}>
                        <div className="flex w-full items-center justify-between">
                          <div className="flex flex-col">
                            <span className="font-medium text-gray-900 dark:text-gray-100">
                              {model.description}
                            </span>
                            <span className="text-xs text-gray-500 dark:text-gray-400">
                              {model.name}
                            </span>
                          </div>
                          <Badge
                            variant="outline"
                            className="ml-2 text-xs border-gray-300 text-gray-600 dark:border-gray-600 dark:text-gray-300"
                          >
                            {model.provider}
                          </Badge>
                        </div>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="image-model">图片模型</Label>
              {isLoadingModels ? (
                <Skeleton className="h-10 w-full rounded-md" />
              ) : isModelsError ? (
                <div className="flex items-center space-x-2 rounded-md border border-red-300 bg-red-50 p-3">
                  <Badge variant="destructive" className="text-xs">
                    错误
                  </Badge>
                  <span className="text-sm text-red-600">无法加载模型列表</span>
                </div>
              ) : enabledImageModels.length === 0 ? (
                <div className="flex items-center space-x-2 rounded-md border border-yellow-300 bg-yellow-50 p-3">
                  <Badge variant="secondary" className="text-xs">
                    无模型
                  </Badge>
                  <span className="text-sm text-yellow-700">
                    暂无可用的图片生成模型
                  </span>
                </div>
              ) : (
                <Select 
                  value={selectedImageModel} 
                  onValueChange={setSelectedImageModel}
                  disabled={isStreaming}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="选择图片模型（可选）" />
                  </SelectTrigger>
                  <SelectContent>
                    {enabledImageModels.map((model: any) => (
                      <SelectItem key={model.name} value={model.name}>
                        <div className="flex w-full items-center justify-between">
                          <div className="flex flex-col">
                            <span className="font-medium text-gray-900 dark:text-gray-100">
                              {model.description}
                            </span>
                            <span className="text-xs text-gray-500 dark:text-gray-400">
                              {model.name}
                            </span>
                          </div>
                          <Badge
                            variant="outline"
                            className="ml-2 text-xs border-gray-300 text-gray-600 dark:border-gray-600 dark:text-gray-300"
                          >
                            {model.provider}
                          </Badge>
                        </div>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="request-params">请求参数（JSON格式）</Label>
              <Textarea
                id="request-params"
                placeholder="输入请求参数JSON"
                value={requestParams}
                onChange={(e) => setRequestParams(e.target.value)}
                disabled={isStreaming}
                rows={12}
                className="font-mono text-sm"
              />
            </div>

            <div className="flex gap-2">
              <Button
                onClick={startStream}
                disabled={isStreaming}
                className="gap-2"
              >
                <Play className="h-4 w-4" />
                开始流式输出
              </Button>
              <Button
                variant="destructive"
                onClick={stopStream}
                disabled={!isStreaming}
                className="gap-2"
              >
                <Square className="h-4 w-4" />
                停止
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* 输出显示区域 */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>流式输出</CardTitle>
                <CardDescription>
                  实时显示后端响应内容
                </CardDescription>
              </div>
              <div className="flex gap-2">
                <Button
                  variant={autoScroll ? "default" : "outline"}
                  size="sm"
                  onClick={() => setAutoScroll(!autoScroll)}
                  className="gap-2"
                >
                  {autoScroll ? <ChevronDown className="h-4 w-4" /> : <ChevronUp className="h-4 w-4" />}
                  {autoScroll ? "自动滚动" : "手动滚动"}
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={clearContent}
                  disabled={!streamContent}
                  className="gap-2"
                >
                  <Trash2 className="h-4 w-4" />
                  清空
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={downloadContent}
                  disabled={!streamContent}
                  className="gap-2"
                >
                  <Download className="h-4 w-4" />
                  下载
                </Button>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="relative">
              {isStreaming && (
                <Badge className="absolute top-2 right-2" variant="secondary">
                  流式输出中...
                </Badge>
              )}
              <div 
                ref={setOutputContainer}
                className="bg-muted rounded-md p-4 min-h-[600px] max-h-[600px] overflow-auto"
              >
                <pre className="text-sm whitespace-pre-wrap break-words font-mono">
                  {streamContent || "输出内容将在这里显示..."}
                </pre>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}