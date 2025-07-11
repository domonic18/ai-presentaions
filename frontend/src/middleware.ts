import createMiddleware from "next-intl/middleware";
import { routing } from "./i18n/routing";

export default createMiddleware(routing);

export const config = {
  // 匹配所有路径，除了API路由、静态文件和管理后台
  matcher: [
    // 匹配所有路径，除了以下路径:
    // - API路由 (/api)
    // - 管理后台 (/admin)
    // - 静态文件 (/_next/static)
    // - 图片文件 (/_next/image)
    // - favicon.ico
    // - 其他静态资源
    "/((?!api|admin|_next/static|_next/image|favicon.ico|.*\\..*).*)",
  ],
};
