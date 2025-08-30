"use client";

import { useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Search, ImageIcon, ExternalLink, Copy } from "lucide-react";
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

export default function ImageSearchPage() {
  const [searchQuery, setSearchQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<SearchResult[]>([]);

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      toast.error("请输入搜索关键词");
      return;
    }

    try {
      setLoading(true);
      const response = await fetch(`${API_BASE_URL}/api/v1/images/search/`, {
        method: "POST",
        headers: {
          ...authClient.getAuthHeaders(),
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          prompt: searchQuery.trim(),
          limit: 10,
          match_threshold: 70,
        }),
      });

      const responseData = await response.json();
      console.log("API响应数据:", responseData);
      console.log("HTTP状态码:", response.status);
      
      // 调试：检查响应结构
      if (responseData.success) {
        console.log("响应包含results字段:", !!responseData.results);
        console.log("响应包含data字段:", !!responseData.data);
        console.log("results字段类型:", typeof responseData.results);
        if (responseData.results) {
          console.log("results数组长度:", responseData.results.length);
          if (responseData.results.length > 0) {
            console.log("第一个结果:", responseData.results[0]);
          }
        }
      }
      
      const data: ApiResponse = responseData;
      
      if (data.success && responseData.results) {
        // 处理后端返回的results字段
        console.log("使用results字段作为数据，结果数量:", responseData.results.length);
        setResults(responseData.results);
        toast.success(`找到 ${responseData.results.length} 个匹配结果`);
      } else if (data.success && data.data) {
        setResults(data.data);
        toast.success(`找到 ${data.data.length} 个匹配结果`);
      } else {
        console.error("搜索失败，响应数据:", responseData);
        toast.error(data.message || responseData.error || "搜索失败");
        setResults([]);
      }
    } catch (error) {
      toast.error("搜索失败");
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const copyUrl = async (url: string) => {
    try {
      await navigator.clipboard.writeText(url);
      toast.success("URL已复制到剪贴板");
    } catch {
      toast.error("复制失败");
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
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">智能图片搜索</h1>
        <p className="text-muted-foreground">使用腾讯云MetaInsight进行语义图片搜索</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>搜索设置</CardTitle>
          <CardDescription>输入自然语言描述来搜索相似图片</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <Label>搜索描述</Label>
            <Input
              placeholder="例如：现代简约的办公室场景、自然风景、科技元素等"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSearch()}
            />
          </div>
          
          <div className="flex items-center gap-4">
            <Button onClick={handleSearch} disabled={loading || !searchQuery.trim()}>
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
              支持自然语言描述，MetaInsight将进行语义理解
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>
            搜索结果 ({results.length})
          </CardTitle>
          <CardDescription>
            基于语义相似度匹配的图片结果
          </CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="space-y-4">
              {Array.from({ length: 3 }).map((_, i) => (
                <Skeleton key={i} className="h-32 w-full" />
              ))}
            </div>
          ) : results.length === 0 ? (
            <div className="text-center py-12">
              <ImageIcon className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
              <p className="text-muted-foreground">
                {searchQuery ? "未找到匹配的图片" : "请输入搜索关键词开始搜索"}
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {results.map((result, index) => (
                <div key={index} className="border rounded-lg p-4 space-y-3">
                  <div className="aspect-video bg-muted rounded-md flex items-center justify-center">
                    {result.url || result.cos_url ? (
                      <img
                        src={result.url || result.cos_url}
                        alt={`搜索结果 ${index + 1}`}
                        className="w-full h-full object-cover rounded-md"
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
                      <Badge variant="outline">
                        {result.score}分
                      </Badge>
                    </div>
                    
                    <div className="text-xs text-muted-foreground">
                      置信度: {(result.confidence * 100).toFixed(1)}%
                    </div>
                    
                    <div className="flex items-center gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => copyUrl(result.url || result.cos_url)}
                      >
                        <Copy className="h-3 w-3 mr-1" />
                        复制
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => window.open(result.url || result.cos_url, '_blank')}
                      >
                        <ExternalLink className="h-3 w-3 mr-1" />
                        查看
                      </Button>
                    </div>
                    
                    {result.cos_key && (
                      <div className="text-xs text-muted-foreground truncate">
                        Key: {result.cos_key}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>搜索说明</CardTitle>
          <CardDescription>智能搜索功能的技术细节</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3 text-sm">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <h4 className="font-medium mb-2">精确匹配</h4>
              <p className="text-muted-foreground">
                基于提示词哈希的完全匹配，分数为100分
              </p>
            </div>
            <div>
              <h4 className="font-medium mb-2">语义匹配</h4>
              <p className="text-muted-foreground">
                使用MetaInsight进行语义理解，分数70-99分
              </p>
            </div>
            <div>
              <h4 className="font-medium mb-2">匹配阈值</h4>
              <p className="text-muted-foreground">
                默认70分以上才显示，可调整匹配灵敏度
              </p>
            </div>
          </div>
          
          <div className="pt-4 border-t">
            <h4 className="font-medium mb-2">技术实现</h4>
            <ul className="text-muted-foreground space-y-1">
              <li>• 基于腾讯云COS MetaInsight智能检索服务</li>
              <li>• 支持自然语言文本到图片的语义映射</li>
              <li>• 内置去重和相关性排序算法</li>
              <li>• 实时返回最相关的图片结果</li>
            </ul>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}