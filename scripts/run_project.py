#!/usr/bin/env python
"""Convenience runner to spin up the full local stack.

Usage (from repository root):
    python scripts/run_project.py

Flags allow customising host/port, skipping DB init, and enabling/disabling the
scheduled daily workflow. See ``python scripts/run_project.py --help`` for a
complete list of options.
"""

from __future__ import annotations

import argparse
import logging
import os
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

from dotenv import load_dotenv
import uvicorn

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PORT = int(os.getenv("PORT", "8000"))


def configure_logging(verbose: bool) -> logging.Logger:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    return logging.getLogger("runner")


def ensure_pythonpath() -> None:
    root_str = str(PROJECT_ROOT)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)


def run_init_db(logger: logging.Logger) -> None:
    script = PROJECT_ROOT / "scripts" / "init_db.py"
    logger.info("Preparing database via %s", script)
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=PROJECT_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        logger.error("Database initialisation failed (exit code %s)", result.returncode)
        if result.stdout:
            logger.error("stdout:\n%s", result.stdout.strip())
        if result.stderr:
            logger.error("stderr:\n%s", result.stderr.strip())
        raise SystemExit(result.returncode)
    if result.stdout.strip():
        logger.debug(result.stdout.strip())
    if result.stderr.strip():
        logger.debug(result.stderr.strip())
    logger.info("Database ready.")


def run_daily_workflow(logger: logging.Logger) -> None:
    # Delayed imports so the environment is loaded first.
    from app.services.sync import run_sync
    from app.services.scheduler import schedule_messages
    from app.services.sender import send_today

    logger.info("Running daily automation tasks (sync, schedule, send)...")
    start = time.perf_counter()
    try:
        run_sync()
        schedule_messages()
        send_today()
    except Exception:  # noqa: BLE001 - broad to ensure loop continues
        logger.exception("Daily automation tasks failed")
    else:
        logger.info("Daily automation tasks completed in %.2fs", time.perf_counter() - start)


def start_daily_loop(
    logger: logging.Logger,
    interval_hours: float,
    delay_minutes: float,
) -> tuple[threading.Event, threading.Thread]:
    stop_event = threading.Event()
    interval_seconds = max(interval_hours * 3600, 60.0)
    delay_seconds = max(delay_minutes * 60, 0.0)

    def worker() -> None:
        if delay_seconds > 0:
            target = datetime.now() + timedelta(seconds=delay_seconds)
            logger.info(
                "First daily workflow scheduled for %s (in %s minutes)",
                target.strftime("%Y-%m-%d %H:%M:%S"),
                f"{delay_seconds / 60:.1f}",
            )
            if stop_event.wait(delay_seconds):
                return
        while not stop_event.is_set():
            run_daily_workflow(logger)
            if stop_event.wait(interval_seconds):
                break

    thread = threading.Thread(target=worker, name="daily-runner", daemon=True)
    thread.start()
    return stop_event, thread


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the full Wirestorm Renewals stack")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind the API server (default: 127.0.0.1)")
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"Port for the API server (default: {DEFAULT_PORT})",
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable autoreload (useful for development)",
    )
    parser.add_argument(
        "--log-level",
        default="info",
        choices=["critical", "error", "warning", "info", "debug", "trace"],
        help="Log level for the API server",
    )
    parser.add_argument(
        "--skip-init",
        action="store_true",
        help="Skip database initialisation step",
    )
    parser.add_argument(
        "--skip-daily",
        action="store_true",
        help="Disable the recurring daily automation worker",
    )
    parser.add_argument(
        "--daily-interval-hours",
        type=float,
        default=24.0,
        help="Interval between daily automation runs (hours, default: 24)",
    )
    parser.add_argument(
        "--daily-delay-minutes",
        type=float,
        default=0.0,
        help="Delay before the first daily automation run (minutes, default: 0)",
    )
    parser.add_argument(
        "--run-daily-now",
        action="store_true",
        help="Execute the daily automation workflow once before starting the server",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logs for the runner script",
    )
    parser.add_argument(
        "--auto-exit-seconds",
        type=float,
        default=0.0,
        help="Automatically stop the API server after N seconds (useful for CI/smoke tests)",
    )
    return parser.parse_args()


def run_server(args: argparse.Namespace, logger: logging.Logger) -> None:
    if args.auto_exit_seconds > 0:
        if args.reload:
            logger.warning("--auto-exit-seconds is incompatible with --reload; autoreload disabled for this run")
        config = uvicorn.Config(
            "app.main:app",
            host=args.host,
            port=args.port,
            log_level=args.log_level,
            reload=False,
        )
        server = uvicorn.Server(config)

        def trigger_stop() -> None:
            logger.info("Auto shutdown scheduled in %.1fs", args.auto_exit_seconds)
            time.sleep(args.auto_exit_seconds)
            logger.info("Auto shutdown triggered.")
            server.should_exit = True

        threading.Thread(target=trigger_stop, name="auto-exit", daemon=True).start()
        server.run()
        return

    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        log_level=args.log_level,
        reload=args.reload,
    )


def main() -> None:
    args = parse_args()

    logger = configure_logging(args.verbose)
    ensure_pythonpath()

    if Path.cwd() != PROJECT_ROOT:
        os.chdir(PROJECT_ROOT)
        logger.debug("Changed working directory to %s", PROJECT_ROOT)

    env_path = PROJECT_ROOT / ".env"
    if env_path.exists():
        load_dotenv(env_path)
        logger.info("Loaded environment variables from %s", env_path)
    else:
        logger.warning("No .env file found at %s", env_path)

    if not args.skip_init:
        run_init_db(logger)

    if args.run_daily_now and args.skip_daily:
        logger.warning("--run-daily-now ignored because --skip-daily is set")
    elif args.run_daily_now:
        run_daily_workflow(logger)

    stopper: threading.Event | None = None
    worker_thread: threading.Thread | None = None
    if not args.skip_daily:
        stopper, worker_thread = start_daily_loop(
            logger,
            interval_hours=args.daily_interval_hours,
            delay_minutes=args.daily_delay_minutes,
        )

    try:
        logger.info("Starting API server on %s:%s", args.host, args.port)
        run_server(args, logger)
    except KeyboardInterrupt:
        logger.info("Received interrupt, shutting down...")
    finally:
        if stopper:
            stopper.set()
        if worker_thread:
            worker_thread.join(timeout=10)
        logger.info("Runner stopped.")


if __name__ == "__main__":
    main()
