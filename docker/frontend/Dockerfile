# ----------- 依赖阶段 -----------
FROM node:20-alpine AS deps
WORKDIR /app

# 使用国内npm镜像源
RUN npm config set registry https://registry.npmmirror.com/

# 仅复制package.json文件以利用缓存层
COPY package.json package-lock.json ./
RUN npm ci --prefer-offline --no-audit --legacy-peer-deps

# ----------- 构建阶段 -----------
FROM node:20-alpine AS builder
WORKDIR /app

# 使用国内npm镜像源
RUN npm config set registry https://registry.npmmirror.com/

# 复制依赖
COPY --from=deps /app/node_modules ./node_modules
COPY . .

# 确保环境变量设置正确
ENV NEXT_TELEMETRY_DISABLED 1
ENV NODE_ENV production
ENV SKIP_ENV_VALIDATION 1

# 构建应用
RUN npm run build

# ----------- 运行阶段 -----------
FROM node:20-alpine AS runner
WORKDIR /app

# 使用国内npm镜像源
RUN npm config set registry https://registry.npmmirror.com/

ENV NODE_ENV production
ENV SKIP_ENV_VALIDATION 1
ENV NEXT_TELEMETRY_DISABLED 1
ENV PORT 3005
ENV HOSTNAME 0.0.0.0

# 复制必要文件
COPY --from=builder /app/public ./public
COPY --from=builder /app/package.json ./package.json
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/src ./src
COPY --from=builder /app/next.config.js ./next.config.js

# 暴露端口
EXPOSE 3005

# 启动应用
CMD ["npm", "start"] 