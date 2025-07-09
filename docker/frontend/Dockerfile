# ----------- 构建阶段 -----------
FROM node:18-alpine AS builder
WORKDIR /app

# 设置环境变量
ARG NODE_ENV=development
ENV NODE_ENV=${NODE_ENV}
ENV CHOKIDAR_USEPOLLING=true
ENV HOST=0.0.0.0

# 使用国内npm镜像源
RUN npm config set registry https://registry.npmmirror.com/

COPY package.json package-lock.json ./
RUN npm install --legacy-peer-deps


COPY . .
RUN if [ "$NODE_ENV" = "production" ]; then npm run build; fi


EXPOSE 3005
CMD ["npm", "run", "dev"] 