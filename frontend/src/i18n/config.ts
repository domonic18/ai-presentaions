import { getRequestConfig } from "next-intl/server";
import { routing } from "./routing";

export default getRequestConfig(async ({ requestLocale }) => {
  // 获取请求的语言，如果没有则使用默认语言
  const locale = (await requestLocale) ?? routing.defaultLocale;

  return {
    locale,
    messages: (await import(`../messages/${locale}.json`)).default as Record<
      string,
      any
    >,
  };
});

// 导出配置供其他地方使用
export const { locales, defaultLocale } = routing;
