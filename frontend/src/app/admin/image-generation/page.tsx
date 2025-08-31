"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Textarea } from "@/components/ui/textarea";
import { Switch } from "@/components/ui/switch";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Slider } from "@/components/ui/slider";
import { Separator } from "@/components/ui/separator";
import { Skeleton } from "@/components/ui/skeleton";
import { 
  RefreshCw, 
  CheckCircle, 
  AlertCircle,
  ImageIcon,
  Play,
  Settings,
  History
} from "lucide-react";
import { toast } from "sonner";
import { authClient } from "@/lib/auth/auth-client";
import { API_BASE_URL } from "@/lib/api-config";
import { useQuery } from "@tanstack/react-query";
import { getAvailableModels } from "@/app/_actions/models/modelActions";

interface GenerationStep {
  name: string;
  status: "pending" | "processing" | "completed" | "error";
  message?: string;
  data?: any;
}


interface LogEntry {
  timestamp: string;
  level: 'info' | 'success' | 'warning' | 'error';
  message: string;
  details?: any;
}

interface SearchConfig {
  enabled: boolean;
  match_threshold: number;
  confidence_threshold: number;
  limit: number;
}

interface GenerationConfig {
  model_name: string;
  width: number;
  height: number;
  quality: string;
  style: string;
}

