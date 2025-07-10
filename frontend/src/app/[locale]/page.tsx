import { setRequestLocale } from "next-intl/server";
import { redirect } from "next/navigation";

interface PageProps {
  params: {
    locale: string;
  };
}

export default function HomePage({ params: { locale } }: PageProps) {
  // 启用静态渲染
  setRequestLocale(locale);

  // 重定向到presentation页面
  redirect(`/${locale}/presentation`);
}
