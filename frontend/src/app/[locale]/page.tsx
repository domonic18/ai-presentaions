import { redirect } from "next/navigation";

interface HomePageProps {
  params: { locale: string };
}

export default function HomePage({ params: { locale } }: HomePageProps) {
  // 重定向到演示文稿页面
  redirect(`/${locale}/presentation`);
}
