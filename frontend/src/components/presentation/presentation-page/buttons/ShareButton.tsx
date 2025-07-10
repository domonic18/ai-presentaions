"use client";
import { Button } from "@/components/ui/button";
import { useQuery } from "@tanstack/react-query";
import { Share } from "lucide-react";
import { useTranslations } from "next-intl";
import { useParams } from "next/navigation";
import { useState } from "react";

import { getPresentation } from "@/app/_actions/presentation/presentationActions";
import { PresentationShareDialog } from "../../PresentationShareDialog";

export function ShareButton() {
  const [isShareDialogOpen, setIsShareDialogOpen] = useState(false);
  const params = useParams();
  const presentationId = params.id as string;
  const t = useTranslations("presentation.buttons");

  // 获取演示文稿数据以获取标题和公开状态
  const { data: presentationData } = useQuery({
    queryKey: ["presentation", presentationId],
    queryFn: async () => {
      const result = await getPresentation(presentationId);
      if (!result.success) {
        throw new Error(result.message ?? "Failed to load presentation");
      }
      return result.presentation;
    },
    enabled: !!presentationId,
  });

  return (
    <>
      <Button
        variant="ghost"
        size="sm"
        className="text-muted-foreground hover:text-foreground"
        onClick={() => setIsShareDialogOpen(true)}
      >
        <Share className="mr-1 h-4 w-4" />
        {t("share")}
      </Button>

      {presentationData && (
        <PresentationShareDialog
          presentationId={presentationId}
          presentationTitle={presentationData.title}
          isPublic={presentationData.is_public ?? false}
          open={isShareDialogOpen}
          onOpenChange={setIsShareDialogOpen}
        />
      )}
    </>
  );
}
