# Solo guide (do in order; take a screenshot at each ✔)
Replace CAPITAL placeholders everywhere, including in Jenkinsfile.

## 1. Run locally
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt && pytest
    flask --app app run

## 2. Git and GitHub
Create an empty repo `campuslibrary`, then:

    git init -b main && git add . && git commit -m "Add CampusLibrary app and pipelines"
    git remote add origin https://github.com/USER/campuslibrary.git && git push -u origin main
Also show: git clone, status, log, fetch, pull, branch, switch, merge.
Create Issues (app, Docker, Jenkins, Actions, Azure, report), a Project board, and one branch + Pull Request per change.
Merge conflict:

    git switch -c title-a   # change the <h1> line, commit
    git switch main && git switch -c title-b   # change the same line differently, commit
    git switch main && git merge title-a && git merge title-b
    # fix the markers, then: git add . && git commit ✔

## 3. Docker
    docker build -t DOCKERUSER/campuslibrary:v1 .
    docker run -d --name st -p 8000:8000 -e APP_TITLE="My CampusLibrary" DOCKERUSER/campuslibrary:v1
    docker logs st ✔
    docker stop st && docker rm st
    docker login && docker push DOCKERUSER/campuslibrary:v1
Pull and run it on another machine or Play with Docker ✔

## 4. Azure (Azure Cloud Shell)
    az group create -n rg-campuslibrary -l REGION
    az appservice plan create -g rg-campuslibrary -n plan-st --is-linux --sku B1
    az webapp create -g rg-campuslibrary -p plan-st -n APPNAME --container-image-name DOCKERUSER/campuslibrary:v1
    az webapp config appsettings set -g rg-campuslibrary -n APPNAME --settings WEBSITES_PORT=8000 APP_TITLE=CampusLibrary
    az webapp log config -g rg-campuslibrary -n APPNAME --docker-container-logging filesystem
If your public URL is not APPNAME.azurewebsites.net (unique default hostname), update the URL in both Verify steps.
For "secure image access", make the Docker Hub repo private and set the registry user and token under Deployment Center.

## 5. Azure identity
    az ad sp create-for-rbac --name sp-campuslibrary --role contributor --scopes /subscriptions/SUBID/resourceGroups/rg-campuslibrary
Keep appId, password, tenant. If your university blocks this, ask the instructor; for Actions, a user-assigned managed identity with a federated credential also works.

OIDC: open https://api.github.com/repos/USER/campuslibrary (public repo) and note `id` and `owner.id`. Repos created after 15 July 2026 use IDs in the subject. Save as cred.json:

    {"name":"gh-main","issuer":"https://token.actions.githubusercontent.com",
     "subject":"repo:USER@OWNERID/campuslibrary@REPOID:ref:refs/heads/main",
     "audiences":["api://AzureADTokenExchange"]}
Then: az ad app federated-credential create --id APPID --parameters cred.json

## 6. GitHub Actions
Settings > Secrets and variables > Actions.
Variables: DOCKERHUB_USERNAME, WEBAPP_NAME. Secrets: DOCKERHUB_TOKEN, AZURE_CLIENT_ID, AZURE_TENANT_ID, AZURE_SUBSCRIPTION_ID.
Push to main ✔

## 7. Jenkins
    docker build -t my-jenkins jenkins/
    docker run -d --name jenkins -u root -p 8080:8080 -v jenkins_home:/var/jenkins_home -v /var/run/docker.sock:/var/run/docker.sock my-jenkins
    docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
(-u root and the Docker socket are for a lab only.) Install suggested plugins. Add credentials: `dockerhub` (username + token), `azure-sp` (appId + password), `azure-tenant` (secret text).
New Item > Pipeline > Pipeline script from SCM > Git > your repo, branch */main. Click Build Now once to register polling ✔

## 8. Scenarios
A: change text, push, check the live site ✔
B: change "ok" to "bad" in the health test, push, screenshot the failure and log, revert ✔
C: new branch, add a delete-member button, PR, merge ✔
D: az webapp config container set -g rg-campuslibrary -n APPNAME --container-image-name DOCKERUSER/campuslibrary:OLDTAG, restart, check /health ✔
Each push starts both pipelines; while demonstrating one, disable the other so they don't overwrite each other.

## 9. Monitoring
Log stream, Deployment Center logs, Metrics (requests, response time, 5xx), Health check on /health, and an Azure Monitor alert or availability test ✔
Delete the resource group after grading to stop charges.
