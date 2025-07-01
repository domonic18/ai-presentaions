import React from "react";
import { useSelector } from "react-redux";
import { RootState } from "../../../store/store";

const SlideFooter: React.FC = () => {
  const { currentColors } = useSelector((state: RootState) => state.theme);

  return (
    <div
      className="absolute bottom-4 right-4 text-xs opacity-30"
      style={{ color: currentColors.textSecondary }}
    >
      Powered by AI
    </div>
  );
};

export default SlideFooter;
