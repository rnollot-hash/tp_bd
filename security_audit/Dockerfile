FROM python:3.12

RUN apt-get update && apt-get install -y \
    procps \
    iproute2 \
    passwd \
    login \
    libpam-modules \
    openssh-server \
    sudo \
    findutils \
    grep \
    coreutils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .
COPY host_checks.py .
COPY db_live_checks.py .

COPY host_security_audit.sh /audit/host_security_audit.sh
COPY entrypoint.sh /audit/entrypoint.sh

RUN chmod +x /audit/host_security_audit.sh
RUN chmod +x /audit/entrypoint.sh

CMD ["bash", "/audit/entrypoint.sh"]