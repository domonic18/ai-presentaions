import { NextRequest, NextResponse } from "next/server";

export async function POST(request: NextRequest) {
  try {
    // 获取请求体
    const body = await request.json();
    const { topic, language, selectedTextModel } = body;

    // 验证必需字段
    if (!topic) {
      return NextResponse.json(
        { error: "Missing required field: topic" },
        { status: 400 }
      );
    }

    // 获取Authorization头
    const authHeader = request.headers.get("authorization");
    if (!authHeader) {
      return NextResponse.json(
        { error: "Missing authorization header" },
        { status: 401 }
      );
    }

    // 构造发送给后端的请求体，匹配后端API期望的格式
    const backendRequestBody = {
      prompt: topic,
      numberOfCards: 8, // 默认8张幻灯片
      language: language || "中文",
      model: selectedTextModel, // 添加模型参数
    };

    // 转发到后端API
    const backendResponse = await fetch(
      `http://localhost:8080/api/v1/generate/outline/markdown`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: authHeader,
        },
        body: JSON.stringify(backendRequestBody),
      }
    );

    if (!backendResponse.ok) {
      const errorText = await backendResponse.text();
      console.error("Backend outline generation error:", errorText);
      return NextResponse.json(
        { error: "Backend request failed" },
        { status: backendResponse.status }
      );
    }

    // 流式响应代理
    const reader = backendResponse.body?.getReader();
    if (!reader) {
      return NextResponse.json({ error: "No response body" }, { status: 500 });
    }

    const stream = new ReadableStream({
      start(controller) {
        function pump(): Promise<void> {
          return reader!.read().then(({ done, value }) => {
            if (done) {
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
    console.error("Outline generation proxy error:", error);
    return NextResponse.json(
      { error: "Internal server error" },
      { status: 500 }
    );
  }
}
