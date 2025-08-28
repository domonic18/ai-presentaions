"use client";

import { generateImageAction } from "@/app/_actions/image/generate";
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
import { Input } from "@/components/ui/input";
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
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { API_BASE_URL } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";
import { useQuery } from "@tanstack/react-query";
import {
  AlertCircle,
  CheckCircle,
  Clock,
  Copy,
  Database,
  Download,
  ExternalLink,
  FileImage,
  ImageIcon,
  RefreshCw,
  Search,
  Trash2,
  Upload,
  Wand2,
  XCircle,
} from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { toast } from "sonner";

interface ImageItem {
  id: string;
  prompt: string;
  url: string;
  cos_key?: string;
  model_name: string;
  width?: number;
  height?: number;
  storage_type: "cos" | "local";
  is_cos_stored: boolean;
  expires_at?: string;
  created_at: string;
  file_size?: number;
  mime_type?: string;
}

interface ApiTestResult {
  id: string;
  operation: string;
  timestamp: Date;
  status: "success" | "error" | "loading";
  request?: any;
  response?: any;
  error?: string;
  duration?: number;
}

export default function ImageManagementTestPage() {
  // 状态管理
  const [activeTab, setActiveTab] = useState("crud");
  const [testResults, setTestResults] = useState<ApiTestResult[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedImageId, setSelectedImageId] = useState("");
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [userUploadPrompt, setUserUploadPrompt] = useState("");
  const [searchPrompt, setSearchPrompt] = useState("");
  const [imageList, setImageList] = useState<ImageItem[]>([]);
  
  // 文生图相关状态
  const [generatePrompt, setGeneratePrompt] = useState("");
  const [selectedModel, setSelectedModel] = useState("");
  
  const fileInputRef = useRef<HTMLInputElement>(null);

  // 获取图像模型列表
  const {
    data: modelsResponse,
    isLoading: modelsLoading,
  } = useQuery({
    queryKey: ["models", "image"],
    queryFn: () => getModelsByType("image"),
    staleTime: 5 * 60 * 1000,
  });

  const imageModels = modelsResponse?.data ?? [];
  const enabledImageModels = imageModels.filter((model) => model.enabled);

  useEffect(() => {
    if (enabledImageModels.length > 0 && !selectedModel) {
      setSelectedModel(enabledImageModels[0]?.name || "");
    }
  }, [enabledImageModels, selectedModel]);

  // 添加测试结果
  const addTestResult = useCallback((result: Omit<ApiTestResult, "id" | "timestamp">) => {
    const newResult: ApiTestResult = {
      ...result,
      id: `${Date.now()}-${Math.random()}`,
      timestamp: new Date(),
    };
    setTestResults(prev => [newResult, ...prev.slice(0, 19)]);
  }, []);

  // 更新测试结果
  const updateTestResult = useCallback((id: string, updates: Partial<ApiTestResult>) => {
    setTestResults(prev => prev.map(result => 
      result.id === id ? { ...result, ...updates } : result
    ));
  }, []);

  // 通用API调用函数
  const makeApiCall = async (
    operation: string,
    method: string,
    endpoint: string,
    body?: any,
    customHeaders?: Record<string, string>
  ) => {
    const resultId = `${Date.now()}-${Math.random()}`;
    const startTime = Date.now();
    
    addTestResult({
      operation,
      status: "loading",
      request: { method, endpoint, body },
    });

    try {
      const headers: Record<string, string> = {
        ...authClient.getAuthHeaders(),
        ...customHeaders,
      };

      if (body && !(body instanceof FormData)) {
        headers["Content-Type"] = "application/json";
      }

      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method,
        headers,
        body: body instanceof FormData ? body : (body ? JSON.stringify(body) : undefined),
      });

      const duration = Date.now() - startTime;
      let responseData;

      try {
        responseData = await response.json();
      } catch {
        responseData = { text: await response.text() };
      }

      updateTestResult(resultId, {
        status: response.ok ? "success" : "error",
        response: responseData,
        duration,
        error: response.ok ? undefined : `HTTP ${response.status}`,
      });

      return { success: response.ok, data: responseData, status: response.status };
    } catch (error) {
      const duration = Date.now() - startTime;
      updateTestResult(resultId, {
        status: "error",
        error: error instanceof Error ? error.message : "网络错误",
        duration,
      });
      return { success: false, error: error instanceof Error ? error.message : "网络错误" };
    }
  };

  // COS CRUD 操作
  const handleGenerateImage = async () => {
    if (!generatePrompt.trim()) {
      toast.error("请输入图片描述");
      return;
    }

    setIsLoading(true);
    try {
      const result = await generateImageAction(generatePrompt.trim(), selectedModel as any);
      
      addTestResult({
        operation: "生成图片",
        status: result.success ? "success" : "error",
        request: { prompt: generatePrompt, model: selectedModel },
        response: result,
        error: result.success ? undefined : result.error,
      });

      if (result.success) {
        toast.success("图片生成成功");
        await loadImageList(); // 刷新图片列表
      } else {
        toast.error(result.error || "生成失败");
      }
    } catch (error) {
      addTestResult({
        operation: "生成图片",
        status: "error",
        request: { prompt: generatePrompt, model: selectedModel },
        error: error instanceof Error ? error.message : "生成失败",
      });
      toast.error("生成失败");
    } finally {
      setIsLoading(false);
    }
  };

  const handleUploadImage = async () => {
    if (!uploadedFile) {
      toast.error("请选择图片文件");
      return;
    }

    const formData = new FormData();
    formData.append("file", uploadedFile);

    const result = await makeApiCall(
      "上传图片",
      "POST",
      "/api/v1/images/upload",
      formData
    );

    if (result.success) {
      toast.success("图片上传成功");
      setUploadedFile(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
      await loadImageList();
    } else {
      toast.error("上传失败");
    }
  };

  const handleUserUploadImage = async () => {
    if (!uploadedFile) {
      toast.error("请选择图片文件");
      return;
    }

    const formData = new FormData();
    formData.append("file", uploadedFile);
    if (userUploadPrompt) {
      formData.append("prompt", userUploadPrompt);
    }

    const result = await makeApiCall(
      "用户上传图片",
      "POST",
      "/api/v1/images/user/upload",
      formData
    );

    if (result.success) {
      toast.success("用户图片上传成功");
      setUploadedFile(null);
      setUserUploadPrompt("");
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
      await loadImageList();
    } else {
      toast.error("用户上传失败");
    }
  };

  const handleDeleteImage = async () => {
    if (!selectedImageId) {
      toast.error("请输入图片ID");
      return;
    }

    const result = await makeApiCall(
      "删除图片",
      "DELETE",
      `/api/v1/images/${selectedImageId}`
    );

    if (result.success) {
      toast.success("图片删除成功");
      setSelectedImageId("");
      await loadImageList();
    } else {
      toast.error("删除失败");
    }
  };

  const handleGetImageUrl = async () => {
    if (!selectedImageId) {
      toast.error("请输入图片ID");
      return;
    }

    const result = await makeApiCall(
      "获取图片URL",
      "GET",
      `/api/v1/images/${selectedImageId}/url?expires=3600`
    );

    if (result.success) {
      toast.success("获取URL成功");
    } else {
      toast.error("获取URL失败");
    }
  };

  // 加载图片列表
  const loadImageList = async () => {
    const result = await makeApiCall(
      "获取图片列表",
      "GET",
      "/api/v1/images/list?limit=20"
    );

    console.log("图片列表API响应:", result);
    
    if (result.success && result.data?.data?.items) {
      console.log("图片列表数据:", result.data.data.items);
      console.log("图片数量:", result.data.data.items.length);
      
      // 详细检查每个图片的URL
      result.data.data.items.forEach((image: any, index: number) => {
        console.log(`图片 ${index + 1}:`, {
          id: image.id,
          url: image.url,
          prompt: image.prompt,
          storage_type: image.storage_type,
          cos_key: image.cos_key,
          image_url: image.image_url
        });
      });
      
      setImageList(result.data.data.items);
    } else {
      console.log("获取图片列表失败或为空", result);
    }
  };

  // 智能检索
  const handleIntelligentSearch = async () => {
    if (!searchPrompt.trim()) {
      toast.error("请输入搜索关键词");
      return;
    }

    const result = await makeApiCall(
      "智能图片搜索",
      "POST",
      "/api/v1/images/search",
      {
        prompt: searchPrompt.trim(),
        limit: 10,
        similarity_threshold: 0.7,
      }
    );

    if (result.success) {
      toast.success("搜索完成");
    } else {
      toast.error("搜索失败");
    }
  };

  // 测试文生图完整流程
  const handleTestFullWorkflow = async () => {
    if (!generatePrompt.trim()) {
      toast.error("请输入图片描述");
      return;
    }

    setIsLoading(true);
    try {
      // 1. 生成图片
      toast.info("开始生成图片...");
      await handleGenerateImage();
      
      // 等待1秒
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // 2. 获取图片列表
      toast.info("获取图片列表...");
      await loadImageList();
      
      // 3. 搜索相似图片
      if (searchPrompt.trim()) {
        toast.info("搜索相似图片...");
        await handleIntelligentSearch();
      }
      
      toast.success("完整流程测试完成");
    } catch (error) {
      toast.error("流程测试失败");
    } finally {
      setIsLoading(false);
    }
  };

  // 清除测试结果
  const clearTestResults = () => {
    setTestResults([]);
    toast.success("已清除测试结果");
  };

  // 复制结果
  const copyResult = async (result: ApiTestResult) => {
    try {
      await navigator.clipboard.writeText(JSON.stringify(result.response, null, 2));
      toast.success("已复制到剪贴板");
    } catch {
      toast.error("复制失败");
    }
  };

  // 文件选择处理
  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      if (file.type.startsWith("image/")) {
        setUploadedFile(file);
        toast.success(`已选择文件: ${file.name}`);
      } else {
        toast.error("请选择图片文件");
        e.target.value = "";
      }
    }
  };

  useEffect(() => {
    loadImageList();
  }, []);

  console.log("组件渲染 - imageList:", imageList);

  return (
    <div className="space-y-6">
      {/* 页面标题 */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">图片管理测试</h1>
          <p className="text-muted-foreground">测试COS存储、智能检索和文生图完整流程</p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant="outline" className="text-xs">
            {testResults.length} 个测试结果
          </Badge>
          <Button variant="outline" size="sm" onClick={clearTestResults}>
            <Trash2 className="h-4 w-4 mr-2" />
            清除结果
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 主测试区域 */}
        <div className="lg:col-span-2 space-y-6">
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="crud">COS CRUD</TabsTrigger>
              <TabsTrigger value="search">智能检索</TabsTrigger>
              <TabsTrigger value="workflow">完整流程</TabsTrigger>
            </TabsList>

            {/* COS CRUD 测试 */}
            <TabsContent value="crud" className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Database className="h-5 w-5" />
                    COS 存储 CRUD 测试
                  </CardTitle>
                  <CardDescription>测试图片的创建、读取、更新、删除功能</CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  {/* 生成图片 */}
                  <div className="space-y-4">
                    <h3 className="font-medium">1. 生成图片 (Create)</h3>
                    <div className="space-y-3">
                      <div>
                        <Label>选择模型</Label>
                        {modelsLoading ? (
                          <Skeleton className="h-10 w-full" />
                        ) : (
                          <Select value={selectedModel} onValueChange={setSelectedModel}>
                            <SelectTrigger>
                              <SelectValue placeholder="选择图像模型" />
                            </SelectTrigger>
                            <SelectContent>
                              {enabledImageModels.map((model) => (
                                <SelectItem key={model.name} value={model.name}>
                                  {model.description || model.name}
                                </SelectItem>
                              ))}
                            </SelectContent>
                          </Select>
                        )}
                      </div>
                      <div>
                        <Label>图片描述</Label>
                        <Textarea
                          placeholder="输入图片描述，例如：一个现代简约的办公室场景"
                          value={generatePrompt}
                          onChange={(e) => setGeneratePrompt(e.target.value)}
                          className="min-h-[80px]"
                        />
                      </div>
                      <Button
                        onClick={handleGenerateImage}
                        disabled={isLoading || !generatePrompt.trim()}
                        className="w-full"
                      >
                        {isLoading ? (
                          <>
                            <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                            生成中...
                          </>
                        ) : (
                          <>
                            <Wand2 className="h-4 w-4 mr-2" />
                            生成图片
                          </>
                        )}
                      </Button>
                    </div>
                  </div>

                  <Separator />

                  {/* 上传图片 */}
                  <div className="space-y-4">
                    <h3 className="font-medium">2. 上传图片 (Upload)</h3>
                    <div className="space-y-3">
                      <div>
                        <Label>选择图片文件</Label>
                        <Input
                          ref={fileInputRef}
                          type="file"
                          accept="image/*"
                          onChange={handleFileSelect}
                        />
                        {uploadedFile && (
                          <p className="text-sm text-muted-foreground mt-1">
                            已选择: {uploadedFile.name} ({(uploadedFile.size / 1024 / 1024).toFixed(2)} MB)
                          </p>
                        )}
                      </div>
                      <Button
                        onClick={handleUploadImage}
                        disabled={!uploadedFile}
                        variant="outline"
                        className="w-full"
                      >
                        <Upload className="h-4 w-4 mr-2" />
                        上传图片
                      </Button>
                    </div>
                  </div>

                  <Separator />

                  {/* 用户上传图片 (创建数据库记录) */}
                  <div className="space-y-4">
                    <h3 className="font-medium">2.1 用户上传图片 (User Upload - 创建数据库记录)</h3>
                    <div className="space-y-3">
                      <div>
                        <Label>图片描述 (可选)</Label>
                        <Input
                          placeholder="输入图片描述或提示词"
                          value={userUploadPrompt}
                          onChange={(e) => setUserUploadPrompt(e.target.value)}
                        />
                      </div>
                      <Button
                        onClick={handleUserUploadImage}
                        disabled={!uploadedFile}
                        variant="default"
                        className="w-full"
                      >
                        <Upload className="h-4 w-4 mr-2" />
                        用户上传图片 (创建记录)
                      </Button>
                      <p className="text-xs text-muted-foreground">
                        此操作会将图片上传到COS并在数据库中创建记录，图片将出现在列表中
                      </p>
                    </div>
                  </div>

                  <Separator />

                  {/* 获取/删除图片 */}
                  <div className="space-y-4">
                    <h3 className="font-medium">3. 图片操作 (Read/Delete)</h3>
                    <div className="space-y-3">
                      <div>
                        <Label>图片ID</Label>
                        <Input
                          placeholder="输入图片ID或从下方列表选择"
                          value={selectedImageId}
                          onChange={(e) => setSelectedImageId(e.target.value)}
                        />
                      </div>
                      <div className="flex gap-2">
                        <Button
                          onClick={handleGetImageUrl}
                          disabled={!selectedImageId}
                          variant="outline"
                          className="flex-1"
                        >
                          <ExternalLink className="h-4 w-4 mr-2" />
                          获取URL
                        </Button>
                        <Button
                          onClick={handleDeleteImage}
                          disabled={!selectedImageId}
                          variant="destructive"
                          className="flex-1"
                        >
                          <Trash2 className="h-4 w-4 mr-2" />
                          删除图片
                        </Button>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* 图片列表 */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <FileImage className="h-5 w-5" />
                    图片列表
                  </CardTitle>
                  <CardDescription>当前用户的图片列表（点击选择）</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4 max-h-96 overflow-auto">
                    {imageList.length === 0 ? (
                      <div className="text-center py-8 text-muted-foreground">
                        <ImageIcon className="h-12 w-12 mx-auto mb-2 opacity-50" />
                        <p>暂无图片</p>
                        <p className="text-xs mt-2">列表长度: {imageList.length}</p>
                      </div>
                    ) : (
                      imageList.map((image) => (
                        <div
                          key={image.id}
                          className={`p-4 border rounded-lg cursor-pointer hover:bg-accent transition-colors ${
                            selectedImageId === image.id ? "border-primary bg-primary/10" : ""
                          }`}
                          onClick={() => setSelectedImageId(image.id)}
                        >
                          <div className="space-y-3">
                            {/* 图片预览 */}
                            <div className="relative">
                              <img
                                src={image.url}
                                alt={image.prompt}
                                className="w-full h-32 object-cover rounded-md bg-muted"
                                onError={(e) => {
                                  const target = e.target as HTMLImageElement;
                                  target.style.display = 'none';
                                  const fallback = target.nextElementSibling as HTMLElement;
                                  if (fallback) fallback.style.display = 'flex';
                                }}
                              />
                              {/* 加载失败的占位符 */}
                              <div 
                                className="hidden w-full h-32 bg-muted rounded-md items-center justify-center"
                                style={{ display: 'none' }}
                              >
                                <div className="text-center text-muted-foreground">
                                  <ImageIcon className="h-8 w-8 mx-auto mb-1" />
                                  <p className="text-xs">加载失败</p>
                                </div>
                              </div>
                              {/* 存储类型标识 */}
                              <div className="absolute top-2 right-2 flex items-center gap-1">
                                <Badge variant={(image.storage_type || "") === "cos" ? "default" : "secondary"} className="text-xs">
                                  {(image.storage_type || "unknown").toUpperCase()}
                                </Badge>
                                {(image.storage_type || "") === "cos" && (
                                  <CheckCircle className="h-3 w-3 text-green-500" />
                                )}
                              </div>
                            </div>
                            
                            {/* 图片信息 */}
                            <div className="space-y-2">
                              <div>
                                <p className="font-medium text-sm overflow-hidden" style={{ 
                                  display: '-webkit-box',
                                  WebkitLineClamp: 2,
                                  WebkitBoxOrient: 'vertical' as const
                                }}>{image.prompt}</p>
                                <p className="text-xs text-muted-foreground font-mono">{image.id}</p>
                              </div>
                              
                              {/* 图片URL */}
                              <div className="space-y-1">
                                <Label className="text-xs font-medium">图片URL:</Label>
                                <div className="flex items-center gap-2">
                                  <Input
                                    value={image.url}
                                    readOnly
                                    className="h-8 text-xs font-mono"
                                    onClick={(e) => e.stopPropagation()}
                                  />
                                  <Button
                                    variant="outline"
                                    size="sm"
                                    className="h-8 px-2"
                                    onClick={async (e) => {
                                      e.stopPropagation();
                                      try {
                                        await navigator.clipboard.writeText(image.url);
                                        toast.success("URL已复制到剪贴板");
                                      } catch {
                                        toast.error("复制失败");
                                      }
                                    }}
                                  >
                                    <Copy className="h-3 w-3" />
                                  </Button>
                                  <Button
                                    variant="outline"
                                    size="sm"
                                    className="h-8 px-2"
                                    onClick={(e) => {
                                      e.stopPropagation();
                                      window.open(image.url, '_blank');
                                    }}
                                  >
                                    <ExternalLink className="h-3 w-3" />
                                  </Button>
                                </div>
                              </div>
                              
                              {/* 图片元数据 */}
                              <div className="flex items-center justify-between text-xs text-muted-foreground">
                                <div className="flex items-center gap-3">
                                  {image.width && image.height && (
                                    <span>{image.width}×{image.height}</span>
                                  )}
                                  {image.model_name && (
                                    <span>模型: {image.model_name}</span>
                                  )}
                                </div>
                                <div className="flex items-center gap-2">
                                  {image.created_at && (
                                    <span>{new Date(image.created_at).toLocaleDateString()}</span>
                                  )}
                                </div>
                              </div>
                            </div>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                  <div className="mt-4">
                    <Button
                      onClick={loadImageList}
                      variant="outline"
                      size="sm"
                      className="w-full"
                    >
                      <RefreshCw className="h-4 w-4 mr-2" />
                      刷新列表
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            {/* 智能检索测试 */}
            <TabsContent value="search" className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Search className="h-5 w-5" />
                    智能图片检索测试
                  </CardTitle>
                  <CardDescription>测试基于提示词的图片智能搜索功能</CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="space-y-4">
                    <div>
                      <Label>搜索关键词</Label>
                      <Textarea
                        placeholder="输入搜索关键词，例如：办公室、风景、科技等"
                        value={searchPrompt}
                        onChange={(e) => setSearchPrompt(e.target.value)}
                        className="min-h-[80px]"
                      />
                    </div>
                    <Button
                      onClick={handleIntelligentSearch}
                      disabled={!searchPrompt.trim()}
                      className="w-full"
                    >
                      <Search className="h-4 w-4 mr-2" />
                      智能搜索
                    </Button>
                  </div>

                  <Separator />

                  <div className="space-y-2">
                    <Label className="text-sm font-medium">预设搜索词</Label>
                    <div className="flex flex-wrap gap-2">
                      {["办公室", "自然风景", "科技元素", "商务会议", "抽象艺术"].map((keyword) => (
                        <Button
                          key={keyword}
                          variant="outline"
                          size="sm"
                          onClick={() => setSearchPrompt(keyword)}
                        >
                          {keyword}
                        </Button>
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            {/* 完整流程测试 */}
            <TabsContent value="workflow" className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Wand2 className="h-5 w-5" />
                    文生图完整流程测试
                  </CardTitle>
                  <CardDescription>测试从生成到检索的完整图片管理流程</CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <Alert>
                    <AlertCircle className="h-4 w-4" />
                    <AlertDescription>
                      此测试将依次执行：生成图片 → 获取列表 → 智能搜索，可以验证完整的工作流程
                    </AlertDescription>
                  </Alert>

                  <div className="space-y-4">
                    <div>
                      <Label>图片描述</Label>
                      <Textarea
                        placeholder="描述您想要生成的图片"
                        value={generatePrompt}
                        onChange={(e) => setGeneratePrompt(e.target.value)}
                        className="min-h-[80px]"
                      />
                    </div>
                    <div>
                      <Label>搜索关键词（可选）</Label>
                      <Input
                        placeholder="用于测试搜索的关键词"
                        value={searchPrompt}
                        onChange={(e) => setSearchPrompt(e.target.value)}
                      />
                    </div>
                    <Button
                      onClick={handleTestFullWorkflow}
                      disabled={isLoading || !generatePrompt.trim()}
                      className="w-full"
                    >
                      {isLoading ? (
                        <>
                          <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                          测试中...
                        </>
                      ) : (
                        <>
                          <CheckCircle className="h-4 w-4 mr-2" />
                          开始完整流程测试
                        </>
                      )}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>

        {/* 测试结果面板 */}
        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Clock className="h-5 w-5" />
                测试结果
              </CardTitle>
              <CardDescription>
                API调用结果和响应详情
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4 max-h-[600px] overflow-auto">
              {testResults.length === 0 ? (
                <div className="text-center py-8 text-muted-foreground">
                  <AlertCircle className="h-12 w-12 mx-auto mb-2 opacity-50" />
                  <p>暂无测试结果</p>
                  <p className="text-xs">执行测试后结果将显示在这里</p>
                </div>
              ) : (
                testResults.map((result) => (
                  <div
                    key={result.id}
                    className="border border-input rounded-md p-3 space-y-3"
                  >
                    <div className="flex items-center justify-between">
                      <div className="font-medium text-sm">{result.operation}</div>
                      <div className="flex items-center gap-2">
                        {result.status === "loading" && (
                          <RefreshCw className="h-3 w-3 animate-spin text-blue-500" />
                        )}
                        {result.status === "success" && (
                          <CheckCircle className="h-3 w-3 text-green-500" />
                        )}
                        {result.status === "error" && (
                          <XCircle className="h-3 w-3 text-red-500" />
                        )}
                        <Badge
                          variant={result.status === "success" ? "default" : result.status === "error" ? "destructive" : "secondary"}
                          className="text-xs"
                        >
                          {result.status}
                        </Badge>
                      </div>
                    </div>

                    <div className="text-xs text-muted-foreground">
                      {result.timestamp.toLocaleTimeString()}
                      {result.duration && ` (${result.duration}ms)`}
                    </div>

                    {result.error && (
                      <div className="text-red-500 text-xs">{result.error}</div>
                    )}

                    {result.response && (
                      <div className="space-y-2">
                        <div className="flex items-center justify-between">
                          <div className="text-xs font-medium">响应</div>
                          <Button
                            variant="ghost"
                            size="sm"
                            className="h-6 text-xs"
                            onClick={() => copyResult(result)}
                          >
                            <Copy className="h-3 w-3" />
                          </Button>
                        </div>
                        <pre className="bg-muted p-2 rounded text-xs overflow-auto max-h-32">
                          {JSON.stringify(result.response, null, 2)}
                        </pre>
                      </div>
                    )}
                  </div>
                ))
              )}
            </CardContent>
          </Card>

          {/* API端点信息 */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">API端点信息</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 text-xs font-mono">
                <div>图片生成: POST /api/v1/images/generate</div>
                <div>图片上传: POST /api/v1/images/upload</div>
                <div>用户图片上传: POST /api/v1/images/user/upload</div>
                <div>图片列表: GET /api/v1/images/list</div>
                <div>获取URL: GET /api/v1/images/[id]/url</div>
                <div>删除图片: DELETE /api/v1/images/[id]</div>
                <div>智能搜索: POST /api/v1/images/search</div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}