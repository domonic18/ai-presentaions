"use client";

import { authClient } from "@/lib/auth/auth-client";
import { Beaker, CheckCircle, Clock, Key, Settings, User } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";

const AdminDashboard = () => {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [userName, setUserName] = useState<string | null>(null);

  useEffect(() => {
    // 检查认证状态
    const checkAuth = async () => {
      const isAuth = authClient.isAuthenticated();
      setIsAuthenticated(isAuth);

      if (isAuth) {
        try {
          const user = await authClient.getCurrentUser();
          setUserName(user.name ?? user.email);
        } catch (error) {
          console.error("获取用户信息失败", error);
        }
      }
    };

    // 调用异步函数并处理Promise
    void checkAuth();
  }, []);

  const quickActions = [
    {
      name: "认证测试",
      description: "测试登录、注册和认证功能",
      href: "/admin/auth-test",
      icon: Key,
      color: "bg-blue-500",
    },
    {
      name: "用户管理",
      description: "查看和管理用户信息",
      href: "/admin/users",
      icon: User,
      color: "bg-green-500",
    },
    {
      name: "API测试",
      description: "测试各种API接口功能",
      href: "/admin/api-test",
      icon: Beaker,
      color: "bg-purple-500",
    },
    {
      name: "系统设置",
      description: "配置系统参数和选项",
      href: "/admin/settings",
      icon: Settings,
      color: "bg-gray-500",
    },
  ];

  const systemStats = [
    {
      name: "认证状态",
      value: isAuthenticated ? "已登录" : "未登录",
      icon: isAuthenticated ? CheckCircle : Clock,
      color: isAuthenticated ? "text-green-500" : "text-yellow-500",
      bgColor: isAuthenticated ? "bg-green-500/10" : "bg-yellow-500/10",
    },
    {
      name: "当前用户",
      value: userName ?? "未登录",
      icon: User,
      color: "text-blue-500",
      bgColor: "bg-blue-500/10",
    },
    {
      name: "API状态",
      value: "正常",
      icon: CheckCircle,
      color: "text-green-500",
      bgColor: "bg-green-500/10",
    },
    {
      name: "系统版本",
      value: "1.0.0",
      icon: Clock,
      color: "text-blue-500",
      bgColor: "bg-blue-500/10",
    },
  ];

  return (
    <div className="space-y-6">
      {/* 欢迎区域 */}
      <div className="bg-background border border-input rounded-lg shadow-sm p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold">欢迎来到后台管理</h1>
            <p className="text-muted-foreground mt-2">
              AI幻灯片助手开发调试和系统管理控制台
            </p>
          </div>
          <div className="text-right">
            <p className="text-sm text-muted-foreground">当前时间</p>
            <p className="text-lg font-semibold">
              {new Date().toLocaleString("zh-CN")}
            </p>
          </div>
        </div>
      </div>

      {/* 系统状态概览 */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {systemStats.map((stat) => (
          <div
            key={stat.name}
            className="bg-background border border-input rounded-lg shadow-sm p-6"
          >
            <div className="flex items-center">
              <div className={`p-3 rounded-md ${stat.bgColor}`}>
                <stat.icon className={`h-6 w-6 ${stat.color}`} />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-muted-foreground">
                  {stat.name}
                </p>
                <p className={`text-lg font-semibold ${stat.color}`}>
                  {stat.value}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* 快速操作 */}
      <div className="bg-background border border-input rounded-lg shadow-sm p-6">
        <h2 className="text-xl font-bold mb-6">快速操作</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {quickActions.map((action) => (
            <Link
              key={action.name}
              href={action.href}
              className="group relative bg-background border border-input rounded-lg p-6 hover:shadow-md transition-all duration-200 hover:border-primary"
            >
              <div className="flex items-center mb-4">
                <div
                  className={`p-3 rounded-md ${action.color} group-hover:scale-110 transition-transform`}
                >
                  <action.icon className="h-6 w-6 text-white" />
                </div>
              </div>
              <h3 className="text-lg font-semibold group-hover:text-primary transition-colors">
                {action.name}
              </h3>
              <p className="text-sm text-muted-foreground mt-2">
                {action.description}
              </p>
            </Link>
          ))}
        </div>
      </div>

      {/* 系统信息 */}
      <div className="bg-background border border-input rounded-lg shadow-sm p-6">
        <h3 className="text-lg font-semibold mb-4">环境信息</h3>
        <dl className="space-y-3">
          <div className="flex justify-between">
            <dt className="text-sm text-muted-foreground">应用版本</dt>
            <dd className="text-sm font-medium">v1.0.0-dev</dd>
          </div>
          <div className="flex justify-between">
            <dt className="text-sm text-muted-foreground">环境</dt>
            <dd className="text-sm font-medium">开发环境</dd>
          </div>
          <div className="flex justify-between">
            <dt className="text-sm text-muted-foreground">API端点</dt>
            <dd className="text-sm font-medium">http://localhost:8080</dd>
          </div>
          <div className="flex justify-between">
            <dt className="text-sm text-muted-foreground">前端端口</dt>
            <dd className="text-sm font-medium">3005</dd>
          </div>
        </dl>
      </div>
    </div>
  );
};

export default AdminDashboard;
