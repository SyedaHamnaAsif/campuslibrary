FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION DB_PATH=/tmp/campuslibrary.db
EXPOSE 8000
CMD ["gunicorn","-b","0.0.0.0:8000","--access-logfile","-","app:create_app()"]
