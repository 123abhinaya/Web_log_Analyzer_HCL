"""
Web Server Log Analyzer (Single File Version)
--------------------------------------------
• Generates large log files automatically
• Analyzes logs line-by-line (memory efficient)
• Handles corrupted lines safely
• Production-ready & scalable
"""

import re
import json
import random
import logging
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timedelta

# ============================================================
# LOG GENERATOR (FOR LARGE DATA TESTING)
# ============================================================

def generate_large_log_file(
    filename="large_sample.log",
    total_lines=10000
):
    """
    Generates a large Apache-style log file automatically.
    """
    ips = ["192.168.1.1", "10.0.0.1", "172.16.0.1", "192.168.1.10"]
    methods = ["GET", "POST", "PUT", "DELETE"]
    endpoints = ["/", "/login", "/products", "/checkout", "/api/data", "/health"]
    status_codes = [200, 201, 400, 401, 403, 404, 500, 502, 503]

    start_time = datetime.utcnow()

    with open(filename, "w", encoding="utf-8") as f:
        for i in range(total_lines):
            # 5% corrupted lines
            if random.random() < 0.05:
                f.write("CORRUPTED_LOG_LINE\n")
                continue

            ip = random.choice(ips)
            method = random.choice(methods)
            endpoint = random.choice(endpoints)
            status = random.choice(status_codes)
            size = random.randint(0, 5000)

            timestamp = (start_time + timedelta(seconds=i)).strftime(
                "%d/%b/%Y:%H:%M:%S +0000"
            )

            log_line = (
                f'{ip} - - [{timestamp}] '
                f'"{method} {endpoint} HTTP/1.1" {status} {size}'
            )

            f.write(log_line + "\n")

    print(f"✅ Generated {total_lines} log lines in '{filename}'")


# ============================================================
# LOG ANALYZER
# ============================================================

class LogAnalyzer:
    """
    Optimized Web Server Log Analyzer for LARGE DATA
    """

    LOG_PATTERN = re.compile(
        r'(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>[^\]]+)\] '
        r'"(?P<method>\S+) (?P<endpoint>\S+) HTTP/\d\.\d" '
        r'(?P<status>\d+) (?P<size>\d+|-)'
    )

    MAX_ERRORS_TO_STORE = 1000

    def __init__(self, progress_interval=50000, log_level="WARNING"):
        self.progress_interval = progress_interval
        self._reset_stats()
        self._setup_logging(log_level)
        self.logger = logging.getLogger(__name__)

    def _setup_logging(self, level):
        logging.basicConfig(
            level=getattr(logging, level),
            format="%(asctime)s - %(levelname)s - %(message)s",
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler("log_analyzer.log")
            ]
        )

    def _reset_stats(self):
        self.total_lines = 0
        self.successful_lines = 0
        self.error_lines = 0
        self.server_errors = 0
        self.status_counts = defaultdict(int)
        self.errors = []
        self.dropped_errors = 0
        self.start_time = None
        self.end_time = None

    def parse_line(self, line):
        match = self.LOG_PATTERN.match(line)
        if not match:
            raise ValueError("Invalid log format")

        data = match.groupdict()
        status = int(data["status"])
        size = 0 if data["size"] == "-" else int(data["size"])

        return {
            "ip": data["ip"],
            "method": data["method"],
            "endpoint": data["endpoint"],
            "status": status,
            "size": size
        }

    def analyze(self, logfile):
        path = Path(logfile)
        if not path.exists():
            raise FileNotFoundError(logfile)

        self._reset_stats()
        self.start_time = datetime.utcnow()

        self.logger.warning(f"Starting analysis: {logfile}")

        with open(logfile, "r", encoding="utf-8", errors="replace") as f:
            for line_no, line in enumerate(f, start=1):
                self.total_lines += 1
                line = line.strip()

                try:
                    parsed = self.parse_line(line)
                    self.successful_lines += 1
                    self.status_counts[parsed["status"]] += 1

                    if parsed["status"] >= 500:
                        self.server_errors += 1

                except Exception as e:
                    self.error_lines += 1
                    if len(self.errors) < self.MAX_ERRORS_TO_STORE:
                        self.errors.append({
                            "line": line_no,
                            "error": str(e),
                            "preview": line[:100]
                        })
                    else:
                        self.dropped_errors += 1

                if self.total_lines % self.progress_interval == 0:
                    self.logger.warning(
                        f"Processed {self.total_lines:,} lines | "
                        f"OK={self.successful_lines:,} | ERR={self.error_lines:,}"
                    )

        self.end_time = datetime.utcnow()
        self._log_summary()
        return self._results()

    def _log_summary(self):
        duration = (self.end_time - self.start_time).total_seconds()
        self.logger.warning("=" * 50)
        self.logger.warning("ANALYSIS COMPLETE")
        self.logger.warning(f"Lines processed: {self.total_lines:,}")
        self.logger.warning(f"Successful: {self.successful_lines:,}")
        self.logger.warning(f"Errors: {self.error_lines:,}")
        self.logger.warning(f"Server errors: {self.server_errors:,}")
        self.logger.warning(f"Time taken: {duration:.2f}s")
        self.logger.warning("=" * 50)

    def _results(self):
        return {
            "statistics": {
                "total_requests": self.successful_lines,
                "server_errors": self.server_errors,
                **{f"status_{k}": v for k, v in self.status_counts.items()}
            },
            "errors": self.errors,
            "summary": {
                "lines_processed": self.total_lines,
                "successful_lines": self.successful_lines,
                "error_lines": self.error_lines,
                "stored_errors": len(self.errors),
                "dropped_errors": self.dropped_errors,
                "processing_seconds": (
                    self.end_time - self.start_time
                ).total_seconds()
            }
        }

    def save_results(self, results, filename="results.json"):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
        self.logger.warning(f"Results saved to {filename}")


# ============================================================
# MAIN EXECUTION
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("WEB SERVER LOG ANALYZER (SINGLE FILE)")
    print("=" * 60)

    # STEP 1: Generate large log file
    generate_large_log_file(
        filename="large_sample.log",
        total_lines=10000   # increase to 100000 / 1000000 if needed
    )

    # STEP 2: Analyze generated log file
    analyzer = LogAnalyzer(
        progress_interval=2000,
        log_level="WARNING"
    )

    results = analyzer.analyze("large_sample.log")

    # STEP 3: Save results
    analyzer.save_results(results, "analysis_results.json")

    print("✔ Analysis completed successfully")
    print("✔ Output saved to analysis_results.json")
