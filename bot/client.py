"""Binance Futures Testnet Client Wrapper."""

import os
from typing import Optional
from dotenv import load_dotenv
from binance.client import Client

from bot.exceptions import ConfigurationError
from bot.logging_config import get_logger

logger = get_logger()

# Testnet Base URL for Binance Futures (USDT-M)
TESTNET_BASE_URL = "https://testnet.binancefuture.com"


def get_client(api_key: Optional[str] = None, api_secret: Optional[str] = None) -> Client:
    """
    Initializes and returns a Binance Client instance configured explicitly for Futures Testnet.

    Loads API credentials from environment variables (or .env file) if not explicitly provided.

    Args:
        api_key: Optional API key override.
        api_secret: Optional API secret override.

    Returns:
        Client: Configured python-binance Client instance for Futures Testnet.

    Raises:
        ConfigurationError: If BINANCE_API_KEY or BINANCE_API_SECRET are missing.
    """
    load_dotenv()

    key = api_key or os.getenv("BINANCE_API_KEY")
    secret = api_secret or os.getenv("BINANCE_API_SECRET")

    if not key or not secret or key.strip() == "" or secret.strip() == "":
        logger.error("Configuration error: BINANCE_API_KEY or BINANCE_API_SECRET missing.")
        raise ConfigurationError(
            "Missing Binance API credentials. Please set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file."
        )

    try:
        logger.info(f"Initializing Binance Futures Client targeting Testnet ({TESTNET_BASE_URL})")
        # Initialize client with testnet=True for Futures Testnet
        client = Client(api_key=key, api_secret=secret, testnet=True)

        # Explicitly configure futures testnet URL
        client.FUTURES_URL = f"{TESTNET_BASE_URL}/fapi/v1"

        return client
    except Exception as e:
        logger.error(f"Failed to create Binance client: {e}")
        raise ConfigurationError(f"Could not create Binance client: {e}") from e
