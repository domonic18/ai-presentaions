"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowLeft, CheckCircle, Sparkles, Upload } from "lucide-react";
import { useRouter } from "next/navigation";
import React, { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import Button from "../../components/ui/Button";
import {
  modelService,
  presentationService,
  themeService,
} from "../../lib/api/services";
import { AIModel, GenerateRequest, OutlineItem, Theme } from "../../types";

// 表单验证架构
const createSchema = z.object({
  slide_count: z
    .number()
    .min(3, "至少需要3张幻灯片")
    .max(20, "最多支持20张幻灯片"),
  language: z.enum(["zh-CN", "en-US", "ja-JP"]),
  input_content: z
    .string()
    .min(10, "内容至少需要10个字符")
    .max(50000, "内容不能超过50000个字符"),
  title: z
    .string()
    .min(1, "请输入幻灯片标题")
    .max(200, "标题不能超过200个字符"),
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
];

// 幻灯片数量选项
const SLIDE_COUNT_OPTIONS = [
  { value: 5, label: "5张" },
  { value: 8, label: "8张" },
  { value: 10, label: "10张" },
  { value: 15, label: "15张" },
  { value: 20, label: "20张" },
];

// 语言选项
const LANGUAGE_OPTIONS = [
  { value: "zh-CN", label: "中文" },
  { value: "en-US", label: "English" },
  { value: "ja-JP", label: "日本語" },
];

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
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [outline, setOutline] = useState<LocalOutlineItem[]>([]);
  const [originalOutline, setOriginalOutline] = useState<OutlineItem[]>([]); // 存储原始大纲数据
  const [availableModels, setAvailableModels] = useState<AIModel[]>([]);
  const [availableThemes, setAvailableThemes] = useState<Theme[]>([]);
  const [selectedTheme, setSelectedTheme] = useState<string>("default");
  const [generatingOutline, setGeneratingOutline] = useState(false);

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
      slide_count: 8,
      language: "zh-CN",
      input_content: "",
      title: "",
      theme: "default",
    },
  });

  const watchedValues = watch();

  // 加载可用模型和主题
  useEffect(() => {
    const loadData = async () => {
      try {
        const [modelsResponse, themesResponse] = await Promise.all([
          modelService.getModels("text"),
          themeService.getThemes(),
        ]);
        const models = modelsResponse.models || [];
        setAvailableModels(models);
        setAvailableThemes(themesResponse.themes);

        // 设置默认AI模型
        if (models.length > 0) {
          const defaultModel =
            models.find((m) => m.name === "qwen/qwen3-32b") || models[0];
          setValue("ai_model_name", defaultModel.name);
        }
      } catch (error) {
        console.error("加载数据失败:", error);
      }
    };
    loadData();
  }, [setValue]);

  // 生成大纲
  const generateOutline = async () => {
    if (!watchedValues.input_content || !watchedValues.title) {
      setError("root", { message: "请先填写标题和内容" });
      return;
    }

    setGeneratingOutline(true);
    try {
      console.log("🎯 开始生成大纲...");
      // 调用后端API生成大纲
      const generateRequest: GenerateRequest = {
        title: watchedValues.title,
        input_content: watchedValues.input_content,
        slide_count: watchedValues.slide_count,
        theme: watchedValues.theme,
        language: watchedValues.language,
        ai_model_name: watchedValues.ai_model_name,
        generation_options: {
          include_images: true,
          include_charts: false,
          text_model: watchedValues.ai_model_name || "qwen/qwen3-32b",
          image_model: "DALL-E-3",
          temperature: 0.7,
        },
      };

      console.log("📤 发送大纲生成请求:", generateRequest);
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
    } catch (error) {
      console.error("❌ 生成大纲失败:", error);
      if (error instanceof Error) {
        if (error.message.includes("timeout")) {
          setError("root", {
            message: "生成大纲超时，这通常是因为AI处理时间较长，请稍后重试",
          });
        } else {
          setError("root", { message: `生成大纲失败: ${error.message}` });
        }
      } else {
        setError("root", { message: "生成大纲失败，请重试" });
      }
    } finally {
      setGeneratingOutline(false);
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
      // 验证第一步的必填字段
      if (!watchedValues.title || !watchedValues.input_content) {
        setError("root", { message: "请填写完整的标题和内容" });
        return;
      }
    } else if (step === 2) {
      // 如果还没有生成大纲，先生成大纲
      if (originalOutline.length === 0) {
        await generateOutline();
        return;
      }
    }

    if (step < 4) {
      setStep(step + 1);
    }
  };

  const handleBack = () => {
    if (step > 1) {
      setStep(step - 1);
    } else {
      router.push("/dashboard");
    }
  };

  const handleThemeSelect = (themeId: string) => {
    setSelectedTheme(themeId);
    setValue("theme", themeId);
  };

  const onSubmit = async (data: CreateFormData) => {
    setIsLoading(true);
    try {
      const generateRequest: GenerateRequest = {
        ...data,
        outline:
          originalOutline.length > 0
            ? originalOutline // 直接使用原始大纲数据，包含needs_image字段
            : undefined, // 如果有生成的大纲，则传递给后端
        generation_options: {
          include_images: true,
          include_charts: false,
          text_model: data.ai_model_name || "GPT-4o",
          image_model: "DALL-E-3",
          temperature: 0.7,
        },
      };

      const result = await presentationService.generate(generateRequest);

      // 跳转到编辑器页面，开始流式生成
      const selectedModel = data.ai_model_name || "qwen/qwen3-32b";
      router.push(
        `/editor/${result.presentation_id}?session=${
          result.session_token
        }&model=${encodeURIComponent(selectedModel)}`
      );
    } catch (submitError) {
      setError("root", {
        message:
          submitError instanceof Error
            ? submitError.message
            : "网络错误，请重试",
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleGenerateClick = () => {
    // 手动调用表单提交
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
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex items-center justify-center mb-12">
          <div className="flex items-center space-x-8">
            {STEPS.map((currentStep, index) => (
              <div key={currentStep.id} className="flex items-center">
                <div className="flex flex-col items-center">
                  <div
                    className={`flex items-center justify-center w-10 h-10 rounded-full border-2 font-medium transition-all duration-200 ${
                      step >= currentStep.id
                        ? "bg-blue-600 border-blue-600 text-white shadow-md"
                        : "bg-white border-gray-300 text-gray-500 hover:border-gray-400"
                    }`}
                  >
                    {step > currentStep.id ? (
                      <CheckCircle className="w-5 h-5" />
                    ) : (
                      currentStep.id
                    )}
                  </div>
                  <span
                    className={`mt-2 text-sm font-medium transition-colors duration-200 ${
                      step >= currentStep.id ? "text-blue-600" : "text-gray-500"
                    }`}
                  >
                    {currentStep.name}
                  </span>
                </div>
                {index < STEPS.length - 1 && (
                  <div
                    className={`ml-8 mr-8 w-20 h-0.5 transition-colors duration-200 ${
                      step > currentStep.id ? "bg-blue-600" : "bg-gray-300"
                    }`}
                  />
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Step Content */}
        <div className="max-w-4xl mx-auto">
          {/* 步骤1: 内容输入 */}
          {step === 1 && (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
              {/* 基础信息 */}
              <div className="grid grid-cols-1 gap-6 mb-8">
                <div>
                  <label className="block text-sm font-medium text-gray-800 mb-3">
                    演示文稿标题 *
                  </label>
                  <input
                    {...register("title")}
                    type="text"
                    placeholder="请输入演示文稿标题"
                    className="w-full px-4 py-3 text-gray-900 bg-white border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                  />
                  {errors.title && (
                    <p className="mt-2 text-sm text-red-500 flex items-center">
                      <span className="mr-1">⚠</span>
                      {errors.title.message}
                    </p>
                  )}
                </div>
              </div>

              {/* 幻灯片数量、语言和AI模型选择 */}
              <div className="grid grid-cols-3 gap-6 mb-8">
                <div>
                  <label className="block text-sm font-medium text-gray-800 mb-3">
                    幻灯片数量
                  </label>
                  <select
                    {...register("slide_count", { valueAsNumber: true })}
                    className="w-full px-3 py-2.5 text-gray-900 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                  >
                    {SLIDE_COUNT_OPTIONS.map((option) => (
                      <option
                        key={option.value}
                        value={option.value}
                        className="text-gray-900"
                      >
                        {option.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-800 mb-3">
                    语言
                  </label>
                  <select
                    {...register("language")}
                    className="w-full px-3 py-2.5 text-gray-900 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                  >
                    {LANGUAGE_OPTIONS.map((option) => (
                      <option
                        key={option.value}
                        value={option.value}
                        className="text-gray-900"
                      >
                        {option.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-800 mb-3">
                    AI模型
                  </label>
                  <select
                    {...register("ai_model_name")}
                    className="w-full px-3 py-2.5 text-gray-900 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                  >
                    <option value="" className="text-gray-400">
                      选择AI模型
                    </option>
                    {availableModels.map((model) => (
                      <option
                        key={model.name}
                        value={model.name}
                        className="text-gray-900"
                      >
                        {model.name} - {model.provider}
                      </option>
                    ))}
                  </select>
                  {errors.ai_model_name && (
                    <p className="mt-2 text-sm text-red-500 flex items-center">
                      <span className="mr-1">⚠</span>
                      {errors.ai_model_name.message}
                    </p>
                  )}
                </div>
              </div>

              {/* 内容输入框 */}
              <div className="mb-8">
                <label className="block text-sm font-medium text-gray-800 mb-3">
                  演示文稿内容和描述 *
                </label>
                <p className="text-sm text-gray-600 mb-3">
                  请详细描述您想要创建的演示文稿内容，包括主题、目标、要点等信息。这些信息将帮助AI生成更准确的幻灯片。
                </p>
                <textarea
                  {...register("input_content")}
                  placeholder="请输入演示文稿的标题、内容描述和详细信息。例如：演示主题是什么？目标是什么？包含哪些要点？希望传达什么信息？..."
                  className="w-full h-64 px-4 py-3 text-gray-900 bg-white border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none transition-colors"
                />
                <div className="flex justify-between items-center mt-2">
                  {errors.input_content && (
                    <p className="text-sm text-red-500 flex items-center">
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

              {/* 文件上传区域 */}
              <div className="mb-8">
                <h3 className="text-sm font-medium text-gray-800 mb-4">
                  支持文档上传（可选）
                </h3>
                <div className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center hover:border-blue-400 hover:bg-blue-50 transition-all duration-200">
                  <Upload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
                  <div className="text-center">
                    <p className="text-gray-700 font-medium mb-2">
                      拖放您的文件到这里或点击下方按钮
                    </p>
                    <p className="text-sm text-gray-500 mb-4">
                      支持 PDF、文本文件、PPTX、DOCX
                    </p>
                    <label htmlFor="file-upload">
                      <Button
                        variant="outline"
                        className="cursor-pointer hover:border-blue-500 hover:text-blue-600"
                      >
                        选择文件
                      </Button>
                      <input
                        id="file-upload"
                        name="file-upload"
                        type="file"
                        className="sr-only"
                        accept=".txt,.doc,.docx,.pdf,.pptx"
                        onChange={handleFileUpload}
                      />
                    </label>
                  </div>
                  {uploadedFile && (
                    <div className="mt-4 px-4 py-2 bg-green-50 border border-green-200 rounded-md text-sm text-green-700 inline-flex items-center">
                      <span className="mr-2">📄</span>
                      已选择文件: {uploadedFile.name}
                    </div>
                  )}
                </div>
              </div>

              {/* 错误提示 */}
              {errors.root && (
                <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-md">
                  <p className="text-sm text-red-600">{errors.root.message}</p>
                </div>
              )}

              {/* 下一步按钮 */}
              <div className="flex justify-end">
                <Button
                  onClick={handleNext}
                  variant="primary"
                  size="lg"
                  disabled={
                    !watchedValues.title || !watchedValues.input_content
                  }
                  className="hover:bg-blue-700 shadow-md hover:shadow-lg transition-all duration-200"
                >
                  下一步
                </Button>
              </div>
            </div>
          )}

          {/* 步骤2: 大纲确认 */}
          {step === 2 && (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
              <div className="text-center mb-8">
                <h2 className="text-xl font-semibold text-gray-800 mb-2">
                  确认演示大纲
                </h2>
                <p className="text-gray-600">
                  基于您的内容，我们为您生成了以下大纲，您可以进行调整
                </p>
              </div>

              {outline.length === 0 ? (
                <div className="text-center py-12">
                  <div className="mb-6">
                    <Sparkles className="mx-auto h-12 w-12 text-blue-500 animate-pulse" />
                  </div>
                  {generatingOutline ? (
                    <div className="mb-6">
                      <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mb-4"></div>
                      <p className="text-sm text-gray-600">
                        AI正在分析您的内容并生成大纲，这通常需要30-120秒，请耐心等待...
                      </p>
                    </div>
                  ) : (
                    <div className="mb-6">
                      <p className="text-sm text-gray-600 mb-4">
                        点击下方按钮，AI将根据您的内容生成演示大纲
                      </p>
                      <p className="text-xs text-gray-500">
                        ⏱️ 预计耗时：30-120秒
                      </p>
                    </div>
                  )}
                  <Button
                    onClick={generateOutline}
                    variant="primary"
                    loading={generatingOutline}
                    disabled={generatingOutline}
                    className="hover:bg-blue-700"
                  >
                    {generatingOutline ? "正在生成大纲..." : "生成演示大纲"}
                  </Button>
                </div>
              ) : (
                <>
                  <div className="space-y-4 mb-8">
                    {outline.map((item) => (
                      <div
                        key={item.index}
                        className="flex items-start p-4 bg-gray-50 rounded-lg border border-gray-200 hover:border-blue-300 transition-colors"
                      >
                        <div className="flex-shrink-0 w-8 h-8 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-sm font-medium mr-4">
                          {item.index}
                        </div>
                        <div className="flex-1">
                          <h3 className="text-lg font-medium text-gray-900 mb-1">
                            {item.title}
                          </h3>
                          <p className="text-gray-600 text-sm">
                            {item.description}
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="flex justify-between">
                    <Button
                      onClick={handleBack}
                      variant="outline"
                      className="hover:border-gray-400 hover:text-gray-700"
                    >
                      上一步
                    </Button>
                    <div className="space-x-4">
                      <Button
                        onClick={generateOutline}
                        variant="outline"
                        loading={generatingOutline}
                        className="hover:border-blue-500 hover:text-blue-600"
                      >
                        重新生成
                      </Button>
                      <Button
                        onClick={handleNext}
                        variant="primary"
                        className="hover:bg-blue-700 shadow-md hover:shadow-lg"
                      >
                        确认大纲
                      </Button>
                    </div>
                  </div>
                </>
              )}
            </div>
          )}

          {/* 步骤3: 主题选择 */}
          {step === 3 && (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
              <div className="text-center mb-8">
                <h2 className="text-xl font-semibold text-gray-800 mb-2">
                  选择演示主题
                </h2>
                <p className="text-gray-600">
                  选择一个适合您演示内容的主题风格
                </p>
              </div>

              {/* AI模型选择 */}
              {availableModels.length > 0 && (
                <div className="mb-8">
                  <label className="block text-sm font-medium text-gray-800 mb-3">
                    AI模型选择（可选）
                  </label>
                  <select
                    {...register("ai_model_name")}
                    className="w-full px-3 py-2.5 text-gray-900 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                  >
                    <option value="">使用默认模型</option>
                    {availableModels.map((model) => (
                      <option key={model.name} value={model.name}>
                        {model.name} - {model.provider}
                      </option>
                    ))}
                  </select>
                </div>
              )}

              {/* 主题选择网格 */}
              <div className="grid grid-cols-2 md:grid-cols-3 gap-6 mb-8">
                {availableThemes.length > 0 ? (
                  availableThemes.map((theme) => (
                    <div
                      key={theme.id}
                      className={`relative cursor-pointer rounded-lg border-2 transition-all duration-200 hover:shadow-md ${
                        selectedTheme === theme.id
                          ? "border-blue-500 bg-blue-50"
                          : "border-gray-200 hover:border-gray-300"
                      }`}
                      onClick={() => handleThemeSelect(theme.id)}
                    >
                      <div className="p-4">
                        <div
                          className="w-full h-32 rounded-md mb-3"
                          style={{
                            background: `linear-gradient(135deg, ${theme.color_scheme.primary}, ${theme.color_scheme.secondary})`,
                          }}
                        />
                        <h3 className="text-sm font-medium text-gray-900 mb-1">
                          {theme.name}
                        </h3>
                        <p className="text-xs text-gray-600">
                          {theme.description}
                        </p>
                      </div>
                      {selectedTheme === theme.id && (
                        <div className="absolute top-2 right-2">
                          <CheckCircle className="w-5 h-5 text-blue-500" />
                        </div>
                      )}
                    </div>
                  ))
                ) : (
                  // 默认主题选项
                  <>
                    <div
                      className={`relative cursor-pointer rounded-lg border-2 transition-all duration-200 hover:shadow-md ${
                        selectedTheme === "default"
                          ? "border-blue-500 bg-blue-50"
                          : "border-gray-200 hover:border-gray-300"
                      }`}
                      onClick={() => handleThemeSelect("default")}
                    >
                      <div className="p-4">
                        <div className="w-full h-32 bg-gradient-to-br from-blue-500 to-blue-600 rounded-md mb-3" />
                        <h3 className="text-sm font-medium text-gray-900 mb-1">
                          默认主题
                        </h3>
                        <p className="text-xs text-gray-600">
                          简洁专业的商务风格
                        </p>
                      </div>
                      {selectedTheme === "default" && (
                        <div className="absolute top-2 right-2">
                          <CheckCircle className="w-5 h-5 text-blue-500" />
                        </div>
                      )}
                    </div>
                    <div
                      className={`relative cursor-pointer rounded-lg border-2 transition-all duration-200 hover:shadow-md ${
                        selectedTheme === "creative"
                          ? "border-blue-500 bg-blue-50"
                          : "border-gray-200 hover:border-gray-300"
                      }`}
                      onClick={() => handleThemeSelect("creative")}
                    >
                      <div className="p-4">
                        <div className="w-full h-32 bg-gradient-to-br from-purple-500 to-pink-500 rounded-md mb-3" />
                        <h3 className="text-sm font-medium text-gray-900 mb-1">
                          创意主题
                        </h3>
                        <p className="text-xs text-gray-600">
                          活泼创新的设计风格
                        </p>
                      </div>
                      {selectedTheme === "creative" && (
                        <div className="absolute top-2 right-2">
                          <CheckCircle className="w-5 h-5 text-blue-500" />
                        </div>
                      )}
                    </div>
                    <div
                      className={`relative cursor-pointer rounded-lg border-2 transition-all duration-200 hover:shadow-md ${
                        selectedTheme === "minimal"
                          ? "border-blue-500 bg-blue-50"
                          : "border-gray-200 hover:border-gray-300"
                      }`}
                      onClick={() => handleThemeSelect("minimal")}
                    >
                      <div className="p-4">
                        <div className="w-full h-32 bg-gradient-to-br from-gray-600 to-gray-700 rounded-md mb-3" />
                        <h3 className="text-sm font-medium text-gray-900 mb-1">
                          简约主题
                        </h3>
                        <p className="text-xs text-gray-600">
                          极简主义设计风格
                        </p>
                      </div>
                      {selectedTheme === "minimal" && (
                        <div className="absolute top-2 right-2">
                          <CheckCircle className="w-5 h-5 text-blue-500" />
                        </div>
                      )}
                    </div>
                  </>
                )}
              </div>

              <div className="flex justify-between">
                <Button
                  onClick={handleBack}
                  variant="outline"
                  className="hover:border-gray-400 hover:text-gray-700"
                >
                  上一步
                </Button>
                <Button
                  onClick={handleNext}
                  variant="primary"
                  className="hover:bg-blue-700 shadow-md hover:shadow-lg"
                >
                  确认主题
                </Button>
              </div>
            </div>
          )}

          {/* 步骤4: 生成幻灯片 */}
          {step === 4 && (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
              <div className="text-center mb-8">
                <h2 className="text-xl font-semibold text-gray-800 mb-2">
                  准备生成幻灯片
                </h2>
                <p className="text-gray-600">
                  确认以下信息，然后开始AI生成您的演示文稿
                </p>
              </div>

              {/* 生成配置总结 */}
              <div className="bg-gray-50 rounded-lg p-6 mb-8">
                <div className="grid grid-cols-2 gap-6">
                  <div>
                    <h3 className="text-sm font-medium text-gray-800 mb-2">
                      基础信息
                    </h3>
                    <div className="space-y-2 text-sm text-gray-600">
                      <p>
                        <span className="font-medium">标题:</span>{" "}
                        {watchedValues.title}
                      </p>
                      <p>
                        <span className="font-medium">幻灯片数量:</span>{" "}
                        {watchedValues.slide_count} 张
                      </p>
                      <p>
                        <span className="font-medium">语言:</span>{" "}
                        {
                          LANGUAGE_OPTIONS.find(
                            (opt) => opt.value === watchedValues.language
                          )?.label
                        }
                      </p>
                    </div>
                  </div>
                  <div>
                    <h3 className="text-sm font-medium text-gray-800 mb-2">
                      生成设置
                    </h3>
                    <div className="space-y-2 text-sm text-gray-600">
                      <p>
                        <span className="font-medium">主题:</span>{" "}
                        {availableThemes.find((t) => t.id === selectedTheme)
                          ?.name || "默认主题"}
                      </p>
                      <p>
                        <span className="font-medium">AI模型:</span>{" "}
                        {watchedValues.ai_model_name || "默认模型"}
                      </p>
                      <p>
                        <span className="font-medium">包含图片:</span> 是
                      </p>
                      <p>
                        <span className="font-medium">预计时间:</span> 2-3 分钟
                      </p>
                    </div>
                  </div>
                </div>
              </div>

              {/* 错误提示 */}
              {errors.root && (
                <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-md">
                  <p className="text-sm text-red-600">{errors.root.message}</p>
                </div>
              )}

              <div className="flex justify-between">
                <Button
                  onClick={handleBack}
                  variant="outline"
                  className="hover:border-gray-400 hover:text-gray-700"
                >
                  上一步
                </Button>
                <Button
                  onClick={handleGenerateClick}
                  variant="primary"
                  loading={isLoading}
                  icon={Sparkles}
                  size="lg"
                  className="hover:bg-blue-700 shadow-md hover:shadow-lg"
                >
                  {isLoading ? "正在生成..." : "开始生成幻灯片"}
                </Button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CreatePage;
