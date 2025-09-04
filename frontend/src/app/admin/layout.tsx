"use client";

import { AdminAuthGuard } from "@/components/auth/AuthGuard";
import { SharedLayout } from "@/components/ui/shared-layout";
import {
  ArrowLeft,
  Beaker,
  Brain,
  ChevronLeft,
  ChevronRight,
  Home,
  ImageIcon,
  Key,
  Search,
  Settings,
  Upload,
  User,
  Wand2,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";

interface AdminLayoutProps {
  children: React.ReactNode;
}

const navigation = [
  {
    name: "管理首页",
    href: "/admin",
    icon: Home,
  },
  {
    name: "认证测试",
    href: "/admin/auth-test",
    icon: Key,
  },
  {
    name: "用户管理",
    href: "/admin/users",
    icon: User,
  },
  {
    name: "API测试",
    href: "/admin/api-test",
    icon: Beaker,
  },
  {
    name: "图片管理",
    href: "/admin/image-management",
    icon: Upload,
  },
  {
    name: "智能搜索",
    href: "/admin/image-search",
    icon: Search,
  },
  {
    name: "生成集成",
    href: "/admin/image-generation",
    icon: Wand2,
  },
  {
    name: "生成测试",
    href: "/admin/image-generation-test",
    icon: ImageIcon,
  },
  {
    name: "模型配置",
    href: "/admin/models",
    icon: Brain,
  },
  {
    name: "系统设置",
    href: "/admin/settings",
    icon: Settings,
  },
  {
    name: "流式调试",
    href: "/admin/stream-debug",
    icon: Wand2,
  },
];

export default function AdminLayout({ children }: AdminLayoutProps) {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const pathname = usePathname();

  return (
    <AdminAuthGuard>
      <SharedLayout showHeader={false}>
        <div className="min-h-screen flex">
          {/* 侧边栏 */}
          <div
            className={`fixed inset-y-0 left-0 z-50 bg-card border-r border-accent transition-all duration-300 ${
              sidebarOpen ? "w-64" : "w-16"
            }`}
          >
            <div className="flex h-16 items-center justify-between px-4 border-b border-accent">
              {sidebarOpen && <h1 className="text-xl font-bold">后台管理</h1>}
              <button
                onClick={() => setSidebarOpen(!sidebarOpen)}
                className="p-2 rounded-md text-muted-foreground hover:text-foreground hover:bg-accent transition-colors"
              >
                {sidebarOpen ? (
                  <ChevronLeft className="h-5 w-5" />
                ) : (
                  <ChevronRight className="h-5 w-5" />
                )}
              </button>
            </div>

            <nav className="mt-8 px-4">
              <ul className="space-y-2">
                {navigation.map((item) => {
                  const isActive = pathname === item.href;
                  return (
                    <li key={item.name}>
                      <Link
                        href={item.href}
                        className={`flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors ${
                          isActive
                            ? "bg-primary/10 text-primary"
                            : "text-foreground hover:bg-accent hover:text-foreground"
                        }`}
                      >
                        <item.icon className="h-5 w-5 mr-3 flex-shrink-0" />
                        {sidebarOpen && (
                          <span className="truncate">{item.name}</span>
                        )}
                      </Link>
                    </li>
                  );
                })}
              </ul>
            </nav>

            {/* 返回主应用链接 */}
            <div className="absolute bottom-4 left-4 right-4">
              <Link
                href="/presentation"
                className="flex items-center px-3 py-2 text-sm font-medium text-muted-foreground hover:text-foreground hover:bg-accent rounded-md transition-colors"
              >
                <ArrowLeft className="h-5 w-5 mr-3 flex-shrink-0" />
                {sidebarOpen && <span>返回主应用</span>}
              </Link>
            </div>
          </div>

          {/* 主内容区域 */}
          <div
            className={`transition-all duration-300 flex-1 ${
              sidebarOpen ? "ml-64" : "ml-16"
            }`}
          >
            {/* 顶部标题栏 */}
            <header className="bg-card shadow-sm border-b border-accent">
              <div className="px-6 py-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="text-2xl font-bold">
                      AI幻灯片助手 - 后台管理
                    </h2>
                    <p className="text-sm text-muted-foreground mt-1">
                      开发调试和系统管理工具
                    </p>
                  </div>
                  <div className="flex items-center space-x-4">
                    <span className="text-sm text-muted-foreground">
                      当前环境: 开发模式
                    </span>
                    <div className="h-2 w-2 bg-green-500 rounded-full"></div>
                  </div>
                </div>
              </div>
            </header>

            {/* 页面内容 */}
            <main className="p-6">{children}</main>
          </div>
        </div>
      </SharedLayout>
    </AdminAuthGuard>
  );
}
