import logging
import platform
import subprocess


logger = logging.getLogger(__name__)


def run_ping(target):
    """Run a bounded ping command without invoking a shell."""
    system = platform.system().lower()

    if system == "windows":
        command = ["ping", "-n", "4", "-w", "2000", target]
    else:
        command = ["ping", "-c", "4", "-W", "2", target]

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            shell=False,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "command": " ".join(command),
            "output": "La commande ping a depasse le delai maximal autorise.",
        }
    except OSError:
        logger.exception("Unable to execute ping command")
        return {
            "ok": False,
            "command": " ".join(command),
            "output": "Impossible d'executer la commande ping sur ce serveur.",
        }

    output = completed.stdout or completed.stderr or "Aucune sortie retournee par ping."
    return {
        "ok": completed.returncode == 0,
        "command": " ".join(command),
        "output": output,
    }
