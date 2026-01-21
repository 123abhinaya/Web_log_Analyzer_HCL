import streamlit as st
import re
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter

# =====================
# PAGE CONFIG
# =====================
st.set_page_config(
    page_title="IT Operations Log Analyzer",
    layout="wide"
)

st.title("Log File Analyzer")

# =====================
# REGEX PATTERN
# =====================
LOG_PATTERN = re.compile(
    r'(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+'
    r'(?P<ip>\d+\.\d+\.\d+\.\d+)\s+'
    r'(?P<method>GET|POST|PUT|DELETE)\s+'
    r'(?P<endpoint>\S+)\s+'
    r'(?P<status>\d{3})'
)

# =====================
# FILE UPLOAD
# =====================
uploaded_file = st.file_uploader(
    "📤 Upload Server Log File",
    type=["log", "txt"]
)

if uploaded_file:
    # =====================
    # INITIALIZE VARIABLES
    # =====================
    total_requests = 0
    invalid_count = 0
    error_counter = Counter()
    ip_error_counter = Counter()
    parsed_data = []

    # =====================
    # PROCESS FILE
    # =====================
    for line in uploaded_file:
        total_requests += 1
        line = line.decode("utf-8").strip()

        match = LOG_PATTERN.match(line)

        if match:
            data = match.groupdict()
            status = int(data["status"])

            parsed_data.append(data)

            if status >= 400:
                error_counter[status] += 1
                ip_error_counter[data["ip"]] += 1
        else:
            invalid_count += 1

    # =====================
    # DATAFRAME
    # =====================
    df = pd.DataFrame(parsed_data)

    total_errors = sum(error_counter.values())

    # =====================
    # KPI METRICS
    # =====================
    st.subheader("📊 Key Metrics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Requests", total_requests)
    col2.metric("Total Errors", total_errors)
    col3.metric("Invalid Logs", invalid_count)
    col4.metric("Unique IPs", df["ip"].nunique() if not df.empty else 0)

    st.divider()

    # =====================
    # ERROR DISTRIBUTION
    # =====================
    st.subheader("📈 HTTP Error Distribution")

    if error_counter:
        error_df = pd.DataFrame(
            error_counter.items(),
            columns=["Error Code", "Count"]
        )

        fig = plt.figure()
        plt.bar(error_df["Error Code"].astype(str), error_df["Count"])
        plt.xlabel("HTTP Error Code")
        plt.ylabel("Frequency")
        plt.title("HTTP Error Distribution")
        st.pyplot(fig)
    else:
        st.info("No HTTP errors found in the log file.")

    st.divider()

    # =====================
    # TOP ERROR IPs
    # =====================
    st.subheader("🔥 Top 5 IPs Generating Errors")

    if ip_error_counter:
        top_ips = ip_error_counter.most_common(5)
        top_ip_df = pd.DataFrame(top_ips, columns=["IP Address", "Error Count"])
        st.table(top_ip_df)
    else:
        st.info("No error-generating IPs found.")

    st.divider()

    # =====================
    # LOG PREVIEW
    # =====================
    st.subheader("📄 Parsed Log Preview (First 100 Rows)")

    if not df.empty:
        st.dataframe(df.head(100))
    else:
        st.warning("No valid log entries to display.")

else:
    st.info("Please upload a log file to start analysis.")
