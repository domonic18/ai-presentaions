"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Search, Settings, Sparkles, X } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface MetaInsightSearchProps {
  onSearch: (query: string, similarityThreshold: number, maxResults: number) => void;
  onClear: () => void;
  loading?: boolean;
  className?: string;
}

export function MetaInsightSearch({
  onSearch,
  onClear,
  loading = false,
  className = ""
}: MetaInsightSearchProps) {
  const [searchQuery, setSearchQuery] = useState("");
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [isSmartSearch, setIsSmartSearch] = useState(true);
  const [similarityThreshold, setSimilarityThreshold] = useState(0.7);
  const [maxResults, setMaxResults] = useState(20);

  const handleSearch = () => {
    if (searchQuery.trim()) {
      onSearch(searchQuery.trim(), similarityThreshold, maxResults);
    }
  };

  const handleClear = () => {
    setSearchQuery("");
    onClear();
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") {
      handleSearch();
    }
  };

  return (
    <Card className={className}>
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-lg flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-primary" />
            MetaInsight 智能搜索
          </CardTitle>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="h-8 w-8 p-0"
          >
            <Settings className="h-4 w-4" />
          </Button>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Smart search toggle */}
        <div className="flex items-center space-x-2">
          <input
            type="checkbox"
            id="smart-search"
            checked={isSmartSearch}
            onChange={(e) => setIsSmartSearch(e.target.checked)}
            className="w-4 h-4 rounded border-gray-300 text-primary focus:ring-primary"
          />
          <label htmlFor="smart-search" className="text-sm font-medium cursor-pointer">
            启用智能语义搜索
          </label>
        </div>

        {/* Search input */}
        <div className="flex gap-2">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder={isSmartSearch ? "用自然语言描述您要查找的图片..." : "输入关键词搜索..."}
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyDown={handleKeyPress}
              className="pl-10"
              disabled={!isSmartSearch}
            />
          </div>
          <Button
            onClick={handleSearch}
            disabled={loading || !searchQuery.trim() || !isSmartSearch}
          >
            <Search className="h-4 w-4 mr-2" />
            {loading ? "搜索中..." : "搜索"}
          </Button>
          <Button
            variant="outline"
            onClick={handleClear}
            disabled={!searchQuery}
          >
            <X className="h-4 w-4" />
          </Button>
        </div>

        {/* Advanced settings */}
        {showAdvanced && isSmartSearch && (
          <div className="space-y-4 pt-4 border-t">
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label htmlFor="similarity-threshold" className="text-sm font-medium">
                  相似度阈值: {similarityThreshold.toFixed(1)}
                </label>
                <span className="text-sm text-muted-foreground">
                  {similarityThreshold < 0.5 ? "宽松" : 
                   similarityThreshold < 0.8 ? "适中" : "严格"}
                </span>
              </div>
              <input
                id="similarity-threshold"
                type="range"
                min={0.1}
                max={1.0}
                step={0.1}
                value={similarityThreshold}
                onChange={(e) => setSimilarityThreshold(parseFloat(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              />
              <div className="flex justify-between text-xs text-muted-foreground">
                <span>宽松匹配</span>
                <span>精确匹配</span>
              </div>
            </div>

            <div className="space-y-2">
              <label htmlFor="max-results" className="text-sm font-medium">
                最大返回结果: {maxResults} 个
              </label>
              <input
                id="max-results"
                type="range"
                min={5}
                max={100}
                step={5}
                value={maxResults}
                onChange={(e) => setMaxResults(parseInt(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              />
              <div className="flex justify-between text-xs text-muted-foreground">
                <span>最少</span>
                <span>最多</span>
              </div>
            </div>

            <div className="text-xs text-muted-foreground space-y-1">
              <p>• 相似度阈值越高，匹配结果越精确但数量可能越少</p>
              <p>• 智能搜索支持自然语言描述和语义理解</p>
              <p>• 搜索结果将按相似度排序显示</p>
            </div>
          </div>
        )}

        {!isSmartSearch && (
          <div className="text-xs text-muted-foreground">
            当前使用关键词搜索模式，仅匹配文字描述中的关键词
          </div>
        )}
      </CardContent>
    </Card>
  );
}