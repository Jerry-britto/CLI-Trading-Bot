"""Custom exception hierarchy for the Binance Futures Trading Bot."""


class TradingBotError(Exception):
    """Base exception class for all trading bot errors."""

    pass


class ValidationError(TradingBotError):
    """Raised when CLI arguments or order inputs fail validation."""

    pass


class BinanceAPIError(TradingBotError):
    """Raised when an API call to Binance fails or returns an error."""

    pass


class ConfigurationError(TradingBotError):
    """Raised when required environment variables or configuration options are missing."""

    pass
