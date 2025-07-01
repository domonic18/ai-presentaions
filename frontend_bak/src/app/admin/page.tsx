"use client";

import {
  BeakerIcon,
  ChartBarIcon,
  CheckCircleIcon,
  ClockIcon,
  CogIcon,
  ExclamationTriangleIcon,
  PhotoIcon,
  RssIcon,
} from "@heroicons/react/24/outline";
import Link from "next/link";
import React from "react";
import { API_CONFIG } from "../../lib/config/api";

const AdminDashboard: React.FC = () => {
  const quickActions = [
    {
      name: "SSE流式调试",
      description: "测试AI生成流式连接和数据传输",
      href: "/admin/sse-debug",
      icon: RssIcon,
      color: "bg-blue-500",
    },
    {
      name: "文生图调试",
      description: "测试AI图像生成功能和参数调优",
      href: "/admin/image-debug",
      icon: PhotoIcon,
      color: "bg-purple-500",
    },
    {
      name: "API测试",
      description: "测试各种API接口的功能和性能",
      href: "/admin/api-test",
      icon: BeakerIcon,
      color: "bg-green-500",
    },
    {
      name: "系统配置",
      description: "查看和修改系统配置参数",
      href: "/admin/settings",
      icon: CogIcon,
      color: "bg-gray-500",
    },
  ];

  const systemStats = [
    {
      name: "AI模型状态",
      value: "正常",
      icon: CheckCircleIcon,
      color: "text-green-600",
      bgColor: "bg-green-100",
    },
    {
      name: "数据库连接",
      value: "正常",
      icon: CheckCircleIcon,
      color: "text-green-600",
      bgColor: "bg-green-100",
    },
    {
      name: "Redis缓存",
      value: "正常",
      icon: CheckCircleIcon,
      color: "text-green-600",
      bgColor: "bg-green-100",
    },
    {
      name: "系统运行时间",
      value: "2天8小时",
      icon: ClockIcon,
      color: "text-blue-600",
      bgColor: "bg-blue-100",
    },
  ];

  const recentActivities = [
    {
      id: 1,
      action: "SSE连接测试",
      status: "成功",
      time: "5分钟前",
      user: "开发者",
    },
    {
      id: 2,
      action: "图像生成测试",
      status: "成功",
      time: "15分钟前",
      user: "开发者",
    },
    {
      id: 3,
      action: "API性能测试",
      status: "警告",
      time: "1小时前",
      user: "系统",
    },
    {
      id: 4,
      action: "模型配置更新",
      status: "成功",
      time: "2小时前",
      user: "管理员",
    },
  ];

  return (
    <div className="space-y-6">
      {/* 欢迎区域 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">
              欢迎来到后台管理
            </h1>
            <p className="text-gray-600 mt-2">
              AI幻灯片助手开发调试和系统管理控制台
            </p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-500">当前时间</p>
            <p className="text-lg font-semibold text-gray-900">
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
            className="bg-white rounded-lg shadow-sm border border-gray-200 p-6"
          >
            <div className="flex items-center">
              <div className={`p-3 rounded-md ${stat.bgColor}`}>
                <stat.icon className={`h-6 w-6 ${stat.color}`} />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">{stat.name}</p>
                <p className={`text-lg font-semibold ${stat.color}`}>
                  {stat.value}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* 快速操作 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-bold text-gray-900 mb-6">快速操作</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {quickActions.map((action) => (
            <Link
              key={action.name}
              href={action.href}
              className="group relative bg-white border border-gray-200 rounded-lg p-6 hover:shadow-md transition-all duration-200 hover:border-gray-300"
            >
              <div className="flex items-center mb-4">
                <div
                  className={`p-3 rounded-md ${action.color} group-hover:scale-110 transition-transform`}
                >
                  <action.icon className="h-6 w-6 text-white" />
                </div>
              </div>
              <h3 className="text-lg font-semibold text-gray-900 group-hover:text-blue-600 transition-colors">
                {action.name}
              </h3>
              <p className="text-sm text-gray-600 mt-2">{action.description}</p>
              <div className="absolute top-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity">
                <ChartBarIcon className="h-5 w-5 text-gray-400" />
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* 最近活动 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-bold text-gray-900 mb-6">最近活动</h2>
        <div className="overflow-hidden">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  操作
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  状态
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  执行者
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  时间
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {recentActivities.map((activity) => (
                <tr key={activity.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {activity.action}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span
                      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                        activity.status === "成功"
                          ? "bg-green-100 text-green-800"
                          : activity.status === "警告"
                          ? "bg-yellow-100 text-yellow-800"
                          : "bg-red-100 text-red-800"
                      }`}
                    >
                      {activity.status === "成功" ? (
                        <CheckCircleIcon className="w-3 h-3 mr-1" />
                      ) : (
                        <ExclamationTriangleIcon className="w-3 h-3 mr-1" />
                      )}
                      {activity.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                    {activity.user}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {activity.time}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* 系统信息 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">环境信息</h3>
          <dl className="space-y-3">
            <div className="flex justify-between">
              <dt className="text-sm text-gray-600">应用版本</dt>
              <dd className="text-sm font-medium text-gray-900">v1.0.0-dev</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-sm text-gray-600">Node.js版本</dt>
              <dd className="text-sm font-medium text-gray-900">v18.17.0</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-sm text-gray-600">Next.js版本</dt>
              <dd className="text-sm font-medium text-gray-900">14.0.0</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-sm text-gray-600">部署环境</dt>
              <dd className="text-sm font-medium text-gray-900">开发环境</dd>
            </div>
          </dl>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">快速链接</h3>
          <div className="space-y-2">
            <Link
              href="/dashboard"
              className="block text-sm text-blue-600 hover:text-blue-800 hover:underline"
            >
              → 返回主应用
            </Link>
            <Link
              href="/admin/sse-debug"
              className="block text-sm text-blue-600 hover:text-blue-800 hover:underline"
            >
              → SSE流式调试
            </Link>
            <Link
              href="/admin/image-debug"
              className="block text-sm text-blue-600 hover:text-blue-800 hover:underline"
            >
              → 文生图调试
            </Link>
            <a
              href={API_CONFIG.DOCS_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="block text-sm text-blue-600 hover:text-blue-800 hover:underline"
            >
              → API文档 (Swagger)
            </a>
          </div>
        </div>
      </div>

      <div className="mt-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">开发工具</h3>
        <div className="space-y-3">
          <a
            href={API_CONFIG.REDOC_URL}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 transition-colors ml-3"
          >
            API文档 (Redoc)
          </a>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
