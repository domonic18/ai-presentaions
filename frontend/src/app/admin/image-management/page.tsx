"use client";

import { useState, useEffect, useRef } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { RefreshCw, Upload, Trash2, Filter, ImageIcon, Grid, List, Download, Eye, Plus, X, Check, ExternalLink } from "lucide-react";
import { toast } from "sonner";
import { authClient } from "@/lib/auth/auth-client";
import { API_ENDPOINTS} from "@/lib/api-config";

interface ImageItem {
  id: string;
  prompt?: string;
  image_url: string;
  model_name?: string;
  width?: number;
  height?: number;
  file_size?: number;
  mime_type?: string;
  source_type: "generated" | "uploaded";
  created_at: string;
  cos_key?: string;
}

interface ApiResponse {
  status: string;
  data?: {
    items: ImageItem[];
    pagination: {
      total: number;
      skip: number;
      limit: number;
      has_next: boolean;
      has_prev: boolean;
    };
  };
  message?: string;
}

interface LogEntry {
  timestamp: string;
  level: 'info' | 'success' | 'warning' | 'error';
  message: string;
  details?: unknown;
}

interface UploadResult {
  filename: string;
  success: boolean;
  message: string;
  image_id?: string;
  image_url?: string;
  error_details?: unknown;
}

