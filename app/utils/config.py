"""
Configuration Module
====================

This module loads environment variables for optional local services such as
PostgreSQL. The analytical pipeline can run without a database connection.

Author: TFM_LeadScoring Team
Date: 2024
"""

import os
from pathlib import Path

from dotenv import load_dotenv


class Config:
    """Load and validate environment-based project configuration."""

    def __init__(self, env_file: str | Path = ".env") -> None:
        """
        Initialize configuration by loading environment variables.

        Args:
            env_file: Path to the environment file.
        """
        load_dotenv(env_file)

        self.postgres_db = os.getenv("POSTGRES_DB")
        self.postgres_user = os.getenv("POSTGRES_USER")
        self.postgres_password = os.getenv("POSTGRES_PASSWORD")
        self.postgres_host = os.getenv("POSTGRES_HOST", "localhost")
        self.postgres_port = os.getenv("POSTGRES_PORT", "5432")

    def validate_database_config(self) -> None:
        """Validate that all required database environment variables are set."""
        required_vars = [
            "postgres_db",
            "postgres_user",
            "postgres_password",
            "postgres_host",
            "postgres_port",
        ]

        missing_vars = [var.upper() for var in required_vars if not getattr(self, var)]

        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

    def get_database_url(self) -> str:
        """
        Construct the PostgreSQL database URL.

        Returns:
            Database connection URL.
        """
        self.validate_database_config()
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )
