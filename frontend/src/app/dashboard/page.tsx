"use client";

import {
  Edit,
  Eye,
  Filter,
  LogOut,
  MoreVertical,
  Plus,
  Search,
  Settings,
  Trash2,
  User,
} from "lucide-react";
import { useRouter } from "next/navigation";
import React, { useEffect, useState } from "react";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import { useAppDispatch, useAppSelector } from "../../hooks/redux";
import { logout } from "../../store/slices/authSlice";
import {
  deletePresentation,
  fetchPresentations,
  setPagination,
} from "../../store/slices/presentationSlice";
import type { RootState } from "../../store/store";

const DashboardPage: React.FC = () => {
  const router = useRouter();
  const dispatch = useAppDispatch();

  const { presentations, isLoading, pagination } = useAppSelector(
    (state: RootState) => state.presentation
  );
  const { isAuthenticated } = useAppSelector((state: RootState) => state.auth);

  const [searchTerm, setSearchTerm] = useState("");
  const [showDropdown, setShowDropdown] = useState<string | null>(null);
  const [showUserMenu, setShowUserMenu] = useState(false);

  // 加载演示文稿数据
  useEffect(() => {
    if (isAuthenticated) {
      dispatch(
        fetchPresentations({
          page: pagination.page,
          limit: pagination.limit,
          search: searchTerm || undefined,
        })
      );
    }
  }, [
    dispatch,
    isAuthenticated,
    pagination.page,
    pagination.limit,
    searchTerm,
  ]);

  // 点击外部关闭菜单
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      const target = event.target as HTMLElement;
      if (!target.closest(".user-menu-container")) {
        setShowUserMenu(false);
      }
      if (!target.closest(".dropdown-container")) {
        setShowDropdown(null);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, []);

  const handleCreateNew = () => {
    router.push("/create");
  };

  const handleEdit = (id: string) => {
    router.push(`/editor/${id}`);
  };

  const handleView = (id: string) => {
    router.push(`/play/${id}`);
  };

  const handleDelete = async (id: string) => {
    if (confirm("确定要删除这个演示文稿吗？")) {
      try {
        await dispatch(deletePresentation(id)).unwrap();
      } catch (error) {
        console.error("删除失败:", error);
      }
    }
  };

  const handleSearch = (value: string) => {
    setSearchTerm(value);
    dispatch(setPagination({ page: 1 })); // 搜索时重置到第一页
  };

  const handleLogout = () => {
    dispatch(logout());
    setShowUserMenu(false);
    router.push("/");
  };

  const filteredPresentations = presentations.filter(
    (p) =>
      p.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      p.description.toLowerCase().includes(searchTerm.toLowerCase())
  );

  // 如果正在加载数据，显示加载状态
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center">
              <h1 className="text-3xl font-bold text-gray-900">AI幻灯片助手</h1>
            </div>
            <nav className="hidden md:flex space-x-8">
              <a
                href="#"
                className="text-gray-900 hover:text-gray-700 px-3 py-2 rounded-md text-sm font-medium"
              >
                工作台
              </a>
              <a
                href="#"
                className="text-gray-500 hover:text-gray-700 px-3 py-2 rounded-md text-sm font-medium"
              >
                模板库
              </a>
              <a
                href="#"
                className="text-gray-500 hover:text-gray-700 px-3 py-2 rounded-md text-sm font-medium"
              >
                帮助中心
              </a>
            </nav>
            <div className="flex items-center space-x-4">
              <div className="relative user-menu-container">
                <button
                  onClick={() => setShowUserMenu(!showUserMenu)}
                  className="flex items-center text-sm rounded-full focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 hover:bg-gray-100 transition-colors p-1"
                >
                  <div className="h-8 w-8 rounded-full bg-gray-300 flex items-center justify-center">
                    <User className="h-5 w-5 text-gray-600" />
                  </div>
                </button>

                {/* 用户下拉菜单 */}
                {showUserMenu && (
                  <div className="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg ring-1 ring-black ring-opacity-5 z-20">
                    <div className="py-1">
                      <button
                        onClick={() => setShowUserMenu(false)}
                        className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 transition-colors"
                      >
                        <User className="mr-3 h-4 w-4" />
                        个人资料
                      </button>
                      <button
                        onClick={() => setShowUserMenu(false)}
                        className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 transition-colors"
                      >
                        <Settings className="mr-3 h-4 w-4" />
                        设置
                      </button>
                      <hr className="my-1 border-gray-200" />
                      <button
                        onClick={handleLogout}
                        className="flex items-center w-full px-4 py-2 text-sm text-red-600 hover:bg-red-50 transition-colors"
                      >
                        <LogOut className="mr-3 h-4 w-4" />
                        退出登录
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          {/* Toolbar */}
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 space-y-4 sm:space-y-0">
            <Button
              onClick={handleCreateNew}
              variant="primary"
              icon={Plus}
              size="lg"
            >
              新建幻灯片
            </Button>

            <div className="flex items-center space-x-4">
              <Input
                placeholder="搜索幻灯片..."
                icon={Search}
                value={searchTerm}
                onChange={(e) => handleSearch(e.target.value)}
                className="w-80"
              />
              <Button variant="outline" icon={Filter}>
                筛选
              </Button>
            </div>
          </div>

          {/* Presentations Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {/* New Project Card */}
            <div
              onClick={handleCreateNew}
              className="group cursor-pointer bg-white rounded-lg border-2 border-dashed border-gray-300 hover:border-gray-400 p-6 flex flex-col items-center justify-center h-64 transition-colors"
            >
              <Plus className="h-12 w-12 text-gray-400 group-hover:text-gray-500 mb-4" />
              <p className="text-gray-500 font-medium">新建幻灯片</p>
            </div>

            {/* Presentation Cards */}
            {filteredPresentations.map((presentation) => (
              <div
                key={presentation.id}
                className="group bg-white rounded-lg shadow hover:shadow-md transition-shadow cursor-pointer"
              >
                <div className="aspect-w-16 aspect-h-9 bg-gray-100 rounded-t-lg overflow-hidden">
                  <div
                    className="w-full h-40 bg-gradient-to-br from-blue-100 to-blue-200 flex items-center justify-center group-hover:opacity-75 transition-opacity cursor-pointer"
                    onClick={() => handleEdit(presentation.id)}
                  >
                    <div className="text-center">
                      <div className="w-12 h-12 bg-blue-500 rounded-lg flex items-center justify-center mx-auto mb-2">
                        <span className="text-white font-bold text-lg">
                          {presentation.title.charAt(0).toUpperCase()}
                        </span>
                      </div>
                      <p className="text-blue-700 text-sm font-medium">
                        {presentation.slide_count} 页
                      </p>
                    </div>
                  </div>
                </div>
                <div className="p-4">
                  <div className="flex items-start justify-between">
                    <div className="flex-1 min-w-0">
                      <h3 className="text-lg font-medium text-gray-900 truncate">
                        {presentation.title}
                      </h3>
                      <p className="text-sm text-gray-500 mt-1 line-clamp-2">
                        {presentation.description}
                      </p>
                      <div className="flex items-center mt-2 text-xs text-gray-400">
                        <span>
                          {new Date(
                            presentation.updated_at
                          ).toLocaleDateString()}
                        </span>
                        <span className="mx-2">•</span>
                        <span>{presentation.slide_count} 页</span>
                      </div>
                    </div>
                    <div className="relative ml-2 dropdown-container">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          setShowDropdown(
                            showDropdown === presentation.id
                              ? null
                              : presentation.id
                          );
                        }}
                        className="p-1 rounded-full hover:bg-gray-100 transition-colors"
                      >
                        <MoreVertical className="h-4 w-4 text-gray-400" />
                      </button>

                      {showDropdown === presentation.id && (
                        <div className="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg ring-1 ring-black ring-opacity-5 z-10">
                          <div className="py-1">
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                handleView(presentation.id);
                                setShowDropdown(null);
                              }}
                              className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 transition-colors"
                            >
                              <Eye className="mr-3 h-4 w-4" />
                              预览
                            </button>
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                handleEdit(presentation.id);
                                setShowDropdown(null);
                              }}
                              className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 transition-colors"
                            >
                              <Edit className="mr-3 h-4 w-4" />
                              编辑
                            </button>
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                handleDelete(presentation.id);
                                setShowDropdown(null);
                              }}
                              className="flex items-center w-full px-4 py-2 text-sm text-red-600 hover:bg-red-50 transition-colors"
                            >
                              <Trash2 className="mr-3 h-4 w-4" />
                              删除
                            </button>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Empty State */}
          {filteredPresentations.length === 0 && searchTerm && (
            <div className="text-center py-12">
              <Search className="mx-auto h-12 w-12 text-gray-400" />
              <h3 className="mt-2 text-sm font-medium text-gray-900">
                没有找到相关演示文稿
              </h3>
              <p className="mt-1 text-sm text-gray-500">
                尝试使用不同的关键词搜索
              </p>
            </div>
          )}

          {filteredPresentations.length === 0 &&
            !searchTerm &&
            presentations.length === 0 && (
              <div className="text-center py-12">
                <Plus className="mx-auto h-12 w-12 text-gray-400" />
                <h3 className="mt-2 text-sm font-medium text-gray-900">
                  还没有演示文稿
                </h3>
                <p className="mt-1 text-sm text-gray-500">
                  开始创建您的第一个AI幻灯片吧
                </p>
                <div className="mt-6">
                  <Button
                    onClick={handleCreateNew}
                    variant="primary"
                    icon={Plus}
                  >
                    新建幻灯片
                  </Button>
                </div>
              </div>
            )}
        </div>
      </main>
    </div>
  );
};

export default DashboardPage;
