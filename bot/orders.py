"""Order placement logic for Binance Futures Testnet."""

from typing import Any, Dict, Optional
import requests
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.exceptions import BinanceAPIError
from bot.logging_config import get_logger

logger = get_logger()


def parse_order_response(response: Dict[str, Any], client: Optional[Client] = None) -> Dict[str, Any]:
    """
    Extracts and standardizes essential fields from Binance order response.

    Extracts: orderId, status, executedQty, avgPrice, symbol, side, type, price, origQty.

    Args:
        response: Raw response dict from Binance API.
        client: Optional Binance client to fetch filled status if avgPrice missing.

    Returns:
        Dict[str, Any]: Clean dictionary of order details.
    """
    order_id = response.get("orderId")
    symbol = response.get("symbol", "N/A")
    status = response.get("status", "UNKNOWN")
    side = response.get("side", "N/A")
    order_type = response.get("type", "N/A")
    orig_qty = response.get("origQty", "0")
    executed_qty = response.get("executedQty", "0")
    price = response.get("price", "0.0")

    # Determine average price
    avg_price = response.get("avgPrice")

    # If avgPrice is missing or '0.0000' and status is FILLED or NEW with client available, attempt update
    if (avg_price is None or float(avg_price) == 0.0) and client and order_id and symbol != "N/A":
        try:
            fetched = client.futures_get_order(symbol=symbol, orderId=order_id)
            status = fetched.get("status", status)
            executed_qty = fetched.get("executedQty", executed_qty)
            fetched_avg = fetched.get("avgPrice")
            if fetched_avg and float(fetched_avg) > 0:
                avg_price = fetched_avg
            else:
                cum_quote = float(fetched.get("cumQuote", 0))
                exec_qty_f = float(executed_qty)
                if exec_qty_f > 0:
                    avg_price = f"{cum_quote / exec_qty_f:.8f}"
        except Exception as e:
            logger.debug(f"Could not fetch updated order status for avgPrice: {e}")

    # Fallback default for avgPrice formatting
    if avg_price is None or float(avg_price) == 0.0:
        if float(price) > 0:
            avg_price_str = f"{float(price):.2f}"
        else:
            avg_price_str = "0.00 (Pending fill)"
    else:
        avg_price_str = f"{float(avg_price):.2f}"

    clean_dict = {
        "orderId": order_id,
        "symbol": symbol,
        "status": status,
        "side": side,
        "type": order_type,
        "quantity": float(orig_qty) if orig_qty else 0.0,
        "executedQty": float(executed_qty) if executed_qty else 0.0,
        "price": float(price) if price else 0.0,
        "avgPrice": avg_price_str,
        "raw_response": response,
    }

    return clean_dict


def place_market_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
) -> Dict[str, Any]:
    """
    Places a MARKET order on Binance Futures Testnet.

    Args:
        client: Authenticated Binance Client instance.
        symbol: Trading pair symbol (e.g. 'BTCUSDT').
        side: Order side ('BUY' or 'SELL').
        quantity: Order quantity.

    Returns:
        Dict[str, Any]: Parsed order response details.

    Raises:
        BinanceAPIError: If order execution fails due to API error or network failure.
    """
    logger.info("Sending MARKET order")
    logger.info(f"Symbol={symbol}")
    logger.info(f"Side={side}")
    logger.info("Type=MARKET")
    logger.info(f"Quantity={quantity}")

    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="MARKET",
            quantity=quantity,
        )
        logger.info(f"Binance Response={response}")
        return parse_order_response(response, client=client)

    except BinanceAPIException as e:
        logger.error(f"Binance Exception: code={e.code}, message={e.message}")
        raise BinanceAPIError(f"Binance API Error [{e.code}]: {e.message}") from e

    except BinanceRequestException as e:
        logger.error(f"Binance Request Exception: {e}")
        raise BinanceAPIError(f"Binance Request Error: {e}") from e

    except requests.exceptions.RequestException as e:
        logger.error(f"Network Error: {e}")
        raise BinanceAPIError(f"Network Error: Unable to connect to Binance Futures Testnet ({e})") from e

    except Exception as e:
        logger.error(f"Unexpected Exception during order placement: {e}")
        raise BinanceAPIError(f"Order placement failed: {e}") from e


def place_limit_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """
    Places a LIMIT order on Binance Futures Testnet.

    Args:
        client: Authenticated Binance Client instance.
        symbol: Trading pair symbol (e.g. 'BTCUSDT').
        side: Order side ('BUY' or 'SELL').
        quantity: Order quantity.
        price: Limit price.
        time_in_force: Time in force policy (default: 'GTC').

    Returns:
        Dict[str, Any]: Parsed order response details.

    Raises:
        BinanceAPIError: If order execution fails due to API error or network failure.
    """
    logger.info("Sending LIMIT order")
    logger.info(f"Symbol={symbol}")
    logger.info(f"Side={side}")
    logger.info("Type=LIMIT")
    logger.info(f"Quantity={quantity}")
    logger.info(f"Price={price}")

    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="LIMIT",
            timeInForce=time_in_force,
            quantity=quantity,
            price=price,
        )
        logger.info(f"Binance Response={response}")
        return parse_order_response(response, client=client)

    except BinanceAPIException as e:
        logger.error(f"Binance Exception: code={e.code}, message={e.message}")
        raise BinanceAPIError(f"Binance API Error [{e.code}]: {e.message}") from e

    except BinanceRequestException as e:
        logger.error(f"Binance Request Exception: {e}")
        raise BinanceAPIError(f"Binance Request Error: {e}") from e

    except requests.exceptions.RequestException as e:
        logger.error(f"Network Error: {e}")
        raise BinanceAPIError(f"Network Error: Unable to connect to Binance Futures Testnet ({e})") from e

    except Exception as e:
        logger.error(f"Unexpected Exception during limit order placement: {e}")
        raise BinanceAPIError(f"Order placement failed: {e}") from e


def place_stop_limit_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """
    Places a STOP_LIMIT order on Binance Futures Testnet (Bonus order type).

    Args:
        client: Authenticated Binance Client instance.
        symbol: Trading pair symbol.
        side: Order side ('BUY' or 'SELL').
        quantity: Order quantity.
        price: Limit execution price.
        stop_price: Trigger stop price.
        time_in_force: Time in force policy (default: 'GTC').

    Returns:
        Dict[str, Any]: Parsed order response details.
    """
    logger.info("Sending STOP_LIMIT order")
    logger.info(f"Symbol={symbol}")
    logger.info(f"Side={side}")
    logger.info("Type=STOP_LIMIT")
    logger.info(f"Quantity={quantity}")
    logger.info(f"Price={price}")
    logger.info(f"StopPrice={stop_price}")

    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="STOP",
            timeInForce=time_in_force,
            quantity=quantity,
            price=price,
            stopPrice=stop_price,
        )
        logger.info(f"Binance Response={response}")
        return parse_order_response(response, client=client)

    except BinanceAPIException as e:
        logger.error(f"Binance Exception: code={e.code}, message={e.message}")
        raise BinanceAPIError(f"Binance API Error [{e.code}]: {e.message}") from e

    except BinanceRequestException as e:
        logger.error(f"Binance Request Exception: {e}")
        raise BinanceAPIError(f"Binance Request Error: {e}") from e

    except requests.exceptions.RequestException as e:
        logger.error(f"Network Error: {e}")
        raise BinanceAPIError(f"Network Error: Unable to connect to Binance Futures Testnet ({e})") from e

    except Exception as e:
        logger.error(f"Unexpected Exception during stop limit order placement: {e}")
        raise BinanceAPIError(f"Order placement failed: {e}") from e
