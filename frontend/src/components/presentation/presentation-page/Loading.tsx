"use client";

import { Spinner } from "@/components/ui/spinner";
import { useTranslations } from "next-intl";
import { ThemeBackground } from "../theme/ThemeBackground";

export function LoadingState() {
  const t = useTranslations("presentation.loading");

  return (
    <ThemeBackground>
      <div className="flex h-[calc(100vh-8rem)] flex-col items-center justify-center">
        <div className="relative">
          <Spinner className="h-10 w-10 text-primary" />
        </div>
        <div className="space-y-2 text-center">
          <h2 className="text-2xl font-bold">{t("title")}</h2>
          <p className="text-muted-foreground">{t("description")}</p>
        </div>
      </div>
    </ThemeBackground>
  );
}
