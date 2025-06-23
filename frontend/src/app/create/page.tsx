"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowLeft, Upload } from "lucide-react";
import { useRouter } from "next/navigation";
import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import Button from "../../components/ui/Button";
import { presentationService } from "../../lib/api/services";
import { GenerateRequest } from "../../types";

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
  description: z
    .string()
    .min(1, "请输入幻灯片描述")
    .max(1000, "描述不能超过1000个字符"),
  theme: z.string().min(1, "请选择主题"),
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

const CreatePage: React.FC = () => {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [step, setStep] = useState(1);
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);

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
      description: "",
      theme: "default",
    },
  });

  const watchedContent = watch("input_content");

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

  const handleNext = () => {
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

  const onSubmit = async (data: CreateFormData) => {
    setIsLoading(true);
    try {
      const generateRequest: GenerateRequest = {
        ...data,
        generation_options: {
          include_images: true,
          include_charts: false,
          text_model: "GPT-4o",
          image_model: "DALL-E-3",
          temperature: 0.7,
        },
      };

      const result = await presentationService.generate(generateRequest);
      // 跳转到编辑器页面，开始流式生成
      router.push(
        `/editor/${result.presentation_id}?session=${result.session_token}`
      );
    } catch (submitError) {
      setError("root", { message: "网络错误，请重试" });
      console.error("提交失败:", submitError);
    } finally {
      setIsLoading(false);
    }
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
                    {currentStep.id}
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
          {step === 1 && (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
              {/* 幻灯片数量和语言选择 */}
              <div className="grid grid-cols-2 gap-8 mb-8">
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
                  {errors.slide_count && (
                    <p className="mt-2 text-sm text-red-500 flex items-center">
                      <span className="mr-1">⚠</span>
                      {errors.slide_count.message}
                    </p>
                  )}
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
                  {errors.language && (
                    <p className="mt-2 text-sm text-red-500 flex items-center">
                      <span className="mr-1">⚠</span>
                      {errors.language.message}
                    </p>
                  )}
                </div>
              </div>

              {/* 内容输入框 */}
              <div className="mb-8">
                <label className="block text-sm font-medium text-gray-800 mb-3">
                  内容文本
                </label>
                <textarea
                  {...register("input_content")}
                  placeholder="请输入您的演示文稿内容，或描述您想要创建的幻灯片主题..."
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
                      {watchedContent?.length || 0}
                    </span>
                    <span className="text-gray-400"> / 50,000</span>
                  </div>
                </div>
              </div>

              {/* 文件上传区域 */}
              <div className="mb-8">
                <h3 className="text-sm font-medium text-gray-800 mb-4">
                  支持文档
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

              {/* 下一步按钮 */}
              <div className="flex justify-end">
                <Button
                  onClick={handleNext}
                  variant="primary"
                  size="lg"
                  disabled={!watchedContent || watchedContent.length < 10}
                  className={`${
                    !watchedContent || watchedContent.length < 10
                      ? "opacity-50 cursor-not-allowed"
                      : "hover:bg-blue-700 shadow-md hover:shadow-lg"
                  } transition-all duration-200`}
                >
                  下一步
                </Button>
              </div>
            </div>
          )}

          {/* 其他步骤的占位内容 */}
          {step > 1 && (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8 text-center">
              <h2 className="text-xl font-semibold text-gray-800 mb-4">
                {STEPS[step - 1]?.name}
              </h2>
              <p className="text-gray-600 mb-8">
                此步骤正在开发中，将在后续版本中提供完整功能
              </p>
              <div className="flex justify-between">
                <Button
                  onClick={handleBack}
                  variant="outline"
                  className="hover:border-gray-400 hover:text-gray-700"
                >
                  上一步
                </Button>
                {step < 4 ? (
                  <Button
                    onClick={handleNext}
                    variant="primary"
                    className="hover:bg-blue-700 shadow-md hover:shadow-lg"
                  >
                    下一步
                  </Button>
                ) : (
                  <Button
                    onClick={handleSubmit(onSubmit)}
                    variant="primary"
                    loading={isLoading}
                    className="hover:bg-blue-700 shadow-md hover:shadow-lg"
                  >
                    开始生成
                  </Button>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CreatePage;
