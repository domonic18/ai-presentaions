import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { usePresentationState } from "@/states/presentation-state";
import { Sparkles, Zap } from "lucide-react";
import { useTranslations } from "next-intl";

export function PresentationTemplates() {
  const { showTemplates, setShowTemplates } = usePresentationState();
  const t = useTranslations("presentation.dialog.templates");

  return (
    <Dialog open={showTemplates} onOpenChange={setShowTemplates}>
      <DialogContent className="sm:max-w-2xl">
        <DialogHeader>
          <div className="flex items-center gap-3">
            <Zap className="h-6 w-6 text-primary" />
            <DialogTitle className="text-2xl font-bold">
              {t("title")}
            </DialogTitle>
          </div>
        </DialogHeader>

        <div className="flex flex-col items-center justify-center p-12 text-center">
          <div className="mb-6 rounded-full bg-primary/10 p-4">
            <Sparkles className="h-8 w-8 text-primary" />
          </div>
          <h3 className="mb-3 text-2xl font-bold text-gray-900 dark:text-white">
            {t("comingSoon")}
          </h3>
          <p className="mb-6 max-w-md text-gray-600 dark:text-gray-400">
            {t("description")}
          </p>
          <Button variant="outline" onClick={() => setShowTemplates(false)}>
            {t("gotIt")}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
