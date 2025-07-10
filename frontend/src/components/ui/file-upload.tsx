"use client";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  File,
  FileCode,
  FileImage,
  FileSpreadsheet,
  FileText,
  UploadCloud,
  X,
} from "lucide-react";
import { useTranslations } from "next-intl";
import { useDropzone } from "react-dropzone";

// 根据文件类型获取图标和颜色
const getFileIconAndColor = (file: File) => {
  const extension = file.name.split(".").pop()?.toLowerCase();

  switch (extension) {
    case "pdf":
      return { icon: <FileText className="h-6 w-6" />, color: "text-red-500" };
    case "doc":
    case "docx":
      return { icon: <FileText className="h-6 w-6" />, color: "text-blue-500" };
    case "txt":
      return { icon: <FileText className="h-6 w-6" />, color: "text-gray-500" };
    case "jpg":
    case "jpeg":
    case "png":
    case "gif":
    case "webp":
      return {
        icon: <FileImage className="h-6 w-6" />,
        color: "text-green-500",
      };
    case "js":
    case "ts":
    case "jsx":
    case "tsx":
      return {
        icon: <FileCode className="h-6 w-6" />,
        color: "text-yellow-500",
      };
    case "csv":
    case "xlsx":
    case "xls":
      return {
        icon: <FileSpreadsheet className="h-6 w-6" />,
        color: "text-green-600",
      };
    default:
      return { icon: <File className="h-6 w-6" />, color: "text-gray-500" };
  }
};

export default function FileUpload({
  files,
  setFiles,
  onUpload,
  isLoading,
  multiple = false,
  maxFiles = 1,
  maxSize = 16 * 1024 * 1024,
  acceptedTypes = ["pdf", "docx", "txt"],
  info,
  showUploadButton = true,
}: {
  files: File[];
  setFiles: (files: File[] | ((prevFiles: File[]) => File[])) => void;
  onUpload?: (files: File[]) => void;
  isLoading: boolean;
  multiple?: boolean;
  maxFiles?: number;
  maxSize?: number;
  acceptedTypes?: string[];
  info?: string;
  showUploadButton?: boolean;
}) {
  const t = useTranslations("fileUpload");

  const onDrop = (acceptedFiles: File[]) => {
    if (multiple) {
      setFiles((prevFiles) => {
        const newFiles = [...prevFiles, ...acceptedFiles];
        return newFiles.slice(0, maxFiles);
      });
    } else {
      setFiles(acceptedFiles.slice(0, 1));
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: acceptedTypes.reduce(
      (acc, type) => {
        acc[`application/${type}`] = [`.${type}`];
        acc[`text/${type}`] = [`.${type}`];
        return acc;
      },
      {} as Record<string, string[]>
    ),
    maxSize,
    multiple,
    maxFiles,
  });

  const removeFile = (fileToRemove: File) => {
    setFiles((prevFiles) => prevFiles.filter((file) => file !== fileToRemove));
  };

  return (
    <div className="min-h-full w-full">
      <div className="grid min-h-[350px]">
        <label
          {...getRootProps()}
          className="relative flex h-full w-full cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed border-primary bg-background py-6 hover:bg-muted"
        >
          <div className=" text-center">
            <div className=" mx-auto max-w-min rounded-md border p-2">
              <UploadCloud className="text-primary" size={20} />
            </div>

            <p className="mt-2 text-sm text-gray-600">
              <span className="font-semibold">{t("clickToUpload")}</span>
            </p>
            <p className="text-xs text-gray-500">
              {t("fileTypes", {
                types: acceptedTypes.join(", ").toUpperCase(),
                size: maxSize / 1024 / 1024,
              })}
            </p>
            {info && (
              <p className="whitespace-pre-line text-xs text-gray-500">
                {info}
              </p>
            )}
          </div>
        </label>

        <Input
          {...getInputProps()}
          id="dropzone-file"
          accept={acceptedTypes.map((type) => `.${type}`).join(", ")}
          type="file"
          className="hidden"
        />
      </div>

      {showUploadButton && files.length > 0 && (
        <div>
          <ScrollArea className="max-h-52">
            <p className="my-2 mt-6 text-sm font-medium text-muted-foreground">
              {t("filesToUpload")}
            </p>
            <div className="space-y-2 pr-3">
              {files.map((file) => {
                return (
                  <div
                    key={file.lastModified}
                    className="group flex justify-between gap-2 overflow-hidden rounded-lg border border-primary pr-2 hover:pr-0"
                  >
                    <div className="flex flex-1 items-center p-2">
                      <div className="text-primary">
                        {getFileIconAndColor(file).icon}
                      </div>

                      <div className="ml-2 w-full space-y-1">
                        <div className="flex justify-between text-sm">
                          <p className="text-muted-foreground ">
                            {file.name.slice(0, 25)}
                          </p>
                        </div>
                      </div>
                    </div>
                    <button
                      onClick={() => removeFile(file)}
                      className="hidden items-center justify-center bg-red-500 px-2 text-primary transition-all group-hover:flex"
                    >
                      <X size={20} />
                    </button>
                  </div>
                );
              })}
            </div>
          </ScrollArea>
        </div>
      )}

      {showUploadButton && files.length > 0 && (
        <div className="flex justify-end pt-4">
          <Button
            variant={isLoading ? "loading" : "default"}
            onClick={async () => onUpload?.(files)}
          >
            {t("upload", { ns: "common" })}
          </Button>
        </div>
      )}
    </div>
  );
}
