import { JSONContent } from "@tiptap/react";
import { ApiResponse } from "../../types";
import { apiClient } from "./client";

// 幻灯片数据类型
export interface SlideData {
  id: string;
  slide_index: number;
  layout_type: number;
  content: JSONContent;
  styles: Record<string, unknown>;
  presentation_id: string;
  created_at: string;
  updated_at: string;
}

// 创建幻灯片请求
export interface CreateSlideRequest {
  slide_index: number;
  layout_type?: number;
  content?: JSONContent;
  styles?: Record<string, unknown>;
}

// 更新幻灯片请求
export interface UpdateSlideRequest {
  layout_type?: number;
  content?: JSONContent;
  styles?: Record<string, unknown>;
}

// 批量更新幻灯片项
export interface SlideBatchUpdateItem {
  id: string;
  slide_index: number;
  layout_type?: number;
  content?: JSONContent;
  styles?: Record<string, unknown>;
}

// 批量更新幻灯片请求
export interface SlideBatchUpdateRequest {
  slides: SlideBatchUpdateItem[];
}

// 幻灯片API客户端
export class SlidesAPI {
  /**
   * 创建新的幻灯片
   */
  static async createSlide(
    presentationId: string,
    slideData: CreateSlideRequest
  ): Promise<SlideData> {
    const response: ApiResponse<SlideData> = await apiClient.post(
      `/presentations/${presentationId}/slides`,
      slideData
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    if (!response.data) {
      throw new Error("创建幻灯片失败：未返回数据");
    }

    return response.data;
  }

  /**
   * 获取单个幻灯片
   */
  static async getSlide(slideId: string): Promise<SlideData> {
    const response: ApiResponse<SlideData> = await apiClient.get(
      `/slides/${slideId}`
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    if (!response.data) {
      throw new Error("获取幻灯片失败：未返回数据");
    }

    return response.data;
  }

  /**
   * 更新幻灯片内容
   */
  static async updateSlide(
    slideId: string,
    slideData: UpdateSlideRequest
  ): Promise<SlideData> {
    const response: ApiResponse<SlideData> = await apiClient.put(
      `/slides/${slideId}`,
      slideData
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    if (!response.data) {
      throw new Error("更新幻灯片失败：未返回数据");
    }

    return response.data;
  }

  /**
   * 删除幻灯片
   */
  static async deleteSlide(slideId: string): Promise<void> {
    const response: ApiResponse<void> = await apiClient.delete(
      `/slides/${slideId}`
    );

    if (response.error) {
      throw new Error(response.error.message);
    }
  }

  /**
   * 批量更新幻灯片（主要用于重新排序）
   */
  static async updateSlidesBatch(
    presentationId: string,
    batchData: SlideBatchUpdateRequest
  ): Promise<SlideData[]> {
    const response: ApiResponse<SlideData[]> = await apiClient.put(
      `/presentations/${presentationId}/slides/batch`,
      batchData
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    if (!response.data) {
      throw new Error("批量更新幻灯片失败：未返回数据");
    }

    return response.data;
  }

  /**
   * 仅更新幻灯片内容（用于频繁的编辑操作）
   */
  static async updateSlideContent(
    slideId: string,
    content: JSONContent
  ): Promise<SlideData> {
    return this.updateSlide(slideId, { content });
  }

  /**
   * 仅更新幻灯片样式
   */
  static async updateSlideStyles(
    slideId: string,
    styles: Record<string, unknown>
  ): Promise<SlideData> {
    return this.updateSlide(slideId, { styles });
  }

  /**
   * 更改幻灯片布局类型
   */
  static async updateSlideLayout(
    slideId: string,
    layoutType: number
  ): Promise<SlideData> {
    return this.updateSlide(slideId, { layout_type: layoutType });
  }
}

export default SlidesAPI;
