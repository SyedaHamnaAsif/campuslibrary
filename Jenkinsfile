pipeline {
  agent any
  triggers { pollSCM('H/2 * * * *') }
  environment {
    IMAGE = 'YOUR_DOCKERHUB_USERNAME/campuslibrary'
    TAG = "jenkins-${BUILD_NUMBER}"
    APP = 'YOUR_WEBAPP_NAME'
    RG = 'rg-campuslibrary'
  }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Install') { steps { sh 'python3 -m venv .venv && .venv/bin/pip install -r requirements.txt' } }
    stage('Build') { steps { sh '.venv/bin/python -m compileall app.py' } }
    stage('Test') { steps { sh '.venv/bin/pytest -v' } }
    stage('Docker Build') { steps { sh 'docker build --build-arg APP_VERSION=$TAG -t $IMAGE:$TAG .' } }
    stage('Publish') { steps {
      withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'U', passwordVariable: 'P')]) {
        sh 'echo "$P" | docker login -u "$U" --password-stdin && docker push $IMAGE:$TAG'
      } } }
    stage('Deploy') { steps {
      withCredentials([usernamePassword(credentialsId: 'azure-sp', usernameVariable: 'ID', passwordVariable: 'SECRET'),
                       string(credentialsId: 'azure-tenant', variable: 'TENANT')]) {
        sh '''az login --service-principal -u "$ID" -p "$SECRET" --tenant "$TENANT" -o none
              az webapp config container set -g $RG -n $APP --container-image-name $IMAGE:$TAG -o none
              az webapp restart -g $RG -n $APP'''
      } } }
    stage('Verify') { steps {
      sh 'for i in $(seq 30); do curl -fs https://$APP.azurewebsites.net/health | grep -q $TAG && exit 0; sleep 10; done; exit 1'
    } }
  }
}
