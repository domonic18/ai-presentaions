"use client";

import { AdminTextarea } from "@/components/ui/admin-textarea";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { authClient } from "@/lib/auth/auth-client";
import { RefreshCw, User } from "lucide-react";
import { useEffect, useState } from "react";

interface User {
  id: string;
  email: string;
  name: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export default function UsersPage() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchCurrentUser = async () => {
    setLoading(true);
    setError(null);

    try {
      if (!authClient.isAuthenticated()) {
        setError("未登录，请先登录");
        setUser(null);
        setLoading(false);
        return;
      }

      const userData = await authClient.getCurrentUser();
      setUser(userData);
    } catch (error) {
      setError(error instanceof Error ? error.message : "获取用户信息失败");
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void fetchCurrentUser();
  }, []);

  // 格式化日期
  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleString("zh-CN");
    } catch (error) {
      return dateString;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">用户管理</h1>
        <Button
          variant="outline"
          size="sm"
          onClick={() => void fetchCurrentUser()}
          disabled={loading}
          className="flex items-center gap-2"
        >
          <RefreshCw className="h-4 w-4" />
          刷新
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>当前用户信息</CardTitle>
          <CardDescription>登录用户的详细信息</CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="text-center py-8">加载中...</div>
          ) : error ? (
            <div className="text-center py-8 text-red-500">{error}</div>
          ) : user ? (
            <div className="space-y-6">
              <div className="flex items-center gap-4">
                <div className="bg-primary/10 p-4 rounded-full">
                  <User className="h-8 w-8 text-primary" />
                </div>
                <div>
                  <h3 className="text-xl font-bold">{user.name}</h3>
                  <p className="text-muted-foreground">{user.email}</p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-1">
                  <p className="text-sm text-muted-foreground">用户ID</p>
                  <p className="font-medium">{user.id}</p>
                </div>
                <div className="space-y-1">
                  <p className="text-sm text-muted-foreground">状态</p>
                  <p className="font-medium">
                    {user.is_active ? (
                      <span className="text-green-500">激活</span>
                    ) : (
                      <span className="text-red-500">未激活</span>
                    )}
                  </p>
                </div>
                <div className="space-y-1">
                  <p className="text-sm text-muted-foreground">创建时间</p>
                  <p className="font-medium">{formatDate(user.created_at)}</p>
                </div>
                <div className="space-y-1">
                  <p className="text-sm text-muted-foreground">最后更新</p>
                  <p className="font-medium">{formatDate(user.updated_at)}</p>
                </div>
              </div>

              <div className="p-4 bg-background border border-input rounded-md">
                <h4 className="font-medium mb-2">原始数据</h4>
                <AdminTextarea
                  value={JSON.stringify(user, null, 2)}
                  readOnly
                  className="text-xs font-mono h-40"
                />
              </div>
            </div>
          ) : (
            <div className="text-center py-8 text-muted-foreground">
              未找到用户信息，请先登录
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>用户管理指南</CardTitle>
          <CardDescription>如何管理用户和权限</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <p>
            这是一个简单的用户管理页面，目前只显示当前登录用户的信息。在实际应用中，这里可以扩展为：
          </p>
          <ul className="list-disc pl-5 space-y-2">
            <li>用户列表管理</li>
            <li>用户权限设置</li>
            <li>用户角色管理</li>
            <li>用户状态修改</li>
          </ul>
          <p className="text-sm text-muted-foreground">
            注意：要访问这些功能，您需要先在认证测试页面登录。
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
