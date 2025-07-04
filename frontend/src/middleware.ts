import { NextResponse, type NextRequest } from "next/server";

export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // 总是从根路径重定向到演示文稿页面
  if (pathname === "/") {
    return NextResponse.redirect(new URL("/presentation", request.url));
  }

  // 简单的路径处理 - 在后续版本中会添加更复杂的认证逻辑
  // 当前版本允许所有页面访问，认证由组件层面的AuthGuard处理

  return NextResponse.next();
}

// 保护的路由将由AuthGuard组件处理
export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico|login|register).*)"],
};
