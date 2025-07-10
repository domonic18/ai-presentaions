import React from "react";

export default function SharedPresentationLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="flex h-screen w-screen flex-col supports-[(height:100dvh)]:h-[100dvh]">
      {/* 分享页面没有header，main占据全部空间 */}
      <main className="relative flex flex-1 overflow-hidden">
        <div className="sheet-container h-[calc(100vh)] flex-1 place-items-center overflow-y-auto overflow-x-clip supports-[(height:100dvh)]:h-[calc(100dvh)]">
          {children}
        </div>
      </main>
    </div>
  );
}
