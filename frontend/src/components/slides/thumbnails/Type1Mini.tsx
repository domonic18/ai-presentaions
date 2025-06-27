"use client";

import React from "react";

interface Type1MiniProps {
  title: string;
  description: string;
  image?: string;
  isSelected?: boolean;
  onClick?: () => void;
}

const Type1Mini: React.FC<Type1MiniProps> = ({
  title,
  description,
  image,
  isSelected = false,
  onClick,
}) => {
  return (
    <div
      className={`slide-container w-full aspect-video bg-white p-2 flex items-center justify-center rounded-lg text-[6px] border shadow-sm cursor-pointer transition-all duration-200 ${
        isSelected
          ? "border-blue-500 shadow-lg ring-2 ring-blue-500 ring-opacity-50"
          : "border-gray-300 hover:border-gray-400 hover:shadow-md"
      }`}
      onClick={onClick}
    >
      <div className="grid grid-cols-2 gap-2 h-full w-full">
        <div className="flex flex-col justify-center space-y-1">
          <div className="font-semibold text-[8px] line-clamp-2 slide-title text-gray-900">
            {title}
          </div>
          <div className="text-gray-600 text-[6px] line-clamp-3 slide-description">
            {description}
          </div>
        </div>
        <div className="bg-gray-100 rounded-sm overflow-hidden">
          {image ? (
            <img
              src={image}
              alt={title}
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center text-gray-400">
              <div className="text-xs">🖼️</div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Type1Mini;
