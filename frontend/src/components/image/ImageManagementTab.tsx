"use client";

import { useState, useEffect } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Input } from "@/components/ui/input";
import { Search, X, Sparkles } from "lucide-react";
import { toast } from "sonner";
import { authClient } from "@/lib/auth/auth-client";
import { API_ENDPOINTS } from "@/lib/api-config";
import { ImageGrid } from "./ImageGrid";
import type { ImageItem, ApiResponse, ImageListResponse, ImageSearchResponse, ImageSearchResult } from "@/types/image";

interface ImageManagementTabProps {
  onImageSelect: (imageUrl: string) => void;
  className?: string;
  maxHeight?: string | number;
}

export function ImageManagementTab({ 
  onImageSelect, 
  className = "",
  maxHeight 
}: ImageManagementTabProps) {
  const [images, setImages] = useState<ImageItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchLoading, setSearchLoading] = useState(false);
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [similarityThreshold, setSimilarityThreshold] = useState(0.7);
  const [pagination, setPagination] = useState({
    total: 0,
    skip: 0,
    limit: 50,
    has_next: false,
    has_prev: false
  });

  const loadImages = async (skip: number = 0) => {
    try {
      setLoading(true);
      
      const response = await fetch(`${API_ENDPOINTS.IMAGES.LIST}?limit=${pagination.limit}&skip=${skip}`, {
        headers: authClient.getAuthHeaders(),
      });

      const data: ApiResponse<ImageListResponse> = await response.json();
      
      if (data.status === "success" && data.data) {
        setImages(data.data.items);
        setPagination(data.data.pagination);
      } else {
        toast.error(data.message ?? "获取图片列表失败");
      }
    } catch (error) {
      toast.error("加载图片列表失败");
    } finally {
      setLoading(false);
    }
  };

  const handleNextPage = () => {
    if (pagination.has_next) {
      void loadImages(pagination.skip + pagination.limit);
    }
  };

  const handlePrevPage = () => {
    if (pagination.has_prev) {
      void loadImages(Math.max(0, pagination.skip - pagination.limit));
    }
  };

  const handleMetaInsightSearch = async (query: string, threshold: number = 0.7, maxResults: number = 20) => {
    try {
      setSearchLoading(true);
      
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
            match_threshold: Math.round(threshold * 100), // Convert 0.1-1.0 to 10-100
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

  const handleSearch = () => {
    if (searchQuery.trim()) {
      void handleMetaInsightSearch(searchQuery.trim(), similarityThreshold, 20);
    }
  };

  const handleClearSearch = () => {
    setSearchQuery("");
    void loadImages(0); // Reload original images from first page
  };

  const handleImageSelect = (imageId: string) => {
    setSelectedImage(prev => prev === imageId ? null : imageId);
  };

  const handleConfirmSelection = () => {
    if (!selectedImage) return;
    
    const selectedImageData = images.find(img => img.id === selectedImage);
    if (selectedImageData?.image_url) {
      onImageSelect(selectedImageData.image_url);
      toast.success("图片已选择");
    }
  };

  useEffect(() => {
    void loadImages();
  }, []);

  // Calculate height for exactly 1 row of images including gaps and padding
  const gridHeight = `calc(120px + 12px + 32px)`; // 1 row * (image height + row gap) + card padding
  
  return (
    <div className={`space-y-4 ${className}`} style={maxHeight ? { 
      maxHeight: typeof maxHeight === 'number' ? `${maxHeight}px` : maxHeight, 
      display: 'flex', 
      flexDirection: 'column' 
    } : undefined}>
      {/* MetaInsight Smart Search */}
      <Card>
        <CardContent className="p-4">
          <div className="flex items-center gap-4">
            {/* Title and Search Input */}
            <div className="flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-primary" />
              <span className="text-sm font-medium whitespace-nowrap">智能搜索</span>
            </div>
            
            <div className="flex-1 relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="用自然语言描述您要查找的图片..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                className="pl-10"
              />
            </div>
            
            <Button 
              onClick={handleSearch} 
              disabled={searchLoading || !searchQuery.trim()}
              size="sm"
              className="whitespace-nowrap"
            >
              <Search className="h-4 w-4 mr-1" />
              {searchLoading ? "搜索中..." : "搜索"}
            </Button>
            
            {searchQuery && (
              <Button 
                variant="outline" 
                size="sm" 
                onClick={handleClearSearch}
                disabled={searchLoading}
                className="whitespace-nowrap"
              >
                <X className="h-4 w-4" />
              </Button>
            )}
          </div>

          {/* Similarity Threshold Control - Compact */}
          <div className="flex items-center gap-3 mt-3">
            <span className="text-xs text-muted-foreground whitespace-nowrap">相似度:</span>
            <input
              type="range"
              min={0.1}
              max={1.0}
              step={0.1}
              value={similarityThreshold}
              onChange={(e) => setSimilarityThreshold(parseFloat(e.target.value))}
              className="flex-1 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
            />
            <span className="text-xs font-medium min-w-[2rem] text-center">
              {similarityThreshold.toFixed(1)}
            </span>
            <span className="text-xs text-muted-foreground whitespace-nowrap">
              {similarityThreshold < 0.5 ? "宽松" : 
               similarityThreshold < 0.8 ? "适中" : "严格"}
            </span>
          </div>
        </CardContent>
      </Card>

      {/* Images Grid */}
      <Card className="flex-1 flex flex-col">
        <CardContent className="p-4" style={{ height: gridHeight, overflow: 'auto' }}>
          {loading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {Array.from({ length: 8 }).map((_, i) => (
                <Skeleton key={i} className="aspect-square" />
              ))}
            </div>
          ) : images.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-48 text-center">
              <p className="text-muted-foreground">
                {searchQuery ? '没有找到符合条件的图片' : '暂无图片'}
              </p>
            </div>
          ) : (
            <ImageGrid
              images={images}
              selectedImages={selectedImage ? [selectedImage] : []}
              onSelectImage={handleImageSelect}
              onPreviewImage={() => {}} // No preview in this context
              onDownloadImage={() => {}} // No download in this context
              showActions={false}
            />
          )}
        </CardContent>
        
        {/* Pagination - Always visible but disabled when not applicable */}
        <div className="flex items-center justify-between p-4 border-t bg-muted/20">
          <Button
            variant="outline"
            size="sm"
            onClick={handlePrevPage}
            disabled={!pagination.has_prev || loading}
            className="min-w-[80px]"
          >
            上一页
          </Button>
          
          <span className="text-sm text-muted-foreground">
            {pagination.total > 0 ? `第 ${Math.floor(pagination.skip / pagination.limit) + 1} 页，共 ${Math.ceil(pagination.total / pagination.limit)} 页` : '暂无数据'}
          </span>
          
          <Button
            variant="outline"
            size="sm"
            onClick={handleNextPage}
            disabled={!pagination.has_next || loading}
            className="min-w-[80px]"
          >
            下一页
          </Button>
        </div>
      </Card>

      {/* Confirm Button */}
      {selectedImage && (
        <div className="sticky bottom-4 bg-background/80 backdrop-blur-sm p-4 rounded-lg border shadow-lg">
          <Button 
            onClick={handleConfirmSelection}
            className="w-full"
            size="lg"
          >
            使用此图片
          </Button>
        </div>
      )}
    </div>
  );
}