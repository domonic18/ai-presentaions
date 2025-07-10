import { defaultLocale } from "@/i18n/config";
import { redirect } from "next/navigation";

export default function RootPage() {
  // 重定向到默认语言
  redirect(`/${defaultLocale}`);
}
