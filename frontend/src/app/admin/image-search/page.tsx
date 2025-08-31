"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Slider } from "@/components/ui/slider";
import { Switch } from "@/components/ui/switch";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Search, ImageIcon, ExternalLink, Copy, Upload, Filter, Settings, History, FileText } from "lucide-react";
import { toast } from "sonner";
import { authClient } from "@/lib/auth/auth-client";
import { API_BASE_URL } from "@/lib/api-config";

interface SearchResult {
  id: string;
  url: string;
  cos_url?: string;
  cos_key: string;
  prompt: string;
  model_name: string;
  width?: number;
  height?: number;
  file_size?: number;
  mime_type?: string;
  created_at?: string;
  score: number;
  match_type: "exact" | "semantic" | "image_search";
  confidence: number;
}

interface ApiResponse {
  success: boolean;
  data?: SearchResult[];
  results?: SearchResult[];
  message?: string;
}

interface LogEntry {
  timestamp: string;
  level: 'info' | 'success' | 'warning' | 'error';
  message: string;
  details?: any;
}

export default function ImageSearchPage() {
  const [searchQuery, setSearchQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<SearchResult[]>([]);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [searchMode, setSearchMode] = useState<'text' | 'image'>('text');
  const [matchThreshold, setMatchThreshold] = useState(70);
  const [limit, setLimit] = useState(10);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);

  const addLog = (level: LogEntry['level'], message: string, details?: any) => {
    const newLog: LogEntry = {
      timestamp: new Date().toLocaleTimeString(),
      level,
      message,
      details
    };
    setLogs(prev => [newLog, ...prev.slice(0, 49)]);
  };

  const handleSearch = async () => {
    if (searchMode === 'text' && !searchQuery.trim()) {
      toast.error("请输入搜索关键词");
      return;
    }
    if (searchMode === 'image' && selectedFiles.length === 0) {
      toast.error("请选择搜索图片");
      return;
    }

    try {
      setLoading(true);
      addLog('info', '开始图片搜索', { 
        searchMode, 
        query: searchQuery, 
        threshold: matchThreshold,
        limit: limit 
      });
      
      let requestBody: string | FormData;
      let endpoint: string;
      
      if (searchMode === 'text') {
        endpoint = `${API_BASE_URL}/api/v1/images/search/`;
        requestBody = JSON.stringify({
          prompt: searchQuery.trim(),
          limit,
          match_threshold: matchThreshold,
        });
      } else {
        // 以图搜图模式
        endpoint = `${API_BASE_URL}/api/v1/images/search/similar`;
        const formData = new FormData();
        if (selectedFiles[0]) {
          formData.append("image", selectedFiles[0]);
        }
        formData.append("limit", limit.toString());
        formData.append("similarity_threshold", (matchThreshold / 100).toString());
        requestBody = formData;
      }

      addLog('info', '发送搜索请求', {
        endpoint,
        searchMode,
        requestPayload: searchMode === 'text' ? JSON.parse(requestBody as string) : {
          image: selectedFiles[0]?.name,
          limit: limit.toString(),
          similarity_threshold: (matchThreshold / 100).toString()
        }
      });

      const response = await fetch(endpoint, {
        method: "POST",
        headers: {
          ...authClient.getAuthHeaders(),
          ...(searchMode === 'text' ? { "Content-Type": "application/json" } : {}),
        },
        body: requestBody,
      });

      const responseData = await response.json();
      addLog('info', `API响应: ${response.status}`, responseData);
      
      const data: ApiResponse = responseData;
      
      if (data.success && responseData.results) {
        const results = responseData.results;
        setResults(results);
        addLog('success', `找到 ${results.length} 个匹配结果`);
        toast.success(`找到 ${results.length} 个匹配结果`);
      } else if (data.success && data.data) {
        setResults(data.data);
        addLog('success', `找到 ${data.data.length} 个匹配结果`);
        toast.success(`找到 ${data.data.length} 个匹配结果`);
      } else {
        addLog('error', `搜索失败: ${data.message || responseData.error}`);
        toast.error(data.message || responseData.error || "搜索失败");
        setResults([]);
      }
    } catch (error) {
      addLog('error', '搜索网络错误', error);
      toast.error("搜索失败");
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);
    if (files.length > 0) {
      setSelectedFiles(files);
      addLog('info', `选择了 ${files.length} 个图片文件用于搜索`);
    }
  };

  const clearSearch = () => {
    setSearchQuery("");
    setSelectedFiles([]);
    setResults([]);
    addLog('info', '清空搜索条件');
  };

  const copyUrl = async (url: string) => {
    try {
      await navigator.clipboard.writeText(url);
      addLog('success', '图片URL已复制到剪贴板');
      toast.success("URL已复制到剪贴板");
    } catch {
      addLog('error', '复制URL失败');
      toast.error("复制失败");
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

  const getMatchTypeLabel = (type: string) => {
    switch (type) {
      case "exact":
        return "精确匹配";
      case "semantic":
        return "语义匹配";
      case "image_search":
        return "以图搜图";
      default:
        return type;
    }
  };

  const getMatchTypeVariant = (type: string) => {
    switch (type) {
      case "exact":
        return "default";
      case "semantic":
        return "secondary";
      case "image_search":
        return "outline";
      default:
        return "secondary";
    }
  };

  return (
    <div className="flex h-[calc(100vh-6rem)] gap-6">
      {/* 主内容区域 */}
      <div className="flex-1 space-y-6">
        {/* 页面标题和工具栏 */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">智能图片搜索</h1>
            <p className="text-muted-foreground">使用腾讯云MetaInsight进行语义和视觉图片搜索</p>
          </div>
          <div className="flex items-center gap-3">
            <Button
              variant="outline"
              size="sm"
              onClick={clearSearch}
              disabled={loading}
            >
              清空
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => setShowAdvanced(!showAdvanced)}
            >
              <Settings className="h-4 w-4 mr-2" />
              高级设置
            </Button>
          </div>
        </div>

        {/* 搜索控制面板 */}
        <Card>
          <CardHeader>
            <CardTitle>搜索控制</CardTitle>
            <CardDescription>选择搜索模式并输入搜索条件</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <Tabs value={searchMode} onValueChange={(v) => setSearchMode(v as 'text' | 'image')}>
              <TabsList>
                <TabsTrigger value="text">
                  <FileText className="h-4 w-4 mr-2" />
                  文本搜索
                </TabsTrigger>
                <TabsTrigger value="image">
                  <ImageIcon className="h-4 w-4 mr-2" />
                  以图搜图
                </TabsTrigger>
              </TabsList>
              
              <TabsContent value="text" className="space-y-4 pt-4">
                <div>
                  <Label>搜索描述</Label>
                  <Input
                    placeholder="例如：现代简约的办公室场景、自然风景、科技元素等"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && handleSearch()}
                  />
                </div>
              </TabsContent>
              
              <TabsContent value="image" className="space-y-4 pt-4">
                <div>
                  <Label>上传搜索图片</Label>
                  <div className="border-2 border-dashed rounded-lg p-6 text-center cursor-pointer hover:border-primary transition-colors">
                    {selectedFiles.length > 0 ? (
                      <div className="space-y-2">
                        <ImageIcon className="h-8 w-8 mx-auto text-primary" />
                        <p className="font-medium">{selectedFiles[0]?.name}</p>
                        <p className="text-sm text-muted-foreground">
                          点击重新选择图片
                        </p>
                      </div>
                    ) : (
                      <div className="space-y-2">
                        <Upload className="h-8 w-8 mx-auto text-muted-foreground" />
                        <p>点击选择图片或拖拽图片到这里</p>
                        <p className="text-sm text-muted-foreground">
                          支持 JPG、PNG、WEBP 格式
                        </p>
                      </div>
                    )}
                    <input
                      type="file"
                      accept="image/*"
                      className="hidden"
                      onChange={handleFileSelect}
                      id="image-search-file"
                    />
                    <label htmlFor="image-search-file" className="cursor-pointer">
                      <Button variant="outline" size="sm" className="mt-2">
                        选择图片
                      </Button>
                    </label>
                  </div>
                </div>
              </TabsContent>
            </Tabs>

            {/* 高级设置 */}
            {showAdvanced && (
              <div className="space-y-4 pt-4 border-t">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label>匹配精度 ({matchThreshold}%)</Label>
                    <Slider
                      value={[matchThreshold]}
                      onValueChange={([value]) => setMatchThreshold(value || 70)}
                      min={50}
                      max={100}
                      step={1}
                    />
                    <div className="text-xs text-muted-foreground mt-2 bg-blue-50 p-3 rounded border">
                      <div className="font-medium mb-2">🎯 匹配精度说明：</div>
                      <div className="space-y-1">
                        <div><strong>文本搜索</strong>：控制语义理解的严格程度</div>
                        <div><strong>以图搜图</strong>：控制视觉相似度的严格程度</div>
                        <div className="text-amber-700 mt-2">
                          ⚡ <strong>精度越高</strong>，匹配越精确但结果越少<br/>
                          📊 <strong>精度较低</strong>，结果更丰富但可能不够精确
                        </div>
                      </div>
                    </div>
                  </div>
                  <div>
                    <Label>返回数量</Label>
                    <Select value={limit.toString()} onValueChange={(v) => setLimit(parseInt(v))}>
                      <SelectTrigger>
                        <SelectValue placeholder="选择数量" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="5">5 个结果</SelectItem>
                        <SelectItem value="10">10 个结果</SelectItem>
                        <SelectItem value="20">20 个结果</SelectItem>
                        <SelectItem value="50">50 个结果</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
              </div>
            )}

            <div className="flex items-center gap-4 pt-4">
              <Button 
                onClick={handleSearch} 
                disabled={loading || (searchMode === 'text' && !searchQuery.trim()) || (searchMode === 'image' && selectedFiles.length === 0)}
                className="min-w-32"
              >
                {loading ? (
                  <>
                    <Search className="h-4 w-4 mr-2 animate-spin" />
                    搜索中...
                  </>
                ) : (
                  <>
                    <Search className="h-4 w-4 mr-2" />
                    开始搜索
                  </>
                )}
              </Button>
              
              <div className="text-sm text-muted-foreground">
                {searchMode === 'text' 
                  ? "支持自然语言描述，MetaInsight将进行语义理解"
                  : "上传图片进行视觉相似度搜索"}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* 搜索结果区域 */}
        <Card className="flex-1">
          <CardHeader className="flex flex-row items-center justify-between">
            <div>
              <CardTitle>搜索结果 ({results.length})</CardTitle>
              <CardDescription>
                {results.length > 0 
                  ? `基于${searchMode === 'text' ? '语义' : '视觉'}相似度匹配的图片结果` 
                  : "搜索结果显示区域"}
              </CardDescription>
            </div>
            {results.length > 0 && (
              <Badge variant="outline" className="text-sm">
                匹配阈值: {matchThreshold}%
              </Badge>
            )}
          </CardHeader>
          <CardContent className="flex-1 overflow-auto">
            {loading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {Array.from({ length: 6 }).map((_, i) => (
                  <Skeleton key={i} className="aspect-video rounded-lg" />
                ))}
              </div>
            ) : results.length === 0 ? (
              <div className="flex flex-col items-center justify-center h-64 text-center">
                <ImageIcon className="h-16 w-16 text-muted-foreground mb-4" />
                <h3 className="text-lg font-medium mb-2">
                  {searchMode === 'text' && searchQuery ? "未找到匹配的图片" : "开始搜索"}
                </h3>
                <p className="text-muted-foreground">
                  {searchMode === 'text' && searchQuery 
                    ? "尝试调整搜索关键词或降低匹配阈值"
                    : searchMode === 'text' 
                      ? "输入搜索关键词开始搜索"
                      : "上传图片进行视觉搜索"}
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {results.map((result, index) => (
                  <div key={result.id} className="group border rounded-lg p-3 space-y-3 hover:shadow-lg transition-all">
                    <div className="aspect-video bg-muted rounded-md flex items-center justify-center overflow-hidden">
                      {result.url || result.cos_url ? (
                        <img
                          src={result.url || result.cos_url}
                          alt={`搜索结果 ${index + 1}`}
                          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                          onError={(e) => {
                            const target = e.target as HTMLImageElement;
                            target.style.display = 'none';
                          }}
                        />
                      ) : (
                        <ImageIcon className="h-8 w-8 text-muted-foreground" />
                      )}
                    </div>
                    
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <Badge variant={getMatchTypeVariant(result.match_type)}>
                          {getMatchTypeLabel(result.match_type)}
                        </Badge>
                        <Badge variant="outline" className="font-mono">
                          {result.score}分
                        </Badge>
                      </div>
                      
                      <div className="text-xs text-muted-foreground">
                        置信度: {(result.confidence * 100).toFixed(1)}%
                      </div>
                      
                      {result.prompt && (
                        <p className="text-sm line-clamp-2 text-muted-foreground">
                          {result.prompt}
                        </p>
                      )}
                      
                      <div className="flex items-center gap-2">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => copyUrl(result.url || result.cos_url || '')}
                          className="flex-1"
                        >
                          <Copy className="h-3 w-3 mr-1" />
                          复制
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => window.open(result.url || result.cos_url || '', '_blank')}
                          className="flex-1"
                        >
                          <ExternalLink className="h-3 w-3 mr-1" />
                          查看
                        </Button>
                      </div>
                      
                      {result.model_name && (
                        <div className="text-xs text-muted-foreground">
                          模型: {result.model_name}
                        </div>
                      )}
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
            <CardTitle className="text-base">搜索日志</CardTitle>
            <CardDescription>实时显示搜索操作记录</CardDescription>
          </CardHeader>
          <CardContent className="flex-1 overflow-auto p-0">
            <div className="space-y-1 p-4">
              {logs.length === 0 ? (
                <p className="text-sm text-muted-foreground text-center py-8">
                  暂无搜索记录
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

        {/* 搜索统计信息 */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">搜索统计</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-muted-foreground">当前结果</span>
              <span className="font-medium">{results.length} 张</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">匹配精度</span>
              <span className="font-medium">{matchThreshold}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">搜索模式</span>
              <span className="font-medium">
                {searchMode === 'text' ? '文本搜索' : '以图搜图'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">内部阈值</span>
              <span className="font-medium text-xs">
                {searchMode === 'text' ? `${matchThreshold}` : `${(matchThreshold/100).toFixed(2)}`}
              </span>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}