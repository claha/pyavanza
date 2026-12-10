"""Test the api."""

import urllib.error

import aiohttp
import pytest
from aiohttp.test_utils import make_mocked_coro

import pyavanza

ORDERBOOK_ID_AVANZA_BANK_HOLDING = 5361
ORDERBOOK_ID_XACT_BEAR = 12251
ORDERBOOK_ID_XACT_BULL = 12252
ORDERBOOK_ID_OMX_STOCKHOLM_30 = 19002
ORDERBOOK_ID_USD_SEK = 19000
ORDERBOOK_ID_FUND = 325406

ORDERBOOK_IDS_STOCK = [
    ORDERBOOK_ID_AVANZA_BANK_HOLDING,
]
ORDERBOOK_IDS_ETF = [
    ORDERBOOK_ID_XACT_BEAR,
    ORDERBOOK_ID_XACT_BULL,
]
ORDERBOOK_IDS_INDEX = [
    ORDERBOOK_ID_OMX_STOCKHOLM_30,
    ORDERBOOK_ID_USD_SEK,
]
SEARCH_QUERIES = [
    "avanza",
    "xact",
    "omx",
]


def check_stock_info(info, orderbook_id):
    """Check retrieved stock info."""
    assert isinstance(info, dict)
    assert int(info["orderbookId"]) == orderbook_id
    assert info["instrumentType"] == pyavanza.InstrumentType.Stock


def check_etf_info(info, orderbook_id):
    """Check retrieved etf info."""
    assert isinstance(info, dict)
    assert int(info["orderbookId"]) == orderbook_id
    assert info["type"] == pyavanza.InstrumentType.ExchangeTradedFund


def check_index_info(info, orderbook_id):
    """Check retrieved index info."""
    assert isinstance(info, dict)
    assert int(info["orderbookId"]) == orderbook_id
    assert info["type"] == pyavanza.InstrumentType.Index


def check_search_info(info, query):
    """Check search info."""
    print(info)
    assert info["searchQuery"] == query
    hits = info["hits"]
    for hit in hits:
        assert isinstance(pyavanza.InstrumentType(hit["type"]), pyavanza.InstrumentType)


def make_mocked_session(mocker):
    """Create a mocked session for asyn tests."""
    mock_session = mocker.Mock()
    mock_session.get = make_mocked_coro()
    return mock_session


def test_request_url_http_error(mocker):
    """Check that http error is handled."""
    mock_urlopen = mocker.patch("pyavanza.urllib.request.urlopen")
    mock_urlopen.side_effect = urllib.error.HTTPError("", 404, "", {}, None)
    info = pyavanza.request_url(pyavanza.AVANZA_API_ENDPOINT)
    assert info == {}


def test_request_url_url_error(mocker):
    """Check that url error is handled."""
    mock_urlopen = mocker.patch("pyavanza.urllib.request.urlopen")
    mock_urlopen.side_effect = urllib.error.URLError("")
    info = pyavanza.request_url(pyavanza.AVANZA_API_ENDPOINT)
    assert info == {}


@pytest.mark.parametrize("orderbook_id", ORDERBOOK_IDS_STOCK)
def test_get_stock(orderbook_id):
    """Retrieve and check stock info."""
    info = pyavanza.get_stock(orderbook_id)
    check_stock_info(info, orderbook_id)


def test_get_stock_details():
    """Retrieve and check stock details."""
    info = pyavanza.get_stock_details(ORDERBOOK_ID_AVANZA_BANK_HOLDING)
    assert "company" in info
    assert "keyIndicators" in info


def test_get_stock_quote():
    """Retrieve and check stock quote."""
    info = pyavanza.get_stock_quote(ORDERBOOK_ID_AVANZA_BANK_HOLDING)
    assert "last" in info


def test_get_stock_historical_closing_prices():
    """Retrieve and check stock historical closing prices."""
    info = pyavanza.get_stock_historical_closing_prices(
        ORDERBOOK_ID_AVANZA_BANK_HOLDING
    )
    assert "oneWeek" in info


def test_get_stock_order_depth():
    """Retrieve and check stock order depth."""
    info = pyavanza.get_stock_order_depth(ORDERBOOK_ID_AVANZA_BANK_HOLDING)
    assert "receivedTime" in info


def test_get_stock_marketplace():
    """Retrieve and check stock marketplace status."""
    info = pyavanza.get_stock_marketplace(ORDERBOOK_ID_AVANZA_BANK_HOLDING)
    assert "marketOpen" in info


def test_get_etf_details():
    """Retrieve and check etf details."""
    info = pyavanza.get_etf_details(ORDERBOOK_ID_XACT_BEAR)
    assert "description" in info


def test_get_etf_marketplace():
    """Retrieve and check etf marketplace status."""
    info = pyavanza.get_etf_marketplace(ORDERBOOK_ID_XACT_BEAR)
    assert "marketOpen" in info


