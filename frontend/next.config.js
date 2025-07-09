/**
 * Run `build` or `dev` with `SKIP_ENV_VALIDATION` to skip env validation. This is especially useful
 * for Docker builds.
 */
await import("./src/env.js");

/** @type {import("next").NextConfig} */
const config = {
  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "ui-avatars.com",
      },
      {
        protocol: "http",
        hostname: "localhost",
      },
    ],
  },
  // 禁用ESLint
  eslint: {
    ignoreDuringBuilds: true,
  },
  // 禁用TypeScript类型检查
  typescript: {
    ignoreBuildErrors: true,
  },
  // 输出独立模式，优化Docker部署
  output: 'standalone',
};

export default config;
