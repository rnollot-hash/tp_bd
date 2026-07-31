import os
import sys
from collections import Counter

from host_checks import run_host_checks
from db_live_checks import DBLiveAuditor


def print_results(results):
    for r in results:
        print(f"[{r.status}] [{r.scope}] {r.name} - {r.details}")


def main():
    compose_path = os.getenv("AUDIT_COMPOSE_FILE", "/workspace/docker-compose.yml")
    max_critical = int(os.getenv("MAX_CRITICAL", "1"))
    max_warning = int(os.getenv("MAX_WARNING", "4"))

    print("\n=== SECURITY AUDIT START ===\n")

    host_results = run_host_checks(compose_path)
    db_results = DBLiveAuditor().run()

    all_results = host_results + db_results
    print_results(all_results)

    counter = Counter(r.status for r in all_results)
    critical = counter.get("CRITICAL", 0)
    warning = counter.get("WARNING", 0)
    error = counter.get("ERROR", 0)

    print("\n=== SUMMARY ===")
    print(f"CRITICAL: {critical}")
    print(f"WARNING : {warning}")
    print(f"ERROR   : {error}")
    print(f"MAX_CRITICAL autorisé: {max_critical}")
    print(f"MAX_WARNING autorisé : {max_warning}")

    # Les ERROR sont traitées comme critiques pour l'exit code
    if critical + error >= max_critical or warning > max_warning:
        print("\nAudit FAILED: seuil dépassé.")
        sys.exit(1)

    print("\nAudit PASSED.")
    sys.exit(0)


if __name__ == "__main__":
    main()