def test_get_fund_orderbook():
    """Retrieve and check fund orderbook information."""
    info = pyavanza.get_fund_orderbook(ORDERBOOK_ID_FUND)
    assert "nav" in info


@pytest.mark.parametrize("orderbook_id", ORDERBOOK_IDS_ETF)
def test_get_etf(orderbook_id):
    """Retrieve and check etf info."""
    info = pyavanza.get_etf(orderbook_id)
    check_etf_info(info, orderbook_id)


@pytest.mark.parametrize("orderbook_id", ORDERBOOK_IDS_INDEX)
def test_get_index(orderbook_id):
    """Retrieve and check index info."""
    info = pyavanza.get_index(orderbook_id)
    check_index_info(info, orderbook_id)


@pytest.mark.parametrize("query", SEARCH_QUERIES)
def test_search(query):
    """Search for query and check result."""
    info = pyavanza.search(query)
    check_search_info(info, query)


@pytest.mark.asyncio
async def test_request_url_async_client_response_error(mocker):
    """Check that client response error is handled."""
    mock_session = make_mocked_session(mocker)
    mock_session.get.side_effect = aiohttp.ClientResponseError(None, None)
    info = await pyavanza.request_url_async(mock_session, "")
    assert info == {}


@pytest.mark.asyncio
async def test_request_url_async_client_connection_error(mocker):
    """Check that client connection error is handled."""
    mock_session = make_mocked_session(mocker)
    mock_session.get.side_effect = aiohttp.ClientConnectionError(None)
    info = await pyavanza.request_url_async(mock_session, "")
    assert info == {}


@pytest.mark.asyncio
@pytest.mark.parametrize("orderbook_id", ORDERBOOK_IDS_STOCK)
async def test_get_stock_async(orderbook_id):
    """Retrieve and check stock info async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.get_stock_async(session, orderbook_id)
        check_stock_info(info, orderbook_id)


@pytest.mark.asyncio
async def test_get_stock_details_async():
    """Retrieve and check stock details async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.get_stock_details_async(
            session, ORDERBOOK_ID_AVANZA_BANK_HOLDING
        )
        assert "company" in info
        assert "keyIndicators" in info


@pytest.mark.asyncio
async def test_get_stock_quote_async():
    """Retrieve and check stock quote async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.get_stock_quote_async(
            session, ORDERBOOK_ID_AVANZA_BANK_HOLDING
        )
        assert "last" in info


@pytest.mark.asyncio
async def test_get_stock_historical_closing_prices_async():
    """Retrieve and check stock historical closing prices async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.get_stock_historical_closing_prices_async(
            session, ORDERBOOK_ID_AVANZA_BANK_HOLDING
        )
        assert "oneWeek" in info


@pytest.mark.asyncio
async def test_get_stock_order_depth_async():
    """Retrieve and check stock order depth async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.get_stock_order_depth_async(
            session, ORDERBOOK_ID_AVANZA_BANK_HOLDING
        )
        assert "receivedTime" in info


@pytest.mark.asyncio
async def test_get_stock_marketplace_async():
    """Retrieve and check stock marketplace status async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.get_stock_marketplace_async(
            session, ORDERBOOK_ID_AVANZA_BANK_HOLDING
        )
        assert "marketOpen" in info


@pytest.mark.asyncio
async def test_get_etf_details_async():
    """Retrieve and check etf details async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.get_etf_details_async(session, ORDERBOOK_ID_XACT_BEAR)
        assert "description" in info


@pytest.mark.asyncio
async def test_get_etf_marketplace_async():
    """Retrieve and check etf marketplace status async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.get_etf_marketplace_async(session, ORDERBOOK_ID_XACT_BEAR)
        assert "marketOpen" in info


@pytest.mark.asyncio
async def test_get_fund_orderbook_async():
    """Retrieve and check fund orderbook information async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.get_fund_orderbook_async(session, ORDERBOOK_ID_FUND)
        assert "nav" in info


@pytest.mark.asyncio
@pytest.mark.parametrize("orderbook_id", ORDERBOOK_IDS_ETF)
async def test_get_etf_async(orderbook_id):
    """Retrieve and check etf info async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.get_etf_async(session, orderbook_id)
        check_etf_info(info, orderbook_id)


@pytest.mark.asyncio
@pytest.mark.parametrize("orderbook_id", ORDERBOOK_IDS_INDEX)
async def test_get_index_async(orderbook_id):
    """Retrieve and check index info async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.get_index_async(session, orderbook_id)
        check_index_info(info, orderbook_id)


@pytest.mark.asyncio
@pytest.mark.parametrize("query", SEARCH_QUERIES)
async def test_search_async(query):
    """Search for query and check result async."""
    async with aiohttp.ClientSession() as session:
        info = await pyavanza.search_async(session, query)
        check_search_info(info, query)
