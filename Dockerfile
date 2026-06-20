FROM python:3.10-slim

# Install Java 21 (Required for Apache Spark) and PostgreSQL client
RUN apt-get update && \
    apt-get install -y openjdk-21-jdk-headless postgresql-client curl && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Set Java Environment Variables
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH=$PATH:$JAVA_HOME/bin

# Set Working Directory inside container
WORKDIR /opt/workspace

# Install Python dependencies
COPY requirements.txt .
# Upgrade pip tooling first to avoid installer/hash issues, then install requirements
RUN pip install --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt

# Keep container running continuously
CMD ["tail", "-f", "/dev/null"]