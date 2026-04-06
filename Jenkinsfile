pipeline {
    agent any

    environment {
        FLASK_ENV   = 'testing'
        SECRET_KEY  = 'ci-test-secret-key-not-for-prod'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Run tests') {
            steps {
                sh '''
                    . venv/bin/activate
                    pytest tests/ -v --tb=short
                '''
            }
        }

        stage('Snyk — dependency scan') {
            steps {
                sh '''
                    snyk test --file=requirements.txt \
                               --package-manager=pip \
                               --severity-threshold=high
                '''
            }
        }

        stage('SonarQube analysis') {
            steps {
                sh 'sonar-scanner'
            }
        }
    }

    post {
        success { echo 'All checks passed.' }
        failure { echo 'Pipeline failed — check SonarQube and Snyk reports.' }
    }
}
