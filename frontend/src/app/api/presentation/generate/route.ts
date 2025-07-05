import { API_BASE_URL } from "@/lib/api-config";
import { NextRequest, NextResponse } from "next/server";

interface GenerateRequestBody {
  title: string;
  outline: string[];
  language: string;
  tone: string;
  model: string;
}

export async function POST(request: NextRequest) {
  try {
    // 获取请求体
    const body = (await request.json()) as GenerateRequestBody;

    // 🔍 添加调试信息 - 检查前端发送的请求体
    console.log("🔍 [DEBUG] API Route /api/presentation/generate - 收到请求");
    console.log("🔍 [DEBUG] 前端发送的请求体:", JSON.stringify(body, null, 2));
    console.log("🔍 [DEBUG] 模型参数:", body.model);

    // 从请求头获取Authorization
    const authorization = request.headers.get("Authorization");

    if (!authorization) {
      console.error("❌ [ERROR] 缺少Authorization头");
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    // 🔍 添加调试信息 - 准备发送到后端的请求
    console.log(
      "🔍 [DEBUG] 准备转发到后端API:",
      `${API_BASE_URL}/api/v1/generate/slides`
    );
    console.log("🔍 [DEBUG] Authorization头存在:", !!authorization);

    // 代理到后端API
    const backendResponse = await fetch(
      `${API_BASE_URL}/api/v1/generate/slides`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: authorization,
        },
        body: JSON.stringify(body),
      }
    );

    // 🔍 添加调试信息 - 后端响应
    console.log("🔍 [DEBUG] 后端API响应状态:", backendResponse.status);
    console.log(
      "🔍 [DEBUG] 后端API响应头:",
      Object.fromEntries(backendResponse.headers.entries())
    );

    if (!backendResponse.ok) {
      const errorText = await backendResponse.text();
      console.error(
        "❌ [ERROR] Backend presentation generation error:",
        errorText
      );
      return NextResponse.json(
        { error: "Backend request failed" },
        { status: backendResponse.status }
      );
    }

    // 流式响应代理
    const reader = backendResponse.body?.getReader();
    if (!reader) {
      console.error("❌ [ERROR] No response body from backend");
      return NextResponse.json({ error: "No response body" }, { status: 500 });
    }

    console.log("🔍 [DEBUG] 开始流式代理后端响应");

    const stream = new ReadableStream({
      start(controller) {
        function pump(): Promise<void> {
          return reader!.read().then(({ done, value }) => {
            if (done) {
              console.log("🔍 [DEBUG] 流式响应结束");
              controller.close();
              return;
            }
            controller.enqueue(value);
            return pump();
          });
        }
        return pump();
      },
    });

    return new NextResponse(stream, {
      headers: {
        "Content-Type": "text/plain",
        "Cache-Control": "no-cache",
        Connection: "keep-alive",
      },
    });
  } catch (error) {
    console.error("❌ [ERROR] Presentation generation proxy error:", error);
    return NextResponse.json(
      { error: "Internal server error" },
      { status: 500 }
    );
  }
}
