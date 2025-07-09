# ----------- 构建阶段 -----------
FROM node:20-alpine AS builder
WORKDIR /app

# 使用国内npm镜像源
RUN npm config set registry https://registry.npmmirror.com/

# 首先只复制依赖相关文件，利用Docker缓存
COPY package.json package-lock.json ./
# 安装依赖，使用legacy-peer-deps解决依赖冲突
RUN npm ci --prefer-offline --no-audit --legacy-peer-deps

# 复制项目文件
COPY . .

# 设置环境变量，跳过环境验证和遥测
ENV SKIP_ENV_VALIDATION=1
ENV NEXT_TELEMETRY_DISABLED=1

# 构建项目
RUN npm run build

# ----------- 运行阶段 -----------
FROM node:20-alpine AS runner
WORKDIR /app

# 设置环境变量
ENV NODE_ENV=production
ENV SKIP_ENV_VALIDATION=1
ENV NEXT_TELEMETRY_DISABLED=1

# 使用国内npm镜像源
RUN npm config set registry https://registry.npmmirror.com/

# 创建非root用户运行应用（安全最佳实践）
RUN addgroup --system --gid 1001 nodejs && \
    adduser --system --uid 1001 nextjs

# 复制构建产物和必要文件
COPY --from=builder /app/next.config.js ./
COPY --from=builder /app/public ./public
COPY --from=builder /app/package.json ./package.json

# 特别处理.next目录，确保正确的权限
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

# 设置正确的用户
USER nextjs

# 暴露端口
EXPOSE 3005

# 使用Node直接启动而不是npm（减少一层进程包装）
CMD ["node", "server.js"] 