"use client";

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { locales } from "@/i18n/config";
import { useLocale, useTranslations } from "next-intl";
import { usePathname, useRouter } from "next/navigation";

export function LanguageSwitcher() {
  const t = useTranslations("common");
  const locale = useLocale();
  const router = useRouter();
  const pathname = usePathname();

  const handleLanguageChange = (newLocale: string) => {
    // 移除当前语言前缀（如果存在）
    const pathnameWithoutLocale = pathname.replace(`/${locale}`, "") || "/";

    // 构建新的路径
    const newPath =
      newLocale === "en"
        ? pathnameWithoutLocale
        : `/${newLocale}${pathnameWithoutLocale}`;

    router.push(newPath);
  };

  const getLanguageLabel = (locale: string) => {
    const labels = {
      en: "English",
      zh: "中文",
    };
    return labels[locale as keyof typeof labels] || locale;
  };

  return (
    <Select value={locale} onValueChange={handleLanguageChange}>
      <SelectTrigger className="w-[120px]">
        <SelectValue placeholder={t("language")} />
      </SelectTrigger>
      <SelectContent>
        {locales.map((locale) => (
          <SelectItem key={locale} value={locale}>
            {getLanguageLabel(locale)}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}
