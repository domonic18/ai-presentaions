# ----------- 构建阶段 -----------
FROM node:20-alpine AS builder
WORKDIR /app

# 使用国内npm镜像源
RUN npm config set registry https://registry.npmmirror.com/

COPY package.json package-lock.json ./
RUN npm ci --prefer-offline --no-audit --legacy-peer-deps

COPY . .
RUN npm run build

# ----------- 运行阶段 -----------
FROM node:20-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production

# 使用国内npm镜像源（防止运行时装包也走国内源）
RUN npm config set registry https://registry.npmmirror.com/

COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/src ./src
COPY --from=builder /app/package.json ./package.json
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/next.config.js ./next.config.js

EXPOSE 3005
CMD ["npm", "start"] 