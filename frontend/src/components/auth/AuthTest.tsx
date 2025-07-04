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
import { useAuthStore } from "@/lib/auth/auth-store";
import { useState } from "react";

/**
 * 认证测试组件 - 用于验证认证功能是否正常工作
 */
export function AuthTest() {
  const { user, isAuthenticated, logout, getCurrentUser } = useAuthStore();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // 测试获取当前用户信息
  const handleTestGetCurrentUser = async () => {
    setIsLoading(true);
    setError(null);
    setSuccess(null);

    try {
      await getCurrentUser();
      setSuccess("成功获取用户信息！");
    } catch (err) {
      setError(err instanceof Error ? err.message : "获取用户信息失败");
    } finally {
      setIsLoading(false);
    }
  };

  // 测试登出功能
  const handleTestLogout = () => {
    logout();
    setSuccess("成功登出！");
  };

  return (
    <Card className="w-full max-w-md mx-auto">
      <CardHeader>
        <CardTitle>认证状态测试</CardTitle>
        <CardDescription>验证前后端认证接口是否正常工作</CardDescription>
      </CardHeader>

      <CardContent className="space-y-4">
        <div className="p-4 bg-gray-50 rounded-md">
          <h3 className="font-medium mb-2">认证状态</h3>
          <p>
            <span className="font-semibold">是否已认证:</span>{" "}
            {isAuthenticated ? "是" : "否"}
          </p>
        </div>

        {user && (
          <div className="p-4 bg-gray-50 rounded-md">
            <h3 className="font-medium mb-2">用户信息</h3>
            <p>
              <span className="font-semibold">ID:</span> {user.id}
            </p>
            <p>
              <span className="font-semibold">邮箱:</span> {user.email}
            </p>
            <p>
              <span className="font-semibold">姓名:</span> {user.name}
            </p>
            <p>
              <span className="font-semibold">状态:</span>{" "}
              {user.is_active ? "活跃" : "未激活"}
            </p>
            <p>
              <span className="font-semibold">创建时间:</span>{" "}
              {new Date(user.created_at).toLocaleString()}
            </p>
          </div>
        )}

        {error && (
          <div className="p-4 bg-red-50 text-red-700 rounded-md">
            <h3 className="font-medium mb-1">错误</h3>
            <p>{error}</p>
          </div>
        )}

        {success && (
          <div className="p-4 bg-green-50 text-green-700 rounded-md">
            <h3 className="font-medium mb-1">成功</h3>
            <p>{success}</p>
          </div>
        )}
      </CardContent>

      <CardFooter className="flex justify-between">
        <Button
          onClick={handleTestGetCurrentUser}
          disabled={isLoading}
          variant="outline"
        >
          {isLoading ? "加载中..." : "测试获取用户信息"}
        </Button>

        <Button onClick={handleTestLogout} variant="destructive">
          测试登出
        </Button>
      </CardFooter>
    </Card>
  );
}
