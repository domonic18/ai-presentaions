"use client";

import { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Play, Square, Download } from "lucide-react";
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
  const [title, setTitle] = useState("");
  const [language, setLanguage] = useState("zh");
  const [tone, setTone] = useState("professional");
  const [selectedModel, setSelectedModel] = useState("");
  const [outline, setOutline] = useState("");
  const [controller, setController] = useState<AbortController | null>(null);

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
  const enabledModels = textModels.filter((model) => model.enabled);
  const defaultTextModel = modelsResponse?.data?.defaults?.text_model;

  // 初始化模型选择
  useEffect(() => {
    if (enabledModels.length > 0 && !selectedModel) {
      if (defaultTextModel && enabledModels.some(model => model.name === defaultTextModel)) {
        setSelectedModel(defaultTextModel);
      } else if (enabledModels.length > 0) {
        const firstModel = enabledModels[0];
        if (firstModel) {
          setSelectedModel(firstModel.name);
        }
      }
    }
  }, [enabledModels, selectedModel, defaultTextModel]);

  const sampleOutline = JSON.stringify([
    "# 可再生能源的重要性\n- 可再生能源是应对气候变化的关键\n- 有助于减少对化石燃料的依赖\n- 促进能源结构的多元化",
    "# 太阳能技术的发展\n- 光伏技术效率不断提高\n- 新型太阳能电池材料的应用\n- 太阳能发电成本持续下降",
    "# 风能技术的进步\n- 风力发电机设计更加高效\n- 海上风电成为新的增长点\n- 智能控制技术提升风能利用率",
    "# 生物质能源的创新\n- 利用农业废弃物和城市垃圾作为原料\n- 生物燃料生产工艺的改进\n- 生物质能源在交通领域的应用前景",
    "# 地热能的开发与利用\n- 地热资源分布广泛，潜力巨大\n- 增强型地热系统技术突破\n- 地热能在供暖和电力供应中的作用",
    "# 水能技术的新进展\n- 小水电站建设更加环保\n- 抽水蓄能电站平衡电网负荷\n- 潮汐能和波浪能的研究进展",
    "# 能源存储技术\n- 电池储能技术快速发展\n- 热能储存技术的应用\n- 氢能作为长期储能解决方案",
    "# 未来展望与挑战\n- 技术创新推动可再生能源普及\n- 政策支持和市场机制的作用\n- 面临的技术、经济和社会挑战"
  ], null, 2);

  const startStream = async () => {
    if (!title.trim() || !outline.trim()) {
      alert("请填写标题和大纲");
      return;
    }

    setIsStreaming(true);
    setStreamContent("");
    
    const abortController = new AbortController();
    setController(abortController);

    try {
      const headers: HeadersInit = {
        'Content-Type': 'application/json',
      };
      
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }

      console.log('🔍 [DEBUG] 开始流式请求');
      console.log('🔍 [DEBUG] 请求URL:', API_ENDPOINTS.GENERATION.SLIDES);
      console.log('🔍 [DEBUG] 请求头:', headers);
      console.log('🔍 [DEBUG] 请求体:', {
        title: title.trim(),
        outline: JSON.parse(outline),
        language,
        tone,
        model: selectedModel || undefined
      });

      const response = await fetch(API_ENDPOINTS.GENERATION.SLIDES, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          title: title.trim(),
          outline: JSON.parse(outline),
          language,
          tone,
          model: selectedModel || undefined
        }),
        signal: abortController.signal
      });

      console.log('🔍 [DEBUG] 响应状态:', response.status, response.statusText);
      console.log('🔍 [DEBUG] 响应头:', Object.fromEntries(response.headers.entries()));

      if (!response.ok) {
        const errorText = await response.text();
        console.error('🔍 [DEBUG] HTTP错误详情:', errorText);
        throw new Error(`HTTP error! status: ${response.status}, details: ${errorText}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error("无法读取响应流");
      }

      console.log('🔍 [DEBUG] 成功获取响应流读取器');

      const decoder = new TextDecoder();

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        console.log('🔍 [DEBUG] 收到流数据块:', chunk);
        
        // 直接添加文本内容到输出
        if (chunk && chunk.trim()) {
          console.log('🔍 [DEBUG] 添加内容:', chunk.length, '字符');
          setStreamContent(prev => prev + chunk);
        }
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

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">流式输出调试</h1>
        <p className="text-muted-foreground">
          测试幻灯片生成过程中的流式输出，实时查看后端响应内容
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 输入配置区域 */}
        <Card>
          <CardHeader>
            <CardTitle>生成配置</CardTitle>
            <CardDescription>
              设置幻灯片生成参数
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="title">标题</Label>
              <Input
                id="title"
                placeholder="输入演示文稿标题"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                disabled={isStreaming}
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="language">语言</Label>
              <Select value={language} onValueChange={setLanguage} disabled={isStreaming}>
                <SelectTrigger>
                  <SelectValue placeholder="选择语言" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="zh">中文</SelectItem>
                  <SelectItem value="en-US">English</SelectItem>
                  <SelectItem value="es">Español</SelectItem>
                  <SelectItem value="fr">Français</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label htmlFor="tone">语气风格</Label>
              <Select value={tone} onValueChange={setTone} disabled={isStreaming}>
                <SelectTrigger>
                  <SelectValue placeholder="选择语气" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="professional">专业</SelectItem>
                  <SelectItem value="creative">创意</SelectItem>
                  <SelectItem value="casual">随意</SelectItem>
                  <SelectItem value="formal">正式</SelectItem>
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
              ) : enabledModels.length === 0 ? (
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
                    <SelectValue placeholder="选择模型" />
                  </SelectTrigger>
                  <SelectContent>
                    {enabledModels.map((model) => (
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
              <Label htmlFor="outline">大纲（JSON格式）</Label>
              <Textarea
                id="outline"
                placeholder="输入大纲JSON"
                value={outline}
                onChange={(e) => setOutline(e.target.value)}
                disabled={isStreaming}
                rows={8}
                className="font-mono text-sm"
              />
              <Button
                variant="outline"
                size="sm"
                onClick={() => setOutline(sampleOutline)}
                disabled={isStreaming}
              >
                使用示例大纲
              </Button>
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
          </CardHeader>
          <CardContent>
            <div className="relative">
              {isStreaming && (
                <Badge className="absolute top-2 right-2" variant="secondary">
                  流式输出中...
                </Badge>
              )}
              <div className="bg-muted rounded-md p-4 min-h-[400px] max-h-[400px] overflow-auto">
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