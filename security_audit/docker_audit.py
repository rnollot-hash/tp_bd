import subprocess
from dataclasses import dataclass

@dataclass
class Result:
    name: str
    status: str
    details: str

results = []

def add(name, status, details):
    results.append(Result(name, status, details))
    print(f"[{status}] {name} - {details}")

def check_ports():
    try:
        out = subprocess.check_output(
            ["docker", "ps", "--format", "{{.Names}} {{.Ports}}"]
        ).decode()

        if "0.0.0.0:5432" in out:
            add("PostgreSQL port exposure", "CRITICAL", "5432 exposed to all interfaces")
        else:
            add("PostgreSQL port exposure", "OK", "Port restricted")

    except Exception as e:
        add("Docker access", "ERROR", str(e))


def check_images():
    out = subprocess.check_output(["docker", "images"]).decode()

    if ":latest" in out:
        add("Image versioning", "WARNING", "latest tag used")
    else:
        add("Image versioning", "OK", "Images pinned")


def check_volumes():
    out = subprocess.check_output(["docker", "volume", "ls"]).decode()
    add("Docker volumes", "INFO", out)


check_ports()
check_images()
check_volumes()

critical = sum(1 for r in results if r.status == "CRITICAL")

if critical > 0:
    exit(1)