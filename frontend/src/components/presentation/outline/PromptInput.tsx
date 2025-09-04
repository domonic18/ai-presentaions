import { usePresentationState } from "@/states/presentation-state";
import { RefreshCw } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";

export function PromptInput() {
  const {
    presentationInput,
    setPresentationInput,
    startOutlineGeneration,
    isGeneratingOutline,
  } = usePresentationState();
  const t = useTranslations("editor.outline");

  const handleGenerateOutline = () => {
    if (!presentationInput.trim()) {
      toast.error("Please enter a presentation topic");
      return;
    }

    startOutlineGeneration();
  };

  return (
    <div className="space-y-4">
      {/* 输入框 - 增强可编辑性视觉提示 */}
      <div className="relative">
        <input
          type="text"
          value={presentationInput}
          onChange={(e) => setPresentationInput(e.target.value)}
          className="w-full rounded-md border border-input bg-background px-4 py-3 pr-12 text-foreground outline-none transition-all focus:border-indigo-400 focus:ring-2 focus:ring-indigo-400 hover:border-indigo-300"
          placeholder="输入演示文稿主题..."
          disabled={isGeneratingOutline}
        />
        <button
          className={`absolute right-3 top-1/2 -translate-y-1/2 transition-colors ${
            isGeneratingOutline
              ? "text-indigo-400 cursor-not-allowed"
              : "text-indigo-500 hover:text-indigo-600 cursor-pointer"
          }`}
          onClick={handleGenerateOutline}
          disabled={isGeneratingOutline || !presentationInput.trim()}
          title="重新生成大纲"
        >
          <RefreshCw 
            size={20} 
            className={isGeneratingOutline ? "animate-spin" : ""} 
          />
        </button>
      </div>
      
      {/* 辅助文本 - 提示用户可编辑 */}
      {!isGeneratingOutline && (
        <p className="text-xs text-muted-foreground">
          输入主题后可按回车或点击刷新图标重新生成大纲
        </p>
      )}
    </div>
  );
}
