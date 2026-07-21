"""Input validation module for Binance Futures Trading Bot."""

from typing import Any, Dict, Optional
from bot.exceptions import ValidationError

ALLOWED_SIDES = {"BUY", "SELL"}
ALLOWED_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


def validate_symbol(symbol: Any) -> str:
    """
    Validates trading symbol. Must be non-empty string.
    Converts input to uppercase.

    Args:
        symbol: Raw symbol input.

    Returns:
        str: Uppercase validated symbol (e.g., 'BTCUSDT').

    Raises:
        ValidationError: If symbol is empty, invalid type, or contains spaces.
    """
    if not symbol or not isinstance(symbol, str) or not symbol.strip():
        raise ValidationError("Symbol must be a non-empty string (e.g. BTCUSDT).")

    cleaned = symbol.strip().upper()
    if not cleaned.isalnum():
        raise ValidationError(f"Invalid symbol '{symbol}'. Symbol must contain alphanumeric characters only.")

    return cleaned


def validate_side(side: Any) -> str:
    """
    Validates order side. Must be 'BUY' or 'SELL'.

    Args:
        side: Raw side input.

    Returns:
        str: Uppercase validated side ('BUY' or 'SELL').

    Raises:
        ValidationError: If side is not BUY or SELL.
    """
    if not side or not isinstance(side, str):
        raise ValidationError("Order side must be provided as a string ('BUY' or 'SELL').")

    cleaned = side.strip().upper()
    if cleaned not in ALLOWED_SIDES:
        raise ValidationError(f"Invalid order side '{side}'. Must be one of: {', '.join(sorted(ALLOWED_SIDES))}.")

    return cleaned


def validate_order_type(order_type: Any) -> str:
    """
    Validates order type. Must be 'MARKET' or 'LIMIT' (or 'STOP_LIMIT').

    Args:
        order_type: Raw order type input.

    Returns:
        str: Uppercase validated order type ('MARKET' or 'LIMIT').

    Raises:
        ValidationError: If order type is unsupported.
    """
    if not order_type or not isinstance(order_type, str):
        raise ValidationError("Order type must be provided as a string ('MARKET' or 'LIMIT').")

    cleaned = order_type.strip().upper()
    if cleaned not in ALLOWED_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Supported types: {', '.join(sorted(ALLOWED_ORDER_TYPES))}."
        )

    return cleaned


def validate_quantity(quantity: Any) -> float:
    """
    Validates order quantity. Must be numeric and greater than zero.

    Args:
        quantity: Raw quantity input.

    Returns:
        float: Validated positive quantity.

    Raises:
        ValidationError: If quantity is not numeric or <= 0.
    """
    if quantity is None:
        raise ValidationError("Quantity is required.")

    try:
        qty_float = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid quantity '{quantity}'. Quantity must be a valid number.")

    if qty_float <= 0:
        raise ValidationError(f"Quantity must be greater than zero. Got: {qty_float}")

    return qty_float


def validate_price(price: Any, order_type: str) -> Optional[float]:
    """
    Validates order price. Required for LIMIT and STOP_LIMIT orders. Must be numeric and > 0.
    Ignored / optional for MARKET orders.

    Args:
        price: Raw price input.
        order_type: Validated order type.

    Returns:
        Optional[float]: Validated price float if provided/required, else None.

    Raises:
        ValidationError: If price is required for LIMIT order but missing, or <= 0.
    """
    cleaned_type = order_type.strip().upper()

    if cleaned_type in {"LIMIT", "STOP_LIMIT"}:
        if price is None or (isinstance(price, str) and not price.strip()):
            raise ValidationError(f"Price is required for {cleaned_type} orders.")

        try:
            price_float = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid price '{price}'. Price must be a valid number.")

        if price_float <= 0:
            raise ValidationError(f"Price must be greater than zero. Got: {price_float}")

        return price_float

    # For MARKET orders, price is optional/ignored
    if price is not None and (not isinstance(price, str) or price.strip()):
        try:
            price_float = float(price)
            if price_float <= 0:
                raise ValidationError(f"Price must be greater than zero if specified. Got: {price_float}")
            return price_float
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid price '{price}'. Price must be a valid number.")

    return None


def validate_inputs(
    symbol: Any,
    side: Any,
    order_type: Any,
    quantity: Any,
    price: Any = None,
    stop_price: Any = None,
) -> Dict[str, Any]:
    """
    Validates all order input parameters.

    Returns:
        Dict containing validated parameter values.

    Raises:
        ValidationError: On any validation failure.
    """
    val_symbol = validate_symbol(symbol)
    val_side = validate_side(side)
    val_type = validate_order_type(order_type)
    val_qty = validate_quantity(quantity)
    val_price = validate_price(price, val_type)

    result = {
        "symbol": val_symbol,
        "side": val_side,
        "order_type": val_type,
        "quantity": val_qty,
        "price": val_price,
    }

    if val_type == "STOP_LIMIT":
        if stop_price is None:
            raise ValidationError("Stop price is required for STOP_LIMIT orders.")
        try:
            val_stop = float(stop_price)
            if val_stop <= 0:
                raise ValidationError(f"Stop price must be greater than zero. Got: {val_stop}")
            result["stop_price"] = val_stop
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid stop price '{stop_price}'. Must be a valid number.")

    return result
