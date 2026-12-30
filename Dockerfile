FROM python:3.12-slim

WORKDIR /app
COPY commit_forecast.py commits.csv ./

ENV PORT=8080
EXPOSE 8080

CMD ["python", "commit_forecast.py", "--serve"]
