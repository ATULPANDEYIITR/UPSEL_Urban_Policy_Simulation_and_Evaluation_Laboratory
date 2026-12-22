"""Compatibility entry point for running UPSEL without installation."""

from upsel.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
