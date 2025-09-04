/**
 * Run `build` or `dev` with `SKIP_ENV_VALIDATION` to skip env validation. This is especially useful
 * for Docker builds.
 */
const skipEnvValidation = process.env.SKIP_ENV_VALIDATION === '1';

if (!skipEnvValidation) {
  await import("./src/env.js");
}

import createNextIntlPlugin from 'next-intl/plugin';

const withNextIntl = createNextIntlPlugin('./src/i18n/config.ts');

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
      {
        protocol: "https",
        hostname: "sc-maas.oss-cn-shanghai.aliyuncs.com",
      },
      {
        protocol: "https",
        hostname: "*.cos.*.myqcloud.com",
      },
      {
        protocol: "https",
        hostname: "*.cos.ap-beijing.myqcloud.com",
      },
      {
        protocol: "https",
        hostname: "*.cos.ap-nanjing.myqcloud.com",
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
  // 确保CSS正确处理
  swcMinify: true,
  // 优化构建过程
  poweredByHeader: false,
  reactStrictMode: true,
  // 解决Docker环境中的网络问题
  experimental: {
    serverComponentsExternalPackages: [],
  },
};

export default withNextIntl(config);
