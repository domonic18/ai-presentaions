"use client";

import { generateImageDirectAction } from "@/app/_actions/image/generate-direct";
import { getModelsByType } from "@/app/_actions/models/modelActions";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { useQuery } from "@tanstack/react-query";
import {
  AlertCircle,
  CheckCircle,
  Clock,
  Copy,
  Download,
  ExternalLink,
  ImageIcon,
  RefreshCw,
  Trash2,
  Wand2,
  Settings,
  History,
} from "lucide-react";
import { useEffect, useState } from "react";
import { toast } from "sonner";

interface GeneratedImage {
  id: string;
  prompt: string;
  url: string;
  model: string;
  timestamp: Date;
  status: "generating" | "success" | "error";
  error?: string;
}

interface LogEntry {
  timestamp: string;
  level: 'info' | 'success' | 'warning' | 'error';
  message: string;
  details?: any;
}

export default function ImageTestPage() {
  const [prompt, setPrompt] = useState("");
  const [selectedModel, setSelectedModel] = useState<string>("");
  const [isGenerating, setIsGenerating] = useState(false);
  const [generatedImages, setGeneratedImages] = useState<GeneratedImage[]>([]);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [imageSize, setImageSize] = useState("1024x1024");
  const [imageQuality, setImageQuality] = useState("standard");
  const [imageStyle, setImageStyle] = useState("vivid");

  const addLog = (level: LogEntry['level'], message: string, details?: any) => {
    const newLog: LogEntry = {
      timestamp: new Date().toLocaleTimeString(),
      level,
      message,
      details
    };
    setLogs(prev => [newLog, ...prev.slice(0, 49)]);
  };

  // 获取图像模型列表
  const {
    data: modelsResponse,
    isLoading: modelsLoading,
    isError: modelsError,
    error: modelsErrorDetail,
  } = useQuery({
    queryKey: ["models", "image"],
    queryFn: () => getModelsByType("image"),
    staleTime: 5 * 60 * 1000, // 5分钟缓存
    retry: 2,
  });

  const imageModels = modelsResponse?.data ?? [];
  const enabledImageModels = imageModels.filter((model) => model.enabled);

  // 设置默认模型
  useEffect(() => {
    if (enabledImageModels.length > 0 && !selectedModel) {
      const firstModel = enabledImageModels[0];
      if (firstModel) {
        setSelectedModel(firstModel.name);
        addLog('info', `默认选择模型: ${firstModel.name}`);
      }
    }
  }, [enabledImageModels, selectedModel]);

  // 生成图像
  const handleGenerateImage = async () => {
    if (!prompt.trim()) {
      toast.error("请输入图像描述");
      return;
    }

    if (!selectedModel) {
      toast.error("请选择图像模型");
      return;
    }

    const imageId = Date.now().toString();
    const newImage: GeneratedImage = {
      id: imageId,
      prompt: prompt.trim(),
      url: "",
      model: selectedModel,
      timestamp: new Date(),
      status: "generating",
    };

    setGeneratedImages((prev) => [newImage, ...prev]);
    setIsGenerating(true);
    
    addLog('info', '开始生成图像', { 
      prompt: prompt.trim(), 
      model: selectedModel,
      size: imageSize,
      quality: imageQuality,
      style: imageStyle,
      advanced_settings: showAdvanced
    });

    try {
      const result = await generateImageDirectAction(
        prompt.trim(),
        selectedModel as
          | "dall-e-3"
          | "dall-e-2"
          | "midjourney"
          | "stable-diffusion"
      );

      if (result.success && result.image && "url" in result.image) {
        setGeneratedImages((prev) =>
          prev.map((img) =>
            img.id === imageId
              ? {
                  ...img,
                  url: (result.image as { url: string }).url,
                  status: "success",
                }
              : img
          )
        );
        addLog('success', '图像生成成功');
        toast.success("图像生成成功！");
      } else {
        setGeneratedImages((prev) =>
          prev.map((img) =>
            img.id === imageId
              ? { ...img, status: "error", error: result.error ?? "生成失败" }
              : img
          )
        );
        addLog('error', `图像生成失败: ${result.error}`);
        toast.error(result.error ?? "图像生成失败");
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : "生成失败";
      setGeneratedImages((prev) =>
        prev.map((img) =>
          img.id === imageId
            ? {
                ...img,
                status: "error",
                error: errorMessage,
              }
            : img
        )
      );
      addLog('error', `图像生成错误: ${errorMessage}`);
      toast.error("图像生成失败");
    } finally {
      setIsGenerating(false);
    }
  };

  // 复制提示词
  const handleCopyPrompt = async (prompt: string) => {
    try {
      await navigator.clipboard.writeText(prompt);
      addLog('success', '提示词已复制到剪贴板');
      toast.success("提示词已复制到剪贴板");
    } catch (error) {
      addLog('error', '复制提示词失败');
      toast.error("复制失败");
    }
  };

  // 下载图像
  const handleDownloadImage = (url: string, prompt: string) => {
    const link = document.createElement("a");
    link.href = url;
    link.download = `generated-image-${Date.now()}.png`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    addLog('success', '图像下载已开始');
    toast.success("图像下载已开始");
  };

  // 删除图像
  const handleDeleteImage = (imageId: string) => {
    setGeneratedImages((prev) => prev.filter((img) => img.id !== imageId));
    addLog('info', '图像已删除');
    toast.success("图像已删除");
  };

  // 清空所有图像
  const handleClearAll = () => {
    setGeneratedImages([]);
    addLog('info', '已清空所有图像');
    toast.success("已清空所有图像");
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
            <h1 className="text-2xl font-bold">文生图直接测试</h1>
            <p className="text-muted-foreground">直接测试AI模型图像生成能力，不包含COS检索和存储</p>
          </div>
          <div className="flex items-center gap-2">
            <Badge variant="outline" className="text-xs">
              {enabledImageModels.length} 个可用模型
            </Badge>
            {generatedImages.length > 0 && (
              <Button variant="outline" size="sm" onClick={handleClearAll}>
                <Trash2 className="h-4 w-4 mr-2" />
                清空所有
              </Button>
            )}
          </div>
        </div>

      {/* 图像生成控制面板 */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Wand2 className="h-5 w-5" />
            直接图像生成控制面板
          </CardTitle>
          <CardDescription>输入图像描述，选择模型，直接调用AI模型生成图像（不含COS检索）</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* 模型选择 */}
          <div className="space-y-2">
            <Label htmlFor="model-select">选择图像模型</Label>
            {modelsLoading ? (
              <Skeleton className="h-10 w-full" />
            ) : modelsError ? (
              <Alert>
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>
                  加载模型列表失败: {modelsErrorDetail?.message ?? "未知错误"}
                </AlertDescription>
              </Alert>
            ) : enabledImageModels.length === 0 ? (
              <Alert>
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>暂无可用的图像生成模型</AlertDescription>
              </Alert>
            ) : (
              <Select value={selectedModel} onValueChange={setSelectedModel}>
                <SelectTrigger id="model-select">
                  <SelectValue placeholder="选择图像模型">
                    {selectedModel && (
                      <div className="flex items-center gap-2">
                        <ImageIcon className="h-4 w-4" />
                        <span>
                          {enabledImageModels.find(
                            (m) => m.name === selectedModel
                          )?.description ?? selectedModel}
                        </span>
                      </div>
                    )}
                  </SelectValue>
                </SelectTrigger>
                <SelectContent>
                  {enabledImageModels.map((model) => (
                    <SelectItem key={model.name} value={model.name}>
                      <div className="flex w-full items-center justify-between">
                        <div className="flex flex-col">
                          <span className="font-medium">
                            {model.description}
                          </span>
                          <span className="text-xs text-muted-foreground">
                            {model.name}
                          </span>
                        </div>
                        <Badge variant="outline" className="ml-2 text-xs">
                          {model.provider}
                        </Badge>
                      </div>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            )}
          </div>

          {/* 提示词输入 */}
          <div className="space-y-2">
            <Label htmlFor="prompt-input">图像描述 (Prompt)</Label>
            <Textarea
              id="prompt-input"
              placeholder="请详细描述您想要生成的图像，例如：一个现代简约的商务演示背景，蓝色渐变，包含几何图形元素..."
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              className="min-h-[100px]"
              disabled={isGenerating}
            />
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>{prompt.length} 个字符</span>
              <span>建议: 详细描述风格、颜色、元素等</span>
            </div>
          </div>

          {/* 高级参数设置 */}
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <Label className="text-sm font-medium">高级参数设置</Label>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setShowAdvanced(!showAdvanced)}
              >
                <Settings className="h-4 w-4 mr-2" />
                {showAdvanced ? '隐藏参数' : '显示参数'}
              </Button>
            </div>

            {showAdvanced && (
              <div className="space-y-4 p-4 border rounded-lg bg-muted/20">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="image-size">图像尺寸</Label>
                    <Select value={imageSize} onValueChange={setImageSize}>
                      <SelectTrigger id="image-size">
                        <SelectValue placeholder="选择尺寸" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="256x256">256×256 (小)</SelectItem>
                        <SelectItem value="512x512">512×512 (中)</SelectItem>
                        <SelectItem value="1024x1024">1024×1024 (大)</SelectItem>
                        <SelectItem value="1792x1024">1792×1024 (宽屏)</SelectItem>
                        <SelectItem value="1024x1792">1024×1792 (竖屏)</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="image-quality">图像质量</Label>
                    <Select value={imageQuality} onValueChange={setImageQuality}>
                      <SelectTrigger id="image-quality">
                        <SelectValue placeholder="选择质量" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="standard">标准质量</SelectItem>
                        <SelectItem value="hd">高清质量</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="image-style">图像风格</Label>
                    <Select value={imageStyle} onValueChange={setImageStyle}>
                      <SelectTrigger id="image-style">
                        <SelectValue placeholder="选择风格" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="vivid">生动风格</SelectItem>
                        <SelectItem value="natural">自然风格</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div className="text-xs text-muted-foreground bg-blue-50 p-3 rounded border">
                  <div className="font-medium mb-1">参数说明：</div>
                  <ul className="space-y-1">
                    <li>• <strong>图像尺寸</strong>：影响生成图片的分辨率和宽高比</li>
                    <li>• <strong>图像质量</strong>：标准质量生成更快，高清质量细节更丰富</li>
                    <li>• <strong>图像风格</strong>：生动风格色彩鲜艳，自然风格更接近真实</li>
                  </ul>
                </div>
              </div>
            )}
          </div>

          {/* 生成按钮 */}
          <div className="flex items-center gap-4">
            <Button
              onClick={handleGenerateImage}
              disabled={isGenerating || !prompt.trim() || !selectedModel}
              className="flex-1"
            >
              {isGenerating ? (
                <>
                  <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                  生成中...
                </>
              ) : (
                <>
                  <Wand2 className="h-4 w-4 mr-2" />
                  直接生成图像
                </>
              )}
            </Button>

            {/* 预设提示词 */}
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() =>
                  setPrompt(
                    "A modern minimalist business presentation background with blue gradient and geometric elements"
                  )
                }
                disabled={isGenerating}
              >
                商务背景
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() =>
                  setPrompt(
                    "A creative technology-themed illustration with circuits, data visualization, and futuristic elements"
                  )
                }
                disabled={isGenerating}
              >
                科技主题
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() =>
                  setPrompt(
                    "An abstract artistic composition with vibrant colors and flowing shapes for presentation slides"
                  )
                }
                disabled={isGenerating}
              >
                抽象艺术
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

        {/* 生成历史 */}
        {generatedImages.length > 0 && (
          <Card className="flex-1">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Clock className="h-5 w-5" />
                生成历史
              </CardTitle>
              <CardDescription>
                已生成 {generatedImages.length} 张图像
              </CardDescription>
            </CardHeader>
            <CardContent className="flex-1 overflow-auto">
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {generatedImages.map((image) => (
                <Card key={image.id} className="overflow-hidden">
                  <div className="aspect-square bg-muted flex items-center justify-center relative">
                    {image.status === "generating" && (
                      <div className="flex flex-col items-center gap-2">
                        <RefreshCw className="h-8 w-8 animate-spin text-muted-foreground" />
                        <span className="text-sm text-muted-foreground">
                          生成中...
                        </span>
                      </div>
                    )}

                    {image.status === "success" && image.url && (
                      <>
                        <img
                          src={image.url}
                          alt={image.prompt}
                          className="w-full h-full object-cover"
                        />
                        <div className="absolute top-2 right-2 flex gap-1">
                          <Button
                            variant="secondary"
                            size="icon"
                            className="h-8 w-8 bg-background/80"
                            onClick={() =>
                              handleDownloadImage(image.url, image.prompt)
                            }
                          >
                            <Download className="h-4 w-4" />
                          </Button>
                          <Button
                            variant="secondary"
                            size="icon"
                            className="h-8 w-8 bg-background/80"
                            onClick={() => window.open(image.url, "_blank")}
                          >
                            <ExternalLink className="h-4 w-4" />
                          </Button>
                          <Button
                            variant="secondary"
                            size="icon"
                            className="h-8 w-8 bg-background/80"
                            onClick={() => handleDeleteImage(image.id)}
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </>
                    )}

                    {image.status === "error" && (
                      <div className="flex flex-col items-center gap-2 text-center p-4">
                        <AlertCircle className="h-8 w-8 text-red-500" />
                        <span className="text-sm text-red-600">生成失败</span>
                        <span className="text-xs text-muted-foreground">
                          {image.error}
                        </span>
                      </div>
                    )}
                  </div>

                  <CardContent className="p-4">
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <Badge variant="outline" className="text-xs">
                          {image.model}
                        </Badge>
                        <div className="flex items-center gap-1">
                          {image.status === "generating" && (
                            <Clock className="h-3 w-3 text-yellow-500" />
                          )}
                          {image.status === "success" && (
                            <CheckCircle className="h-3 w-3 text-green-500" />
                          )}
                          {image.status === "error" && (
                            <AlertCircle className="h-3 w-3 text-red-500" />
                          )}
                        </div>
                      </div>

                      <p className="text-sm text-muted-foreground line-clamp-2">
                        {image.prompt}
                      </p>

                      <div className="flex items-center justify-between text-xs text-muted-foreground">
                        <span>{image.timestamp.toLocaleString()}</span>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleCopyPrompt(image.prompt)}
                          className="h-6 px-2"
                        >
                          <Copy className="h-3 w-3" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

      {/* 调试信息 */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">调试信息</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label className="text-sm font-medium">模型配置状态</Label>
                <div className="text-sm space-y-1">
                  <div className="flex justify-between">
                    <span>加载状态:</span>
                    <span
                      className={
                        modelsLoading
                          ? "text-yellow-600"
                          : modelsError
                            ? "text-red-600"
                            : "text-green-600"
                      }
                    >
                      {modelsLoading
                        ? "加载中"
                        : modelsError
                          ? "加载失败"
                          : "已加载"}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span>可用模型数:</span>
                    <span>{enabledImageModels.length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>当前选择:</span>
                    <span>{selectedModel || "未选择"}</span>
                  </div>
                </div>
              </div>

              <div className="space-y-2">
                <Label className="text-sm font-medium">生成统计</Label>
                <div className="text-sm space-y-1">
                  <div className="flex justify-between">
                    <span>总生成数:</span>
                    <span>{generatedImages.length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>成功数:</span>
                    <span className="text-green-600">
                      {
                        generatedImages.filter(
                          (img) => img.status === "success"
                        ).length
                      }
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span>失败数:</span>
                    <span className="text-red-600">
                      {
                        generatedImages.filter((img) => img.status === "error")
                          .length
                      }
                    </span>
                  </div>
                </div>
              </div>
            </div>

            <Separator />

            <div className="space-y-2">
              <Label className="text-sm font-medium">API端点信息</Label>
              <div className="bg-muted p-3 rounded-md text-sm font-mono">
                <div>模型列表: GET /api/v1/models?model_type=image</div>
                <div>直接图像生成: POST /api/v1/images/generate/direct</div>
                <div className="text-xs text-muted-foreground mt-2">
                  注：使用直接生成端点，跳过COS智能检索流程
                </div>
              </div>
            </div>
          </div>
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

        {/* 生成参数卡片 */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">当前参数</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-muted-foreground">模型</span>
              <span className="font-medium">{selectedModel || "未选择"}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">尺寸</span>
              <span className="font-medium">{imageSize}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">质量</span>
              <span className="font-medium">
                {imageQuality === 'standard' ? '标准' : '高清'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">风格</span>
              <span className="font-medium">
                {imageStyle === 'vivid' ? '生动' : '自然'}
              </span>
            </div>
          </CardContent>
        </Card>

        {/* 生成统计卡片 */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">生成统计</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-muted-foreground">总数</span>
              <span className="font-medium">{generatedImages.length} 张</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">成功</span>
              <span className="font-medium text-green-600">
                {generatedImages.filter(img => img.status === 'success').length} 张
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">失败</span>
              <span className="font-medium text-red-600">
                {generatedImages.filter(img => img.status === 'error').length} 张
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">成功率</span>
              <span className="font-medium text-blue-600">
                {generatedImages.length > 0 
                  ? Math.round((generatedImages.filter(img => img.status === 'success').length / generatedImages.length) * 100)
                  : 0}%
              </span>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
