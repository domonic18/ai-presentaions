"use client";

import { useLocale } from "next-intl";
import { usePathname, useRouter } from "next/navigation";
import { Languages } from "lucide-react";
import { Button } from "./button";

const LanguageSelector = () => {
  const locale = useLocale();
  const router = useRouter();
  const pathname = usePathname();

  const toggleLanguage = () => {
    const newLocale = locale === "zh" ? "en" : "zh";
    
    // Remove current locale from pathname
    const pathWithoutLocale = pathname.replace(/^\/(zh|en)/, "");
    
    // Navigate to new locale
    router.push(`/${newLocale}${pathWithoutLocale}`);
  };

  const isChinese = locale === "zh";

  return (
    <Button
      variant="ghost"
      size="sm"
      onClick={toggleLanguage}
      className={`flex items-center gap-2 px-3 h-8 text-sm font-medium transition-all duration-200 border ${
        isChinese
          ? "bg-accent text-accent-foreground hover:bg-accent/80 border-border"
          : "bg-background text-muted-foreground hover:bg-accent hover:text-accent-foreground border-border"
      }`}
      title={isChinese ? "切换到英文" : "Switch to Chinese"}
    >
      <Languages className="h-4 w-4" />
      <span className="font-medium">
        {isChinese ? "中文" : "EN"}
      </span>
    </Button>
  );
};

export default LanguageSelector;