pipeline {
    agent any

    options {
        skipDefaultCheckout()                          // we do our own (shallow) checkout
        timeout(time: 20, unit: 'MINUTES')             // avoid builds hanging forever
        buildDiscarder(logRotator(numToKeepStr: '10')) // keep disk usage under control
        disableConcurrentBuilds()
    }

    triggers {
        githubPush()   // build automatically on GitHub webhook
    }

    environment {
        IMAGE_NAME    = 'ahdih/flask-jenkins-ci'
        IMAGE_TAG     = "${env.BUILD_NUMBER}"
        // pip cache lives OUTSIDE the workspace, so it survives between builds
        PIP_CACHE_DIR = '/var/lib/jenkins/.cache/pip'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scmGit(
                    branches: [[name: '*/main']],
                    extensions: [cloneOption(shallow: true, depth: 1, noTags: true)],
                    userRemoteConfigs: [[
                        url: 'https://github.com/ahdikureja/Class-9-Debugging-and-Optimization-of-Jenkins-Build-Pipelines.git'
                    ]]
                )
            }
        }

        stage('Build') {
            steps {
                sh '''
                    python3 --version
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install -r requirements.txt -r requirements-dev.txt
                '''
            }
        }

        stage('Checks') {
            failFast true
            parallel {
                stage('Lint') {
                    steps {
                        sh '. venv/bin/activate && flake8 app.py tests/'
                    }
                }
                stage('Test') {
                    steps {
                        sh '. venv/bin/activate && python -m pytest --junitxml=results.xml'
                    }
                    post {
                        always { junit 'results.xml' }
                    }
                }
            }
        }

        stage('Docker Build') {
            steps {
                sh 'docker build -t $IMAGE_NAME:$IMAGE_TAG -t $IMAGE_NAME:latest .'
            }
        }

        stage('Push') {
            steps {
                // Secrets come from Jenkins credentials, never from the code.
                // Single quotes = the SHELL expands the variables, so Groovy never sees the password.
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS')]) {
                    sh '''
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push $IMAGE_NAME:$IMAGE_TAG
                        docker push $IMAGE_NAME:latest
                    '''
                }
            }
        }

        stage('Deploy') {
            steps {
                // Build details are passed in so the web page can show them.
                // --restart unless-stopped brings the app back after an EC2 reboot.
                sh '''
                    docker rm -f flask-app || true
                    docker run -d --name flask-app --restart unless-stopped -p 5000:5000 \
                        -e BUILD_NUMBER="$BUILD_NUMBER" \
                        -e IMAGE_TAG="$IMAGE_NAME:$IMAGE_TAG" \
                        -e GIT_COMMIT="$(git rev-parse --short HEAD)" \
                        $IMAGE_NAME:$IMAGE_TAG
                '''
            }
        }
    }

    post {
        success {
            echo "Build ${env.BUILD_NUMBER} succeeded. Image: ${env.IMAGE_NAME}:${env.IMAGE_TAG}"
        }
        failure {
            echo 'Build failed. Open Console Output, read from the bottom up, find the first ERROR line.'
        }
        always {
            sh 'docker logout || true'
            sh 'docker image prune -f || true'
        }
        cleanup {
            deleteDir()
        }
    }
}
