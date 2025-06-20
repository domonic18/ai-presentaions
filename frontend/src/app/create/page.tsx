"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowLeft, FileText, Upload, Wand2 } from "lucide-react";
import { useRouter } from "next/navigation";
import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import { presentationService } from "../../lib/api/services";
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
  theme: z.string().min(1, "请选择主题"),
  language: z.enum(["zh-CN", "en-US", "ja-JP"]),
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
    setValue,
    watch,
    setError,
    formState: { errors },
  } = useForm<CreateFormData>({
    resolver: zodResolver(createSchema),
    defaultValues: {
      title: "",
      description: "",
      input_content: "",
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
                            上传文件
                          </span>
                          <input
                            id="file-upload"
                            name="file-upload"
                            type="file"
                            className="sr-only"
                            accept=".txt,.doc,.docx,.pdf"
                            onChange={handleFileUpload}
                          />
                        </label>
                        <p className="text-gray-500">或拖拽文件到此处</p>
                      </div>
                      <p className="text-xs text-gray-400 mt-2">
                        支持 TXT, DOC, DOCX, PDF
                      </p>
                      {uploadedFile && (
                        <p className="text-sm text-green-600 mt-2">
                          已上传: {uploadedFile.name}
                        </p>
                      )}
                    </div>

                    <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
                      <FileText className="mx-auto h-12 w-12 text-gray-400 mb-4" />
                      <p className="text-sm text-gray-600 font-medium mb-2">
                        直接输入内容
                      </p>
                      <p className="text-xs text-gray-400">
                        在下方文本框中输入您的内容
                      </p>
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      内容文本
                    </label>
                    <textarea
                      {...register("input_content")}
                      rows={8}
                      className="w-full border border-gray-300 rounded-md shadow-sm px-3 py-2 focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                      placeholder="输入您要制作幻灯片的内容..."
                    />
                    {errors.input_content && (
                      <p className="text-red-600 text-sm mt-1">
                        {errors.input_content.message}
                      </p>
                    )}
                    <p className="text-sm text-gray-500 mt-1">
                      当前字数: {watchedContent?.length || 0} / 50,000
                    </p>
                  </div>
                </div>

                <div className="flex justify-end">
                  <Button
                    type="button"
                    variant="primary"
                    onClick={() => setStep(2)}
                    disabled={!watchedContent || watchedContent.length < 10}
                  >
                    下一步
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

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      幻灯片数量
                    </label>
                    <select
                      {...register("slide_count", { valueAsNumber: true })}
                      className="w-full border border-gray-300 rounded-md shadow-sm px-3 py-2 focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                    >
                      {Array.from({ length: 18 }, (_, i) => i + 3).map(
                        (num) => (
                          <option key={num} value={num}>
                            {num} 张
                          </option>
                        )
                      )}
                    </select>
                    {errors.slide_count && (
                      <p className="text-red-600 text-sm mt-1">
                        {errors.slide_count.message}
                      </p>
                    )}
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      语言
                    </label>
                    <select
                      {...register("language")}
                      className="w-full border border-gray-300 rounded-md shadow-sm px-3 py-2 focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                    >
                      <option value="zh-CN">中文</option>
                      <option value="en-US">英文</option>
                      <option value="ja-JP">日文</option>
                    </select>
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    主题选择
                  </label>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    {["default", "business", "academic", "creative"].map(
                      (theme) => (
                        <label key={theme} className="cursor-pointer">
                          <input
                            type="radio"
                            {...register("theme")}
                            value={theme}
                            className="sr-only"
                          />
                          <div className="border-2 border-gray-200 rounded-lg p-4 text-center hover:border-blue-500 transition-colors">
                            <div className="h-16 bg-gradient-to-br from-blue-400 to-blue-600 rounded mb-2"></div>
                            <p className="text-sm font-medium capitalize">
                              {theme}
                            </p>
                          </div>
                        </label>
                      )
                    )}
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
                  >
                    开始生成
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
