# CampusLibrary: CI/CD deployment to Azure
Course: Cloud Computing. Prepared by: Syeda Hamna Asif.

## Application
A Flask and SQLite library system with book, member and loan modules, plus a dashboard.

## Architecture
```mermaid
flowchart LR
 Dev-->GitHub
 GitHub-->Jenkins
 GitHub-->Actions
 Jenkins-->Hub[Docker Hub]
 Actions-->Hub
 Jenkins-->Azure[Azure App Service]
 Actions-->Azure
 Hub-->Azure
 User-->Azure-->Monitor[Logs and Azure Monitor]
```
## Jenkins pipeline
```mermaid
flowchart LR
 Checkout-->Install-->Build-->Test-->D[Docker build]-->Publish-->Deploy-->Verify
```
## GitHub Actions pipeline
```mermaid
flowchart LR
 P[Push or PR]-->Test-->M{Push to main?}
 M-->|yes|B[Build and push image]-->L[Azure OIDC login]-->Deploy-->Verify
```
## Jenkins compared with GitHub Actions
| Point | Jenkins | GitHub Actions |
|---|---|---|
| Hosting | Self-managed | GitHub-hosted runners |
| Configuration | Jenkinsfile (Groovy) | YAML |
| Trigger here | SCM polling | Push and PR events |
| Azure login here | Service principal secret | OIDC, no stored Azure password |

## Security and limitations
Credentials are kept in Jenkins and GitHub secret stores. The SQLite data is inside the container, so it resets on redeploy; a managed database would fix this.

## Results (fill in after running)
- Repository URL:
- Docker Hub URL:
- Azure URL:
- Screenshots: Jenkins, Actions, deployment, failed run, monitoring
- Problems faced and how I fixed them:

## Contribution
All work: Syeda Hamna Asif.
