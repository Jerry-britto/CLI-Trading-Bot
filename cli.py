"""CLI entry point for Binance Futures Testnet Trading Bot."""

import argparse
import sys
from typing import Optional

from bot.client import get_client
from bot.exceptions import BinanceAPIError, ConfigurationError, ValidationError
from bot.logging_config import setup_logging
from bot.orders import place_limit_order, place_market_order, place_stop_limit_order
from bot.utils import format_error, format_order_request, format_order_response
from bot.validators import validate_inputs


def parse_args(args: Optional[list] = None) -> argparse.Namespace:
    """
    Parses command-line arguments.

    Args:
        args: List of command-line arguments (default: sys.argv[1:]).

    Returns:
        argparse.Namespace: Parsed command-line arguments.
    """
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet (USDT-M) Trading Bot CLI",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""Examples:
  # Place Market BUY Order:
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Place Limit SELL Order:
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 110000
""",
    )

    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)",
    )
    parser.add_argument(
        "--side",
        type=str,
        required=True,
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        type=str,
        dest="order_type",
        required=True,
        help="Order type: MARKET or LIMIT (or STOP_LIMIT)",
    )
    parser.add_argument(
        "--quantity",
        type=str,
        required=True,
        help="Order quantity (e.g., 0.001)",
    )
    parser.add_argument(
        "--price",
        type=str,
        default=None,
        help="Limit order price (Required for LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        type=str,
        default=None,
        help="Trigger price (Required for STOP_LIMIT orders)",
    )

    return parser.parse_args(args)


def main() -> int:
    """
    Main CLI execution flow.

    Returns:
        int: Exit status code (0 for success, 1 for failure).
    """
    # Initialize logging logger
    logger = setup_logging()

    try:
        args = parse_args()

        # Step 1: Validate inputs
        validated = validate_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )

        symbol = validated["symbol"]
        side = validated["side"]
        order_type = validated["order_type"]
        quantity = validated["quantity"]
        price = validated["price"]
        stop_price = validated.get("stop_price")

        # Step 2: Print Order Request Summary
        print(format_order_request(symbol, side, order_type, quantity, price, stop_price))

        # Step 3: Initialize Binance Futures Client
        client = get_client()

        # Step 4: Execute Order
        if order_type == "MARKET":
            response = place_market_order(
                client=client,
                symbol=symbol,
                side=side,
                quantity=quantity,
            )
        elif order_type == "LIMIT":
            response = place_limit_order(
                client=client,
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
            )
        elif order_type == "STOP_LIMIT":
            response = place_stop_limit_order(
                client=client,
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
                stop_price=stop_price,
            )
        else:
            raise ValidationError(f"Unsupported order type: {order_type}")

        # Step 5: Print Order Response Summary
        print(format_order_response(response))
        return 0

    except ValidationError as e:
        logger.error(f"Validation Error: {e}")
        print(format_error(str(e)), file=sys.stderr)
        return 1

    except ConfigurationError as e:
        logger.error(f"Configuration Error: {e}")
        print(format_error(str(e)), file=sys.stderr)
        return 1

    except BinanceAPIError as e:
        logger.error(f"Binance API Error: {e}")
        print(format_error(str(e)), file=sys.stderr)
        return 1

    except Exception as e:
        logger.error(f"Unhandled Error: {e}", exc_info=True)
        print(format_error(f"An unexpected error occurred: {e}"), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
