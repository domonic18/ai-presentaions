import React from "react";

export default function SharedPresentationLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="flex h-screen w-screen flex-col supports-[(height:100dvh)]:h-[100dvh]">
      {/* 分享页面有自己的简化header，所以main需要占据剩余空间 */}
      <main className="relative flex flex-1 overflow-hidden">
        <div className="sheet-container h-full flex-1 place-items-center overflow-y-auto overflow-x-clip">
          {children}
        </div>
      </main>
    </div>
  );
}
