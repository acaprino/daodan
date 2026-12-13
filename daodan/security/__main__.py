"""Run the catalog independently of the application CLI."""
from daodan.security.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
