"""Formatting and utility functions for CLI output."""

from typing import Any, Dict, Optional


def safe_float(value: Any, default: float = 0.0) -> float:
    """
    Safely converts a value to float.

    Args:
        value: Input value to convert.
        default: Fallback default float value.

    Returns:
        float: Converted value or default.
    """
    if value is None:
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def format_order_request(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> str:
    """
    Formats the order request parameters into the exact specified ASCII block.

    Returns:
        str: Formatted order request summary string.
    """
    lines = [
        "==============================",
        "ORDER REQUEST",
        "==============================",
        f"Symbol   : {symbol}",
        f"Side     : {side}",
        f"Type     : {order_type}",
        f"Quantity : {quantity}",
    ]

    if price is not None and order_type in {"LIMIT", "STOP_LIMIT"}:
        lines.append(f"Price    : {price}")

    if stop_price is not None and order_type == "STOP_LIMIT":
        lines.append(f"StopPrice: {stop_price}")

    lines.append("==============================")
    return "\n".join(lines)


def format_order_response(response: Dict[str, Any]) -> str:
    """
    Formats the order response dictionary into the exact specified ASCII block.

    Args:
        response: Standardized dictionary containing order response details.

    Returns:
        str: Formatted order response details string.
    """
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "UNKNOWN")
    executed_qty = response.get("executedQty", 0.0)
    avg_price = response.get("avgPrice", "0.00")

    lines = [
        "==============================",
        "ORDER RESPONSE",
        "==============================",
        f"Order ID      : {order_id}",
        f"Status        : {status}",
        f"Executed Qty  : {executed_qty}",
        f"Average Price : {avg_price}",
        "==============================",
    ]
    return "\n".join(lines)


def format_error(reason: str) -> str:
    """
    Formats an error message according to specification.

    Args:
        reason: Description of the failure.

    Returns:
        str: Formatted error string.
    """
    return f"Order Failed\nReason\n{reason}"