export default function ImageGenerationPage() {
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [steps, setSteps] = useState<GenerationStep[]>([]);
  const [generatedImage, setGeneratedImage] = useState<string | null>(null);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [showAdvanced, setShowAdvanced] = useState(false);
  
  // 搜索配置
  const [searchConfig, setSearchConfig] = useState<SearchConfig>({
    enabled: true,
    match_threshold: 70,
    confidence_threshold: 50,
    limit: 3
  });
  
  // 生成配置
  const [generationConfig, setGenerationConfig] = useState<GenerationConfig>({
    model_name: "dall-e-3",
    width: 1024,
    height: 1024,
    quality: "standard",
    style: "vivid"
  });

  // 获取图像模型列表
  const {
    data: modelsResponse,
    isLoading: modelsLoading,
    isError: modelsError,
    error: modelsErrorDetail,
  } = useQuery({
    queryKey: ["models", "all"],
    queryFn: () => getAvailableModels(),
    staleTime: 5 * 60 * 1000, // 5分钟缓存
    retry: 2,
  });

  const imageModels = modelsResponse?.data?.image_models ?? [];
  const enabledImageModels = imageModels.filter((model) => model.enabled);
  const modelDefaults = modelsResponse?.data?.defaults ?? {};

  // 调试日志
  useEffect(() => {
    if (modelsResponse) {
      console.log('Models API Response:', modelsResponse);
      console.log('Image Models:', imageModels);
      console.log('Enabled Image Models:', enabledImageModels);
      console.log('Model Defaults:', modelDefaults);
    }
  }, [modelsResponse, imageModels, enabledImageModels, modelDefaults]);

  // 设置默认模型
  useEffect(() => {
    if (modelsResponse?.success && !generationConfig.model_name) {
      // 优先使用系统默认模型
      const defaultImageModel = modelDefaults.image_model;
      if (defaultImageModel && enabledImageModels.some(model => model.name === defaultImageModel)) {
        setGenerationConfig(prev => ({
          ...prev,
          model_name: defaultImageModel
        }));
        addLog('info', `使用系统默认模型: ${defaultImageModel}`);
      } else if (enabledImageModels.length > 0) {
        // 如果没有系统默认或默认模型未启用，使用第一个可用模型
        const firstModel = enabledImageModels[0];
        setGenerationConfig(prev => ({
          ...prev,
          model_name: firstModel.name
        }));
        addLog('info', `使用第一个可用模型: ${firstModel.name}`);
      }
    }
  }, [modelsResponse, enabledImageModels, modelDefaults, generationConfig.model_name]);

  const addLog = (level: LogEntry['level'], message: string, details?: any) => {
    const newLog: LogEntry = {
      timestamp: new Date().toLocaleTimeString(),
      level,
      message,
      details
    };
    setLogs(prev => [newLog, ...prev.slice(0, 49)]);
  };

  const workflowSteps: GenerationStep[] = [
    { name: "输入提示词", status: "pending" },
    { name: searchConfig.enabled ? "智能搜索" : "跳过搜索", status: "pending" },
    { name: "AI图片生成", status: "pending" },
    { name: "COS存储", status: "pending" },
    { name: "数据库记录", status: "pending" },
    { name: "流程完成", status: "pending" }
  ];

  const updateStepStatus = (stepIndex: number, status: GenerationStep["status"], message?: string, data?: any) => {
    setSteps(prev => prev.map((step, index) => 
      index === stepIndex ? { ...step, status, message, data } : step
    ));
  };

  const executeWorkflow = async () => {
    if (!prompt.trim()) {
      toast.error("请输入图片描述");
      addLog('error', '请输入图片描述');
      return;
    }

    try {
      setLoading(true);
      setSteps(workflowSteps.map(step => ({ ...step })));
      setGeneratedImage(null);
      
      addLog('info', '开始完整图片生成流程', {
        prompt: prompt.trim(),
        search_enabled: searchConfig.enabled,
        generation_config: generationConfig
      });

      // 步骤1: 输入提示词（已完成）
      updateStepStatus(0, "completed", "提示词已输入");
      addLog('success', '提示词已输入');
      await new Promise(resolve => setTimeout(resolve, 500));

      // 步骤2-5: 调用集成生成API（后端处理完整流程）
      if (searchConfig.enabled) {
        updateStepStatus(1, "processing", "开始智能搜索...");
        addLog('info', '开始智能搜索', { search_config: searchConfig });
      } else {
        updateStepStatus(1, "completed", "跳过智能搜索");
        addLog('info', '已跳过智能搜索');
      }
      
      updateStepStatus(2, "pending", "等待搜索结果");
      updateStepStatus(3, "pending", "等待生成结果");
      updateStepStatus(4, "pending", "等待存储结果");
      
      const requestBody = {
        prompt: prompt.trim(),
        model_name: generationConfig.model_name,
        width: generationConfig.width,
        height: generationConfig.height,
        quality: generationConfig.quality,
        style: generationConfig.style,
        // 搜索配置参数
        search_enabled: searchConfig.enabled,
        match_threshold: searchConfig.match_threshold,
        confidence_threshold: searchConfig.confidence_threshold,
        search_limit: searchConfig.limit
      };
      
      addLog('info', '调用后端集成API', { request_body: requestBody });
      
      const generateResponse = await fetch(`${API_BASE_URL}/api/v1/images/generate/`, {
        method: "POST",
        headers: {
          ...authClient.getAuthHeaders(),
          "Content-Type": "application/json",
        },
        body: JSON.stringify(requestBody),
      });

      addLog('info', `后端API响应状态: ${generateResponse.status}`);
      
      if (!generateResponse.ok) {
        const errorData = await generateResponse.json();
        addLog('error', '后端API响应错误', { status: generateResponse.status, error: errorData });
        throw new Error(errorData.detail || errorData.message || "API请求失败");
      }
      
      const generateData = await generateResponse.json();
      addLog('success', '后端API响应成功', { response: generateData });
      
      if (generateData.success) {
        // 根据是否复用图片更新步骤状态
        if (generateData.reused) {
          updateStepStatus(1, "completed", "找到相似图片，直接复用");
          updateStepStatus(2, "completed", "跳过生成，使用现有图片");
          updateStepStatus(3, "completed", "图片已就绪");
          updateStepStatus(4, "completed", "使用现有记录");
          addLog('success', '找到相似图片，复用现有图片', { image_info: generateData.image });
          toast.success("找到相似图片，直接使用现有图片");
        } else {
          updateStepStatus(1, searchConfig.enabled ? "completed" : "completed", searchConfig.enabled ? "未找到相似图片" : "跳过搜索");
          updateStepStatus(2, "completed", "调用AI生成新图片");
          updateStepStatus(3, "completed", "上传到COS存储");
          updateStepStatus(4, "completed", "保存数据库记录");
          addLog('success', '生成新图片并保存成功', { image_info: generateData.image });
          toast.success("图片生成并保存成功");
        }
        
        updateStepStatus(5, "completed", "完整流程执行成功");
        addLog('success', '完整流程执行成功');
        
        if (generateData.image && generateData.image.url) {
          setGeneratedImage(generateData.image.url);
          addLog('success', '图片URL设置成功', { url: generateData.image.url });
        }
      } else {
        addLog('error', '图片生成失败', { response: generateData });
        throw new Error(generateData.message || "图片生成失败");
      }

    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : "流程执行失败";
      
      addLog('error', '流程执行失败', { error: errorMessage });
      
      // 标记所有后续步骤为错误
      const currentStepIndex = steps.findIndex(step => step.status === "processing");
      if (currentStepIndex !== -1) {
        updateStepStatus(currentStepIndex, "error", errorMessage);
        
        // 标记所有后续步骤为pending（未执行）
        for (let i = currentStepIndex + 1; i < steps.length; i++) {
          updateStepStatus(i, "pending");
        }
      }
      
      toast.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const getLogColor = (level: LogEntry['level']) => {
    switch (level) {
      case 'success': return 'text-green-600';
      case 'error': return 'text-red-600';
      case 'warning': return 'text-yellow-600';
      default: return 'text-gray-600';
    }
  };


  return (
    <div className="flex h-[calc(100vh-6rem)] gap-6">
      {/* 主内容区域 */}
      <div className="flex-1 space-y-6">
        {/* 页面标题 */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">图片生成集成</h1>
            <p className="text-muted-foreground">智能图片生成与搜索集成</p>
          </div>
          <div className="flex items-center gap-2">
            <Badge variant="outline" className="text-xs">
              {searchConfig.enabled ? '启用搜索' : '禁用搜索'}
            </Badge>
            <Button
              variant="outline"
              size="sm"
              onClick={() => setShowAdvanced(!showAdvanced)}
            >
              <Settings className="h-4 w-4 mr-2" />
              {showAdvanced ? '隐藏高级设置' : '显示高级设置'}
            </Button>
          </div>
        </div>

        {/* 高级设置 */}
        {showAdvanced && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Settings className="h-5 w-5" />
                高级配置
              </CardTitle>
              <CardDescription>配置MetaInsight搜索和图片生成参数</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* MetaInsight搜索配置 */}
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="space-y-1">
                    <Label className="text-sm font-medium">启用MetaInsight智能搜索</Label>
                    <p className="text-xs text-muted-foreground">优先搜索现有图片，避免重复生成</p>
                  </div>
                  <Switch
                    checked={searchConfig.enabled}
                    onCheckedChange={(checked) => 
                      setSearchConfig(prev => ({ ...prev, enabled: checked }))
                    }
                  />
                </div>
                
                {searchConfig.enabled && (
                  <div className="space-y-4 p-4 border rounded-lg bg-muted/20">
                    <div className="space-y-2">
                      <Label className="text-sm">匹配阈值: {searchConfig.match_threshold}%</Label>
                      <Slider
                        value={[searchConfig.match_threshold]}
                        onValueChange={(value) => 
                          setSearchConfig(prev => ({ ...prev, match_threshold: value[0] ?? 70 }))
                        }
                        min={50}
                        max={95}
                        step={1}
                        className="w-full"
                      />
                      <p className="text-xs text-muted-foreground">控制提示词匹配的严格程度</p>
                    </div>
                    
                    <div className="space-y-2">
                      <Label className="text-sm">置信度阈值: {searchConfig.confidence_threshold}%</Label>
                      <Slider
                        value={[searchConfig.confidence_threshold]}
                        onValueChange={(value) => 
                          setSearchConfig(prev => ({ ...prev, confidence_threshold: value[0] ?? 50 }))
                        }
                        min={30}
                        max={80}
                        step={1}
                        className="w-full"
                      />
                      <p className="text-xs text-muted-foreground">控制图片相似度判断的严格程度</p>
                    </div>
                    
                    <div className="space-y-2">
                      <Label className="text-sm">搜索结果数量</Label>
                      <Select
                        value={searchConfig.limit.toString()}
                        onValueChange={(value) => 
                          setSearchConfig(prev => ({ ...prev, limit: parseInt(value) }))
                        }
                      >
                        <SelectTrigger>
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="1">1个结果</SelectItem>
                          <SelectItem value="3">3个结果</SelectItem>
                          <SelectItem value="5">5个结果</SelectItem>
                          <SelectItem value="10">10个结果</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                  </div>
                )}
              </div>

              <Separator />

              {/* 图片生成配置 */}
              <div className="space-y-4">
                <Label className="text-sm font-medium">图片生成参数</Label>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label className="text-sm">生成模型</Label>
                    <Select
                      value={generationConfig.model_name}
                      onValueChange={(value) => {
                        setGenerationConfig(prev => ({ ...prev, model_name: value }));
                        addLog('info', `切换生成模型: ${value}`);
                      }}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="选择图像模型">
                          {generationConfig.model_name && (
                            <div className="flex items-center gap-2">
                              <span className="text-xs bg-muted px-2 py-1 rounded">
                                {enabledImageModels.find(m => m.name === generationConfig.model_name)?.provider || 'AI'}
                              </span>
                              <span>
                                {enabledImageModels.find(m => m.name === generationConfig.model_name)?.description || generationConfig.model_name}
                              </span>
                            </div>
                          )}
                        </SelectValue>
                      </SelectTrigger>
                      <SelectContent>
                        {modelsLoading ? (
                          <div className="p-2 text-sm text-muted-foreground">加载模型中...</div>
                        ) : modelsError ? (
                          <div className="p-2 text-sm text-destructive">
                            加载模型失败: {modelsErrorDetail?.message || '未知错误'}
                          </div>
                        ) : enabledImageModels.length === 0 ? (
                          <div className="p-2 text-sm text-muted-foreground">
                            暂无可用模型，请通过管理界面配置
                          </div>
                        ) : (
                          enabledImageModels.map((model) => (
                            <SelectItem key={model.name} value={model.name}>
                              <div className="flex w-full items-center justify-between">
                                <div className="flex flex-col">
                                  <span className="font-medium">
                                    {model.description || model.name}
                                  </span>
                                  <span className="text-xs text-muted-foreground">
                                    {model.name}
                                  </span>
                                </div>
                                <span className="ml-2 text-xs px-2 py-1 bg-muted rounded">
                                  {model.provider}
                                </span>
                              </div>
                            </SelectItem>
                          ))
                        )}
                      </SelectContent>
                    </Select>
                  </div>
                  
                  <div className="space-y-2">
                    <Label className="text-sm">图片尺寸</Label>
                    <Select
                      value={`${generationConfig.width}x${generationConfig.height}`}
                      onValueChange={(value) => {
                        const [width, height] = value.split('x').map(Number);
                        setGenerationConfig(prev => ({ 
                          ...prev, 
                          width: width ?? 1024, 
                          height: height ?? 1024 
                        }));
                      }}
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="1024x1024">1024×1024 (正方形)</SelectItem>
                        <SelectItem value="1792x1024">1792×1024 (宽屏)</SelectItem>
                        <SelectItem value="1024x1792">1024×1792 (竖屏)</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  
                  <div className="space-y-2">
                    <Label className="text-sm">图片质量</Label>
                    <Select
                      value={generationConfig.quality}
                      onValueChange={(value) => 
                        setGenerationConfig(prev => ({ ...prev, quality: value }))
                      }
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="standard">标准质量</SelectItem>
                        <SelectItem value="hd">高清质量</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  
                  <div className="space-y-2">
                    <Label className="text-sm">图片风格</Label>
                    <Select
                      value={generationConfig.style}
                      onValueChange={(value) => 
                        setGenerationConfig(prev => ({ ...prev, style: value }))
                      }
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="vivid">生动风格</SelectItem>
                        <SelectItem value="natural">自然风格</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* 输入区域 */}
          <Card>
            <CardHeader>
              <CardTitle>生成设置</CardTitle>
              <CardDescription>输入图片描述开始完整流程</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label>图片描述</Label>
                <Textarea
                  placeholder="详细描述您想要生成的图片，例如：现代简约的办公室场景，有落地窗、植物和简洁的办公桌"
                  value={prompt}
                  onChange={(e) => setPrompt(e.target.value)}
                  className="min-h-[100px]"
                />
                <div className="mt-2">
                  <Label className="text-xs text-muted-foreground mb-1 block">快速示例：</Label>
                  <div className="flex flex-wrap gap-2">
                    {[
                      "现代简约的办公室场景，有落地窗、植物和简洁的办公桌",
                      "未来科技感的城市夜景，霓虹灯光和飞行汽车",
                      "温馨的家庭客厅，有壁炉、沙发和书架",
                      "抽象的艺术图案，色彩鲜艳的几何形状"
                    ].map((sample, index) => (
                      <button
                        key={index}
                        type="button"
                        onClick={() => setPrompt(sample)}
                        className="text-xs bg-muted hover:bg-muted/80 px-2 py-1 rounded border transition-colors"
                      >
                        {sample.length > 20 ? sample.substring(0, 20) + '...' : sample}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
              
              <Button 
                onClick={executeWorkflow} 
                disabled={loading || !prompt.trim()}
                className="w-full"
              >
                {loading ? (
                  <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                ) : (
                  <Play className="h-4 w-4 mr-2" />
                )}
                {loading ? "执行中..." : "开始完整流程"}
              </Button>
            </CardContent>
          </Card>

          {/* 当前配置 */}
          <Card>
            <CardHeader>
              <CardTitle>当前配置</CardTitle>
              <CardDescription>确认当前生成配置参数</CardDescription>
            </CardHeader>
            <CardContent className="space-y-3 text-sm">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <div className="text-muted-foreground">搜索状态</div>
                  <div className="font-medium">{searchConfig.enabled ? '已启用' : '已禁用'}</div>
                </div>
                <div>
                  <div className="text-muted-foreground">生成模型</div>
                  <div className="font-medium">{generationConfig.model_name}</div>
                </div>
                {searchConfig.enabled && (
                  <>
                    <div>
                      <div className="text-muted-foreground">匹配阈值</div>
                      <div className="font-medium">{searchConfig.match_threshold}%</div>
                    </div>
                    <div>
                      <div className="text-muted-foreground">置信度</div>
                      <div className="font-medium">{searchConfig.confidence_threshold}%</div>
                    </div>
                    <div>
                      <div className="text-muted-foreground">搜索数量</div>
                      <div className="font-medium">{searchConfig.limit}个</div>
                    </div>
                  </>
                )}
                <div>
                  <div className="text-muted-foreground">图片尺寸</div>
                  <div className="font-medium">{generationConfig.width}x{generationConfig.height}</div>
                </div>
                <div>
                  <div className="text-muted-foreground">图片质量</div>
                  <div className="font-medium">{generationConfig.quality}</div>
                </div>
                <div>
                  <div className="text-muted-foreground">图片风格</div>
                  <div className="font-medium">{generationConfig.style}</div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* 生成结果 */}
        <Card>
          <CardHeader>
            <CardTitle>生成结果</CardTitle>
            <CardDescription>最终生成的图片预览</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="aspect-video bg-muted rounded-lg flex items-center justify-center">
                <div className="text-center">
                  <RefreshCw className="h-8 w-8 mx-auto mb-2 animate-spin text-blue-500" />
                  <p className="text-sm text-muted-foreground">图片生成中...</p>
                </div>
              </div>
            ) : generatedImage ? (
              <div className="space-y-4">
                <div className="aspect-video bg-muted rounded-lg overflow-hidden">
                  <img
                    src={generatedImage}
                    alt="生成的图片"
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      const target = e.target as HTMLImageElement;
                      target.style.display = 'none';
                    }}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <Badge variant="outline">生成成功</Badge>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => window.open(generatedImage, '_blank')}
                  >
                    查看原图
                  </Button>
                </div>
              </div>
            ) : (
              <div className="aspect-video bg-muted rounded-lg flex items-center justify-center">
                <div className="text-center">
                  <ImageIcon className="h-12 w-12 mx-auto mb-2 text-muted-foreground" />
                  <p className="text-muted-foreground">暂无生成结果</p>
                  <p className="text-sm mt-1">输入描述并执行流程后显示结果</p>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* 右侧日志面板 */}
      <div className="w-80 space-y-4">
        <Card className="h-full">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <History className="h-4 w-4" />
              生成日志
            </CardTitle>
            <CardDescription>实时显示图片生成操作记录</CardDescription>
          </CardHeader>
          <CardContent className="flex-1 overflow-auto p-0">
            <div className="space-y-1 p-4">
              {logs.length === 0 ? (
                <p className="text-sm text-muted-foreground text-center py-8">
                  暂无生成记录
                </p>
              ) : (
                logs.map((log, index) => (
                  <div 
                    key={index} 
                    className="text-xs border-l-2 pl-3 py-2" 
                    style={{ 
                      borderLeftColor: log.level === 'success' ? '#10b981' : 
                                       log.level === 'error' ? '#ef4444' : 
                                       log.level === 'warning' ? '#f59e0b' : '#6b7280' 
                    }}
                  >
                    <div className="flex items-center gap-2">
                      <span className="text-muted-foreground">{log.timestamp}</span>
                      <span className={`font-medium ${getLogColor(log.level)}`}>
                        {log.level.toUpperCase()}
                      </span>
                    </div>
                    <p className="mt-1">{log.message}</p>
                    {log.details && (
                      <details className="mt-1">
                        <summary className="cursor-pointer text-muted-foreground">详情</summary>
                        <pre className="mt-1 text-xs bg-muted p-2 rounded overflow-auto">
                          {JSON.stringify(log.details, null, 2)}
                        </pre>
                      </details>
                    )}
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>

        {/* 当前配置卡片 */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">当前配置</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-muted-foreground">搜索状态</span>
              <span className={`font-medium ${searchConfig.enabled ? 'text-green-600' : 'text-red-600'}`}>
                {searchConfig.enabled ? '已启用' : '已禁用'}
              </span>
            </div>
            {searchConfig.enabled && (
              <>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">匹配阈值</span>
                  <span className="font-medium">{searchConfig.match_threshold}%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">置信度</span>
                  <span className="font-medium">{searchConfig.confidence_threshold}%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">搜索数量</span>
                  <span className="font-medium">{searchConfig.limit}个</span>
                </div>
              </>
            )}
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">生成模型</span>
              <span className="font-medium">{generationConfig.model_name}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">图片尺寸</span>
              <span className="font-medium">{generationConfig.width}×{generationConfig.height}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">图片质量</span>
              <span className="font-medium">
                {generationConfig.quality === 'standard' ? '标准' : '高清'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">图片风格</span>
              <span className="font-medium">
                {generationConfig.style === 'vivid' ? '生动' : '自然'}
              </span>
            </div>
          </CardContent>
        </Card>

        {/* 操作统计卡片 */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">操作统计</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-muted-foreground">日志条数</span>
              <span className="font-medium">{logs.length}/50</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">成功操作</span>
              <span className="font-medium text-green-600">
                {logs.filter(log => log.level === 'success').length}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">错误操作</span>
              <span className="font-medium text-red-600">
                {logs.filter(log => log.level === 'error').length}
              </span>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}