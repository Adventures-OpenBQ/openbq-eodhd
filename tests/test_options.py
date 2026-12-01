# Copyright 2026 SecretoftheUniverse.com LLC. Licensed under the Apache License, Version 2.0.
# SPDX-License-Identifier: Apache-2.0
"""EODHD option chains (Marketplace US Stock Options) in the standard OptionsChains shape."""

import asyncio
import copy
from datetime import date

import pytest

from openbq_eodhd.models import options
from openbq_eodhd.models.options import (
    EODHDOptionsChainsFetcher,
    EODHDOptionsChainsQueryParams,
    read_chain,
)

# Two AAPL rows as /mp/unicornbay/options/contracts answered them (demo key, 2026-11-30 close):
# one that traded that day and one that did not.
TRADED = {
    "contract": "AAPL261224P00355000", "underlying_symbol": "AAPL", "exp_date": "2026-12-24",
    "expiration_type": "weekly", "type": "put", "strike": 355, "exchange": "NASDAQ",
    "currency": "USD", "open": 6.8, "high": 9, "low": 6.5, "last": 8.75, "last_size": 2,
    "change": 1.94, "pctchange": 28.49, "previous": 6.81, "previous_date": "2026-11-28",
    "bid": 8.15, "bid_date": "2026-12-01T07:15:00.000000Z", "bid_size": 23, "ask": 9,
    "ask_date": "2026-11-30 21:15:00", "ask_size": 2, "moneyness": 0, "volume": 514,
    "volume_change": -59, "volume_pctchange": -10.3, "open_interest": 355,
    "open_interest_change": 10, "open_interest_pctchange": 2.9, "volatility": 0.2328,
    "volatility_change": -0.0018, "volatility_pctchange": -0.76, "theoretical": 8.58,
    "delta": -0.495482, "gamma": 0.019039, "theta": -0.160342, "vega": 0.36155,
    "rho": -0.100178, "tradetime": "2026-11-30", "vol_oi_ratio": 1.45, "dte": 24,
    "midpoint": 8.58,
}
QUOTED = {
    "contract": "AAPL261224P00425000", "underlying_symbol": "AAPL", "exp_date": "2026-12-24",
    "expiration_type": "weekly", "type": "put", "strike": 425, "exchange": "NASDAQ",
    "currency": "USD", "open": 0, "high": 0, "low": 0, "last": 0, "last_size": 0, "change": 0,
    "pctchange": 0, "previous": 0, "previous_date": None, "bid": 70.45,
    "bid_date": "2026-12-01T07:14:59.000000Z", "bid_size": 1, "ask": 72.95,
    "ask_date": "2026-11-30 21:14:59", "ask_size": 11, "moneyness": 0.2, "volume": 0,
    "volume_change": 0, "volume_pctchange": 0, "open_interest": 0, "open_interest_change": 0,
    "open_interest_pctchange": 0, "volatility": 0.4637, "volatility_change": 0,
    "volatility_pctchange": 0, "theoretical": 71.7, "delta": -0.937705, "gamma": 0.003029,
    "theta": -0.087458, "vega": 0.108959, "rho": -0.117638, "tradetime": None,
    "vol_oi_ratio": 0, "dte": 24, "midpoint": 71.7,
}


def row(**changes):
    out = copy.deepcopy(TRADED)
    out.update(changes)
    return out


def test_query_takes_one_us_underlying():
    assert EODHDOptionsChainsQueryParams(symbol=" aapl.us ").symbol == "AAPL"
    for bad in ("AAPL,MSFT", "VOD.LSE", " "):
        with pytest.raises(ValueError):
            EODHDOptionsChainsQueryParams(symbol=bad)


def test_standard_columns_and_units():
    query = EODHDOptionsChainsFetcher.transform_query({"symbol": "AAPL"})
    calls = row(contract="AAPL261224C00355000", type="call")
    data = EODHDOptionsChainsFetcher.transform_data(
        query, {"contracts": [QUOTED, TRADED, calls], "eod_date": "2026-11-30", "underlying_price": 354.0}
    )
    # Sorted by expiration, strike, then call before put.
    assert data.contract_symbol == ["AAPL261224C00355000", "AAPL261224P00355000", "AAPL261224P00425000"]
    assert data.expiration == [date(2026, 12, 24)] * 3
    assert set(data.underlying_symbol) == {"AAPL"}
    assert set(data.underlying_price) == {354.0}
    assert set(data.eod_date) == {date(2026, 11, 30)}
    traded, quoted = 1, 2
    assert data.implied_volatility[traded] == 0.2328  # a decimal fraction, as EODHD sends it
    assert data.change_percent[traded] == pytest.approx(0.2849)  # EODHD's percent, as a fraction
    assert (data.last_trade_price[traded], data.prev_close[traded], data.change[traded]) == (8.75, 6.81, 1.94)
    assert (data.bid[traded], data.ask[traded], data.mark[traded], data.theoretical_price[traded]) == (8.15, 9, 8.58, 8.58)
    assert (data.delta[traded], data.dte[traded], data.expiration_type[traded]) == (-0.495482, 24, "weekly")
    # A contract that did not trade: its zero prices are missing values, its quote is real.
    assert (data.last_trade_price[quoted], data.open[quoted], data.prev_close[quoted]) == (None, None, None)
    assert (data.change[quoted], data.change_percent[quoted], data.last_trade_size[quoted]) == (None, None, None)
    assert (data.bid[quoted], data.ask[quoted], data.implied_volatility[quoted]) == (70.45, 72.95, 0.4637)
    assert data.volume[quoted] == 0 and data.open_interest[quoted] == 0


