import { ArrowLeft, Download, Eye, Palette, Share2 } from "lucide-react";
import { useRouter } from "next/navigation";
import React from "react";
import Button from "../../../../components/ui/Button";

interface PresentationHeaderProps {
  presentationId: string;
  currentSlide: number;
}

const PresentationHeader: React.FC<PresentationHeaderProps> = ({
  presentationId,
  currentSlide,
}) => {
  const router = useRouter();

  const handleBack = () => router.push("/dashboard");
  const handlePreview = () => window.open(`/play/${presentationId}`, "_blank");
  const handleDownload = () => console.log("🔽 导出幻灯片");
  const handleShare = () => console.log("🔗 分享幻灯片");

  return (
    <header className="bg-white border-b border-gray-200 px-4 py-3 z-50 relative">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Button
            variant="outline"
            size="sm"
            onClick={handleBack}
            className="flex items-center gap-2"
          >
            <ArrowLeft className="w-4 h-4" />
            返回
          </Button>

          <div className="text-lg font-semibold text-gray-900">
            幻灯片编辑器
          </div>

          <div className="text-sm text-gray-500">
            第 {currentSlide + 1} 张幻灯片
          </div>
        </div>

        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={handlePreview}
            className="flex items-center gap-2"
          >
            <Eye className="w-4 h-4" />
            预览
          </Button>

          <Button
            variant="outline"
            size="sm"
            onClick={handleDownload}
            className="flex items-center gap-2"
          >
            <Download className="w-4 h-4" />
            导出
          </Button>

          <Button
            variant="outline"
            size="sm"
            onClick={handleShare}
            className="flex items-center gap-2"
          >
            <Share2 className="w-4 h-4" />
            分享
          </Button>

          <Button
            variant="outline"
            size="sm"
            className="flex items-center gap-2"
          >
            <Palette className="w-4 h-4" />
            主题
          </Button>
        </div>
      </div>
    </header>
  );
};

export default PresentationHeader;
