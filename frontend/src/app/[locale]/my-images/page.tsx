"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { RefreshCw, Upload, Trash2, Grid, List, ImageIcon, Plus, Sparkles, Search, X, Filter } from "lucide-react";
import { toast } from "sonner";
import { authClient } from "@/lib/auth/auth-client";
import { API_ENDPOINTS } from "@/lib/api-config";
import type { ImageItem, ApiResponse, ImageListResponse, ImageSearchResponse, ImageSearchResult, BatchUploadResponse } from "@/types/image";
import { ImageGrid } from "@/components/image/ImageGrid";
import { ImageList } from "@/components/image/ImageList";
import { ImageUploadModal } from "@/components/image/ImageUploadModal";
import { ImagePreviewModal } from "@/components/image/ImagePreviewModal";
import {
  Pagination,
  PaginationContent,
  PaginationItem,
  PaginationLink,
  PaginationNext,
  PaginationPrevious,
} from "@/components/ui/pagination";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Input } from "@/components/ui/input";

export default function MyImagesPage() {
  const [images, setImages] = useState<ImageItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [filterTerm, setFilterTerm] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedImages, setSelectedImages] = useState<string[]>([]);
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [sourceFilter, setSourceFilter] = useState<'all' | 'generated' | 'uploaded'>('all');
  const [showUploadModal, setShowUploadModal] = useState(false);
  const [previewImage, setPreviewImage] = useState<ImageItem | null>(null);
  const [searchLoading, setSearchLoading] = useState(false);
  
  // Pagination state
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [totalImages, setTotalImages] = useState(0);
  const [totalPages, setTotalPages] = useState(1);

  const loadImages = async (page: number = currentPage, size: number = pageSize) => {
    try {
      setLoading(true);
      const skip = (page - 1) * size;
      
      const response = await fetch(`${API_ENDPOINTS.IMAGES.LIST}?skip=${skip}&limit=${size}`, {
        headers: authClient.getAuthHeaders(),
      });

      const data: ApiResponse<ImageListResponse> = await response.json();
      
      if (data.status === "success" && data.data) {
        setImages(data.data.items);
        setTotalImages(data.data.pagination.total);
        setTotalPages(Math.ceil(data.data.pagination.total / size));
        setCurrentPage(page);
        
        if (data.data.items.length === 0 && page > 1) {
          // If no items on current page but page > 1, go to previous page
          await loadImages(page - 1, size);
        } else {
          toast.success(`加载了 ${data.data.items.length} 张图片（共 ${data.data.pagination.total} 张）`);
        }
      } else {
        toast.error(data.message ?? "获取图片列表失败");
      }
    } catch (error) {
      toast.error("加载图片列表失败");
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (files: File[]) => {
    try {
      setUploading(true);
      
      const formData = new FormData();
      files.forEach((file) => {
        formData.append("files", file);
      });

      const response = await fetch(`${API_ENDPOINTS.IMAGES.UPLOAD}batch`, {
        method: "POST",
        headers: authClient.getAuthHeaders(),
        body: formData,
      });

      const data: BatchUploadResponse = await response.json();
      
      if (data.success) {
        const { successful_uploads, failed_uploads } = data;
        
        if (successful_uploads > 0) {
          toast.success(`成功上传 ${successful_uploads} 张图片`);
        }
        if (failed_uploads > 0) {
          toast.error(`${failed_uploads} 张图片上传失败`);
        }
        
        setShowUploadModal(false);
        await loadImages();
      } else {
        toast.error(data.message ?? "上传失败");
      }
    } catch (error) {
      toast.error("上传失败");
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (imageIds: string[]) => {
    if (!confirm(`确定要删除 ${imageIds.length} 张图片吗？`)) return;

    let successCount = 0;
    let errorCount = 0;

    for (const imageId of imageIds) {
      try {
        const response = await fetch(API_ENDPOINTS.IMAGES.DELETE(imageId), {
          method: "DELETE",
          headers: authClient.getAuthHeaders(),
        });

        const data: ApiResponse = await response.json();
        
        if (data.status === "success") {
          successCount++;
        } else {
          errorCount++;
        }
      } catch (error) {
        errorCount++;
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

  const handleDownloadImage = (image: ImageItem) => {
    const a = document.createElement('a');
    a.href = image.image_url;
    a.download = `image-${image.id}.jpg`;
    a.click();
  };

  const handleMetaInsightSearch = async (query: string, similarityThreshold: number, maxResults: number) => {
    try {
      setSearchLoading(true);
      setSearchTerm(query);
      
      const response = await fetch(
        API_ENDPOINTS.IMAGES.SEARCH,
        {
          method: "POST",
          headers: {
            ...authClient.getAuthHeaders(),
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            prompt: query,
            limit: maxResults,
            match_threshold: Math.round(similarityThreshold * 100), // Convert 0.1-1.0 to 10-100
          }),
        }
      );

      const data: ImageSearchResponse = await response.json();
      
      if (data.success && data.results) {
        // Convert ImageSearchResult to ImageItem format
        const imageItems: ImageItem[] = data.results.map((result: ImageSearchResult) => ({
          id: result.id,
          prompt: result.prompt,
          image_url: result.url ?? '',
          model_name: result.model_name,
          width: result.width,
          height: result.height,
          file_size: result.file_size,
          mime_type: result.mime_type,
          source_type: 'generated' as const, // Search results are typically generated images
          created_at: result.created_at ?? new Date().toISOString(),
          cos_key: result.cos_key,
        }));
        
        setImages(imageItems);
        setTotalImages(imageItems.length);
        setTotalPages(1);
        setCurrentPage(1);
        toast.success(`找到 ${imageItems.length} 张相关图片`);
      } else {
        toast.error(data.error ?? "搜索失败");
      }
    } catch (error) {
      toast.error("搜索失败");
    } finally {
      setSearchLoading(false);
    }
  };


  const filteredImages = images.filter(image => {
    if (sourceFilter !== 'all' && image.source_type !== sourceFilter) {
      return false;
    }
    if (filterTerm) {
      const searchStr = filterTerm.toLowerCase();
      return (
        (image.prompt ?? "").toLowerCase().includes(searchStr) ||
        (image.model_name ?? "").toLowerCase().includes(searchStr)
      );
    }
    return true;
  });

  useEffect(() => {
    void loadImages(1);
  }, []);

  return (
    <div className="container mx-auto py-6 space-y-6">
      {/* Page header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">我的图片</h1>
          <p className="text-muted-foreground">管理您上传和生成的图片</p>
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
            onClick={() => void loadImages()}
            disabled={loading}
          >
            <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
            刷新
          </Button>
          <Button onClick={() => setShowUploadModal(true)}>
            <Plus className="h-4 w-4 mr-2" />
            上传图片
          </Button>
        </div>
      </div>

      {/* Combined Search and Filters */}
      <Card>
        <CardContent className="p-4">
          <div className="flex items-center gap-4">
            {/* 图片过滤 */}
            <div className="flex items-center gap-2">
              <div className="text-sm font-medium text-primary flex items-center gap-1">
                <Filter className="h-4 w-4" />
                图片过滤
              </div>
              <div className="relative">
                <Input
                  placeholder="输入关键词实时过滤..."
                  value={filterTerm}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => setFilterTerm(e.target.value)}
                  className="w-48"
                />
                {filterTerm && (
                  <button
                    onClick={() => setFilterTerm("")}
                    className="absolute right-2 top-1/2 transform -translate-y-1/2 text-muted-foreground hover:text-foreground"
                  >
                    <X className="h-4 w-4" />
                  </button>
                )}
              </div>
            </div>

            {/* 分隔线 */}
            <div className="h-6 w-px bg-border" />

            {/* MetaInsight智能搜索 */}
            <div className="flex items-center gap-2">
              <div className="text-sm font-medium text-muted-foreground flex items-center gap-1">
                <Sparkles className="h-4 w-4" />
                智能搜索
              </div>
              <div className="flex items-center gap-2">
                <div className="relative">
                  <Input
                    placeholder="用自然语言描述图片内容..."
                    value={searchTerm}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) => setSearchTerm(e.target.value)}
                    className="w-64"
                    disabled={searchLoading}
                  />
                  {searchTerm && (
                    <button
                      onClick={() => setSearchTerm("")}
                      className="absolute right-2 top-1/2 transform -translate-y-1/2 text-muted-foreground hover:text-foreground"
                      disabled={searchLoading}
                    >
                      <X className="h-4 w-4" />
                    </button>
                  )}
                </div>
                <Button
                  onClick={() => handleMetaInsightSearch(searchTerm, 0.7, 20)}
                  disabled={searchLoading || !searchTerm.trim()}
                  size="sm"
                >
                  <Search className="h-4 w-4 mr-1" />
                  {searchLoading ? "搜索中..." : "搜索"}
                </Button>
              </div>
            </div>

            {/* 分隔线 */}
            <div className="h-6 w-px bg-border" />

            {/* 文件类型过滤 */}
            <div className="flex items-center gap-2">
              <div className="text-sm font-medium text-primary flex items-center gap-1">
                <Filter className="h-4 w-4" />
                文件类型
              </div>
              <select
                value={sourceFilter}
                onChange={(e) => setSourceFilter(e.target.value as 'all' | 'generated' | 'uploaded')}
                className="px-3 py-1 border rounded-md bg-background text-sm"
              >
                <option value="all">所有类型</option>
                <option value="uploaded">用户上传</option>
                <option value="generated">AI生成</option>
              </select>
            </div>
            <div className="text-sm text-muted-foreground">
              共 {totalImages} 张图片（第 {currentPage}/{totalPages} 页）
            </div>
            <div className="flex items-center gap-2">
              <span className="text-sm text-muted-foreground">每页显示</span>
              <Select
                value={pageSize.toString()}
                onValueChange={(value) => {
                  const newSize = parseInt(value);
                  setPageSize(newSize);
                  void loadImages(1, newSize);
                }}
              >
                <SelectTrigger className="w-20 h-8">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="20">20</SelectItem>
                  <SelectItem value="50">50</SelectItem>
                  <SelectItem value="100">100</SelectItem>
                </SelectContent>
              </Select>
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

      {/* Images content */}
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
              <Button onClick={() => setShowUploadModal(true)}>
                <Upload className="h-4 w-4 mr-2" />
                上传图片
              </Button>
            </div>
          ) : viewMode === 'grid' ? (
            <ImageGrid
              images={filteredImages}
              selectedImages={selectedImages}
              onSelectImage={toggleSelectImage}
              onPreviewImage={setPreviewImage}
              onDownloadImage={handleDownloadImage}
            />
          ) : (
            <ImageList
              images={filteredImages}
              selectedImages={selectedImages}
              onSelectImage={toggleSelectImage}
              onPreviewImage={setPreviewImage}
              onDownloadImage={handleDownloadImage}
            />
          )}
        </CardContent>
      </Card>

      {/* Pagination */}
      {totalPages > 1 && (
        <Pagination>
          <PaginationContent>
            <PaginationItem>
              <PaginationPrevious 
                onClick={() => currentPage > 1 && void loadImages(currentPage - 1)}
                className={currentPage === 1 ? "pointer-events-none opacity-50" : "cursor-pointer"}
              />
            </PaginationItem>
            
            {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
              const pageNum = Math.max(1, Math.min(currentPage - 2, totalPages - 4)) + i;
              return pageNum <= totalPages ? (
                <PaginationItem key={pageNum}>
                  <PaginationLink
                    isActive={currentPage === pageNum}
                    onClick={() => void loadImages(pageNum)}
                    className="cursor-pointer"
                  >
                    {pageNum}
                  </PaginationLink>
                </PaginationItem>
              ) : null;
            })}
            
            <PaginationItem>
              <PaginationNext 
                onClick={() => currentPage < totalPages && void loadImages(currentPage + 1)}
                className={currentPage === totalPages ? "pointer-events-none opacity-50" : "cursor-pointer"}
              />
            </PaginationItem>
          </PaginationContent>
        </Pagination>
      )}

      {/* Upload modal */}
      <ImageUploadModal
        isOpen={showUploadModal}
        onClose={() => setShowUploadModal(false)}
        onUpload={handleUpload}
        uploading={uploading}
        maxBatchUpload={25}
      />

      {/* Preview modal */}
      <ImagePreviewModal
        image={previewImage}
        onClose={() => setPreviewImage(null)}
        onDownload={handleDownloadImage}
      />
    </div>
  );
}