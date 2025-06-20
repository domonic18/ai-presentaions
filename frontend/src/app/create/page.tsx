"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowLeft, FileText, Settings, Upload, Wand2 } from "lucide-react";
import { useRouter } from "next/navigation";
import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import { GenerateRequest } from "../../types";

// 表单验证架构
const createSchema = z.object({
  title: z
    .string()
    .min(1, "请输入幻灯片标题")
    .max(200, "标题不能超过200个字符"),
  description: z
    .string()
    .min(1, "请输入幻灯片描述")
    .max(1000, "描述不能超过1000个字符"),
  input_content: z
    .string()
    .min(10, "内容至少需要10个字符")
    .max(50000, "内容不能超过50000个字符"),
  slide_count: z
    .number()
    .min(3, "至少需要3张幻灯片")
    .max(20, "最多支持20张幻灯片"),
  theme: z.string().default("default"),
  language: z.enum(["zh-CN", "en-US", "ja-JP"]).default("zh-CN"),
});

type CreateFormData = z.infer<typeof createSchema>;

const CreatePage: React.FC = () => {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [step, setStep] = useState(1);
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
    setValue,
    watch,
    setError,
  } = useForm<CreateFormData>({
    resolver: zodResolver(createSchema),
    defaultValues: {
      slide_count: 10,
      theme: "default",
      language: "zh-CN",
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

      const response = await fetch("/api/v1/presentations/generate", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(generateRequest),
      });

      if (response.ok) {
        const result = await response.json();
        // 跳转到编辑器页面，开始流式生成
        router.push(
          `/editor/${result.presentation_id}?session=${result.session_token}`
        );
      } else {
        const error = await response.json();
        setError("root", { message: error.error?.message || "创建失败" });
      }
    } catch {
      setError("root", { message: "网络错误，请重试" });
    } finally {
      setIsLoading(false);
    }
  };

  const handleBack = () => {
    router.push("/dashboard");
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between py-4">
            <Button variant="ghost" icon={ArrowLeft} onClick={handleBack}>
              返回
            </Button>
            <h1 className="text-xl font-semibold text-gray-900">
              创建AI幻灯片
            </h1>
            <div className="w-20"></div>
          </div>
        </div>
      </div>

      {/* Progress Steps */}
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="flex items-center justify-center mb-8">
          <div className="flex items-center space-x-4">
            {[1, 2].map((stepNumber) => (
              <div key={stepNumber} className="flex items-center">
                <div
                  className={`flex items-center justify-center w-8 h-8 rounded-full ${
                    step >= stepNumber
                      ? "bg-blue-600 text-white"
                      : "bg-gray-200 text-gray-600"
                  }`}
                >
                  {stepNumber}
                </div>
                <span
                  className={`ml-2 text-sm font-medium ${
                    step >= stepNumber ? "text-blue-600" : "text-gray-500"
                  }`}
                >
                  {stepNumber === 1 ? "输入内容" : "生成设置"}
                </span>
                {stepNumber < 2 && (
                  <div
                    className={`ml-4 w-16 h-0.5 ${
                      step > stepNumber ? "bg-blue-600" : "bg-gray-200"
                    }`}
                  />
                )}
              </div>
            ))}
          </div>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          {step === 1 && (
            <div className="bg-white rounded-lg shadow p-6">
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <Input
                    label="幻灯片标题"
                    placeholder="输入您的幻灯片标题"
                    fullWidth
                    {...register("title")}
                    error={errors.title?.message}
                  />
                  <Input
                    label="描述"
                    placeholder="简要描述幻灯片内容"
                    fullWidth
                    {...register("description")}
                    error={errors.description?.message}
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    内容来源
                  </label>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                    <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-gray-400 transition-colors">
                      <Upload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
                      <div className="text-sm">
                        <label htmlFor="file-upload" className="cursor-pointer">
                          <span className="text-blue-600 hover:text-blue-500 font-medium">
                            上传文档
                          </span>
                          <input
                            id="file-upload"
                            type="file"
                            accept=".txt,.docx,.pdf"
                            className="sr-only"
                            onChange={handleFileUpload}
                          />
                        </label>
                      </div>
                      <p className="text-xs text-gray-500 mt-1">
                        支持 TXT, DOCX, PDF 格式
                      </p>
                      {uploadedFile && (
                        <p className="text-xs text-green-600 mt-2">
                          已上传: {uploadedFile.name}
                        </p>
                      )}
                    </div>

                    <div className="border rounded-lg p-6 bg-blue-50 border-blue-200">
                      <FileText className="mx-auto h-12 w-12 text-blue-500 mb-4" />
                      <div className="text-sm text-center">
                        <span className="text-blue-600 font-medium">
                          直接输入
                        </span>
                      </div>
                      <p className="text-xs text-blue-600 mt-1 text-center">
                        在下方文本框中输入内容
                      </p>
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      内容描述
                    </label>
                    <textarea
                      {...register("input_content")}
                      rows={8}
                      className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="请输入您想要制作幻灯片的内容，例如：
- 课程大纲
- 产品介绍
- 项目计划
- 研究报告
等等..."
                    />
                    {errors.input_content && (
                      <p className="mt-1 text-sm text-red-600">
                        {errors.input_content.message}
                      </p>
                    )}
                    <div className="mt-1 text-xs text-gray-500 text-right">
                      {watchedContent?.length || 0} / 50000 字符
                    </div>
                  </div>
                </div>

                <div className="flex justify-end">
                  <Button
                    type="button"
                    variant="primary"
                    icon={Settings}
                    onClick={() => setStep(2)}
                    disabled={!watchedContent || watchedContent.length < 10}
                  >
                    下一步：生成设置
                  </Button>
                </div>
              </div>
            </div>
          )}

          {step === 2 && (
            <div className="bg-white rounded-lg shadow p-6">
              <div className="space-y-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4">
                  生成设置
                </h3>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      幻灯片数量
                    </label>
                    <input
                      type="number"
                      min="3"
                      max="20"
                      {...register("slide_count", { valueAsNumber: true })}
                      className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                    {errors.slide_count && (
                      <p className="mt-1 text-sm text-red-600">
                        {errors.slide_count.message}
                      </p>
                    )}
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      主题风格
                    </label>
                    <select
                      {...register("theme")}
                      className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    >
                      <option value="default">默认主题</option>
                      <option value="business">商务主题</option>
                      <option value="academic">学术主题</option>
                      <option value="creative">创意主题</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      语言
                    </label>
                    <select
                      {...register("language")}
                      className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    >
                      <option value="zh-CN">中文</option>
                      <option value="en-US">English</option>
                      <option value="ja-JP">日本語</option>
                    </select>
                  </div>
                </div>

                <div className="border-t pt-4">
                  <h4 className="text-sm font-medium text-gray-900 mb-3">
                    生成选项
                  </h4>
                  <div className="space-y-3">
                    <div className="flex items-center">
                      <input
                        id="include-images"
                        type="checkbox"
                        defaultChecked
                        className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                      />
                      <label
                        htmlFor="include-images"
                        className="ml-2 text-sm text-gray-700"
                      >
                        包含配图
                      </label>
                    </div>
                    <div className="flex items-center">
                      <input
                        id="include-charts"
                        type="checkbox"
                        className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                      />
                      <label
                        htmlFor="include-charts"
                        className="ml-2 text-sm text-gray-700"
                      >
                        包含图表（即将推出）
                      </label>
                    </div>
                  </div>
                </div>

                {errors.root && (
                  <div className="text-red-600 text-sm text-center">
                    {errors.root.message}
                  </div>
                )}

                <div className="flex justify-between">
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => setStep(1)}
                  >
                    上一步
                  </Button>
                  <Button
                    type="submit"
                    variant="primary"
                    icon={Wand2}
                    loading={isLoading}
                    size="lg"
                  >
                    开始生成幻灯片
                  </Button>
                </div>
              </div>
            </div>
          )}
        </form>
      </div>
    </div>
  );
};

export default CreatePage;
