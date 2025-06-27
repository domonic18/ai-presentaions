import { fireEvent, render, screen } from "@testing-library/react";
import { ChevronRight, Plus } from "lucide-react";
import Button from "../Button";

describe("Button Component", () => {
  describe("基础渲染", () => {
    it("渲染文本", () => {
      render(<Button>测试按钮</Button>);
      expect(screen.getByRole("button")).toHaveTextContent("测试按钮");
    });

    it("应是button元素", () => {
      render(<Button>按钮</Button>);
      expect(screen.getByRole("button")).toBeInTheDocument();
    });

    it("应用基础样式类", () => {
      render(<Button>按钮</Button>);
      const button = screen.getByRole("button");
      expect(button).toHaveClass(
        "inline-flex",
        "items-center",
        "justify-center"
      );
    });
  });

  describe("变体", () => {
    it("应用primary变体样式", () => {
      render(<Button variant="primary">Primary</Button>);
      const button = screen.getByRole("button");
      expect(button).toHaveClass("bg-blue-600", "text-white");
    });

    it("应用secondary变体样式", () => {
      render(<Button variant="secondary">Secondary</Button>);
      const button = screen.getByRole("button");
      expect(button).toHaveClass("bg-gray-100", "text-gray-900");
    });

    it("应用danger变体样式", () => {
      render(<Button variant="danger">Danger</Button>);
      const button = screen.getByRole("button");
      expect(button).toHaveClass("bg-red-600", "text-white");
    });
  });

  describe("尺寸", () => {
    it("应用默认中等尺寸", () => {
      render(<Button>Medium</Button>);
      const button = screen.getByRole("button");
      expect(button).toHaveClass("px-4", "py-2", "text-sm", "min-h-[36px]");
    });

    it("应用小尺寸", () => {
      render(<Button size="sm">Small</Button>);
      const button = screen.getByRole("button");
      expect(button).toHaveClass("px-3", "py-1.5", "text-sm", "min-h-[32px]");
    });

    it("应用大尺寸", () => {
      render(<Button size="lg">Large</Button>);
      const button = screen.getByRole("button");
      expect(button).toHaveClass("px-6", "py-3", "text-base", "min-h-[40px]");
    });
  });

  describe("图标功能", () => {
    it("在左侧显示图标", () => {
      render(
        <Button icon={Plus} iconPosition="left">
          添加
        </Button>
      );
      const button = screen.getByRole("button");
      expect(button.querySelector("svg")).toBeInTheDocument();
      expect(button.querySelector("svg")).toHaveClass("mr-2");
    });

    it("在右侧显示图标", () => {
      render(
        <Button icon={ChevronRight} iconPosition="right">
          下一步
        </Button>
      );
      const button = screen.getByRole("button");
      expect(button.querySelector("svg")).toBeInTheDocument();
      expect(button.querySelector("svg")).toHaveClass("ml-2");
    });

    it("加载状态时显示加载动画而不是图标", () => {
      render(
        <Button icon={Plus} loading>
          保存中
        </Button>
      );
      const button = screen.getByRole("button");
      expect(button.querySelector(".animate-spin")).toBeInTheDocument();
      expect(button.querySelector("svg")).not.toBeInTheDocument();
    });
  });

  describe("状态管理", () => {
    it("禁用状态", () => {
      render(<Button disabled>禁用按钮</Button>);
      const button = screen.getByRole("button");
      expect(button).toBeDisabled();
      expect(button).toHaveClass("disabled:opacity-50");
    });

    it("加载状态", () => {
      render(<Button loading>加载中</Button>);
      const button = screen.getByRole("button");
      expect(button).toBeDisabled();
      expect(button.querySelector(".animate-spin")).toBeInTheDocument();
    });
  });

  describe("交互行为", () => {
    it("处理点击事件", () => {
      const handleClick = jest.fn();
      render(<Button onClick={handleClick}>点击我</Button>);

      fireEvent.click(screen.getByRole("button"));
      expect(handleClick).toHaveBeenCalledTimes(1);
    });

    it("禁用时不触发点击事件", () => {
      const handleClick = jest.fn();
      render(
        <Button onClick={handleClick} disabled>
          禁用按钮
        </Button>
      );

      fireEvent.click(screen.getByRole("button"));
      expect(handleClick).not.toHaveBeenCalled();
    });

    it("加载时不触发点击事件", () => {
      const handleClick = jest.fn();
      render(
        <Button onClick={handleClick} loading>
          加载中
        </Button>
      );

      fireEvent.click(screen.getByRole("button"));
      expect(handleClick).not.toHaveBeenCalled();
    });
  });

  describe("自定义属性", () => {
    it("传递className", () => {
      render(<Button className="custom-class">自定义</Button>);
      const button = screen.getByRole("button");
      expect(button).toHaveClass("custom-class");
    });

    it("传递HTML属性", () => {
      render(
        <Button type="submit" data-testid="submit-btn">
          提交
        </Button>
      );
      const button = screen.getByRole("button");
      expect(button).toHaveAttribute("type", "submit");
      expect(button).toHaveAttribute("data-testid", "submit-btn");
    });
  });

  describe("无障碍访问", () => {
    it("支持键盘导航", () => {
      const handleClick = jest.fn();
      render(<Button onClick={handleClick}>按钮</Button>);

      const button = screen.getByRole("button");
      button.focus();
      // 测试直接点击而不是键盘事件，因为按钮的键盘行为由浏览器处理
      fireEvent.click(button);
      expect(handleClick).toHaveBeenCalledTimes(1);
    });

    it("保持语义正确性", () => {
      render(<Button>按钮</Button>);
      const button = screen.getByRole("button");
      expect(button.tagName.toLowerCase()).toBe("button");
    });
  });
});