export default function ImageManagementPage() {
  const [images, setImages] = useState<ImageItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [filterTerm, setFilterTerm] = useState("");
  const [selectedImages, setSelectedImages] = useState<string[]>([]);
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [sourceFilter, setSourceFilter] = useState<'all' | 'generated' | 'uploaded'>('all');
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [dragActive, setDragActive] = useState(false);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [showUploadArea, setShowUploadArea] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<Record<string, number>>({});
  const [uploadResults, setUploadResults] = useState<UploadResult[]>([]);
  const [showResults, setShowResults] = useState(false);
  const [previewImage, setPreviewImage] = useState<ImageItem | null>(null);
  const [maxBatchUpload, setMaxBatchUpload] = useState<number>(25); // 默认值
  const fileInputRef = useRef<HTMLInputElement>(null);

  const addLog = (level: LogEntry['level'], message: string, details?: unknown) => {
    const newLog: LogEntry = {
      timestamp: new Date().toLocaleTimeString(),
      level,
      message,
      details
    };
    setLogs(prev => [newLog, ...prev.slice(0, 49)]);  // 保留最近50条日志
  };

  const loadConfig = async () => {
    try {
      const response = await fetch(API_ENDPOINTS.CONFIG, {
        headers: authClient.getAuthHeaders(),
      });
      
      if (response.ok) {
        const config = await response.json() as { data?: { max_batch_upload_count?: number } };
        if (config.data?.max_batch_upload_count) {
          setMaxBatchUpload(config.data.max_batch_upload_count);
        }
      }
    } catch (error) {
      addLog('warning', '获取配置失败，使用默认值', error);
    }
  };

  const loadImages = async () => {
    try {
      setLoading(true);
      addLog('info', '开始加载图片列表');
      
      const response = await fetch(`${API_ENDPOINTS.IMAGES.LIST}?limit=50`, {
        headers: authClient.getAuthHeaders(),
      });

      const data = await response.json() as ApiResponse;
      addLog('info', `API响应: ${response.status}`, data);
      
      if (data.status === "success" && data.data) {
        setImages(data.data.items);
        addLog('success', `成功加载 ${data.data.items.length} 张图片`);
        toast.success(`加载了 ${data.data.items.length} 张图片`);
      } else {
        const errorMessage = data.message ?? "获取图片列表失败";
        addLog('error', `加载失败: ${errorMessage}`);
        toast.error(errorMessage);
      }
    } catch (error) {
      addLog('error', '网络错误', error);
      toast.error("加载图片列表失败");
    } finally {
      setLoading(false);
    }
  };

  const handleSingleUpload = async (file: File) => {
    try {
      setUploading(true);
      addLog('info', `开始上传文件: ${file.name} (${(file.size / 1024 / 1024).toFixed(2)}MB)`);
      
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(API_ENDPOINTS.IMAGES.UPLOAD, {
        method: "POST",
        headers: authClient.getAuthHeaders(),
        body: formData,
      });

      const data = await response.json() as { success?: boolean; message?: string; detail?: { message?: string } };
      addLog('info', `上传API响应: ${response.status}`, data);
      
      if (response.ok && data.success) {
        addLog('success', '文件上传成功');
        toast.success("图片上传成功");
        setSelectedFiles([]);
        setShowUploadArea(false);
        await loadImages();
      } else {
        const errorMessage = data.message ?? data.detail?.message ?? "上传失败";
        addLog('error', `上传失败: ${errorMessage}`);
        toast.error(errorMessage);
      }
    } catch (error) {
      addLog('error', '上传网络错误', error);
      toast.error("上传失败");
    } finally {
      setUploading(false);
    }
  };

  const handleBatchUpload = async (files: File[]) => {
    try {
      setUploading(true);
      setUploadResults([]);
      setShowResults(false);
      
      const totalSize = files.reduce((sum, file) => sum + file.size, 0);
      addLog('info', `开始批量上传 ${files.length} 个文件 (总大小: ${(totalSize / 1024 / 1024).toFixed(2)}MB)`);
      
      // 初始化进度
      const progressMap: Record<string, number> = {};
      files.forEach(file => {
        progressMap[file.name] = 0;
      });
      setUploadProgress(progressMap);
      
      const formData = new FormData();
      files.forEach((file) => {
        formData.append("files", file);
      });

      // 模拟进度更新（实际项目中可以使用XMLHttpRequest或fetch with stream）
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => {
          const updated = { ...prev };
          Object.keys(updated).forEach(filename => {
            if (updated[filename] < 90) {
              updated[filename] = Math.min(90, updated[filename] + Math.random() * 20);
            }
          });
          return updated;
        });
      }, 500);

      const response = await fetch(`${API_ENDPOINTS.IMAGES.UPLOAD}batch`, {
        method: "POST",
        headers: authClient.getAuthHeaders(),
        body: formData,
      });

      clearInterval(progressInterval);
      
      // 完成进度
      const finalProgress: Record<string, number> = {};
      files.forEach(file => {
        finalProgress[file.name] = 100;
      });
      setUploadProgress(finalProgress);

      const data = await response.json() as { status?: string; message?: string; data?: { successful_uploads?: number; failed_uploads?: number; results?: UploadResult[] } };
      addLog('info', `批量上传API响应: ${response.status}`, data);
      
      if (data.status === "success" && data.data) {
        const successful_uploads = data.data.successful_uploads ?? 0;
        const failed_uploads = data.data.failed_uploads ?? 0;
        const results = data.data.results;
        
        addLog('success', `批量上传完成: 成功 ${successful_uploads} 个，失败 ${failed_uploads} 个`);
        
        // 设置详细结果
        if (results && Array.isArray(results)) {
          setUploadResults(results);
          setShowResults(true);
        }
        
        if (successful_uploads > 0) {
          toast.success(`成功上传 ${successful_uploads} 张图片`);
        }
        if (failed_uploads > 0) {
          toast.error(`${failed_uploads} 张图片上传失败`);
        }
        
        // 延迟重新加载图片列表，让用户看到结果
        setTimeout(() => {
          void loadImages();
        }, 2000);
        
      } else {
        const errorMessage = data.message ?? "批量上传失败";
        addLog('error', `批量上传失败: ${errorMessage}`);
        toast.error(errorMessage);
      }
    } catch (error) {
      addLog('error', '批量上传网络错误', error);
      toast.error("批量上传失败");
    } finally {
      setUploading(false);
      // 保持进度显示一段时间
      setTimeout(() => {
        setUploadProgress({});
      }, 3000);
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files ?? []);
    if (files.length > 0) {
      // 验证文件数量
      if (files.length > maxBatchUpload) {
        toast.error(`最多只能选择 ${maxBatchUpload} 个文件`);
        addLog('warning', `文件数量超过限制: ${files.length} > ${maxBatchUpload}`);
        return;
      }
      
      setSelectedFiles(files);
      addLog('info', `选择了 ${files.length} 个文件: ${files.map(f => f.name).join(', ')}`);
    }
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragActive(false);
    const files = Array.from(e.dataTransfer.files).filter(file => 
      file.type.startsWith('image/')
    );
    
    if (files.length > 0) {
      // 验证文件数量
      if (files.length > maxBatchUpload) {
        toast.error(`最多只能拖拽 ${maxBatchUpload} 个文件`);
        addLog('warning', `拖拽文件数量超过限制: ${files.length} > ${maxBatchUpload}`);
        return;
      }
      
      setSelectedFiles(files);
      addLog('info', `拖拽了 ${files.length} 个文件: ${files.map(f => f.name).join(', ')}`);
    } else {
      toast.error('请选择有效的图片文件');
    }
  };

  const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragActive(true);
  };

  const handleDragLeave = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragActive(false);
  };

  const handleDropAreaClick = () => {
    fileInputRef.current?.click();
  };

  const handleDelete = async (imageIds: string[]) => {
    if (!confirm(`确定要删除 ${imageIds.length} 张图片吗？`)) return;

    addLog('info', `开始删除 ${imageIds.length} 张图片`);
    let successCount = 0;
    let errorCount = 0;

    for (const imageId of imageIds) {
      try {
        const response = await fetch(API_ENDPOINTS.IMAGES.DETAIL(imageId), {
          method: "DELETE",
          headers: authClient.getAuthHeaders(),
        });

        const data = await response.json() as { status?: string; message?: string };
        
        if (data.status === "success") {
          successCount++;
          addLog('success', `删除图片成功: ${imageId}`);
        } else {
          errorCount++;
          const errorMessage = data.message ?? "未知错误";
          addLog('error', `删除图片失败: ${imageId} - ${errorMessage}`);
        }
      } catch (error) {
        errorCount++;
        addLog('error', `删除图片网络错误: ${imageId}`, error);
      }
    }

    if (successCount > 0) {
      toast.success(`成功删除 ${successCount} 张图片`);
    }
    if (errorCount > 0) {
      toast.error(`${errorCount} 张图片删除失败`);
    }
    
    setSelectedImages([]);
    await loadImages();
  };

  const toggleSelectImage = (imageId: string) => {
    setSelectedImages(prev => 
      prev.includes(imageId) 
        ? prev.filter(id => id !== imageId)
        : [...prev, imageId]
    );
  };

  const selectAllImages = () => {
    if (selectedImages.length === filteredImages.length) {
      setSelectedImages([]);
    } else {
      setSelectedImages(filteredImages.map(img => img.id));
    }
  };

  const filteredImages = images.filter(image => {
    // 来源过滤
    if (sourceFilter !== 'all' && image.source_type !== sourceFilter) {
      return false;
    }
    // 文本过滤
    if (filterTerm) {
      const searchStr = filterTerm.toLowerCase();
      return (
        (image.prompt ?? "").toLowerCase().includes(searchStr) ||
        (image.model_name ?? "").toLowerCase().includes(searchStr)
      );
    }
    return true;
  });

  const formatFileSize = (bytes?: number) => {
    if (!bytes) return 'Unknown';
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / 1048576).toFixed(1) + ' MB';
  };

  const getLogColor = (level: LogEntry['level']) => {
    switch (level) {
      case 'success': return 'text-green-600';
      case 'error': return 'text-red-600';
      case 'warning': return 'text-yellow-600';
      default: return 'text-gray-600';
    }
  };

  useEffect(() => {
    void loadImages();
    void loadConfig();
    addLog('info', '页面初始化完成');
  }, []);

  return (
    <div className="flex h-[calc(100vh-6rem)] gap-6">
      {/* 主内容区域 */}
      <div className="flex-1 space-y-6">
        {/* 页面标题和工具栏 */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">图片管理</h1>
            <p className="text-muted-foreground">管理用户上传和生成的图片</p>
          </div>
          <div className="flex items-center gap-3">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setViewMode(viewMode === 'grid' ? 'list' : 'grid')}
            >
              {viewMode === 'grid' ? <List className="h-4 w-4" /> : <Grid className="h-4 w-4" />}
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={loadImages}
              disabled={loading}
            >
              <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
              刷新
            </Button>
            <Button onClick={() => setShowUploadArea(true)}>
              <Plus className="h-4 w-4 mr-2" />
              上传图片
            </Button>
          </div>
        </div>

        {/* 过滤和操作栏 */}
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-4">
              <div className="flex-1">
                <Input
                  placeholder="按描述或模型名过滤..."
                  value={filterTerm}
                  onChange={(e) => setFilterTerm(e.target.value)}
                  className="max-w-sm"
                />
              </div>
              <div className="flex items-center gap-2">
                <Filter className="h-4 w-4" />
                <select
                  value={sourceFilter}
                  onChange={(e) => {
                    const value = e.target.value;
                    if (value === 'all' || value === 'generated' || value === 'uploaded') {
                      setSourceFilter(value);
                    }
                  }}
                  className="px-3 py-2 border rounded-md bg-background"
                >
                  <option value="all">所有类型</option>
                  <option value="uploaded">用户上传</option>
                  <option value="generated">AI生成</option>
                </select>
              </div>
              <div className="text-sm text-muted-foreground">
                共 {filteredImages.length} 张图片
              </div>
              {selectedImages.length > 0 && (
                <div className="flex items-center gap-2">
                  <span className="text-sm text-muted-foreground">
                    已选择 {selectedImages.length} 张
                  </span>
                  <Button
                    variant="destructive"
                    size="sm"
                    onClick={() => handleDelete(selectedImages)}
                  >
                    <Trash2 className="h-4 w-4 mr-2" />
                    删除选中
                  </Button>
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* 图片区域 */}
        <Card className="flex-1">
          <CardHeader className="flex flex-row items-center justify-between">
            <div>
              <CardTitle>图片库</CardTitle>
              <CardDescription>点击图片可以选中，支持批量操作</CardDescription>
            </div>
            {filteredImages.length > 0 && (
              <Button
                variant="outline"
                size="sm"
                onClick={selectAllImages}
              >
                <Check className="h-4 w-4 mr-2" />
                {selectedImages.length === filteredImages.length ? '取消全选' : '全选'}
              </Button>
            )}
          </CardHeader>
          <CardContent className="flex-1 overflow-auto">
            {loading ? (
              <div className={`grid gap-4 ${viewMode === 'grid' ? 'grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4' : 'grid-cols-1'}`}>
                {Array.from({ length: 8 }).map((_, i) => (
                  <Skeleton key={i} className={viewMode === 'grid' ? "aspect-square" : "h-20"} />
                ))}
              </div>
            ) : filteredImages.length === 0 ? (
              <div className="flex flex-col items-center justify-center h-64 text-center">
                <ImageIcon className="h-16 w-16 text-muted-foreground mb-4" />
                <h3 className="text-lg font-medium mb-2">暂无图片</h3>
                <p className="text-muted-foreground mb-4">
                  {filterTerm || sourceFilter !== 'all' ? '没有符合条件的图片' : '开始上传您的第一张图片'}
                </p>
                <Button onClick={() => setShowUploadArea(true)}>
                  <Upload className="h-4 w-4 mr-2" />
                  上传图片
                </Button>
              </div>
            ) : viewMode === 'grid' ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
                {filteredImages.map((image) => (
                  <div
                    key={image.id}
                    className={`relative group border-2 rounded-lg overflow-hidden cursor-pointer transition-all hover:shadow-lg ${
                      selectedImages.includes(image.id) 
                        ? 'ring-4 ring-primary border-primary shadow-xl scale-[1.02]' 
                        : 'border-muted hover:border-primary/30'
                    }`}
                    onClick={() => toggleSelectImage(image.id)}
                  >
                    <div className="aspect-square bg-muted flex items-center justify-center">
                      {image.image_url ? (
                        <img
                          src={image.image_url}
                          alt={image.prompt ?? "图片"}
                          className="w-full h-full object-cover"
                          onError={(e) => {
                            const target = e.target as HTMLImageElement;
                            target.style.display = 'none';
                          }}
                        />
                      ) : (
                        <ImageIcon className="h-8 w-8 text-muted-foreground" />
                      )}
                    </div>
                    <div className="absolute top-2 left-2">
                      <div className={`w-6 h-6 rounded-full border-2 border-white shadow-lg transition-all flex items-center justify-center ${
                        selectedImages.includes(image.id) 
                          ? 'bg-primary ring-2 ring-primary-foreground/50' 
                          : 'bg-background/90 backdrop-blur-sm border-background/50'
                      }`}>
                        {selectedImages.includes(image.id) && (
                          <Check className="h-4 w-4 text-primary-foreground font-bold" />
                        )}
                      </div>
                    </div>
                    <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/60 to-transparent p-3">
                      <p className="text-white text-xs line-clamp-2 mb-1">
                        {image.prompt ?? "无描述"}
                      </p>
                      <div className="flex items-center justify-between text-xs text-white/80">
                        <Badge variant="secondary" className="text-xs">
                          {image.source_type === "uploaded" ? "上传" : "生成"}
                        </Badge>
                        <span>{formatFileSize(image.file_size)}</span>
                      </div>
                    </div>
                    <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
                      <div className="flex gap-1">
                        <Button
                          size="sm"
                          variant="secondary"
                          className="h-7 w-7 p-0"
                          onClick={(e) => {
                            e.stopPropagation();
                            setPreviewImage(image);
                          }}
                        >
                          <Eye className="h-3 w-3" />
                        </Button>
                        <Button
                          size="sm"
                          variant="secondary"
                          className="h-7 w-7 p-0"
                          onClick={(e) => {
                            e.stopPropagation();
                            const a = document.createElement('a');
                            a.href = image.image_url;
                            a.download = `image-${image.id}.jpg`;
                            a.click();
                          }}
                        >
                          <Download className="h-3 w-3" />
                        </Button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="space-y-2">
                {filteredImages.map((image) => (
                  <div
                    key={image.id}
                    className={`flex items-center gap-4 p-4 border-2 rounded-xl cursor-pointer transition-all duration-200 hover:bg-muted/60 ${
                      selectedImages.includes(image.id) 
                        ? 'ring-4 ring-primary border-primary bg-primary/10 shadow-md' 
                        : 'border-muted hover:border-primary/30'
                    }`}
                    onClick={() => toggleSelectImage(image.id)}
                  >
                    <div className={`w-6 h-6 rounded-full border-2 transition-all flex items-center justify-center ${
                      selectedImages.includes(image.id) 
                        ? 'bg-primary border-primary ring-2 ring-primary-foreground/50' 
                        : 'border-muted-foreground/50 bg-background/80'
                    }`}>
                      {selectedImages.includes(image.id) && (
                        <Check className="h-4 w-4 text-primary-foreground font-bold" />
                      )}
                    </div>
                    <div className="w-16 h-16 bg-muted rounded flex items-center justify-center flex-shrink-0">
                      {image.image_url ? (
                        <img
                          src={image.image_url}
                          alt={image.prompt ?? "图片"}
                          className="w-full h-full object-cover rounded"
                        />
                      ) : (
                        <ImageIcon className="h-6 w-6 text-muted-foreground" />
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="font-medium truncate">{image.prompt ?? "无描述"}</p>
                      <div className="flex items-center gap-2 text-sm text-muted-foreground">
                        <Badge variant="outline" className="text-xs">
                          {image.model_name ?? "未知模型"}
                        </Badge>
                        <span>•</span>
                        <span>{image.source_type === "uploaded" ? "用户上传" : "AI生成"}</span>
                        <span>•</span>
                        <span>{formatFileSize(image.file_size)}</span>
                        <span>•</span>
                        <span>{new Date(image.created_at).toLocaleDateString()}</span>
                      </div>
                    </div>
                    <div className="flex items-center gap-1">
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={(e) => {
                          e.stopPropagation();
                          setPreviewImage(image);
                        }}
                      >
                        <Eye className="h-4 w-4" />
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={(e) => {
                          e.stopPropagation();
                          const a = document.createElement('a');
                          a.href = image.image_url;
                          a.download = `image-${image.id}.jpg`;
                          a.click();
                        }}
                      >
                        <Download className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* 右侧日志面板 */}
      <div className="w-80 space-y-4">
        <Card className="h-full">
          <CardHeader>
            <CardTitle className="text-base">操作日志</CardTitle>
            <CardDescription>实时显示与服务器的交互记录</CardDescription>
          </CardHeader>
          <CardContent className="flex-1 overflow-auto p-0">
            <div className="space-y-1 p-4">
              {logs.length === 0 ? (
                <p className="text-sm text-muted-foreground text-center py-8">
                  暂无操作记录
                </p>
              ) : (
                logs.map((log, index) => (
                  <div key={index} className="text-xs border-l-2 pl-3 py-2" 
                       style={{ borderLeftColor: log.level === 'success' ? '#10b981' : 
                                                log.level === 'error' ? '#ef4444' : 
                                                log.level === 'warning' ? '#f59e0b' : '#6b7280' }}>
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
      </div>

      {/* 上传模态框 */}
      {showUploadArea && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <Card className="w-96">
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>上传图片</CardTitle>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => {
                    setShowUploadArea(false);
                    setSelectedFiles([]);
                  }}
                >
                  <X className="h-4 w-4" />
                </Button>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div
                className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors cursor-pointer hover:border-primary hover:bg-primary/5 ${
                  dragActive ? 'border-primary bg-primary/5' : 'border-muted-foreground/25'
                }`}
                onDrop={handleDrop}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onClick={handleDropAreaClick}
              >
                <Upload className="h-8 w-8 mx-auto mb-4 text-muted-foreground" />
                <p className="mb-2">拖拽图片到这里，或者点击选择文件</p>
                <p className="text-primary font-medium">点击此区域选择文件</p>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  multiple
                  className="hidden"
                  onChange={handleFileSelect}
                />
                <p className="text-xs text-muted-foreground mt-2">
                  支持批量上传，最多 {maxBatchUpload} 张图片
                </p>
              </div>
              
              {selectedFiles.length > 0 && (
                <div className="space-y-3">
                  <div className="max-h-48 overflow-y-auto space-y-2">
                    {selectedFiles.map((file, index) => (
                      <div key={index} className="flex items-center gap-3 p-3 bg-muted rounded-lg">
                        <ImageIcon className="h-6 w-6 text-muted-foreground flex-shrink-0" />
                        <div className="flex-1 min-w-0">
                          <p className="font-medium truncate text-sm">{file.name}</p>
                          <p className="text-xs text-muted-foreground">
                            {formatFileSize(file.size)}
                          </p>
                        </div>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => {
                            setSelectedFiles(files => files.filter((_, i) => i !== index));
                          }}
                          disabled={uploading}
                          className="h-6 w-6 p-0"
                        >
                          <X className="h-3 w-3" />
                        </Button>
                      </div>
                    ))}
                  </div>
                  
                  <div className="flex items-center justify-between text-sm text-muted-foreground">
                    <span>共 {selectedFiles.length} 个文件</span>
                    <span>总大小: {formatFileSize(selectedFiles.reduce((sum, file) => sum + file.size, 0))}</span>
                  </div>
                  
                  <div className="flex gap-2">
                    <Button
                      onClick={() => {
                        if (selectedFiles.length === 1 && selectedFiles[0]) {
                          void handleSingleUpload(selectedFiles[0]);
                        } else if (selectedFiles.length > 1) {
                          void handleBatchUpload(selectedFiles);
                        }
                      }}
                      disabled={uploading || selectedFiles.length === 0}
                      className="flex-1"
                    >
                      {uploading ? (
                        <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                      ) : (
                        <Upload className="h-4 w-4 mr-2" />
                      )}
                      {uploading ? "上传中..." : 
                       selectedFiles.length === 1 ? "上传图片" : `批量上传 ${selectedFiles.length} 张`}
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => setSelectedFiles([])}
                      disabled={uploading}
                    >
                      清空
                    </Button>
                  </div>
                </div>
              )}
              
              {/* 上传进度显示 */}
              {Object.keys(uploadProgress).length > 0 && (
                <div className="space-y-3">
                  <div className="text-sm font-medium">上传进度</div>
                  <div className="space-y-2 max-h-32 overflow-y-auto">
                    {Object.entries(uploadProgress).map(([filename, progress]) => (
                      <div key={filename} className="space-y-1">
                        <div className="flex justify-between text-xs">
                          <span className="truncate">{filename}</span>
                          <span>{Math.round(progress)}%</span>
                        </div>
                        <div className="w-full bg-muted rounded-full h-2">
                          <div 
                            className="bg-primary h-2 rounded-full transition-all duration-300"
                            style={{ width: `${progress}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              
              {/* 上传结果显示 */}
              {showResults && uploadResults.length > 0 && (
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="text-sm font-medium">上传结果</div>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => setShowResults(false)}
                    >
                      <X className="h-3 w-3" />
                    </Button>
                  </div>
                  <div className="space-y-2 max-h-40 overflow-y-auto">
                    {uploadResults.map((result, index) => (
                      <div 
                        key={index} 
                        className={`flex items-center gap-2 p-2 rounded text-xs ${
                          result.success 
                            ? 'bg-green-50 border border-green-200' 
                            : 'bg-red-50 border border-red-200'
                        }`}
                      >
                        <div className={`w-2 h-2 rounded-full ${
                          result.success ? 'bg-green-500' : 'bg-red-500'
                        }`} />
                        <div className="flex-1 min-w-0">
                          <p className="truncate font-medium">{result.filename}</p>
                          <p className={`truncate ${
                            result.success ? 'text-green-700' : 'text-red-700'
                          }`}>
                            {result.message}
                          </p>
                        </div>
                        {result.success ? (
                          <Check className="h-3 w-3 text-green-500" />
                        ) : (
                          <X className="h-3 w-3 text-red-500" />
                        )}
                      </div>
                    ))}
                  </div>
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        setShowResults(false);
                        setSelectedFiles([]);
                        setShowUploadArea(false);
                      }}
                      className="flex-1"
                    >
                      完成
                    </Button>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      )}

      {/* 图片预览模态框 */}
      {previewImage && (
        <div className="fixed inset-0 bg-black/90 flex items-center justify-center z-50 p-4" onClick={() => setPreviewImage(null)}>
          <div className="relative max-w-4xl max-h-full" onClick={(e) => e.stopPropagation()}>
            {/* 关闭按钮 */}
            <button
              className="absolute -top-12 right-0 text-white/80 hover:text-white transition-colors z-10"
              onClick={() => setPreviewImage(null)}
            >
              <X className="h-8 w-8" />
            </button>
            
            {/* 图片容器 */}
            <div className="relative">
              <img
                src={previewImage.image_url}
                alt={previewImage.prompt ?? "图片预览"}
                className="max-w-full max-h-[80vh] object-contain rounded-lg"
                onError={(e) => {
                  const target = e.target as HTMLImageElement;
                  target.style.display = 'none';
                }}
              />
              
              {/* 图片信息 */}
              <div className="absolute bottom-4 left-4 right-4 bg-black/60 backdrop-blur-sm rounded-lg p-3 text-white">
                <p className="text-sm font-medium truncate">
                  {previewImage.prompt ?? "无描述"}
                </p>
                <div className="flex items-center justify-between text-xs text-white/80 mt-1">
                  <span>{previewImage.model_name ?? "未知模型"}</span>
                  <span>{formatFileSize(previewImage.file_size)}</span>
                </div>
              </div>
            </div>
            
            {/* 操作按钮 */}
            <div className="flex gap-3 mt-4 justify-center">
              <Button
                variant="secondary"
                size="sm"
                onClick={() => {
                  const a = document.createElement('a');
                  a.href = previewImage.image_url;
                  a.download = `image-${previewImage.id}.jpg`;
                  a.click();
                }}
                className="bg-white/10 hover:bg-white/20 text-white border-white/20"
              >
                <Download className="h-4 w-4 mr-2" />
                下载
              </Button>
              <Button
                variant="secondary"
                size="sm"
                onClick={() => window.open(previewImage.image_url, '_blank')}
                className="bg-white/10 hover:bg-white/20 text-white border-white/20"
              >
                <ExternalLink className="h-4 w-4 mr-2" />
                新标签页打开
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}