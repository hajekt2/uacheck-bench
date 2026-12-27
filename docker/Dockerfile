# Every checker in one image, each at a fixed version with a checked SHA-256.
# The benchmark runs it without a network.
FROM debian:trixie-20261218-slim

RUN apt-get update \
  && apt-get install -y --no-install-recommends ca-certificates curl unzip xz-utils python3 python3-venv openjdk-21-jre-headless \
  && rm -rf /var/lib/apt/lists/*

COPY docker/tools.json docker/auto-install.xml docker/install.py /setup/
RUN python3 /setup/install.py
COPY docker/tools.json /bench/docker/tools.json
COPY bench /bench/bench
WORKDIR /bench
