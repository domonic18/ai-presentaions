import "@testing-library/jest-dom";
import { fireEvent, render, screen } from "@testing-library/react";
import { Search, User } from "lucide-react";
import Input from "../Input";

describe("Input Component", () => {
  describe("基础渲染", () => {
    it("渲染输入框", () => {
      render(<Input placeholder="请输入内容" />);
      expect(screen.getByPlaceholderText("请输入内容")).toBeInTheDocument();
    });

    it("渲染为input元素", () => {
      render(<Input />);
      expect(screen.getByRole("textbox")).toBeInTheDocument();
    });
  });

  describe("标签功能", () => {
    it("显示标签文本", () => {
      render(<Input label="用户名" />);
      expect(screen.getByText("用户名")).toBeInTheDocument();
    });

    it("标签与输入框关联", () => {
      render(<Input label="邮箱" />);
      const label = screen.getByText("邮箱");
      const input = screen.getByRole("textbox");
      expect(label).toBeInTheDocument();
      expect(input).toBeInTheDocument();
    });
  });

  describe("错误状态", () => {
    it("显示错误信息", () => {
      render(<Input error="这是一个错误信息" />);
      expect(screen.getByText("这是一个错误信息")).toBeInTheDocument();
    });

    it("错误状态应用错误样式", () => {
      render(<Input error="错误信息" />);
      const input = screen.getByRole("textbox");
      expect(input).toHaveClass("border-red-300");
    });

    it("错误信息包含警告图标", () => {
      render(<Input error="错误信息" />);
      expect(screen.getByText("⚠")).toBeInTheDocument();
    });
  });

  describe("图标功能", () => {
    it("在左侧显示图标（默认位置）", () => {
      render(<Input icon={Search} placeholder="搜索" />);
      const iconContainer = screen.getByPlaceholderText("搜索").parentElement;
      const icon = iconContainer?.querySelector("svg");
      expect(icon).toBeInTheDocument();
    });

    it("在右侧显示图标", () => {
      render(<Input icon={User} iconPosition="right" placeholder="用户" />);
      const iconContainer = screen.getByPlaceholderText("用户").parentElement;
      const icon = iconContainer?.querySelector("svg");
      expect(icon).toBeInTheDocument();
    });

    it("有图标时应用正确的内边距", () => {
      render(<Input icon={Search} placeholder="搜索" />);
      const input = screen.getByPlaceholderText("搜索");
      expect(input).toHaveClass("pl-10");
    });

    it("右侧图标时应用正确的内边距", () => {
      render(<Input icon={User} iconPosition="right" placeholder="用户" />);
      const input = screen.getByPlaceholderText("用户");
      expect(input).toHaveClass("pr-10");
    });
  });

  describe("尺寸和布局", () => {
    it("默认不是全宽", () => {
      const { container } = render(<Input />);
      const wrapper = container.firstChild as HTMLElement;
      expect(wrapper).not.toHaveClass("w-full");
    });

    it("全宽模式", () => {
      const { container } = render(<Input fullWidth />);
      const wrapper = container.firstChild as HTMLElement;
      expect(wrapper).toHaveClass("w-full");
    });
  });

  describe("交互", () => {
    it("处理输入事件", () => {
      const handleChange = jest.fn();
      render(<Input onChange={handleChange} />);

      const input = screen.getByRole("textbox");
      fireEvent.change(input, { target: { value: "测试内容" } });

      expect(handleChange).toHaveBeenCalledTimes(1);
      expect(input).toHaveValue("测试内容");
    });

    it("处理焦点事件", () => {
      const handleFocus = jest.fn();
      render(<Input onFocus={handleFocus} />);

      const input = screen.getByRole("textbox");
      fireEvent.focus(input);

      expect(handleFocus).toHaveBeenCalledTimes(1);
    });

    it("处理失焦事件", () => {
      const handleBlur = jest.fn();
      render(<Input onBlur={handleBlur} />);

      const input = screen.getByRole("textbox");
      fireEvent.blur(input);

      expect(handleBlur).toHaveBeenCalledTimes(1);
    });
  });

  describe("状态", () => {
    it("处理禁用状态", () => {
      render(<Input disabled />);
      const input = screen.getByRole("textbox");
      expect(input).toBeDisabled();
    });

    it("处理只读状态", () => {
      render(<Input readOnly />);
      const input = screen.getByRole("textbox");
      expect(input).toHaveAttribute("readOnly");
    });

    it("设置初始值", () => {
      render(<Input value="初始值" readOnly />);
      const input = screen.getByRole("textbox");
      expect(input).toHaveValue("初始值");
    });
  });

  describe("自定义属性", () => {
    it("传递自定义className", () => {
      render(<Input className="custom-input" />);
      const input = screen.getByRole("textbox");
      expect(input).toHaveClass("custom-input");
    });

    it("传递其他HTML属性", () => {
      render(<Input type="email" maxLength={50} data-testid="email-input" />);
      const input = screen.getByRole("textbox");
      expect(input).toHaveAttribute("type", "email");
      expect(input).toHaveAttribute("maxLength", "50");
      expect(input).toHaveAttribute("data-testid", "email-input");
    });
  });

  describe("无障碍访问", () => {
    it("支持键盘导航", () => {
      render(<Input />);
      const input = screen.getByRole("textbox");
      input.focus();
      expect(input).toHaveFocus();
    });

    it("错误状态不影响输入功能", () => {
      render(<Input error="错误信息" />);
      const input = screen.getByRole("textbox");
      expect(input).toBeInTheDocument();
      expect(input.tagName).toBe("INPUT");
    });
  });

  describe("复合场景", () => {
    it("同时显示标签、图标和错误信息", () => {
      render(
        <Input
          label="用户名"
          icon={User}
          error="用户名不能为空"
          placeholder="请输入用户名"
        />
      );

      expect(screen.getByText("用户名")).toBeInTheDocument();
      expect(screen.getByPlaceholderText("请输入用户名")).toBeInTheDocument();
      expect(screen.getByText("用户名不能为空")).toBeInTheDocument();

      const iconContainer =
        screen.getByPlaceholderText("请输入用户名").parentElement;
      const icon = iconContainer?.querySelector("svg");
      expect(icon).toBeInTheDocument();
    });

    it("全宽模式下的布局正确", () => {
      const { container } = render(
        <Input label="描述" fullWidth placeholder="请输入描述" />
      );

      const wrapper = container.firstChild as HTMLElement;
      expect(wrapper).toHaveClass("w-full");
      expect(screen.getByText("描述")).toBeInTheDocument();
      expect(screen.getByPlaceholderText("请输入描述")).toBeInTheDocument();
    });
  });
});
