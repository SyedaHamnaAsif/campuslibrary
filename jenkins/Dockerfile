FROM jenkins/jenkins:lts-jdk21
USER root
RUN apt-get update && apt-get install -y docker.io python3-venv curl \
 && curl -sL https://aka.ms/InstallAzureCLIDeb | bash
