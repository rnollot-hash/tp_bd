import os
from dataclasses import dataclass
from typing import List, Optional, Callable, Any

import psycopg2
import requests
from psycopg2.extras import RealDictCursor


@dataclass
class CheckResult:
    scope: str
    name: str
    status: str
    details: str


class DBLiveAuditor:
    def __init__(self):
        self.host = os.getenv("DB_HOST", "postgres")
        self.port = int(os.getenv("DB_PORT", "5432"))
        self.dbname = os.getenv("DB_NAME", "mobigreen_urban")
        self.user = os.getenv("DB_USER", "app_user")
        self.password = os.getenv("DB_PASSWORD", "")
        self.target_app_url = os.getenv("TARGET_APP_URL", "").strip()
        self.conn = None

    def _add(self, results: List[CheckResult], name: str, status: str, details: str):
        results.append(CheckResult("db_live", name, status, details))

    def _rollback_quietly(self):
        if self.conn:
            try:
                self.conn.rollback()
            except Exception:
                pass

    def connect(self, results: List[CheckResult]) -> bool:
        try:
            self.conn = psycopg2.connect(
                host=self.host,
                port=self.port,
                dbname=self.dbname,
                user=self.user,
                password=self.password,
                connect_timeout=5,
            )
            self.conn.autocommit = False
            self._add(results, "Connexion PostgreSQL", "OK", "Connexion réussie.")
            self._add(
                results,
                "Debug",
                "INFO",
                f"{self.port}, {self.host}, {self.user}, {'*' * max(4, len(self.password))}"
            )
            return True
        except Exception as e:
            self._add(results, "Connexion PostgreSQL", "CRITICAL", f"Connexion impossible: {e}")
            return False

    def q1(self, sql: str) -> Optional[dict]:
        if not self.conn:
            return None
        try:
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql)
                return cur.fetchone()
        except Exception:
            self._rollback_quietly()
            raise

    def qall(self, sql: str) -> List[dict]:
        if not self.conn:
            return []
        try:
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql)
                return cur.fetchall()
        except Exception:
            self._rollback_quietly()
            raise

    def safe_check(
        self,
        results: List[CheckResult],
        name: str,
        fn: Callable[[], Any],
        on_error_status: str = "ERROR",
        on_error_prefix: str = "",
    ):
        try:
            fn()
        except Exception as e:
            self._rollback_quietly()
            prefix = f"{on_error_prefix}: " if on_error_prefix else ""
            self._add(results, name, on_error_status, f"{prefix}{e}")

    def check_version(self, results: List[CheckResult]):
        def _impl():
            row = self.q1("SHOW server_version;")
            value = list(row.values())[0]
            self._add(results, "Version PostgreSQL", "INFO", f"Version détectée: {value}")

        self.safe_check(results, "Version PostgreSQL", _impl)

    def check_password_policy(self, results: List[CheckResult]):
        weak_values = {"admin", "password", "postgres", "mobigreen", "123456", "root", "app_pass"}

        if len(self.password) < 12 or self.password.lower() in weak_values:
            self._add(results, "Politique de mot de passe", "CRITICAL", "Mot de passe de connexion faible ou trivial.")
        else:
            self._add(results, "Politique de mot de passe", "OK", "Mot de passe de connexion non trivial.")

        def _impl():
            row = self.q1("SHOW password_encryption;")
            value = str(list(row.values())[0]).lower()
            if value == "scram-sha-256":
                self._add(results, "password_encryption", "OK", "SCRAM-SHA-256 est activé.")
            else:
                self._add(results, "password_encryption", "WARNING", f"Valeur actuelle: {value}")

        self.safe_check(results, "password_encryption", _impl)

    def check_logging(self, results: List[CheckResult]):
        checks = {
            "logging_collector": "on",
            "log_connections": "on",
            "log_disconnections": "on",
        }

        for setting, expected in checks.items():
            def _impl(setting=setting, expected=expected):
                row = self.q1(f"SHOW {setting};")
                value = str(list(row.values())[0]).lower()
                if value == expected:
                    self._add(results, setting, "OK", f"Valeur: {value}")
                else:
                    self._add(results, setting, "WARNING", f"Valeur actuelle: {value}, attendu: {expected}")

            self.safe_check(results, setting, _impl)

        def _check_pgaudit():
            row = self.q1("SHOW shared_preload_libraries;")
            value = str(list(row.values())[0])
            if "pgaudit" in value:
                self._add(results, "pgaudit", "OK", "pgaudit semble chargé.")
            else:
                self._add(results, "pgaudit", "WARNING", "pgaudit ne semble pas chargé.")

        self.safe_check(
            results,
            "pgaudit",
            _check_pgaudit,
            on_error_status="WARNING",
            on_error_prefix="Impossible de vérifier pgaudit avec ce rôle"
        )

    def check_access_security(self, results: List[CheckResult]):
        def _check_app_role():
            rows = self.qall("""
                SELECT rolname, rolsuper, rolcreaterole, rolcreatedb, rolreplication
                FROM pg_roles
                ORDER BY rolname;
            """)
            app_role = [r for r in rows if r["rolname"] == self.user]
            if not app_role:
                self._add(results, "Compte applicatif", "WARNING", f"Rôle {self.user} introuvable.")
                return

            role = app_role[0]
            if role["rolsuper"] or role["rolcreaterole"] or role["rolcreatedb"] or role["rolreplication"]:
                self._add(
                    results,
                    "Privilèges du compte applicatif",
                    "CRITICAL",
                    f"Le rôle {self.user} possède des privilèges administratifs excessifs."
                )
            else:
                self._add(
                    results,
                    "Privilèges du compte applicatif",
                    "OK",
                    f"Le rôle {self.user} ne possède pas de privilèges administratifs dangereux."
                )

        self.safe_check(results, "Privilèges du compte applicatif", _check_app_role)

        def _check_superusers():
            rows = self.qall("""
                SELECT rolname
                FROM pg_roles
                WHERE rolsuper = true
                ORDER BY rolname;
            """)
            names = [r["rolname"] for r in rows]
            if len(names) > 1:
                self._add(results, "Superusers", "WARNING", f"Plusieurs superusers détectés: {', '.join(names)}")
            else:
                self._add(results, "Superusers", "OK", f"Superuser(s): {', '.join(names)}")

        self.safe_check(results, "Superusers", _check_superusers)

        def _check_pg_hba():
            rows = self.qall("""
                SELECT type, database, user_name, address, auth_method, line_number
                FROM pg_hba_file_rules
                ORDER BY line_number;
            """)
            findings = []
            for r in rows:
                auth = str(r.get("auth_method", "")).lower()
                address = str(r.get("address", ""))

                if auth == "trust":
                    findings.append(
                        f"ligne {r.get('line_number')}: auth_method=trust ({r.get('type')} {r.get('database')} {r.get('user_name')} {address})"
                    )
                if address == "0.0.0.0/0" and auth in ("md5", "password", "trust"):
                    findings.append(
                        f"ligne {r.get('line_number')}: règle trop large ({auth})"
                    )

            if findings:
                self._add(results, "Règles pg_hba", "CRITICAL", " | ".join(findings))
            else:
                self._add(results, "Règles pg_hba", "OK", "Aucune règle critique détectée.")

        self.safe_check(
            results,
            "Règles pg_hba",
            _check_pg_hba,
            on_error_status="WARNING",
            on_error_prefix="Impossible de lire pg_hba_file_rules avec ce rôle"
        )

    def check_table_grants(self, results: List[CheckResult]):
        def _impl():
            rows = self.qall("""
                SELECT grantee, table_schema, table_name, privilege_type
                FROM information_schema.role_table_grants
                WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
                ORDER BY grantee, table_schema, table_name, privilege_type;
            """)
            if not rows:
                self._add(results, "Privilèges sur tables", "INFO", "Aucun grant utilisateur trouvé.")
                return

            suspicious = []
            for r in rows:
                if r["grantee"] == self.user and r["privilege_type"] in ("TRIGGER", "REFERENCES"):
                    suspicious.append(
                        f"{r['grantee']} sur {r['table_schema']}.{r['table_name']} -> {r['privilege_type']}"
                    )

            if suspicious:
                self._add(results, "Privilèges sur tables", "WARNING", " | ".join(suspicious))
            else:
                self._add(results, "Privilèges sur tables", "OK", "Pas de privilèges anormaux évidents sur les tables.")

        self.safe_check(results, "Privilèges sur tables", _impl)

    def check_sql_injection_defensive(self, results: List[CheckResult]):
        def _db_impl():
            with self.conn.cursor() as cur:
                payload = "' OR '1'='1"
                cur.execute("SELECT 1 WHERE %s = %s", (payload, payload))
                cur.fetchone()
                self._add(
                    results,
                    "Test injection SQL côté DB",
                    "OK",
                    "La requête de contrôle paramétrée fonctionne correctement."
                )

        self.safe_check(
            results,
            "Test injection SQL côté DB",
            _db_impl,
            on_error_status="WARNING",
            on_error_prefix="Erreur pendant le test défensif"
        )

        if not self.target_app_url:
            self._add(
                results,
                "Test injection SQL côté application",
                "INFO",
                "Aucun TARGET_APP_URL fourni, test applicatif ignoré."
            )
            return

        payloads = ["'", "\"", "' OR '1'='1", "'; SELECT 1; --"]
        suspicious_markers = [
            "syntax error",
            "postgresql",
            "psycopg2",
            "sqlstate",
            "unterminated quoted string",
            "database error",
        ]

        try:
            for payload in payloads:
                resp = requests.post(
                    self.target_app_url,
                    json={"email": payload, "password": payload},
                    timeout=5,
                )
                body = resp.text.lower()

                if any(marker in body for marker in suspicious_markers):
                    self._add(
                        results,
                        "Test injection SQL côté application",
                        "WARNING",
                        f"Réponse suspecte pour payload {payload!r}"
                    )
                    return

                if resp.status_code >= 500:
                    self._add(
                        results,
                        "Test injection SQL côté application",
                        "WARNING",
                        f"Erreur HTTP {resp.status_code} pour payload {payload!r}"
                    )
                    return

            self._add(
                results,
                "Test injection SQL côté application",
                "OK",
                "Aucun indice évident de fuite SQL côté application."
            )
        except Exception as e:
            self._add(
                results,
                "Test injection SQL côté application",
                "WARNING",
                f"Test impossible: {e}"
            )

    def run(self) -> List[CheckResult]:
        results: List[CheckResult] = []

        if not self.connect(results):
            return results

        self.check_version(results)
        self.check_password_policy(results)
        self.check_logging(results)
        self.check_access_security(results)
        self.check_table_grants(results)
        self.check_sql_injection_defensive(results)

        if self.conn:
            try:
                self.conn.close()
            except Exception:
                pass

        return results