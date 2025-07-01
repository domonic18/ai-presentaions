import { Sparkles, Upload } from "lucide-react";
import React from "react";
import { FieldErrors, UseFormRegister } from "react-hook-form";
import { SLIDE_COUNT_OPTIONS, SUPPORTED_LANGUAGES } from "../../lib/constants";
import { BASE_STYLES, LAYOUT_STYLES } from "../../lib/constants/styles";
import { AIModel, Theme } from "../../types";
import GenerationStatus, {
  GenerationStatus as StatusType,
} from "../editor/GenerationStatus";
import Button from "../ui/Button";
import Input from "../ui/Input";
import Select from "../ui/Select";
import OutlineDisplay from "./OutlineDisplay";
import ThemeSelector from "./ThemeSelector";

interface CreateFormData {
  slide_count: number;
  language: "zh-CN" | "en-US" | "ja-JP";
  input_content: string;
  title: string;
  theme: string;
  ai_model_name?: string;
}

interface LocalOutlineItem {
  index: number;
  title: string;
  description: string;
  layout_type: string;
}

interface StepContentProps {
  step: number;
  register: UseFormRegister<CreateFormData>;
  errors: FieldErrors<CreateFormData>;
  watchedValues: CreateFormData;
  outline: LocalOutlineItem[];
  generationStatus: StatusType;
  availableThemes: Theme[];
  availableModels: AIModel[];
  selectedTheme: string;
  onFileUpload: (event: React.ChangeEvent<HTMLInputElement>) => void;
  onGenerateOutline: () => void;
  onThemeSelect: (themeId: string) => void;
  onNext: () => void;
  onBack: () => void;
  onSubmit: () => void;
  isLoading: boolean;
}

