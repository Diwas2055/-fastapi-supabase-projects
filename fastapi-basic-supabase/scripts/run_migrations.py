#!/usr/bin/env python3
"""
Run database migrations using Alembic.
"""

import subprocess
import sys
from pathlib import Path

# Add the project root to the path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from app.config import settings


def run_command(command):
    """Run a shell command and return the result."""
    try:
        result = subprocess.run(
            command, shell=True, check=True, capture_output=True, text=True
        )
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}")
        print(f"Error output: {e.stderr}")
        return False


def main():
    """Main migration function."""
    if len(sys.argv) < 2:
        print("Usage: python run_migrations.py <command>")
        print("Commands:")
        print("  init     - Initialize Alembic")
        print("  generate - Generate a new migration")
        print("  upgrade  - Run migrations")
        print("  downgrade - Rollback migrations")
        print("  current  - Show current revision")
        print("  history  - Show migration history")
        sys.exit(1)

    command = sys.argv[1]

    # Set database URL environment variable
    import os

    os.environ["DATABASE_URL"] = settings.database_url

    if command == "init":
        print("Initializing Alembic...")
        run_command("alembic init alembic")

    elif command == "generate":
        if len(sys.argv) < 3:
            print("Usage: python run_migrations.py generate <message>")
            sys.exit(1)
        message = sys.argv[2]
        print(f"Generating migration: {message}")
        run_command(f'alembic revision --autogenerate -m "{message}"')

    elif command == "upgrade":
        revision = "head"
        if len(sys.argv) > 2:
            revision = sys.argv[2]
        print(f"Upgrading to revision: {revision}")
        run_command(f"alembic upgrade {revision}")

    elif command == "downgrade":
        revision = "-1"
        if len(sys.argv) > 2:
            revision = sys.argv[2]
        print(f"Downgrading to revision: {revision}")
        run_command(f"alembic downgrade {revision}")

    elif command == "current":
        print("Current revision:")
        run_command("alembic current")

    elif command == "history":
        print("Migration history:")
        run_command("alembic history")

    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
