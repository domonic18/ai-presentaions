pipeline {
    agent any

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '20'))
        timeout(time: 30, unit: 'MINUTES')
    }

    environment {
        COMPOSE_FILE = 'docker-compose-test.yml'
        // 测试报告输出目录
        UNIT_REPORT_DIR = 'backend/reports/unit'
        INTEGRATION_REPORT_DIR = 'backend/reports/interface'
        // 动态端口分配
        POSTGRES_PORT = '0'
        REDIS_PORT = '0'
        BACKEND_PORT = '0'
    }

    stages {
        stage('环境检查') {
            steps {
                sh '''
                echo "=== 环境检查 ==="
                echo "WORKSPACE: ${WORKSPACE}"
                echo "Git 分支: ${GIT_BRANCH}"
                docker --version
                docker compose version || docker-compose --version || true
                '''
            }
        }

        stage('构建测试镜像') {
            steps {
                sh '''
                set -eux
                echo "构建 backend 测试镜像..."
                docker build -t ai_presentation-backend:latest -f docker/backend/Dockerfile .
                echo "✅ 镜像构建完成"
                '''
            }
        }

        stage('启动测试环境') {
            steps {
                sh '''
                set -eux
                # 先确保干净环境
                docker stop ai_ppt_test_postgres ai_ppt_test_redis ai_ppt_test_backend ai_ppt_test_runner 2>/dev/null || true
                docker rm ai_ppt_test_postgres ai_ppt_test_redis ai_ppt_test_backend ai_ppt_test_runner 2>/dev/null || true
                docker network rm ai_presentation_default 2>/dev/null || true
                docker volume rm ai_presentation_ai_ppt_test_pgdata 2>/dev/null || true
                
                # 清理可能存在的旧配置文件
                rm -f .env.ports
                echo "已清理旧的端口配置文件"
                
                # 创建网络
                docker network create ai_presentation_default
                
                # 启动 postgres
                docker run -d --name ai_ppt_test_postgres \
                  --network ai_presentation_default \
                  -e POSTGRES_USER=ai_ppt_user \
                  -e POSTGRES_PASSWORD=ai_ppt_dev_password \
                  -e POSTGRES_DB=ai_ppt_test_db \
                  -e PGDATA=/var/lib/postgresql/data/pgdata \
                  -v ai_presentation_ai_ppt_test_pgdata:/var/lib/postgresql/data \
                  -p 0:5432 \
                  --health-cmd="pg_isready -U ai_ppt_user -d ai_ppt_test_db" \
                  --health-interval=5s \
                  --health-timeout=5s \
                  --health-retries=10 \
                  postgres:15
                
                # 获取 postgres 实际端口
                POSTGRES_PORT=$(docker port ai_ppt_test_postgres 5432 | cut -d: -f2)
                echo "PostgreSQL 端口: ${POSTGRES_PORT}"
                
                # 启动 redis
                docker run -d --name ai_ppt_test_redis \
                  --network ai_presentation_default \
                  -p 0:6379 \
                  --health-cmd="redis-cli ping" \
                  --health-interval=5s \
                  --health-timeout=3s \
                  --health-retries=10 \
                  redis:7
                
                # 获取 redis 实际端口
                REDIS_PORT=$(docker port ai_ppt_test_redis 6379 | cut -d: -f2)
                echo "Redis 端口: ${REDIS_PORT}"
                
                # 等待 postgres 和 redis 健康
                echo "等待 postgres 和 redis 健康检查通过..."
                for i in $(seq 1 60); do
                  if docker inspect ai_ppt_test_postgres | grep -q '"Status": "healthy"' && \
                     docker inspect ai_ppt_test_redis | grep -q '"Status": "healthy"'; then
                    echo "✅ postgres 和 redis 健康检查通过"
                    break
                  fi
                  echo "等待服务启动中...(${i}/60)"
                  sleep 2
                done
                
                # 启动 backend
                docker run -d --name ai_ppt_test_backend \
                  --network ai_presentation_default \
                  -e DB_HOST=ai_ppt_test_postgres \
                  -e DB_PORT=5432 \
                  -e DB_USER=ai_ppt_user \
                  -e DB_PASSWORD=ai_ppt_dev_password \
                  -e DB_NAME=ai_ppt_test_db \
                  -e REDIS_HOST=ai_ppt_test_redis \
                  -e REDIS_PORT=6379 \
                  -e FRONTEND_URL=http://localhost:3005 \
                  -e ENABLE_MLFLOW=false \
                  -p 0:8080 \
                  --health-cmd="python -c \\"import urllib.request; urllib.request.urlopen('http://localhost:8080/health')\\"" \
                  --health-interval=10s \
                  --health-timeout=5s \
                  --health-retries=5 \
                  --health-start-period=30s \
                  ai_presentation-backend:latest
                
                # 获取 backend 实际端口
                BACKEND_PORT=$(docker port ai_ppt_test_backend 8080 | cut -d: -f2)
                echo "Backend 端口: ${BACKEND_PORT}"
                
                # 等待 backend 健康
                echo "等待 backend 健康检查通过..."
                for i in $(seq 1 60); do
                  if docker inspect ai_ppt_test_backend | grep -q '"Status": "healthy"'; then
                    echo "✅ backend 健康检查通过"
                    break
                  fi
                  echo "等待 backend 启动中...(${i}/60)"
                  sleep 2
                done
                
                # 启动 test-runner
                docker run -d --name ai_ppt_test_runner \
                  --network ai_presentation_default \
                  -e DB_HOST=ai_ppt_test_postgres \
                  -e DB_PORT=5432 \
                  -e DB_USER=ai_ppt_user \
                  -e DB_PASSWORD=ai_ppt_dev_password \
                  -e DB_NAME=ai_ppt_test_db \
                  -e REDIS_HOST=ai_ppt_test_redis \
                  -e REDIS_PORT=6379 \
                  -e FRONTEND_URL=http://localhost:3005 \
                  -e ENABLE_MLFLOW=false \
                  -e PYTHONDONTWRITEBYTECODE=1 \
                  -e PIP_DISABLE_PIP_VERSION_CHECK=1 \
                  -e TEST_SERVER_URL=http://localhost:${BACKEND_PORT} \
                  -e TEST_DB_HOST=localhost \
                  -e TEST_DB_PORT=${POSTGRES_PORT} \
                  -e TEST_REDIS_HOST=localhost \
                  -e TEST_REDIS_PORT=${REDIS_PORT} \
                  -v ${WORKSPACE}/backend:/app/backend \
                  -v ${WORKSPACE}/backend/reports:/app/backend/reports \
                  -w /app/backend \
                  ai_presentation-backend:latest \
                  tail -f /dev/null
                
                # 打印容器状态和端口信息
                echo "=== 容器状态 ==="
                docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
                
                echo "=== 端口分配信息 ==="
                echo "PostgreSQL: localhost:${POSTGRES_PORT} -> 5432"
                echo "Redis: localhost:${REDIS_PORT} -> 6379"
                echo "Backend: localhost:${BACKEND_PORT} -> 8080"
                
                # 验证端口分配
                if [ -z "${POSTGRES_PORT}" ] || [ -z "${REDIS_PORT}" ] || [ -z "${BACKEND_PORT}" ]; then
                  echo "❌ 端口分配失败"
                  exit 1
                fi
                echo "✅ 端口分配成功"
                
                # 保存端口信息到文件，供后续阶段使用
                echo "POSTGRES_PORT=${POSTGRES_PORT}" > .env.ports
                echo "REDIS_PORT=${REDIS_PORT}" >> .env.ports
                echo "BACKEND_PORT=${BACKEND_PORT}" >> .env.ports
                echo "TEST_SERVER_URL=http://localhost:${BACKEND_PORT}" >> .env.ports
                echo "TEST_DB_HOST=localhost" >> .env.ports
                echo "TEST_DB_PORT=${POSTGRES_PORT}" >> .env.ports
                echo "TEST_REDIS_HOST=localhost" >> .env.ports
                echo "TEST_REDIS_PORT=${REDIS_PORT}" >> .env.ports
                
                echo "端口信息已保存到 .env.ports 文件"
                cat .env.ports
                
                # 使用 Jenkins stash 保存端口信息，避免文件残留问题
                stash includes: '.env.ports', name: 'ports-config'
                '''
            }
        }

        stage('单元测试') {
            steps {
                sh '''
                set -eux
                # 创建报告目录
                mkdir -p ${UNIT_REPORT_DIR}
                
                # 使用 Jenkins stash 获取端口信息
                echo "=== 获取端口配置 ==="
                unstash 'ports-config'
                
                # 读取端口信息
                if [ -f .env.ports ]; then
                  echo "=== 读取端口信息 ==="
                  cat .env.ports
                  source .env.ports
                else
                  echo "❌ 端口信息文件 .env.ports 不存在"
                  exit 1
                fi
                
                # 调试：检查环境变量
                echo "=== 调试信息 ==="
                echo "TEST_SERVER_URL: ${TEST_SERVER_URL}"
                echo "POSTGRES_PORT: ${POSTGRES_PORT}"
                echo "REDIS_PORT: ${REDIS_PORT}"
                echo "BACKEND_PORT: ${BACKEND_PORT}"
                
                # 调试：检查容器内环境变量
                echo "=== 容器内环境变量 ==="
                docker exec ai_ppt_test_runner env | grep -E "(TEST_|DB_|REDIS_)" | sort
                
                # 在 test-runner 容器中执行单元测试
                docker exec ai_ppt_test_runner python -m pytest tests/unit -v -s \
                  --junitxml=reports/unit/junit.xml -o junit_family=legacy
                '''
            }
            post {
                always {
                    junit testResults: 'backend/reports/unit/junit.xml', allowEmptyResults: true
                    archiveArtifacts artifacts: 'backend/reports/unit/**/*.xml', allowEmptyArchive: true
                }
            }
        }



        stage('接口集成测试') {
            steps {
                sh '''
                set -eux
                # 创建报告目录
                mkdir -p ${INTEGRATION_REPORT_DIR}
                
                # 使用 Jenkins stash 获取端口信息
                echo "=== 获取端口配置 ==="
                unstash 'ports-config'
                
                # 读取端口信息
                if [ -f .env.ports ]; then
                  echo "=== 读取端口信息 ==="
                  cat .env.ports
                  source .env.ports
                else
                  echo "❌ 端口信息文件 .env.ports 不存在"
                  exit 1
                fi
                
                # 在 test-runner 容器中执行接口测试
                docker exec ai_ppt_test_runner python -m pytest tests/interface -v -s \
                  --junitxml=reports/interface/junit.xml -o junit_family=legacy
                '''
            }
            post {
                always {
                    // 收集后端容器日志以便排查
                    sh '''docker logs ai_ppt_test_backend > backend-container.log 2>/dev/null || true'''
                    // 收集端口信息
                    sh '''
                    if [ -f .env.ports ]; then
                      source .env.ports
                      echo "PostgreSQL 端口: ${POSTGRES_PORT}" > ports-info.log
                      echo "Redis 端口: ${REDIS_PORT}" >> ports-info.log
                      echo "Backend 端口: ${BACKEND_PORT}" >> ports-info.log
                      echo "测试服务器: ${TEST_SERVER_URL}" >> ports-info.log
                    else
                      echo "端口信息文件不存在" > ports-info.log
                    fi
                    '''
                    junit testResults: 'backend/reports/interface/junit.xml', allowEmptyResults: true
                    archiveArtifacts artifacts: 'backend/reports/interface/**/*.xml,backend-container.log,ports-info.log,.env.ports', allowEmptyArchive: true
                }
            }
        }
    }

    post {
        always {
            // 测试环境清理
            sh '''
            docker stop ai_ppt_test_postgres ai_ppt_test_redis ai_ppt_test_backend ai_ppt_test_runner 2>/dev/null || true
            docker rm ai_ppt_test_postgres ai_ppt_test_redis ai_ppt_test_backend ai_ppt_test_runner 2>/dev/null || true
            docker network rm ai_presentation_default 2>/dev/null || true
            docker volume rm ai_presentation_ai_ppt_test_pgdata 2>/dev/null || true
            '''
        }
        success {
            echo '✅ CI 测试成功'
        }
        failure {
            echo '❌ CI 测试失败，请查看报告与容器日志'
        }
        cleanup {
            cleanWs()
        }
    }
}


