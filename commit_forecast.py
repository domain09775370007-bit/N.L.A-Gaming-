import argparse
import csv
import json
import os
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse


def read_commits(csv_path):
    observations = []
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["Week of", "Commits"]:
            raise ValueError("CSV must contain 'Week of' and 'Commits' columns")

        for row in reader:
            week = date.fromisoformat(row["Week of"].strip())
            commits = int(row["Commits"].strip())
            if commits < 0:
                raise ValueError("Commit counts cannot be negative")
            observations.append((week, commits))

    if not observations:
        raise ValueError("CSV contains no observations")
    observations.sort(key=lambda observation: observation[0])
    return observations


def linear_regression(observations):
    xs = list(range(len(observations)))
    ys = [commits for _, commits in observations]
    count = len(xs)
    mean_x = sum(xs) / count
    mean_y = sum(ys) / count

    denominator = sum((x - mean_x) ** 2 for x in xs)
    if denominator == 0:
        slope = 0.0
    else:
        slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)) / denominator
    intercept = mean_y - slope * mean_x

    residual_sum = sum((y - (intercept + slope * x)) ** 2 for x, y in zip(xs, ys))
    total_sum = sum((y - mean_y) ** 2 for y in ys)
    r_squared = 1.0 if total_sum == 0 else 1.0 - (residual_sum / total_sum)
    r_squared = max(0.0, min(1.0, r_squared))
    return slope, intercept, r_squared


def forecast(observations, horizon):
    if horizon < 1 or horizon > 52:
        raise ValueError("Horizon must be between 1 and 52 weeks")

    slope, intercept, r_squared = linear_regression(observations)
    last_week = observations[-1][0]
    predictions = []
    for week_offset in range(1, horizon + 1):
        x = len(observations) - 1 + week_offset
        predicted = max(0.0, intercept + slope * x)
        predictions.append({
            "week": (last_week + timedelta(weeks=week_offset)).isoformat(),
            "commits": round(predicted, 2),
        })

    return {
        "model": "linear-regression",
        "horizon_weeks": horizon,
        "r_squared": round(r_squared, 4),
        "forecast": predictions,
    }


class ForecastHandler(BaseHTTPRequestHandler):
    csv_path = None

    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/health":
            self.send_json(200, {"status": "ok"})
            return
        if url.path != "/forecast":
            self.send_json(404, {"error": "Not found"})
            return

        query = parse_qs(url.query)
        try:
            horizon = int(query.get("horizon", ["12"])[0])
            observations = read_commits(self.csv_path)
            self.send_json(200, forecast(observations, horizon))
        except (ValueError, OSError) as error:
            self.send_json(400, {"error": str(error)})

    def log_message(self, format, *args):
        print("%s - %s" % (self.address_string(), format % args))


def serve(csv_path, host, port):
    ForecastHandler.csv_path = str(Path(csv_path).resolve())
    server = ThreadingHTTPServer((host, port), ForecastHandler)
    print("Forecast API listening on http://%s:%d" % (host, port))
    server.serve_forever()


def main():
    parser = argparse.ArgumentParser(description="Forecast weekly GitHub commits")
    parser.add_argument("--csv", default=os.environ.get("COMMITS_CSV", "commits.csv"))
    parser.add_argument("--horizon", type=int, default=12)
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--host", default=os.environ.get("HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8080")))
    args = parser.parse_args()

    if args.serve:
        serve(args.csv, args.host, args.port)
    else:
        observations = read_commits(args.csv)
        print(json.dumps(forecast(observations, args.horizon), indent=2))


if __name__ == "__main__":
    main()
