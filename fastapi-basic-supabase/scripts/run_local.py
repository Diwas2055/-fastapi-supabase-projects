#!/usr/bin/env python3
"""
Run the application locally for development.
This script starts Supabase with Docker and runs the FastAPI app locally.
"""

import asyncio
import subprocess
import sys
from pathlib import Path
import time
import signal

# Add the project root to the path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from loguru import logger


def run_command_async(command, cwd=None):
    """Run a command asynchronously."""
    return subprocess.Popen(
        command,
        shell=True,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def run_command(command, cwd=None):
    """Run a shell command and return the result."""
    try:
        result = subprocess.run(
            command, shell=True, check=True, capture_output=True, text=True, cwd=cwd
        )
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr


def start_supabase_services():
    """Start only the Supabase services with Docker."""
    logger.info("Starting Supabase services...")

    services = [
        "supabase-db",
        "supabase-kong",
        "supabase-auth",
        "supabase-rest",
        "supabase-realtime",
        "supabase-storage",
        "supabase-imgproxy",
        "supabase-inbucket",
        "redis",
    ]

    success, output = run_command(f"docker-compose up -d {' '.join(services)}")
    if not success:
        logger.error(f"Failed to start Supabase services: {output}")
        return False

    logger.info("Supabase services started successfully!")
    return True


def wait_for_services():
    """Wait for services to be ready."""
    logger.info("Waiting for services to be ready...")
    time.sleep(15)  # Give services time to start

    # Check if services are responding
    import httpx

    services_to_check = [
        ("Supabase API", "http://localhost:54321/rest/v1/"),
        ("Redis", None),  # Redis doesn't have HTTP endpoint
    ]

    for service_name, url in services_to_check:
        if url:
            max_retries = 10
            for i in range(max_retries):
                try:
                    response = httpx.get(url, timeout=5.0)
                    if response.status_code == 200:
                        logger.info(f"{service_name} is ready!")
                        break
                except Exception:
                    logger.info(
                        f"Waiting for {service_name}... (attempt {i+1}/{max_retries})"
                    )
                    time.sleep(3)
            else:
                logger.error(f"{service_name} is not responding")
                return False

    return True


def setup_database():
    """Run database setup."""
    logger.info("Setting up database...")

    success, output = run_command("python scripts/init_db.py --with-data")
    if not success:
        logger.error(f"Failed to setup database: {output}")
        return False

    logger.info("Database setup completed!")
    return True


def start_local_app():
    """Start the FastAPI application locally."""
    logger.info("Starting FastAPI application locally...")

    # Start the main application
    app_process = run_command_async(
        "uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
    )

    # Start the worker
    worker_process = run_command_async("dramatiq app.workers.tasks")

    return app_process, worker_process


def show_info():
    """Show information about the running services."""
    logger.info("🎉 Local development environment is ready!")
    print("\n" + "=" * 60)
    print("📋 SERVICE INFORMATION")
    print("=" * 60)
    print("🚀 FastAPI Application:     http://localhost:8000")
    print("📚 API Documentation:       http://localhost:8000/docs")
    print("🔍 GraphQL Playground:      http://localhost:8000/graphql")
    print("🏥 Health Check:            http://localhost:8000/api/v1/health")
    print("\n🔧 SUPABASE SERVICES")
    print("-" * 60)
    print("🌐 Supabase API:            http://localhost:54321")
    print("🗄️  Database:                localhost:54322")
    print("📧 Email Testing (Inbucket): http://localhost:54324")
    print("📊 Redis:                   localhost:6379")
    print("\n🔑 TEST ACCOUNTS")
    print("-" * 60)
    print("👑 Admin:      admin@example.com")
    print("👤 User:       user@example.com")
    print("🛡️  Moderator:  moderator@example.com")
    print("\n💡 COMMANDS")
    print("-" * 60)
    print("🛑 Stop: Press Ctrl+C")
    print("🔄 Restart Supabase: docker-compose restart")
    print("📋 View Supabase logs: docker-compose logs -f")
    print("=" * 60)


def cleanup(app_process, worker_process):
    """Clean up processes."""
    logger.info("Cleaning up...")

    if app_process:
        app_process.terminate()
        app_process.wait()

    if worker_process:
        worker_process.terminate()
        worker_process.wait()

    logger.info("Cleanup completed!")


def main():
    """Main function."""
    logger.info("🚀 Starting local development environment...")

    # Check if .env file exists
    if not Path(".env").exists():
        logger.error(
            ".env file not found! Please copy .env.example to .env and configure it."
        )
        sys.exit(1)

    app_process = None
    worker_process = None

    try:
        # Start Supabase services
        if not start_supabase_services():
            sys.exit(1)

        # Wait for services
        if not wait_for_services():
            sys.exit(1)

        # Setup database
        if not setup_database():
            sys.exit(1)

        # Start local application
        app_process, worker_process = start_local_app()

        # Show info
        show_info()

        # Wait for interrupt
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Received interrupt signal...")

    except Exception as e:
        logger.error(f"Error: {e}")

    finally:
        cleanup(app_process, worker_process)


if __name__ == "__main__":
    main()
