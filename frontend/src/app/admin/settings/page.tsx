"use client";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { API_BASE_URL } from "@/lib/api-config";
import { useState } from "react";

export default function SettingsPage() {
  const [apiBaseUrl, setApiBaseUrl] = useState(API_BASE_URL);
  const [darkMode, setDarkMode] = useState(false);
  const [debugMode, setDebugMode] = useState(true);
  const [saveStatus, setSaveStatus] = useState<{
    status: "idle" | "saving" | "success" | "error";
    message: string;
  }>({
    status: "idle",
    message: "",
  });

  // 保存设置（模拟）
  const saveSettings = () => {
    setSaveStatus({
      status: "saving",
      message: "保存中...",
    });

    // 模拟API调用
    setTimeout(() => {
      // 这里只是模拟，实际上我们不会真的修改API_BASE_URL
      console.log("保存设置:", {
        apiBaseUrl,
        darkMode,
        debugMode,
      });

      setSaveStatus({
        status: "success",
        message: "设置已保存",
      });

      // 3秒后清除状态
      setTimeout(() => {
        setSaveStatus({
          status: "idle",
          message: "",
        });
      }, 3000);
    }, 1000);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">系统设置</h1>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* API设置 */}
        <Card>
          <CardHeader>
            <CardTitle>API设置</CardTitle>
            <CardDescription>配置API连接参数</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="api-base-url">API基础URL</Label>
              <Input
                id="api-base-url"
                value={apiBaseUrl}
                onChange={(e) => setApiBaseUrl(e.target.value)}
                placeholder="http://localhost:8080"
              />
              <p className="text-xs text-gray-500">
                注意：此设置仅在当前会话中有效，刷新页面后将恢复默认值
              </p>
            </div>

            <div className="space-y-2">
              <Label htmlFor="api-timeout">API超时时间 (毫秒)</Label>
              <Input
                id="api-timeout"
                type="number"
                defaultValue={30000}
                min={1000}
                max={60000}
                step={1000}
              />
            </div>
          </CardContent>
          <CardFooter>
            <Button onClick={saveSettings}>保存API设置</Button>
          </CardFooter>
        </Card>

        {/* 界面设置 */}
        <Card>
          <CardHeader>
            <CardTitle>界面设置</CardTitle>
            <CardDescription>配置用户界面选项</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label htmlFor="dark-mode">深色模式</Label>
                <p className="text-sm text-gray-500">
                  启用深色模式以减少眼睛疲劳
                </p>
              </div>
              <Switch
                id="dark-mode"
                checked={darkMode}
                onCheckedChange={setDarkMode}
              />
            </div>

            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label htmlFor="debug-mode">调试模式</Label>
                <p className="text-sm text-gray-500">
                  在控制台显示详细的调试信息
                </p>
              </div>
              <Switch
                id="debug-mode"
                checked={debugMode}
                onCheckedChange={setDebugMode}
              />
            </div>
          </CardContent>
          <CardFooter>
            <Button onClick={saveSettings}>保存界面设置</Button>
          </CardFooter>
        </Card>
      </div>

      {/* 环境信息 */}
      <Card>
        <CardHeader>
          <CardTitle>环境信息</CardTitle>
          <CardDescription>当前系统环境参数</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-1">
              <p className="text-sm text-gray-500">前端版本</p>
              <p className="font-medium">1.0.0</p>
            </div>
            <div className="space-y-1">
              <p className="text-sm text-gray-500">后端版本</p>
              <p className="font-medium">1.0.0</p>
            </div>
            <div className="space-y-1">
              <p className="text-sm text-gray-500">环境</p>
              <p className="font-medium">开发环境</p>
            </div>
            <div className="space-y-1">
              <p className="text-sm text-gray-500">前端端口</p>
              <p className="font-medium">3005</p>
            </div>
            <div className="space-y-1">
              <p className="text-sm text-gray-500">后端端口</p>
              <p className="font-medium">8080</p>
            </div>
            <div className="space-y-1">
              <p className="text-sm text-gray-500">Node.js版本</p>
              <p className="font-medium">v18.x</p>
            </div>
          </div>
        </CardContent>
        <CardFooter>
          <p className="text-xs text-gray-500">
            这些信息仅供参考，无法通过设置页面修改
          </p>
        </CardFooter>
      </Card>

      {/* 保存状态提示 */}
      {saveStatus.status !== "idle" && (
        <div
          className={`fixed bottom-4 right-4 p-4 rounded-md shadow-lg ${
            saveStatus.status === "success"
              ? "bg-green-100 text-green-800 border border-green-200"
              : saveStatus.status === "error"
                ? "bg-red-100 text-red-800 border border-red-200"
                : "bg-blue-100 text-blue-800 border border-blue-200"
          }`}
        >
          {saveStatus.message}
        </div>
      )}
    </div>
  );
}
