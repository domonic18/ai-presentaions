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
        
        // COS环境变量 - 从Jenkins凭据中读取，如果不存在则使用空值
        // 这样即使凭据未配置，流水线也不会立即失败
        COS_SECRET_ID = ""
        COS_SECRET_KEY = ""
        COS_BUCKET = ""
        COS_REGION = "ap-nanjing"  // 默认区域
    }

    stages {
        stage('凭据验证') {
            steps {
                script {
                    // 检查必要的COS凭据是否存在并设置环境变量
                    def credentialConfig = [
                        'COS_SECRET_ID': 'COS_SECRET_ID',
                        'COS_SECRET_KEY': 'COS_SECRET_KEY', 
                        'COS_BUCKET': 'COS_BUCKET',
                        'COS_REGION': 'COS_REGION'
                    ]
                    
                    credentialConfig.each { envVar, credId ->
                        try {
                            // 尝试访问凭据
                            def credValue = credentials(credId)
                            // 设置环境变量
                            env[envVar] = credValue
                            echo "✅ 凭据 ${credId} 存在，已设置到 ${envVar}"
                        } catch (Exception e) {
                            echo "⚠️  凭据 ${credId} 不存在，使用默认值: ${e.message}"
                            // 保持默认的空值或默认区域
                        }
                    }
                    
                    // 检查COS配置是否完整
                    def cosEnabled = env.COS_SECRET_ID && env.COS_SECRET_KEY && env.COS_BUCKET
                    if (cosEnabled) {
                        echo "✅ COS配置完整，COS功能将启用"
                    } else {
                        echo "⚠️  COS配置不完整，COS相关测试可能会被跳过"
                        echo "缺失的配置: SecretID=${env.COS_SECRET_ID ? '已设置' : '未设置'}, SecretKey=${env.COS_SECRET_KEY ? '已设置' : '未设置'}, Bucket=${env.COS_BUCKET ? '已设置' : '未设置'}"
                    }
                }
            }
        }
        
        stage('环境检查') {
            steps {
                sh '''#!/bin/bash
                echo "=== 环境检查 ==="
                echo "WORKSPACE: ${WORKSPACE}"
                echo "Git 分支: ${GIT_BRANCH}"
                echo "COS环境变量检查:"
                echo "COS_SECRET_ID: ${COS_SECRET_ID:0:5}... (长度: ${#COS_SECRET_ID})"
                echo "COS_SECRET_KEY: ${COS_SECRET_KEY:0:5}... (长度: ${#COS_SECRET_KEY})"
                echo "COS_BUCKET: ${COS_BUCKET}"
                echo "COS_REGION: ${COS_REGION}"
                echo "COS启用状态: $([ -n "$COS_SECRET_ID" ] && [ -n "$COS_SECRET_KEY" ] && [ -n "$COS_BUCKET" ] && echo "✅ 已启用" || echo "⚠️  未启用")"
                docker --version
                docker compose version || docker-compose --version || true
                '''
            }
        }

        stage('构建测试镜像') {
            steps {
                sh '''#!/bin/bash
                set -eux
                echo "构建 backend 测试镜像..."
                docker build -t ai_presentation-backend:latest -f docker/backend/Dockerfile .
                echo "✅ 镜像构建完成"
                '''
            }
        }

        stage('启动测试环境') {
            steps {
                sh '''#!/bin/bash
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
                  --health-cmd="pg_isready -U ai_ppt_user -d ai_ppt_test_db" \
                  --health-interval=5s \
                  --health-timeout=5s \
                  --health-retries=10 \
                  postgres:15
                
                # 启动 redis
                docker run -d --name ai_ppt_test_redis \
                  --network ai_presentation_default \
                  --health-cmd="redis-cli ping" \
                  --health-interval=5s \
                  --health-timeout=3s \
                  --health-retries=10 \
                  redis:7
                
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
                  -e COS_SECRET_ID=${COS_SECRET_ID} \
                  -e COS_SECRET_KEY=${COS_SECRET_KEY} \
                  -e COS_BUCKET=${COS_BUCKET} \
                  -e COS_REGION=${COS_REGION} \
                  ai_presentation-backend:latest
                
                # 等待 backend 健康
                echo "等待 backend 健康检查通过..."
                for i in $(seq 1 60); do
                  if docker exec ai_ppt_test_backend python -c 'import urllib.request; urllib.request.urlopen("http://localhost:8080/health")' >/dev/null 2>&1; then
                    echo "✅ backend 健康检查通过"
                    break
                  fi
                  echo "等待 backend 启动中...(${i}/60)"
                  sleep 2
                done
                
                # 启动 test-runner（容器内通过服务名访问：ai_ppt_test_backend:8080）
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
                  -e TEST_SERVER_URL=http://ai_ppt_test_backend:8080 \
                  -e TEST_DB_HOST=ai_ppt_test_postgres \
                  -e TEST_DB_PORT=5432 \
                  -e TEST_REDIS_HOST=ai_ppt_test_redis \
                  -e TEST_REDIS_PORT=6379 \
                  -e COS_SECRET_ID=${COS_SECRET_ID} \
                  -e COS_SECRET_KEY=${COS_SECRET_KEY} \
                  -e COS_BUCKET=${COS_BUCKET} \
                  -e COS_REGION=${COS_REGION} \
                  -v ${WORKSPACE}/backend:/app/backend \
                  -v ${WORKSPACE}/backend/reports:/app/backend/reports \
                  -w /app/backend \
                  ai_presentation-backend:latest \
                  tail -f /dev/null
                
                # 打印容器状态和端口信息
                echo "=== 容器状态 ==="
                docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
                
                echo "✅ 服务容器已启动"
                '''
            }
        }

        stage('单元测试') {
            steps {
                sh '''#!/bin/bash
                set -eux
                # 创建报告目录
                mkdir -p ${UNIT_REPORT_DIR}
                
                # 调试：检查容器内环境变量
                echo "=== 容器内环境变量（关键项） ==="
                docker exec ai_ppt_test_runner env | grep -E "^(TEST_|DB_|REDIS_|COS_)" | sort
                
                # 在 test-runner 容器中执行单元测试
                # 如果COS配置不完整，使用标记跳过相关测试
                if [ -n "$COS_SECRET_ID" ] && [ -n "$COS_SECRET_KEY" ] && [ -n "$COS_BUCKET" ]; then
                    echo "✅ COS配置完整，执行所有单元测试"
                    docker exec ai_ppt_test_runner python -m pytest tests/unit -v -s \
                      --junitxml=reports/unit/junit.xml -o junit_family=legacy
                else
                    echo "⚠️  COS配置不完整，跳过COS相关测试"
                    docker exec ai_ppt_test_runner python -m pytest tests/unit -v -s \
                      --junitxml=reports/unit/junit.xml -o junit_family=legacy \
                      -k "not cos" --maxfail=5
                fi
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
                sh '''#!/bin/bash
                set -eux
                # 创建报告目录
                mkdir -p ${INTEGRATION_REPORT_DIR}
                
                # 调试：检查容器内环境变量
                echo "=== 容器内环境变量（关键项） ==="
                docker exec ai_ppt_test_runner env | grep -E "^(TEST_|DB_|REDIS_|COS_)" | sort
                
                # 在 test-runner 容器中执行接口测试
                # 如果COS配置不完整，使用标记跳过相关测试
                if [ -n "$COS_SECRET_ID" ] && [ -n "$COS_SECRET_KEY" ] && [ -n "$COS_BUCKET" ]; then
                    echo "✅ COS配置完整，执行所有接口测试"
                    docker exec ai_ppt_test_runner python -m pytest tests/interface -v -s \
                      --junitxml=reports/interface/junit.xml -o junit_family=legacy
                else
                    echo "⚠️  COS配置不完整，跳过COS相关接口测试"
                    docker exec ai_ppt_test_runner python -m pytest tests/interface -v -s \
                      --junitxml=reports/interface/junit.xml -o junit_family=legacy \
                      -k "not cos" --maxfail=5
                fi
                '''
            }
            post {
                always {
                    // 收集后端容器日志以便排查
                    sh '''#!/bin/bash
                    docker logs ai_ppt_test_backend > backend-container.log 2>/dev/null || true'''
                    junit testResults: 'backend/reports/interface/junit.xml', allowEmptyResults: true
                    archiveArtifacts artifacts: 'backend/reports/interface/**/*.xml,backend-container.log', allowEmptyArchive: true
                }
            }
        }
    }

    post {
        always {
            // 测试环境清理
            sh '''#!/bin/bash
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


