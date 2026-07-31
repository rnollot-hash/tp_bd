FROM postgres:15

RUN apt-get update && \
    apt-get install -y borgbackup && \
    rm -rf /var/lib/apt/lists/*

COPY backup.sh /backup.sh
RUN chmod +x /backup.sh

CMD ["/backup.sh"]