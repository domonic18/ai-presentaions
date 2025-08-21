pipeline {
    agent any

    options {
        ansiColor('xterm')
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '20'))
        timeout(time: 30, unit: 'MINUTES')
    }

    environment {
        PYTHONDONTWRITEBYTECODE = '1'
        PIP_DISABLE_PIP_VERSION_CHECK = '1'
        VENV_PATH = '.venv'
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
                python3 --version || python --version || true
                pip3 --version || pip --version || true
                docker --version
                docker compose version || docker-compose --version || true
                '''
            }
        }

        stage('安装依赖') {
            steps {
                sh '''
                set -eux
                // 创建虚拟环境并安装依赖
                if [ ! -d "${VENV_PATH}" ]; then
                  python3 -m venv ${VENV_PATH}
                fi
                . ${VENV_PATH}/bin/activate
                pip install --upgrade pip
                pip install -r backend/requirements.txt
                // 确保 pytest 在环境中
                pip install pytest pytest-cov
                '''
            }
        }

        stage('单元测试') {
            steps {
                sh '''
                set -eux
                . ${VENV_PATH}/bin/activate
                mkdir -p ${UNIT_REPORT_DIR}
                cd backend
                python -m pytest tests/unit -v -s \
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

        stage('启动集成测试环境') {
            steps {
                sh '''
                set -eux
                // 先确保干净环境
                docker compose -f ${COMPOSE_FILE} down -v --remove-orphans || true
                // 启动 postgres/redis/backend
                docker compose -f ${COMPOSE_FILE} up -d postgres redis backend

                echo "等待后端健康检查通过..."
                for i in $(seq 1 60); do
                  if curl -fsS http://localhost:8080/health >/dev/null 2>&1; then
                    echo "✅ 后端健康检查通过"
                    break
                  fi
                  echo "等待后端启动中...(${i}/60)"
                  sleep 2
                done
                // 打印容器状态与端口映射
                docker ps --format '{{.Names}} {{.Ports}}'
                '''
            }
        }

        stage('接口集成测试') {
            steps {
                sh '''
                set -eux
                . ${VENV_PATH}/bin/activate
                mkdir -p ${INTEGRATION_REPORT_DIR}
                cd backend
                // 顺序：在单元测试之后，运行接口测试
                python -m pytest tests/interface -v -s \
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


