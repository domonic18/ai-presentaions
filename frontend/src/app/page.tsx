"use client";

import { Sparkles, Wand2, Zap } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import Button from "../components/ui/Button";

export default function HomePage() {
  const router = useRouter();

  useEffect(() => {
    // 检查是否已登录
    const authData = localStorage.getItem("auth_tokens");
    if (authData) {
      try {
        const tokens = JSON.parse(authData);
        if (tokens.access_token) {
          router.push("/dashboard");
          return;
        }
      } catch {
        localStorage.removeItem("auth_tokens");
      }
    }
  }, [router]);

  const handleGetStarted = () => {
    router.push("/login");
  };

  const handleSignUp = () => {
    router.push("/register");
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <header className="pt-6 pb-4">
          <nav className="flex justify-between items-center">
            <div className="flex items-center">
              <Wand2 className="h-8 w-8 text-blue-600 mr-2" />
              <span className="text-2xl font-bold text-gray-900">
                AI幻灯片助手
              </span>
            </div>
            <div className="flex items-center space-x-4">
              <Button variant="ghost" onClick={handleGetStarted}>
                登录
              </Button>
              <Button variant="primary" onClick={handleSignUp}>
                注册
              </Button>
            </div>
          </nav>
        </header>

        {/* Hero Section */}
        <main className="pt-16 pb-24">
          <div className="text-center">
            <h1 className="text-4xl sm:text-6xl font-bold text-gray-900 mb-6">
              让AI为您创造
              <span className="text-blue-600">精美幻灯片</span>
            </h1>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto mb-10">
              只需输入您的内容，AI将自动生成专业、美观的幻灯片。
              节省时间，提升效率，让创作变得更简单。
            </p>

            <div className="flex flex-col sm:flex-row justify-center items-center space-y-4 sm:space-y-0 sm:space-x-4 mb-16">
              <Button
                variant="primary"
                size="lg"
                icon={Wand2}
                onClick={handleGetStarted}
                className="w-full sm:w-auto"
              >
                立即开始创作
              </Button>
              <Button
                variant="outline"
                size="lg"
                onClick={handleSignUp}
                className="w-full sm:w-auto"
              >
                免费注册
              </Button>
            </div>

            {/* Features */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-4xl mx-auto">
              <div className="bg-white rounded-lg p-6 shadow-sm">
                <div className="flex items-center justify-center w-12 h-12 bg-blue-100 rounded-lg mx-auto mb-4">
                  <Zap className="h-6 w-6 text-blue-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  快速生成
                </h3>
                <p className="text-gray-600">
                  几分钟内完成整套幻灯片，AI自动优化布局和设计
                </p>
              </div>

              <div className="bg-white rounded-lg p-6 shadow-sm">
                <div className="flex items-center justify-center w-12 h-12 bg-green-100 rounded-lg mx-auto mb-4">
                  <Sparkles className="h-6 w-6 text-green-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  智能配图
                </h3>
                <p className="text-gray-600">
                  AI根据内容自动匹配合适的图片和图标，让幻灯片更生动
                </p>
              </div>

              <div className="bg-white rounded-lg p-6 shadow-sm">
                <div className="flex items-center justify-center w-12 h-12 bg-purple-100 rounded-lg mx-auto mb-4">
                  <Wand2 className="h-6 w-6 text-purple-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  专业模板
                </h3>
                <p className="text-gray-600">
                  多种精美主题模板，适合不同场景和行业需求
                </p>
              </div>
            </div>
          </div>
        </main>

        {/* Footer */}
        <footer className="border-t border-gray-200 py-8">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="flex items-center mb-4 md:mb-0">
              <Wand2 className="h-6 w-6 text-blue-600 mr-2" />
              <span className="text-lg font-semibold text-gray-900">
                AI幻灯片助手
              </span>
            </div>
            <div className="text-sm text-gray-500">
              © 2024 AI幻灯片助手. 让创作更简单.
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
}
