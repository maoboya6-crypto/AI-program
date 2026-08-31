FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

# Python venv support (python3-venv/ensurepip) is not in the default base image;
# install it plus the minimal toolchain the agent needs (git, curl).
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        python3-venv \
        python3-pip \
        git \
        curl \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Ubuntu 24.04 ships a default non-root "ubuntu" user (UID 1000).
USER ubuntu