const StepContent: React.FC<StepContentProps> = ({
  step,
  register,
  errors,
  watchedValues,
  outline,
  generationStatus,
  availableThemes,
  availableModels,
  selectedTheme,
  onFileUpload,
  onGenerateOutline,
  onThemeSelect,
  onNext,
  onBack,
  onSubmit,
  isLoading,
}) => {
  const renderStep1 = () => (
    <div className={BASE_STYLES.CARD}>
      <div className="p-8">
        <h2 className={`${BASE_STYLES.TEXT.HEADING} text-xl mb-6`}>
          基础信息设置
        </h2>

        {/* 标题输入 */}
        <div className="mb-6">
          <Input
            label="演示文稿标题 *"
            placeholder="请输入演示文稿标题"
            error={errors.title?.message}
            {...register("title")}
          />
        </div>

        {/* 配置选项 */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <Select
            label="幻灯片数量"
            options={SLIDE_COUNT_OPTIONS.map((opt) => ({
              value: opt.value.toString(),
              label: opt.label,
            }))}
            {...register("slide_count", { valueAsNumber: true })}
          />

          <Select
            label="语言"
            options={SUPPORTED_LANGUAGES.map((opt) => ({
              value: opt.value,
              label: opt.label,
            }))}
            {...register("language")}
          />

          <Select
            label="AI模型"
            options={[
              { value: "", label: "选择AI模型" },
              ...availableModels.map((model) => ({
                value: model.name,
                label: `${model.name} - ${model.provider}`,
              })),
            ]}
            placeholder={
              availableModels.length === 0 ? "加载中..." : "选择AI模型"
            }
            disabled={availableModels.length === 0}
            {...register("ai_model_name")}
            error={errors.ai_model_name?.message}
          />
        </div>

        {/* 内容输入 */}
        <div className="mb-8">
          <label className={`${BASE_STYLES.TEXT.LABEL} mb-3`}>
            演示文稿内容和描述 *
          </label>
          <p className={`${BASE_STYLES.TEXT.MUTED} mb-3`}>
            请详细描述您想要创建的演示文稿内容，包括主题、目标、要点等信息。
          </p>
          <textarea
            {...register("input_content")}
            placeholder="请输入演示文稿的标题、内容描述和详细信息..."
            className={`${BASE_STYLES.INPUT_BASE} h-64 resize-none`}
          />
          <div className="flex justify-between items-center mt-2">
            {errors.input_content && (
              <p className={BASE_STYLES.TEXT.ERROR}>
                <span className="mr-1">⚠</span>
                {errors.input_content.message}
              </p>
            )}
            <div className="text-sm text-gray-500 ml-auto">
              <span className="text-gray-700 font-medium">
                {watchedValues.input_content?.length || 0}
              </span>
              <span className="text-gray-400"> / 50,000</span>
            </div>
          </div>
        </div>

        {/* 文件上传 */}
        <div className="mb-8">
          <h3 className={`${BASE_STYLES.TEXT.LABEL} mb-4`}>
            支持文档上传（可选）
          </h3>
          <div className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center hover:border-blue-400 hover:bg-blue-50 transition-all duration-200">
            <Upload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
            <div className="text-center">
              <p className="text-gray-700 font-medium mb-2">
                拖放您的文件到这里或点击下方按钮
              </p>
              <p className="text-gray-500 text-sm mb-4">
                支持 .txt, .docx, .pdf 文件，最大 10MB
              </p>
              <input
                type="file"
                onChange={onFileUpload}
                accept=".txt,.docx,.pdf"
                className="hidden"
                id="file-upload"
              />
              <label htmlFor="file-upload">
                <Button variant="outline" className="cursor-pointer">
                  选择文件
                </Button>
              </label>
            </div>
          </div>
        </div>

        {/* 操作按钮 */}
        <div className={LAYOUT_STYLES.FLEX_BETWEEN}>
          <Button variant="ghost" onClick={onBack}>
            返回
          </Button>
          <Button
            variant="primary"
            onClick={onNext}
            disabled={!watchedValues.title || !watchedValues.input_content}
          >
            下一步
          </Button>
        </div>
      </div>
    </div>
  );

  const renderStep2 = () => (
    <div className={BASE_STYLES.CARD}>
      <div className="p-8">
        <h2 className={`${BASE_STYLES.TEXT.HEADING} text-xl mb-6`}>
          生成演示大纲
        </h2>

        {/* 生成状态 */}
        <GenerationStatus status={generationStatus} className="mb-6" />

        {/* 生成按钮 */}
        {outline.length === 0 && (
          <div className="text-center py-12">
            <div className="mb-6">
              <Sparkles className="mx-auto h-12 w-12 text-blue-500 animate-pulse" />
            </div>
            <h3 className={`${BASE_STYLES.TEXT.HEADING} text-lg mb-4`}>
              生成演示大纲
            </h3>
            <p className={`${BASE_STYLES.TEXT.MUTED} mb-6`}>
              基于您提供的内容，AI将为您生成专业的演示大纲
            </p>
            <Button
              onClick={onGenerateOutline}
              variant="primary"
              loading={generationStatus === "generating"}
              disabled={generationStatus === "generating"}
              className="hover:bg-blue-700"
            >
              {generationStatus === "generating"
                ? "正在生成大纲..."
                : "生成演示大纲"}
            </Button>
          </div>
        )}

        {/* 大纲显示 */}
        {outline.length > 0 && (
          <>
            <OutlineDisplay outline={outline} />
            <div className="mt-6">
              <Button
                onClick={onGenerateOutline}
                variant="outline"
                loading={generationStatus === "generating"}
                className="hover:border-blue-500 hover:text-blue-600"
              >
                重新生成大纲
              </Button>
            </div>
          </>
        )}

        {/* 操作按钮 */}
        <div className={`${LAYOUT_STYLES.FLEX_BETWEEN} mt-8`}>
          <Button variant="ghost" onClick={onBack}>
            上一步
          </Button>
          <Button
            variant="primary"
            onClick={onNext}
            disabled={outline.length === 0}
          >
            下一步
          </Button>
        </div>
      </div>
    </div>
  );

  const renderStep3 = () => (
    <div className={BASE_STYLES.CARD}>
      <div className="p-8">
        <h2 className={`${BASE_STYLES.TEXT.HEADING} text-xl mb-6`}>
          选择演示主题
        </h2>

        <ThemeSelector
          themes={availableThemes}
          selectedTheme={selectedTheme}
          onThemeSelect={onThemeSelect}
        />

        {/* 操作按钮 */}
        <div className={`${LAYOUT_STYLES.FLEX_BETWEEN} mt-8`}>
          <Button variant="ghost" onClick={onBack}>
            上一步
          </Button>
          <Button variant="primary" onClick={onNext}>
            下一步
          </Button>
        </div>
      </div>
    </div>
  );

  const renderStep4 = () => (
    <div className={BASE_STYLES.CARD}>
      <div className="p-8">
        <h2 className={`${BASE_STYLES.TEXT.HEADING} text-xl mb-6`}>
          确认信息并生成
        </h2>

        {/* 显示配置信息 */}
        <div className="bg-gray-50 rounded-lg p-6 mb-8">
          <h3 className={`${BASE_STYLES.TEXT.HEADING} mb-4`}>生成配置确认</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-gray-600">标题：</span>
              <span className="font-medium">{watchedValues.title}</span>
            </div>
            <div>
              <span className="text-gray-600">幻灯片数量：</span>
              <span className="font-medium">
                {watchedValues.slide_count} 张
              </span>
            </div>
            <div>
              <span className="text-gray-600">语言：</span>
              <span className="font-medium">
                {watchedValues.language === "zh-CN"
                  ? "简体中文"
                  : watchedValues.language === "en-US"
                  ? "English"
                  : "日本語"}
              </span>
            </div>
            <div>
              <span className="text-gray-600">AI模型：</span>
              <span className="font-medium">
                {watchedValues.ai_model_name || "未选择"}
              </span>
            </div>
            <div className="md:col-span-2">
              <span className="text-gray-600">主题：</span>
              <span className="font-medium">{selectedTheme}</span>
            </div>
          </div>
        </div>

        {/* 操作按钮 */}
        <div className={`${LAYOUT_STYLES.FLEX_BETWEEN}`}>
          <Button variant="ghost" onClick={onBack}>
            上一步
          </Button>
          <Button
            variant="primary"
            onClick={onSubmit}
            loading={isLoading}
            disabled={isLoading}
            className="hover:bg-blue-700"
          >
            {isLoading ? "正在生成幻灯片..." : "开始生成幻灯片"}
          </Button>
        </div>
      </div>
    </div>
  );

  return (
    <div>
      {step === 1 && renderStep1()}
      {step === 2 && renderStep2()}
      {step === 3 && renderStep3()}
      {step === 4 && renderStep4()}
    </div>
  );
};

export default StepContent;
