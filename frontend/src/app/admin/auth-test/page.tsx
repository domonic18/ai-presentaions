"use client";

import { AdminInput } from "@/components/ui/admin-input";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { authClient } from "@/lib/auth/auth-client";
import {
  CheckCircle,
  Key,
  LogOut,
  RefreshCw,
  User,
  XCircle,
} from "lucide-react";
import { useEffect, useState } from "react";

interface AuthStatus {
  isAuthenticated: boolean;
  user: {
    id: string;
    name: string;
    email: string;
    is_active: boolean;
  } | null;
  token: string | null;
  error: string | null;
}

export default function AuthTestPage() {
  // 登录表单状态
  const [loginEmail, setLoginEmail] = useState("");
  const [loginPassword, setLoginPassword] = useState("");
  const [loginLoading, setLoginLoading] = useState(false);
  const [loginError, setLoginError] = useState<string | null>(null);

  // 注册表单状态
  const [registerName, setRegisterName] = useState("");
  const [registerEmail, setRegisterEmail] = useState("");
  const [registerPassword, setRegisterPassword] = useState("");
  const [registerLoading, setRegisterLoading] = useState(false);
  const [registerError, setRegisterError] = useState<string | null>(null);
  const [registerSuccess, setRegisterSuccess] = useState(false);

  // 认证状态
  const [authStatus, setAuthStatus] = useState<AuthStatus>({
    isAuthenticated: false,
    user: null,
    token: null,
    error: null,
  });

  // 初始化时检查认证状态
  useEffect(() => {
    void checkAuthStatus();
  }, []);

  // 检查认证状态
  const checkAuthStatus = async () => {
    try {
      const isAuth = authClient.isAuthenticated();
      const token = authClient.getToken();

      setAuthStatus({
        isAuthenticated: isAuth,
        user: null,
        token,
        error: null,
      });

      if (isAuth) {
        try {
          const user = await authClient.getCurrentUser();
          setAuthStatus((prev) => ({
            ...prev,
            user,
          }));
        } catch (error) {
          setAuthStatus((prev) => ({
            ...prev,
            error: "获取用户信息失败",
          }));
        }
      }
    } catch (error) {
      setAuthStatus({
        isAuthenticated: false,
        user: null,
        token: null,
        error: "检查认证状态失败",
      });
    }
  };

  // 处理登录
  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoginLoading(true);
    setLoginError(null);

    try {
      await authClient.login({
        email: loginEmail,
        password: loginPassword,
      });

      // 登录成功后更新认证状态
      void checkAuthStatus();
      setLoginEmail("");
      setLoginPassword("");
    } catch (error) {
      setLoginError(error instanceof Error ? error.message : "登录失败");
    } finally {
      setLoginLoading(false);
    }
  };

  // 处理注册
  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setRegisterLoading(true);
    setRegisterError(null);
    setRegisterSuccess(false);

    try {
      await authClient.register({
        name: registerName,
        email: registerEmail,
        password: registerPassword,
      });

      setRegisterSuccess(true);
      setRegisterName("");
      setRegisterEmail("");
      setRegisterPassword("");
    } catch (error) {
      setRegisterError(error instanceof Error ? error.message : "注册失败");
    } finally {
      setRegisterLoading(false);
    }
  };

  // 处理登出
  const handleLogout = () => {
    authClient.logout();
    void checkAuthStatus();
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">认证功能测试</h1>
        <Button
          variant="outline"
          size="sm"
          onClick={() => void checkAuthStatus()}
          className="flex items-center gap-2"
        >
          <RefreshCw className="h-4 w-4" />
          刷新状态
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 认证状态卡片 */}
        <Card>
          <CardHeader>
            <CardTitle>认证状态</CardTitle>
            <CardDescription>当前用户的认证状态和信息</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-2">
              <span className="font-medium">认证状态:</span>
              <div className="flex items-center">
                {authStatus.isAuthenticated ? (
                  <>
                    <CheckCircle className="h-5 w-5 text-green-500 mr-1" />
                    <span className="text-green-600">已登录</span>
                  </>
                ) : (
                  <>
                    <XCircle className="h-5 w-5 text-red-500 mr-1" />
                    <span className="text-red-600">未登录</span>
                  </>
                )}
              </div>
            </div>

            {authStatus.token && (
              <div className="space-y-2">
                <div className="font-medium">访问令牌:</div>
                <div className="bg-background border border-input p-2 rounded-md text-xs overflow-auto max-h-20 text-foreground">
                  {authStatus.token}
                </div>
              </div>
            )}

            {authStatus.user && (
              <div className="space-y-4">
                <div className="font-medium">用户信息:</div>
                <div className="bg-background border border-input p-4 rounded-md">
                  <div className="grid grid-cols-2 gap-2">
                    <div className="text-sm text-muted-foreground">ID:</div>
                    <div className="text-sm font-medium">
                      {authStatus.user.id}
                    </div>
                    <div className="text-sm text-muted-foreground">名称:</div>
                    <div className="text-sm font-medium">
                      {authStatus.user.name}
                    </div>
                    <div className="text-sm text-muted-foreground">邮箱:</div>
                    <div className="text-sm font-medium">
                      {authStatus.user.email}
                    </div>
                    <div className="text-sm text-muted-foreground">状态:</div>
                    <div className="text-sm font-medium">
                      {authStatus.user.is_active ? "激活" : "未激活"}
                    </div>
                  </div>
                </div>
              </div>
            )}

            {authStatus.error && (
              <div className="text-red-500 text-sm">{authStatus.error}</div>
            )}
          </CardContent>
          <CardFooter>
            {authStatus.isAuthenticated ? (
              <Button
                variant="destructive"
                onClick={handleLogout}
                className="flex items-center gap-2"
              >
                <LogOut className="h-4 w-4" />
                退出登录
              </Button>
            ) : (
              <div className="text-sm text-muted-foreground">
                请使用下方表单登录
              </div>
            )}
          </CardFooter>
        </Card>

        {/* 登录/注册表单 */}
        <Tabs defaultValue="login" className="w-full">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="login" className="flex items-center gap-2">
              <Key className="h-4 w-4" />
              登录
            </TabsTrigger>
            <TabsTrigger value="register" className="flex items-center gap-2">
              <User className="h-4 w-4" />
              注册
            </TabsTrigger>
          </TabsList>

          {/* 登录表单 */}
          <TabsContent value="login">
            <Card>
              <CardHeader>
                <CardTitle>登录</CardTitle>
                <CardDescription>使用您的账户凭据登录系统。</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <form onSubmit={handleLogin} className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="login-email">邮箱地址</Label>
                    <AdminInput
                      id="login-email"
                      type="email"
                      placeholder="输入您的邮箱地址"
                      value={loginEmail}
                      onChange={(e) => setLoginEmail(e.target.value)}
                      required
                      autoComplete="username"
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="login-password">密码</Label>
                    <AdminInput
                      id="login-password"
                      type="password"
                      placeholder="输入您的密码"
                      value={loginPassword}
                      onChange={(e) => setLoginPassword(e.target.value)}
                      required
                      autoComplete="current-password"
                    />
                  </div>

                  {loginError && (
                    <div className="text-red-500 text-sm bg-red-900/20 border border-red-800 rounded-md p-2">
                      {loginError}
                    </div>
                  )}

                  <Button
                    type="submit"
                    className="w-full"
                    disabled={loginLoading}
                  >
                    {loginLoading ? "登录中..." : "登录"}
                  </Button>
                </form>
              </CardContent>
            </Card>
          </TabsContent>

          {/* 注册表单 */}
          <TabsContent value="register">
            <Card>
              <CardHeader>
                <CardTitle>注册</CardTitle>
                <CardDescription>创建一个新账户。</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {registerSuccess ? (
                  <div className="bg-green-900/20 border border-green-800 text-green-500 p-4 rounded-md">
                    <div className="font-bold mb-2">注册成功!</div>
                    <p>您的账户已成功创建，现在可以使用这些凭据登录。</p>
                  </div>
                ) : (
                  <form onSubmit={handleRegister} className="space-y-4">
                    <div className="space-y-2">
                      <Label htmlFor="register-name">姓名</Label>
                      <AdminInput
                        id="register-name"
                        placeholder="输入您的姓名"
                        value={registerName}
                        onChange={(e) => setRegisterName(e.target.value)}
                        required
                        autoComplete="name"
                      />
                    </div>

                    <div className="space-y-2">
                      <Label htmlFor="register-email">邮箱地址</Label>
                      <AdminInput
                        id="register-email"
                        type="email"
                        placeholder="输入您的邮箱地址"
                        value={registerEmail}
                        onChange={(e) => setRegisterEmail(e.target.value)}
                        required
                        autoComplete="email"
                      />
                    </div>

                    <div className="space-y-2">
                      <Label htmlFor="register-password">密码</Label>
                      <AdminInput
                        id="register-password"
                        type="password"
                        placeholder="输入您的密码"
                        value={registerPassword}
                        onChange={(e) => setRegisterPassword(e.target.value)}
                        required
                        autoComplete="new-password"
                      />
                    </div>

                    {registerError && (
                      <div className="text-red-500 text-sm bg-red-900/20 border border-red-800 rounded-md p-2">
                        {registerError}
                      </div>
                    )}

                    <Button
                      type="submit"
                      className="w-full"
                      disabled={registerLoading}
                    >
                      {registerLoading ? "注册中..." : "注册"}
                    </Button>
                  </form>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>

      {/* API端点信息 */}
      <Card>
        <CardHeader>
          <CardTitle>API端点信息</CardTitle>
          <CardDescription>认证相关的API端点</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <div className="font-medium">登录</div>
                <div className="bg-background border border-input p-2 rounded-md text-xs text-foreground">
                  POST /api/v1/auth/login
                </div>
              </div>
              <div className="space-y-2">
                <div className="font-medium">注册</div>
                <div className="bg-background border border-input p-2 rounded-md text-xs text-foreground">
                  POST /api/v1/auth/register
                </div>
              </div>
              <div className="space-y-2">
                <div className="font-medium">获取当前用户</div>
                <div className="bg-background border border-input p-2 rounded-md text-xs text-foreground">
                  GET /api/v1/users/me
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
