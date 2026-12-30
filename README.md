# N.L.A-Gaming-
https://nlagamingwebsite.com.free/update/gaming-llc-system/3785143

## Commit Forecast AI

This repository includes a dependency-free Python forecasting service for the
weekly commit history in `commits.csv`.

Run a 12-week forecast:

```bash
python3 commit_forecast.py
```

Run the JSON API:

```bash
python3 commit_forecast.py --serve --port 8080
curl "http://localhost:8080/forecast?horizon=12"
curl "http://localhost:8080/health"
```

Run as a container:

```bash
docker build -t nla-commit-ai .
docker run --rm -p 8080:8080 nla-commit-ai
```
