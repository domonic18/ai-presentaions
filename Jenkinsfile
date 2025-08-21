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

        stage('启动测试环境') {
            steps {
                sh '''
                set -eux
                # 先确保干净环境
                docker compose -f ${COMPOSE_FILE} down -v --remove-orphans || true
                # 启动所有服务（postgres/redis/backend/test-runner）
                docker compose -f ${COMPOSE_FILE} up -d

                echo "等待所有服务健康检查通过..."
                for i in $(seq 1 120); do
                  if docker compose -f ${COMPOSE_FILE} ps | grep -q "healthy.*ai_ppt_test_backend"; then
                    echo "✅ 所有服务健康检查通过"
                    break
                  fi
                  echo "等待服务启动中...(${i}/120)"
                  sleep 2
                done
                # 打印容器状态
                docker compose -f ${COMPOSE_FILE} ps
                '''
            }
        }

        stage('单元测试') {
            steps {
                sh '''
                set -eux
                # 创建报告目录
                mkdir -p ${UNIT_REPORT_DIR}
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
                # 在 test-runner 容器中执行接口测试
                docker exec ai_ppt_test_runner python -m pytest tests/interface -v -s \
                  --junitxml=reports/interface/junit.xml -o junit_family=legacy
                '''
            }
            post {
                always {
                    // 收集后端容器日志以便排查
                    sh '''docker logs ai_ppt_test_backend > backend-container.log 2>/dev/null || true'''
                    junit testResults: 'backend/reports/interface/junit.xml', allowEmptyResults: true
                    archiveArtifacts artifacts: 'backend/reports/interface/**/*.xml,backend-container.log', allowEmptyArchive: true
                }
            }
        }
    }

    post {
        always {
            // 测试环境清理
            sh '''
            docker compose -f ${COMPOSE_FILE} down -v --remove-orphans || true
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


