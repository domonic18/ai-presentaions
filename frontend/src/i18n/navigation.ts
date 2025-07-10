import { createNavigation } from "next-intl/navigation";
import { defineRouting } from "next-intl/routing";

export const routing = defineRouting({
  // 支持的语言列表
  locales: ["en", "zh"],
  // 默认语言
  defaultLocale: "en",
  // 语言前缀策略
  localePrefix: "always",
});

// 创建导航辅助函数
export const { Link, redirect, usePathname, useRouter } =
  createNavigation(routing);
