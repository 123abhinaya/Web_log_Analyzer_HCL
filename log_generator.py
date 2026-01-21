import random
from datetime import datetime, timedelta

NUM_LINES = 50000
OUTPUT_FILE = "server.log"

ips = [f"192.168.1.{i}" for i in range(1, 255)]
methods = ["GET", "POST", "PUT", "DELETE"]
endpoints = ["/login", "/logout", "/dashboard", "/api/data", "/index.html"]
status_codes = [200, 200, 200, 404, 403, 500]

start_time = datetime.now()

with open(OUTPUT_FILE, "w") as f:
    for i in range(NUM_LINES):
        # Introduce corrupted lines
        if random.random() < 0.03:
            f.write("CORRUPTED LOG ENTRY ###\n")
            continue

        timestamp = start_time + timedelta(seconds=i)
        ip = random.choice(ips)
        method = random.choice(methods)
        endpoint = random.choice(endpoints)
        status = random.choice(status_codes)

        log_line = f"{timestamp.strftime('%Y-%m-%d %H:%M:%S')} {ip} {method} {endpoint} {status}\n"
        f.write(log_line)

print("✅ 50,000+ log lines generated successfully")
