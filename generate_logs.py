"""
Log File Generator
Generates large web server log files for testing log analyzers.
"""

import random
from datetime import datetime, timedelta

OUTPUT_FILE = "large_sample.log"
TOTAL_LINES = 10000   # Change this to 50000, 100000, etc.

IPS = [
    "192.168.1.1", "192.168.1.2", "192.168.1.3",
    "10.0.0.1", "10.0.0.2", "172.16.0.1"
]

METHODS = ["GET", "POST", "PUT", "DELETE"]
ENDPOINTS = [
    "/", "/login", "/logout", "/dashboard",
    "/api/users", "/api/orders", "/health",
    "/products", "/checkout"
]

STATUS_CODES = [200, 201, 400, 401, 403, 404, 500, 502, 503]

def random_timestamp(start):
    delta = timedelta(seconds=random.randint(0, 86400))
    return (start + delta).strftime("%d/%b/%Y:%H:%M:%S +0000")

def generate_log_line():
    # 5% chance of malformed line
    if random.random() < 0.05:
        return "THIS_IS_A_CORRUPTED_LOG_LINE"

    ip = random.choice(IPS)
    method = random.choice(METHODS)
    endpoint = random.choice(ENDPOINTS)
    status = random.choice(STATUS_CODES)
    size = random.randint(0, 5000)

    timestamp = random_timestamp(datetime.utcnow())

    return (
        f'{ip} - - [{timestamp}] '
        f'"{method} {endpoint} HTTP/1.1" {status} {size}'
    )

def main():
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for _ in range(TOTAL_LINES):
            f.write(generate_log_line() + "\n")

    print(f"✅ Generated {TOTAL_LINES} log lines in '{OUTPUT_FILE}'")

if __name__ == "__main__":
    main()
