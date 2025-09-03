"use client";

import { Input } from "@/components/ui/input";
import { Filter } from "lucide-react";

interface ImageFiltersProps {
  filterTerm: string;
  onFilterChange: (term: string) => void;
  sourceFilter: 'all' | 'generated' | 'uploaded';
  onSourceFilterChange: (filter: 'all' | 'generated' | 'uploaded') => void;
  className?: string;
}

export function ImageFilters({
  filterTerm,
  onFilterChange,
  sourceFilter,
  onSourceFilterChange,
  className = ""
}: ImageFiltersProps) {
  return (
    <div className={`flex items-center gap-4 ${className}`}>
      <div className="flex-1">
        <Input
          placeholder="按描述或模型名过滤..."
          value={filterTerm}
          onChange={(e) => onFilterChange(e.target.value)}
          className="max-w-sm"
        />
      </div>
      <div className="flex items-center gap-2">
        <Filter className="h-4 w-4" />
        <select
          value={sourceFilter}
          onChange={(e) => onSourceFilterChange(e.target.value as 'all' | 'generated' | 'uploaded')}
          className="px-3 py-2 border rounded-md bg-background"
        >
          <option value="all">所有类型</option>
          <option value="uploaded">用户上传</option>
          <option value="generated">AI生成</option>
        </select>
      </div>
    </div>
  );
}