"use client";

import {
  ChartBarIcon,
  CheckCircleIcon,
  ClipboardDocumentIcon,
  CloudIcon,
  CogIcon,
  CircleStackIcon as DatabaseIcon,
  ExclamationTriangleIcon,
  ServerIcon,
} from "@heroicons/react/24/outline";
import React, { useCallback, useEffect, useState } from "react";

interface SystemInfo {
  version: string;
  environment: string;
  uptime: string;
  memory: {
    used: string;
    total: string;
    percentage: number;
  };
  database: {
    status: "connected" | "disconnected";
    connections: number;
  };
  redis: {
    status: "connected" | "disconnected";
    memory: string;
  };
  ai_models: {
    text_models: number;
    image_models: number;
    total: number;
  };
}

const SettingsPage: React.FC = () => {
  const [systemInfo, setSystemInfo] = useState<SystemInfo | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [status, setStatus] = useState({
    message: "准备就绪",
    type: "info" as "info" | "success" | "error",
  });

  // 环境配置
  const environments = [
    {
      name: "开发环境",
      value: "development",
      description: "本地开发环境，启用调试功能",
      current: true,
    },
    {
      name: "测试环境",
      value: "testing",
      description: "测试环境，用于功能验证",
      current: false,
    },
    {
      name: "生产环境",
      value: "production",
      description: "生产环境，性能优化配置",
      current: false,
    },
  ];

  const updateStatus = (
    message: string,
    type: "info" | "success" | "error" = "info"
  ) => {
    setStatus({ message, type });
  };

  const loadSystemInfo = useCallback(async () => {
    setIsLoading(true);
    updateStatus("正在获取系统信息...", "info");

    try {
      // 模拟系统信息（实际项目中应从API获取）
      await new Promise((resolve) => setTimeout(resolve, 1000));

      const mockSystemInfo: SystemInfo = {
        version: "v1.0.0-dev",
        environment: "development",
        uptime: "2天8小时15分钟",
        memory: {
          used: "256MB",
          total: "512MB",
          percentage: 50,
        },
        database: {
          status: "connected",
          connections: 5,
        },
        redis: {
          status: "connected",
          memory: "64MB",
        },
        ai_models: {
          text_models: 8,
          image_models: 3,
          total: 11,
        },
      };

      setSystemInfo(mockSystemInfo);
      updateStatus("系统信息获取成功", "success");
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      updateStatus(`获取系统信息失败: ${errorMessage}`, "error");
    } finally {
      setIsLoading(false);
    }
  }, []);

  const copySystemInfo = () => {
    if (systemInfo) {
      const infoText = JSON.stringify(systemInfo, null, 2);
      navigator.clipboard.writeText(infoText);
      updateStatus("系统信息已复制到剪贴板", "success");
    }
  };

  const restartService = async (serviceName: string) => {
    updateStatus(`正在重启 ${serviceName}...`, "info");

    try {
      // 模拟重启服务
      await new Promise((resolve) => setTimeout(resolve, 2000));
      updateStatus(`${serviceName} 重启成功`, "success");
      // 重启后重新加载系统信息
      setTimeout(() => loadSystemInfo(), 500);
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      updateStatus(`${serviceName} 重启失败: ${errorMessage}`, "error");
    }
  };

  useEffect(() => {
    loadSystemInfo();
  }, [loadSystemInfo]);

  return (
    <div className="space-y-6">
      {/* 页面标题 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">系统配置</h1>
        <p className="text-gray-600">
          查看系统运行状态、配置信息和管理系统服务
        </p>
      </div>

      {/* 状态显示 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div
          className={`flex items-center px-3 py-2 rounded-md text-sm ${
            status.type === "success"
              ? "bg-green-100 text-green-800"
              : status.type === "error"
              ? "bg-red-100 text-red-800"
              : "bg-blue-100 text-blue-800"
          }`}
        >
          {status.type === "success" ? (
            <CheckCircleIcon className="h-4 w-4 mr-2" />
          ) : status.type === "error" ? (
            <ExclamationTriangleIcon className="h-4 w-4 mr-2" />
          ) : (
            <CogIcon className="h-4 w-4 mr-2" />
          )}
          {status.message}
        </div>
      </div>

      {/* 系统概览 */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-md bg-blue-100">
              <ServerIcon className="h-6 w-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">系统版本</p>
              <p className="text-lg font-semibold text-blue-600">
                {systemInfo?.version || "加载中..."}
              </p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-md bg-green-100">
              <DatabaseIcon className="h-6 w-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">数据库状态</p>
              <p
                className={`text-lg font-semibold ${
                  systemInfo?.database.status === "connected"
                    ? "text-green-600"
                    : "text-red-600"
                }`}
              >
                {systemInfo?.database.status === "connected" ? "正常" : "异常"}
              </p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-md bg-purple-100">
              <CloudIcon className="h-6 w-6 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">AI模型</p>
              <p className="text-lg font-semibold text-purple-600">
                {systemInfo?.ai_models.total || 0} 个
              </p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-md bg-orange-100">
              <ChartBarIcon className="h-6 w-6 text-orange-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">运行时间</p>
              <p className="text-lg font-semibold text-orange-600">
                {systemInfo?.uptime || "计算中..."}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* 详细系统信息 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 系统信息 */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-800">系统信息</h2>
            <div className="flex space-x-2">
              <button
                onClick={loadSystemInfo}
                disabled={isLoading}
                className="flex items-center px-3 py-1 bg-blue-600 text-white text-sm rounded hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                <CogIcon
                  className={`h-4 w-4 mr-1 ${isLoading ? "animate-spin" : ""}`}
                />
                刷新
              </button>
              <button
                onClick={copySystemInfo}
                disabled={!systemInfo}
                className="flex items-center px-3 py-1 bg-gray-600 text-white text-sm rounded hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                <ClipboardDocumentIcon className="h-4 w-4 mr-1" />
                复制
              </button>
            </div>
          </div>

          {systemInfo ? (
            <dl className="space-y-3">
              <div className="flex justify-between">
                <dt className="text-sm text-gray-600">应用版本</dt>
                <dd className="text-sm font-medium text-gray-900">
                  {systemInfo.version}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-sm text-gray-600">运行环境</dt>
                <dd className="text-sm font-medium text-gray-900">
                  {systemInfo.environment}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-sm text-gray-600">运行时间</dt>
                <dd className="text-sm font-medium text-gray-900">
                  {systemInfo.uptime}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-sm text-gray-600">内存使用</dt>
                <dd className="text-sm font-medium text-gray-900">
                  {systemInfo.memory.used} / {systemInfo.memory.total} (
                  {systemInfo.memory.percentage}%)
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-sm text-gray-600">数据库连接</dt>
                <dd className="text-sm font-medium text-gray-900">
                  {systemInfo.database.connections} 个活跃连接
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-sm text-gray-600">Redis内存</dt>
                <dd className="text-sm font-medium text-gray-900">
                  {systemInfo.redis.memory}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-sm text-gray-600">文本模型</dt>
                <dd className="text-sm font-medium text-gray-900">
                  {systemInfo.ai_models.text_models} 个
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-sm text-gray-600">图像模型</dt>
                <dd className="text-sm font-medium text-gray-900">
                  {systemInfo.ai_models.image_models} 个
                </dd>
              </div>
            </dl>
          ) : (
            <div className="text-center py-8 text-gray-500">
              {isLoading ? "正在加载系统信息..." : "暂无系统信息"}
            </div>
          )}
        </div>

        {/* 环境配置 */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">环境配置</h2>
          <div className="space-y-3">
            {environments.map((env) => (
              <div
                key={env.value}
                className={`p-4 rounded-lg border ${
                  env.current
                    ? "border-blue-200 bg-blue-50"
                    : "border-gray-200 bg-gray-50"
                }`}
              >
                <div className="flex items-center justify-between">
                  <div>
                    <h3
                      className={`font-medium ${
                        env.current ? "text-blue-900" : "text-gray-900"
                      }`}
                    >
                      {env.name}
                    </h3>
                    <p
                      className={`text-sm ${
                        env.current ? "text-blue-700" : "text-gray-600"
                      }`}
                    >
                      {env.description}
                    </p>
                  </div>
                  {env.current && (
                    <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                      <CheckCircleIcon className="h-3 w-3 mr-1" />
                      当前
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 服务管理 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">服务管理</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div className="border border-gray-200 rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <h3 className="font-medium text-gray-900">数据库服务</h3>
              <span
                className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                  systemInfo?.database.status === "connected"
                    ? "bg-green-100 text-green-800"
                    : "bg-red-100 text-red-800"
                }`}
              >
                {systemInfo?.database.status === "connected" ? "正常" : "异常"}
              </span>
            </div>
            <p className="text-sm text-gray-600 mb-3">PostgreSQL数据库服务</p>
            <button
              onClick={() => restartService("数据库服务")}
              className="w-full px-3 py-2 bg-yellow-600 text-white text-sm rounded hover:bg-yellow-700 focus:outline-none focus:ring-2 focus:ring-yellow-500 transition-colors"
            >
              重启服务
            </button>
          </div>

          <div className="border border-gray-200 rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <h3 className="font-medium text-gray-900">缓存服务</h3>
              <span
                className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                  systemInfo?.redis.status === "connected"
                    ? "bg-green-100 text-green-800"
                    : "bg-red-100 text-red-800"
                }`}
              >
                {systemInfo?.redis.status === "connected" ? "正常" : "异常"}
              </span>
            </div>
            <p className="text-sm text-gray-600 mb-3">Redis缓存服务</p>
            <button
              onClick={() => restartService("缓存服务")}
              className="w-full px-3 py-2 bg-yellow-600 text-white text-sm rounded hover:bg-yellow-700 focus:outline-none focus:ring-2 focus:ring-yellow-500 transition-colors"
            >
              重启服务
            </button>
          </div>

          <div className="border border-gray-200 rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <h3 className="font-medium text-gray-900">AI服务</h3>
              <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                正常
              </span>
            </div>
            <p className="text-sm text-gray-600 mb-3">AI模型推理服务</p>
            <button
              onClick={() => restartService("AI服务")}
              className="w-full px-3 py-2 bg-yellow-600 text-white text-sm rounded hover:bg-yellow-700 focus:outline-none focus:ring-2 focus:ring-yellow-500 transition-colors"
            >
              重启服务
            </button>
          </div>
        </div>
      </div>

      {/* 配置提示 */}
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-yellow-800 mb-2">配置说明</h3>
        <div className="text-yellow-700 space-y-2 text-sm">
          <p>
            <strong>系统监控：</strong> 实时监控系统资源使用情况和服务状态
          </p>
          <p>
            <strong>服务管理：</strong>{" "}
            可以重启各种系统服务，注意重启可能影响正在进行的任务
          </p>
          <p>
            <strong>环境切换：</strong> 不同环境有不同的配置和性能特征
          </p>
          <p>
            <strong>数据备份：</strong> 建议定期备份系统配置和数据
          </p>
        </div>
      </div>
    </div>
  );
};

export default SettingsPage;
