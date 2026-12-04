import os
import subprocess
import sys


def main():
    required_variables = (
        "DJANGO_SECRET_KEY",
        "DJANGO_DEBUG",
        "DJANGO_ALLOWED_HOSTS",
        "DJANGO_CSRF_TRUSTED_ORIGINS",
        "DJANGO_SUPERUSER_USERNAME",
        "DJANGO_SUPERUSER_PASSWORD",
    )
    missing_variables = [
        name for name in required_variables if not os.environ.get(name)
    ]
    if not os.environ.get("DATABASE_URL") and not os.environ.get(
        "DATABASE_POSTGRES_URL"
    ):
        missing_variables.insert(0, "DATABASE_URL or DATABASE_POSTGRES_URL")
    if missing_variables:
        raise RuntimeError(
            "Set these Vercel environment variables before deploying: "
            + ", ".join(missing_variables)
        )
    if os.environ["DJANGO_DEBUG"].lower() in {"1", "true", "yes", "on"}:
        raise RuntimeError("Set DJANGO_DEBUG to false for deployment.")

    for command in (
        ("migrate", "--noinput"),
        ("seed_demo",),
        ("create_deploy_superuser",),
    ):
        subprocess.run(
            [sys.executable, "manage.py", *command],
            check=True,
        )


if __name__ == "__main__":
    main()
