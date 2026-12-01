"""Backward-compatible entry point for create_admin."""
from scripts.create_admin import *  # noqa: F401,F403

if __name__ == "__main__":
    from scripts.create_admin import main
    main()
