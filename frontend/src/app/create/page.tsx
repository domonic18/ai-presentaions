"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowLeft, CheckCircle } from "lucide-react";
import { useRouter } from "next/navigation";
import React, { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import StepContent from "../../components/create/StepContent";
import { GenerationStatus as StatusType } from "../../components/editor/GenerationStatus";
import Button from "../../components/ui/Button";
import { useModels } from "../../hooks/useModels";
import { useThemes } from "../../hooks/useThemes";
import { presentationService } from "../../lib/api/services";
import {
  DEFAULT_VALUES,
  ERROR_MESSAGES,
  ROUTES,
  VALIDATION,
} from "../../lib/constants";
import { GenerateRequest, OutlineItem } from "../../types";

// 表单验证架构
const createSchema = z.object({
  slide_count: z
    .number()
    .min(
      VALIDATION.SLIDE_COUNT.MIN,
      `至少需要${VALIDATION.SLIDE_COUNT.MIN}张幻灯片`
    )
    .max(
      VALIDATION.SLIDE_COUNT.MAX,
      `最多支持${VALIDATION.SLIDE_COUNT.MAX}张幻灯片`
    ),
  language: z.enum(["zh-CN", "en-US", "ja-JP"]),
  input_content: z
    .string()
    .min(
      VALIDATION.CONTENT.MIN_LENGTH,
      `内容至少需要${VALIDATION.CONTENT.MIN_LENGTH}个字符`
    )
    .max(
      VALIDATION.CONTENT.MAX_LENGTH,
      `内容不能超过${VALIDATION.CONTENT.MAX_LENGTH}个字符`
    ),
  title: z
    .string()
    .min(VALIDATION.TITLE.MIN_LENGTH, "请输入幻灯片标题")
    .max(
      VALIDATION.TITLE.MAX_LENGTH,
      `标题不能超过${VALIDATION.TITLE.MAX_LENGTH}个字符`
    ),
  theme: z.string().min(1, "请选择主题"),
  ai_model_name: z.string().optional(),
});

type CreateFormData = z.infer<typeof createSchema>;

// 步骤配置
const STEPS = [
  { id: 1, name: "内容输入", description: "输入或上传内容" },
  { id: 2, name: "大纲确认", description: "确认生成大纲" },
  { id: 3, name: "主题选择", description: "选择演示主题" },
  { id: 4, name: "生成幻灯片", description: "AI生成幻灯片" },
] as const;

// 本地大纲项目类型（用于页面显示）
interface LocalOutlineItem {
  index: number;
  title: string;
  description: string;
  layout_type: string;
}

const CreatePage: React.FC = () => {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [step, setStep] = useState(1);
  const [, setUploadedFile] = useState<File | null>(null);
  const [outline, setOutline] = useState<LocalOutlineItem[]>([]);
  const [originalOutline, setOriginalOutline] = useState<OutlineItem[]>([]);
  const [generationStatus, setGenerationStatus] = useState<StatusType>("idle");
  const [selectedTheme, setSelectedTheme] = useState<string>(
    DEFAULT_VALUES.THEME
  );

  // 使用专用的主题Hook和模型Hook
  const { themes } = useThemes();
  const { textModels, getDefaultTextModel, getDefaultImageModel } = useModels();

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    setError,
    formState: { errors },
  } = useForm<CreateFormData>({
    resolver: zodResolver(createSchema),
    defaultValues: {
      slide_count: DEFAULT_VALUES.SLIDE_COUNT,
      language: DEFAULT_VALUES.LANGUAGE,
      input_content: "",
      title: "",
      theme: DEFAULT_VALUES.THEME,
      ai_model_name: "", // 将在模型加载后设置默认值
    },
  });

  const watchedValues = watch();

  // 设置默认模型
  useEffect(() => {
    if (textModels.length > 0 && !watchedValues.ai_model_name) {
      const defaultModel = getDefaultTextModel();
      setValue("ai_model_name", defaultModel);
      console.log("🎯 设置默认AI模型:", defaultModel);
    }
  }, [textModels, watchedValues.ai_model_name, getDefaultTextModel, setValue]);

  // 生成大纲
  const generateOutline = async () => {
    if (!watchedValues.input_content || !watchedValues.title) {
      setError("root", { message: ERROR_MESSAGES.GENERAL.MISSING_PARAMS });
      return;
    }

    // 确保有选择的模型
    const selectedModel = watchedValues.ai_model_name || getDefaultTextModel();
    if (!selectedModel) {
      setError("root", { message: "请选择AI模型" });
      return;
    }

    setGenerationStatus("preparing");
    try {
      console.log("🎯 开始生成大纲...");

      setGenerationStatus("connecting");

      // 统一模型参数：保持完整的generation_options结构
      const generateRequest: GenerateRequest = {
        title: watchedValues.title,
        input_content: watchedValues.input_content,
        slide_count: watchedValues.slide_count,
        theme: watchedValues.theme,
        language: watchedValues.language,
        ai_model_name: selectedModel, // 主要的模型参数
        generation_options: {
          include_images: true,
          include_charts: false,
          text_model: selectedModel, // 保持向后兼容
          image_model: getDefaultImageModel(),
          temperature: 0.7,
        },
      };

      console.log("📤 发送大纲生成请求:", generateRequest);
      setGenerationStatus("generating");
      const result = await presentationService.generateOutline(generateRequest);
      console.log("✅ 大纲生成成功:", result);

      // 保存原始大纲数据
      setOriginalOutline(result.outline);

      // 转换API响应格式为组件需要的格式
      const convertedOutline: LocalOutlineItem[] = result.outline.map(
        (item: OutlineItem, index: number) => ({
          index: index + 1,
          title: item.title,
          description: item.points.join("、"),
          layout_type: `type_${item.slide_type}`,
        })
      );

      setOutline(convertedOutline);
      setGenerationStatus("completed");
    } catch (error) {
      console.error("❌ 生成大纲失败:", error);
      setGenerationStatus("error");

      if (error instanceof Error) {
        if (error.message.includes("timeout")) {
          setError("root", {
            message: ERROR_MESSAGES.PRESENTATION.OUTLINE_TIMEOUT,
          });
        } else {
          setError("root", {
            message: `${ERROR_MESSAGES.PRESENTATION.OUTLINE_FAILED}: ${error.message}`,
          });
        }
      } else {
        setError("root", {
          message: ERROR_MESSAGES.PRESENTATION.OUTLINE_FAILED,
        });
      }
    }
  };

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setUploadedFile(file);

      // 读取文件内容
      const reader = new FileReader();
      reader.onload = (e) => {
        const content = e.target?.result as string;
        setValue("input_content", content);
      };
      reader.readAsText(file);
    }
  };

  const handleNext = async () => {
    if (step === 1) {
      // 验证第一步的内容
      if (!watchedValues.title || !watchedValues.input_content) {
        setError("root", { message: "请填写完整的标题和内容" });
        return;
      }
      setStep(2);
    } else if (step === 2) {
      if (outline.length === 0) {
        setError("root", { message: "请先生成大纲" });
        return;
      }
      setStep(3);
    } else if (step === 3) {
      setStep(4);
    }
  };

  const handleBack = () => {
    if (step > 1) {
      setStep(step - 1);
    } else {
      router.push(ROUTES.DASHBOARD);
    }
  };

  const handleThemeSelect = (themeId: string) => {
    setSelectedTheme(themeId);
    setValue("theme", themeId);
  };

  const onSubmit = async (data: CreateFormData) => {
    setIsLoading(true);
    try {
      console.log("🚀 开始创建演示文稿...");

      // 确保有选择的模型
      const selectedModel = data.ai_model_name || getDefaultTextModel();
      if (!selectedModel) {
        setError("root", { message: "请选择AI模型" });
        return;
      }

      // 首先创建演示文稿基础信息
      const createData = {
        title: data.title,
        description: data.input_content.substring(0, 200) + "...",
        theme_id: data.theme,
      };

      console.log("📤 发送创建请求:", createData);
      const presentation = await presentationService.create(createData);
      console.log("✅ 创建成功:", presentation);

      // 然后生成内容 - 统一模型参数
      const generateRequest: GenerateRequest = {
        ...data,
        ai_model_name: selectedModel, // 统一使用这个参数
        outline: originalOutline,
        generation_options: {
          include_images: true,
          include_charts: false,
          text_model: selectedModel, // 保持向后兼容
          image_model: getDefaultImageModel(),
          temperature: 0.7,
        },
      };

      console.log("📤 发送生成请求:", generateRequest);
      const generateResult = await presentationService.generate(
        generateRequest
      );
      console.log("✅ 生成任务创建成功:", generateResult);

      // 跳转到编辑器
      router.push(`${ROUTES.EDITOR}/${presentation.id}`);
    } catch (error) {
      console.error("❌ 创建失败:", error);
      setError("root", {
        message:
          error instanceof Error
            ? `${ERROR_MESSAGES.PRESENTATION.GENERATION_FAILED}: ${error.message}`
            : ERROR_MESSAGES.PRESENTATION.GENERATION_FAILED,
      });
    } finally {
      setIsLoading(false);
    }
  };

  // 处理最终提交
  const handleFinalSubmit = () => {
    handleSubmit(onSubmit)();
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between py-4">
            <Button variant="ghost" icon={ArrowLeft} onClick={handleBack}>
              返回
            </Button>
            <h1 className="text-xl font-semibold text-gray-800">
              创建演示文稿
            </h1>
            <div className="w-20"></div>
          </div>
        </div>
      </div>

      {/* Progress Steps */}
      <div className="bg-white border-b">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="py-6">
            <nav aria-label="Progress">
              <ol className="flex items-center">
                {STEPS.map((stepItem, index) => (
                  <li
                    key={stepItem.id}
                    className={`flex items-center ${
                      index !== STEPS.length - 1 ? "flex-1" : ""
                    }`}
                  >
                    <div
                      className={`flex flex-col items-center ${
                        stepItem.id === step
                          ? "text-blue-600"
                          : stepItem.id < step
                          ? "text-green-600"
                          : "text-gray-400"
                      }`}
                    >
                      <div
                        className={`flex items-center justify-center w-8 h-8 rounded-full border-2 text-sm font-medium ${
                          stepItem.id === step
                            ? "border-blue-600 text-blue-600"
                            : stepItem.id < step
                            ? "border-green-600 bg-green-600 text-white"
                            : "border-gray-300 text-gray-400"
                        }`}
                      >
                        {stepItem.id < step ? (
                          <CheckCircle className="w-5 h-5" />
                        ) : (
                          stepItem.id
                        )}
                      </div>
                      <div className="mt-2 text-center">
                        <div className="text-sm font-medium">
                          {stepItem.name}
                        </div>
                        <div className="text-xs text-gray-500">
                          {stepItem.description}
                        </div>
                      </div>
                    </div>
                    {index !== STEPS.length - 1 && (
                      <div
                        className={`flex-1 h-0.5 mx-4 ${
                          stepItem.id < step ? "bg-green-600" : "bg-gray-200"
                        }`}
                      />
                    )}
                  </li>
                ))}
              </ol>
            </nav>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <StepContent
          step={step}
          register={register}
          errors={errors}
          watchedValues={watchedValues}
          outline={outline}
          onGenerateOutline={generateOutline}
          generationStatus={generationStatus}
          selectedTheme={selectedTheme}
          availableThemes={themes || []}
          availableModels={textModels}
          onFileUpload={handleFileUpload}
          onThemeSelect={handleThemeSelect}
          onNext={handleNext}
          onBack={handleBack}
          onSubmit={handleFinalSubmit}
          isLoading={isLoading}
        />
      </div>
    </div>
  );
};

export default CreatePage;
