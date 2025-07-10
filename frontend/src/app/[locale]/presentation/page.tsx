import { PresentationDashboard } from "@/components/presentation/dashboard/PresentationDashboard";
import { setRequestLocale } from "next-intl/server";

interface PageProps {
  params: {
    locale: string;
  };
}

export default function PresentationPage({ params: { locale } }: PageProps) {
  // 启用静态渲染
  setRequestLocale(locale);

  return <PresentationDashboard />;
}
