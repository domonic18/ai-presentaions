import React, { useEffect, useState } from "react";
import { modelService } from "../../lib/api/services";
import { API_CONSTANTS, ERROR_MESSAGES } from "../../lib/constants";
import { AIModel } from "../../types";
import Select from "../ui/Select";

interface ModelSelectorProps {
  selectedModel: string;
  onModelChange: (model: string) => void;
  disabled?: boolean;
  className?: string;
}

const ModelSelector: React.FC<ModelSelectorProps> = ({
  selectedModel,
  onModelChange,
  disabled = false,
  className = "",
}) => {
  const [availableModels, setAvailableModels] = useState<AIModel[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchModels = async () => {
      try {
        setIsLoading(true);
        setError(null);
        const response = await modelService.getModels(
          API_CONSTANTS.MODEL_TYPES.TEXT
        );
        const models = response.models || [];
        setAvailableModels(models);

        // 如果没有选中的模型，自动选择第一个可用的模型
        if (!selectedModel && models.length > 0) {
          const defaultModel = models.find((m) => m.is_available) || models[0];
          if (defaultModel) {
            onModelChange(defaultModel.name);
          }
        }
      } catch (err) {
        console.error("获取模型列表失败:", err);
        setError(ERROR_MESSAGES.GENERAL.NETWORK_ERROR);
      } finally {
        setIsLoading(false);
      }
    };

    fetchModels();
  }, [selectedModel, onModelChange]);

  const handleModelChange = (event: React.ChangeEvent<HTMLSelectElement>) => {
    onModelChange(event.target.value);
  };

  const modelOptions = availableModels.map((model) => ({
    value: model.name,
    label: `${model.name} ${model.is_available ? "" : "(不可用)"}`,
  }));

  if (error) {
    return <div className="text-red-500 text-sm">{error}</div>;
  }

  return (
    <Select
      label="AI模型"
      value={selectedModel}
      onChange={handleModelChange}
      options={modelOptions}
      disabled={disabled || isLoading}
      className={className}
      placeholder={isLoading ? "加载中..." : "选择AI模型"}
    />
  );
};

export default ModelSelector;
