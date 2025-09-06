"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import { authClient } from "@/lib/auth/auth-client";
import { API_ENDPOINTS } from "@/lib/api-config";
import { usePresentationState } from "@/states/presentation-state";

export interface StreamEvent {
  event: string;
  data: {
    slide_index?: number;
    content_type?: "title" | "content" | "image_prompt" | "xml";
    content?: string;
    xml_content?: string;
    progress?: number;
    image_url?: string;
    cos_key?: string;
    image_info?: {
      id?: string;
      url?: string;
      cos_key?: string;
      model_name?: string;
      width?: number;
      height?: number;
      storage_type?: string;
      is_cos_stored?: boolean;
    };
    presentation_id?: string;
    total_slides?: number;
    generated_slides?: number;
    request_id?: string;
    timestamp?: string;
    error?: string;
    code?: string;
  };
}

export interface UsePresentationStreamReturn {
  connectionState: 'disconnected' | 'connecting' | 'connected';
  progress: number;
  startGeneration: (requestData: any, requestId: string, eventHandler?: (event: StreamEvent) => void) => Promise<void>;
  stopGeneration: () => void;
  error: string | null;
}

export const usePresentationStream = (): UsePresentationStreamReturn => {
  const [connectionState, setConnectionState] = useState<'disconnected' | 'connecting' | 'connected'>('disconnected');
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  
  const eventSourceRef = useRef<EventSource | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const eventHandlerRef = useRef<((event: StreamEvent) => void) | null>(null);
  
  const { setIsGeneratingPresentation } = usePresentationState();

  const stopGeneration = useCallback(() => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
      eventSourceRef.current = null;
    }
    
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    
    setConnectionState('disconnected');
    reconnectAttemptsRef.current = 0;
    setError(null);
  }, []);

  const handleStreamEvent = useCallback((event: StreamEvent) => {
    console.log('🔍 [DEBUG] usePresentationStream - 收到SSE事件:', event.event);
    
    // 首先调用外部事件处理器（如果存在）
    if (eventHandlerRef.current) {
      eventHandlerRef.current(event);
    }
    
    // 基础事件处理（进度更新和连接状态管理）
    switch (event.event) {
      case 'progress':
        if (event.data.progress !== undefined) {
          setProgress(event.data.progress);
        }
        break;
        
      case 'complete':
        setIsGeneratingPresentation(false);
        stopGeneration();
        break;
        
      case 'error':
        setError(event.data.content || 'Generation error');
        stopGeneration();
        break;
        
      default:
        // 其他事件由外部处理器处理
        break;
    }
  }, [setIsGeneratingPresentation, stopGeneration, setProgress]);

  const startGeneration = useCallback(async (requestData: any, requestId: string, eventHandler?: (event: StreamEvent) => void) => {
    stopGeneration(); // 先停止任何现有的连接
    
    // 设置外部事件处理器
    eventHandlerRef.current = eventHandler || null;
    
    const token = authClient.getToken();
    if (!token) {
      setError('Authentication required');
      return;
    }

    setConnectionState('connecting');
    setError(null);
    setProgress(0);
    setIsGeneratingPresentation(true);

    try {
      // 使用fetch API进行POST请求来建立SSE连接
      // EventSource只支持GET，我们需要使用fetch + ReadableStream
      const response = await fetch(`${API_ENDPOINTS.STREAM}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          ...requestData,
          request_id: requestId
        })
      });

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(`SSE connection failed: ${errorText}`);
      }

      if (!response.body) {
        throw new Error('No response body from server');
      }

      setConnectionState('connected');
      reconnectAttemptsRef.current = 0;
      console.log('🔍 [DEBUG] SSE connection established successfully');

      // 使用ReadableStream处理SSE事件
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      
      const processStream = async () => {
        try {
          while (true) {
            const { done, value } = await reader.read();
            if (done) {
              console.log('SSE stream completed');
              break;
            }

            const chunk = decoder.decode(value);
            console.log('🔍 [DEBUG] Received SSE chunk:', chunk);
            const lines = chunk.split('\n');
            
            for (const line of lines) {
              if (line.startsWith('data: ')) {
                const data = line.slice(6); // Remove 'data: ' prefix
                console.log('🔍 [DEBUG] Processing SSE data:', data);
                try {
                  const event: StreamEvent = JSON.parse(data);
                  handleStreamEvent(event);
                } catch (parseError) {
                  console.error('Failed to parse SSE event:', parseError, data);
                }
              }
            }
          }
        } catch (error) {
          console.error('SSE stream error:', error);
          setError('Stream connection error');
          stopGeneration();
        }
      };

      // 开始处理流
      processStream();

    } catch (error) {
      console.error('Failed to create SSE connection:', error);
      setError('Failed to start generation');
      setConnectionState('disconnected');
      setIsGeneratingPresentation(false);
    }
  }, [handleStreamEvent, setIsGeneratingPresentation, stopGeneration]);

  // 清理函数
  useEffect(() => {
    return () => {
      stopGeneration();
    };
  }, [stopGeneration]);

  return {
    connectionState,
    progress,
    startGeneration,
    stopGeneration,
    error,
  };
};