FROM postgres:15

RUN apt-get update -yqq && \
    apt-get install -yqq --no-install-recommends postgresql-15-pgaudit bash-completion && \
    rm -rf /var/lib/apt/lists/*
    
CMD ["postgres", "-c", "shared_preload_libraries=pgaudit"]