class Client:
    """Pages a fixed list of contracts the way the API does, offset capped at 10,000."""

    def __init__(self, contracts, bars=()):
        self.contracts, self.bars, self.calls = contracts, list(bars), []

    def get_us_options_contracts(self, **kw):
        self.calls.append(kw)
        assert kw["sort"] == "exp_date" and kw["page_limit"] == 1000
        if kw["page_offset"] > 10000:
            return {"errors": {"page.offset": ["The page.offset may not be greater than 10000."]}}
        rows = [c for c in self.contracts
                if (kw["exp_date_eq"] is None or c["exp_date"] == kw["exp_date_eq"])
                and (kw["exp_date_from"] is None or c["exp_date"] >= kw["exp_date_from"])]
        page = rows[kw["page_offset"]:kw["page_offset"] + 1000]
        more = kw["page_offset"] + 1000 < len(rows)
        return {"meta": {}, "data": [{"attributes": c} for c in page], "links": {"next": "more" if more else None}}

    def get_eod_historical_stock_market_data(self, **kw):
        self.calls.append(kw)
        return self.bars


def chain(expirations, per):
    return [row(contract=f"X{e}{i:05d}", exp_date=e, strike=float(i)) for e in expirations for i in range(per)]


def test_short_chain_is_one_request_per_page():
    client = Client(chain(["2026-12-04", "2026-12-11"], 600))
    rows = read_chain(client, "AAPL", None, date(2026, 12, 1))
    assert len(rows) == 1200 and len(client.calls) == 2
    assert client.calls[0]["exp_date_from"] == "2026-12-01" and client.calls[0]["exp_date_eq"] is None


def test_chain_beyond_the_offset_cap_is_read_in_whole_expirations():
    expirations = [f"2027-01-{d:02d}" for d in range(1, 15)]  # 14 x 1,000 = 14,000 contracts
    client = Client(chain(expirations, 1000))
    rows = read_chain(client, "SPY", None, date(2026, 12, 1))
    assert len(rows) == 14000
    assert len({r["contract"] for r in rows}) == 14000  # nothing twice, nothing cut
    windows = [c["exp_date_from"] for c in client.calls if c["page_offset"] == 0]
    assert windows == ["2026-12-01", "2027-01-11"]  # the window that ran out re-reads its last expiration


def test_one_expiration_beyond_the_cap_is_refused_not_cut():
    client = Client(chain(["2027-01-15"], 12000))
    with pytest.raises(Exception, match="more than 11000 contracts"):
        read_chain(client, "SPY", None, date(2026, 12, 1))


def test_one_expiration_query_uses_the_equality_filter(monkeypatch):
    client = Client(chain(["2026-12-04", "2026-12-11"], 3), bars=[{"date": "2026-11-30", "close": 354.0}])
    monkeypatch.setattr(options, "sdk_call", lambda credentials, call, context: call(client))
    data = asyncio.run(EODHDOptionsChainsFetcher.fetch_data({"symbol": "AAPL", "expiration": "2026-12-11"}, {}))
    assert set(data.expiration) == {date(2026, 12, 11)}
    assert client.calls[0]["exp_date_eq"] == "2026-12-11" and client.calls[0]["exp_date_from"] is None


def test_underlying_close_is_the_latest_trade_date(monkeypatch):
    contracts = [row(tradetime="2026-11-26"), row(contract="B", tradetime="2026-11-30"), QUOTED]
    client = Client(contracts, bars=[{"date": "2026-11-30", "close": 354.0}])
    monkeypatch.setattr(options, "sdk_call", lambda credentials, call, context: call(client))
    data = asyncio.run(EODHDOptionsChainsFetcher.fetch_data({"symbol": "AAPL"}, {}))
    assert set(data.eod_date) == {date(2026, 11, 30)} and set(data.underlying_price) == {354.0}
    bars = client.calls[-1]
    assert (bars["symbol"], bars["from_date"], bars["to_date"]) == ("AAPL.US", "2026-11-30", "2026-11-30")


def test_no_trades_means_no_eod_date_and_no_underlying_request(monkeypatch):
    client = Client([QUOTED])
    monkeypatch.setattr(options, "sdk_call", lambda credentials, call, context: call(client))
    data = asyncio.run(EODHDOptionsChainsFetcher.fetch_data({"symbol": "AAPL"}, {}))
    assert data.eod_date == [None] and data.underlying_price == [None]
    assert all("symbol" not in c for c in client.calls)


def test_no_contracts_is_empty_data(monkeypatch):
    from openbb_core.provider.utils.errors import EmptyDataError

    client = Client([])
    monkeypatch.setattr(options, "sdk_call", lambda credentials, call, context: call(client))
    with pytest.raises(EmptyDataError):
        asyncio.run(EODHDOptionsChainsFetcher.fetch_data({"symbol": "AAPL"}, {}))
