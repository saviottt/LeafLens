
pipeline {
    agent any

    environment {
        IMAGE_NAME = "leaflens"
        CONTAINER_NAME = "leaf_test"
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out LeafLens source code'
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                echo 'Building Docker image'
                sh '''
                    docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} .
                '''
            }
        }

        stage('Remove Old Container') {
            steps {
                echo 'Removing previous deployment'
                sh '''
                    docker rm -f ${CONTAINER_NAME} || true
                '''
            }
        }

        stage('Deploy') {
            steps {
                echo 'Deploying LeafLens'
                sh '''
                    docker run -d \
                        --restart unless-stopped \
                        --name ${CONTAINER_NAME} \
                        -p 8000:8000 \
                        -p 8081:8080 \
                        ${IMAGE_NAME}:${BUILD_NUMBER}
                '''
            }
        }

        stage('Verify Deployment') {
            steps {
                sh '''
                    docker ps --filter name=${CONTAINER_NAME}
                    docker logs --tail 30 ${CONTAINER_NAME}
                '''
            }
        }
    }

    post {
        success {
            echo 'LeafLens deployment successful!'
        }

        failure {
            echo 'Pipeline failed. Check the console output.'
        }
    }
}
