import { CheckCircle } from "lucide-react";
import React from "react";
import { Theme } from "../../types";

interface ThemeSelectorProps {
  themes: Theme[];
  selectedTheme: string;
  onThemeSelect: (themeId: string) => void;
}

const ThemeSelector: React.FC<ThemeSelectorProps> = ({
  themes,
  selectedTheme,
  onThemeSelect,
}) => {
  // 默认主题选项（当API主题不可用时）
  const defaultThemes: Theme[] = [
    {
      id: "default",
      name: "默认主题",
      description: "简洁专业的商务风格",
      preview_url: "",
      color_scheme: { primary: "#3b82f6", secondary: "#1e40af" },
      is_system: true,
    },
    {
      id: "creative",
      name: "创意主题",
      description: "活泼创新的设计风格",
      preview_url: "",
      color_scheme: { primary: "#8b5cf6", secondary: "#ec4899" },
      is_system: true,
    },
    {
      id: "minimal",
      name: "简约主题",
      description: "极简主义设计风格",
      preview_url: "",
      color_scheme: { primary: "#6b7280", secondary: "#374151" },
      is_system: true,
    },
  ];

  const displayThemes = themes.length > 0 ? themes : defaultThemes;

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {displayThemes.map((theme) => (
        <div
          key={theme.id}
          className={`relative cursor-pointer rounded-lg border-2 transition-all duration-200 hover:shadow-md ${
            selectedTheme === theme.id
              ? "border-blue-500 bg-blue-50"
              : "border-gray-200 hover:border-gray-300"
          }`}
          onClick={() => onThemeSelect(theme.id)}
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
            <p className="text-xs text-gray-600">{theme.description}</p>
          </div>
          {selectedTheme === theme.id && (
            <div className="absolute top-2 right-2">
              <CheckCircle className="w-5 h-5 text-blue-500" />
            </div>
          )}
        </div>
      ))}
    </div>
  );
};

export default ThemeSelector;
