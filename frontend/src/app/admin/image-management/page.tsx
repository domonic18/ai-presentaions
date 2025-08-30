"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { RefreshCw, Upload, Trash2, Search, ImageIcon } from "lucide-react";
import { toast } from "sonner";
import { authClient } from "@/lib/auth/auth-client";
import { API_BASE_URL } from "@/lib/api-config";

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

export default function ImageManagementPage() {
  const [images, setImages] = useState<ImageItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const loadImages = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${API_BASE_URL}/api/v1/images/?limit=50`, {
        headers: authClient.getAuthHeaders(),
      });

      const data: ApiResponse = await response.json();
      
      if (data.status === "success" && data.data) {
        console.log("图片数据:", data.data.items);
        setImages(data.data.items);
        toast.success(`加载了 ${data.data.items.length} 张图片`);
      } else {
        toast.error(data.message || "获取图片列表失败");
      }
    } catch (error) {
      toast.error("加载图片列表失败");
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      toast.error("请选择图片文件");
      return;
    }

    try {
      setUploading(true);
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch(`${API_BASE_URL}/api/v1/images/upload/`, {
        method: "POST",
        headers: authClient.getAuthHeaders(),
        body: formData,
      });

      const data = await response.json();
      
      if (data.status === "success") {
        toast.success("图片上传成功");
        setSelectedFile(null);
        await loadImages();
      } else {
        toast.error(data.message || "上传失败");
      }
    } catch (error) {
      toast.error("上传失败");
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (imageId: string) => {
    if (!confirm("确定要删除这张图片吗？")) return;

    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/images/${imageId}`, {
        method: "DELETE",
        headers: authClient.getAuthHeaders(),
      });

      const data = await response.json();
      
      if (data.status === "success") {
        toast.success("图片删除成功");
        await loadImages();
      } else {
        toast.error(data.message || "删除失败");
      }
    } catch (error) {
      toast.error("删除失败");
    }
  };

  const filteredImages = images.filter(image =>
    (image.prompt || "").toLowerCase().includes(searchTerm.toLowerCase()) ||
    (image.model_name || "").toLowerCase().includes(searchTerm.toLowerCase())
  );

  useEffect(() => {
    loadImages();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">图片管理</h1>
        <p className="text-muted-foreground">管理用户上传和生成的图片</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 上传区域 */}
        <Card>
          <CardHeader>
            <CardTitle>上传图片</CardTitle>
            <CardDescription>上传新的图片文件到COS存储</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>选择图片文件</Label>
              <Input
                type="file"
                accept="image/*"
                onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
              />
              {selectedFile && (
                <p className="text-sm text-muted-foreground mt-1">
                  已选择: {selectedFile.name} ({(selectedFile.size / 1024 / 1024).toFixed(2)} MB)
                </p>
              )}
            </div>
            <Button
              onClick={handleUpload}
              disabled={!selectedFile || uploading}
              className="w-full"
            >
              {uploading ? (
                <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
              ) : (
                <Upload className="h-4 w-4 mr-2" />
              )}
              {uploading ? "上传中..." : "上传图片"}
            </Button>
          </CardContent>
        </Card>

        {/* 搜索区域 */}
        <Card>
          <CardHeader>
            <CardTitle>搜索图片</CardTitle>
            <CardDescription>按提示词或模型名称搜索图片</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div>
                <Label>搜索关键词</Label>
                <Input
                  placeholder="输入提示词或模型名称..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">
                  找到 {filteredImages.length} 张图片
                </span>
                <Button 
                  variant="outline" 
                  size="sm" 
                  onClick={loadImages}
                  disabled={loading}
                >
                  <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
                  {loading ? '刷新中...' : '刷新'}
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* 图片列表 */}
      <Card>
        <CardHeader>
          <CardTitle>图片列表</CardTitle>
          <CardDescription>所有已上传和生成的图片</CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="space-y-4">
              {Array.from({ length: 6 }).map((_, i) => (
                <Skeleton key={i} className="h-32 w-full" />
              ))}
            </div>
          ) : filteredImages.length === 0 ? (
            <div className="text-center py-12">
              <ImageIcon className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
              <p className="text-muted-foreground">暂无图片</p>
              {searchTerm && (
                <p className="text-sm mt-2">尝试调整搜索关键词</p>
              )}
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {filteredImages.map((image) => (
                <div key={image.id} className="border rounded-lg p-4 space-y-3">
                  <div className="aspect-video bg-muted rounded-md flex items-center justify-center">
                    {image.image_url ? (
                      <img
                        src={image.image_url}
                        alt={image.prompt || "图片"}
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
                    <p className="text-sm font-medium line-clamp-2">{image.prompt || "无描述"}</p>
                    
                    <div className="flex items-center justify-between text-xs text-muted-foreground">
                      <Badge variant="outline">{image.model_name || "未知模型"}</Badge>
                      <span>{new Date(image.created_at).toLocaleDateString()}</span>
                    </div>
                    
                    <div className="flex items-center justify-between">
                      <span className="text-xs text-muted-foreground">
                        {image.source_type === "uploaded" ? "用户上传" : "AI生成"}
                      </span>
                      <Button
                        variant="destructive"
                        size="sm"
                        onClick={() => handleDelete(image.id)}
                      >
                        <Trash2 className="h-3 w-3" />
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}