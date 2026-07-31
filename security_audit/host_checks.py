import os
import re
from dataclasses import dataclass
from typing import List

import yaml


@dataclass
class CheckResult:
    scope: str
    name: str
    status: str   # OK / WARNING / CRITICAL / ERROR / INFO
    details: str


WEAK_VALUES = {
    "admin", "password", "postgres", "mobigreen", "123456", "root", "changeme"
}


def _load_compose(compose_path: str):
    if not os.path.exists(compose_path):
        raise FileNotFoundError(f"docker-compose introuvable: {compose_path}")
    with open(compose_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _extract_port_bindings(service_def) -> List[str]:
    ports = service_def.get("ports", []) or []
    out = []
    for p in ports:
        if isinstance(p, str):
            out.append(p.strip())
        elif isinstance(p, dict):
            published = str(p.get("published", ""))
            target = str(p.get("target", ""))
            host_ip = str(p.get("host_ip", ""))
            if host_ip:
                out.append(f"{host_ip}:{published}:{target}")
            else:
                out.append(f"{published}:{target}")
    return out


def _extract_env(service_def) -> dict:
    env = service_def.get("environment", {}) or {}
    if isinstance(env, list):
        env_dict = {}
        for item in env:
            if "=" in item:
                k, v = item.split("=", 1)
                env_dict[k] = v
        return env_dict
    return env


def _is_weak_secret(value: str) -> bool:
    if value is None:
        return False
    v = str(value).strip().strip('"').strip("'")
    if not v:
        return True
    if v.lower() in WEAK_VALUES:
        return True
    if len(v) < 12:
        return True
    return False


def run_host_checks(compose_path: str) -> List[CheckResult]:
    results: List[CheckResult] = []

    try:
        compose = _load_compose(compose_path)
    except Exception as e:
        return [CheckResult("host", "Lecture docker-compose", "ERROR", str(e))]

    services = compose.get("services", {}) or {}

    postgres = services.get("postgres", {})
    pgadmin = services.get("pgadmin", {})

    if not postgres:
        results.append(CheckResult("host", "Service postgres", "CRITICAL", "Service postgres absent."))
        return results

    postgres_ports = _extract_port_bindings(postgres)
    pgadmin_ports = _extract_port_bindings(pgadmin) if pgadmin else []

    if any(
    (p == "5432:5432") or (p.endswith(":5432:5432") and not p.startswith("127.0.0.1:"))
    for p in postgres_ports
    ):
        results.append(CheckResult(
            "host",
            "Exposition PostgreSQL",
            "CRITICAL",
            "PostgreSQL semble exposé au-delà de localhost."
        ))
    elif any(p.startswith("127.0.0.1:5432:5432") for p in postgres_ports):
        results.append(CheckResult(
            "host",
            "Exposition PostgreSQL",
            "OK",
            "PostgreSQL est limité à 127.0.0.1."
        ))
    else:
        results.append(CheckResult(
            "host",
            "Exposition PostgreSQL",
            "WARNING",
            f"Mapping PostgreSQL non standard: {postgres_ports or 'aucun'}"
        ))

    if pgadmin:
        if any(
        (p == "5050:80") or (p.endswith(":5050:80") and not p.startswith("127.0.0.1:"))
        for p in postgres_ports
        ):
            results.append(CheckResult(
                "host",
                "Exposition pgAdmin",
                "WARNING",
                "pgAdmin semble exposé au-delà de localhost."
            ))
        elif any(p.startswith("127.0.0.1:5050:80") for p in pgadmin_ports):
            results.append(CheckResult(
                "host",
                "Exposition pgAdmin",
                "OK",
                "pgAdmin est limité à 127.0.0.1."
            ))
        else:
            results.append(CheckResult(
                "host",
                "Exposition pgAdmin",
                "WARNING",
                f"Mapping pgAdmin non standard: {pgadmin_ports or 'aucun'}"
            ))

        image = str(pgadmin.get("image", ""))
        if image.endswith(":latest"):
            results.append(CheckResult(
                "host",
                "Version pgAdmin",
                "WARNING",
                "L'image pgAdmin utilise le tag latest."
            ))
        else:
            results.append(CheckResult(
                "host",
                "Version pgAdmin",
                "OK",
                f"Image pgAdmin épinglée: {image}"
            ))

    postgres_env = _extract_env(postgres)
    pgadmin_env = _extract_env(pgadmin) if pgadmin else {}

    postgres_pwd = postgres_env.get("POSTGRES_PASSWORD")
    pgadmin_pwd = pgadmin_env.get("PGADMIN_DEFAULT_PASSWORD")

    if postgres_pwd and not str(postgres_pwd).startswith("${"):
        if _is_weak_secret(postgres_pwd):
            results.append(CheckResult(
                "host",
                "POSTGRES_PASSWORD",
                "CRITICAL",
                "Mot de passe PostgreSQL en clair et faible dans docker-compose."
            ))
        else:
            results.append(CheckResult(
                "host",
                "POSTGRES_PASSWORD",
                "WARNING",
                "Mot de passe PostgreSQL en clair dans docker-compose."
            ))
    else:
        results.append(CheckResult(
            "host",
            "POSTGRES_PASSWORD",
            "OK",
            "POSTGRES_PASSWORD n'est pas codé en dur dans docker-compose."
        ))

    if pgadmin and pgadmin_pwd and not str(pgadmin_pwd).startswith("${"):
        if _is_weak_secret(pgadmin_pwd):
            results.append(CheckResult(
                "host",
                "PGADMIN_DEFAULT_PASSWORD",
                "CRITICAL",
                "Mot de passe pgAdmin en clair et faible dans docker-compose."
            ))
        else:
            results.append(CheckResult(
                "host",
                "PGADMIN_DEFAULT_PASSWORD",
                "WARNING",
                "Mot de passe pgAdmin en clair dans docker-compose."
            ))
    elif pgadmin:
        results.append(CheckResult(
            "host",
            "PGADMIN_DEFAULT_PASSWORD",
            "OK",
            "PGADMIN_DEFAULT_PASSWORD n'est pas codé en dur dans docker-compose."
        ))

    build_value = postgres.get("build")
    image_value = postgres.get("image")
    if build_value and not image_value:
        results.append(CheckResult(
            "host",
            "Traçabilité image PostgreSQL",
            "INFO",
            "Service postgres construit localement via build."
        ))
    elif image_value:
        results.append(CheckResult(
            "host",
            "Traçabilité image PostgreSQL",
            "INFO",
            f"Image postgres déclarée: {image_value}"
        ))

    volumes = postgres.get("volumes", []) or []
    if not any("/docker-entrypoint-initdb.d" in str(v) for v in volumes):
        results.append(CheckResult(
            "host",
            "Scripts init DB",
            "WARNING",
            "Aucun volume initdb détecté."
        ))
    else:
        results.append(CheckResult(
            "host",
            "Scripts init DB",
            "OK",
            "Volume initdb détecté."
        ))

    return results