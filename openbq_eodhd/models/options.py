# Copyright 2026 SecretoftheUniverse.com LLC. Licensed under the Apache License, Version 2.0.
# SPDX-License-Identifier: Apache-2.0

"""EODHD US stock option chains (Marketplace: /mp/unicornbay/options/contracts) — OptionsChains.

`/options/contracts` answers each contract's latest end-of-day record, so filtering it to
expirations from today on gives the whole current chain, quoted at one close. (`/options/eod`
with `filter[tradetime_eq]` matches the date of a contract's last *trade*, so it leaves out
every contract that did not trade that day: on AAPL, 2026-11-30, 1,621 of 3,360.)

Units, checked against EODHD's own numbers (AAPL, 2026-11-30): `volatility` is a decimal
fraction (a Black-Scholes inversion of the mid price agrees within one vol point);
`pctchange` is a percentage (change / previous * 100); `moneyness` is strike / spot - 1;
`dte` counts from the record's date. A price of 0 where nothing traded (`last`, `open`,
`high`, `low`, `previous`) is a missing value, not a price.

The rows carry no underlying price. It is the underlying's close on the chain's latest trade
date, read from /eod: one more request.

The API pages at most 1,000 rows and refuses an offset above 10,000. A chain longer than
that is read in expiration windows: when the offset runs out, the last expiration read is
dropped and read again as the first of the next window, so no expiration is cut in half.
"""

from datetime import date
from typing import Any

from openbb_core.provider.abstract.fetcher import Fetcher
from openbb_core.provider.standard_models.options_chains import (
    OptionsChainsData,
    OptionsChainsQueryParams,
)
from openbb_core.provider.utils.errors import EmptyDataError
from pydantic import Field, field_validator

from openbq_eodhd.models._client import sdk_call

PAGE = 1000
MAX_OFFSET = 10000

# Standard column -> EODHD attribute, passed through as EODHD reports it.
PASSTHROUGH = {
    "contract_symbol": "contract",
    "expiration": "exp_date",
    "dte": "dte",
    "strike": "strike",
    "option_type": "type",
    "open_interest": "open_interest",
    "volume": "volume",
    "theoretical_price": "theoretical",
    "bid": "bid",
    "bid_size": "bid_size",
    "bid_time": "bid_date",
    "ask": "ask",
    "ask_size": "ask_size",
    "ask_time": "ask_date",
    "mark": "midpoint",
    "implied_volatility": "volatility",
    "delta": "delta",
    "gamma": "gamma",
    "theta": "theta",
    "vega": "vega",
    "rho": "rho",
    "expiration_type": "expiration_type",
}

# Prices where 0 means "did not trade": standard column -> EODHD attribute.
TRADED = {
    "last_trade_price": "last",
    "last_trade_size": "last_size",
    "open": "open",
    "high": "high",
    "low": "low",
    "prev_close": "previous",
}


class EODHDOptionsChainsQueryParams(OptionsChainsQueryParams):
    """EODHD Options Chains Query."""

    expiration: date | None = Field(
        default=None,
        description="One expiration date. Omit for every listed expiration from today on.",
    )

    @field_validator("symbol", mode="after")
    @classmethod
    def us_underlying(cls, value: str) -> str:
        """One US underlying, bare or with EODHD's .US suffix."""
        value = value.strip().upper().removesuffix(".US")
        if not value or "," in value or "." in value:
            raise ValueError("Provide one US underlying symbol, such as AAPL.")
        return value


class EODHDOptionsChainsData(OptionsChainsData):
    """EODHD Options Chains Data."""

    __doc__ = OptionsChainsData.__doc__

    expiration_type: list[str | None] = Field(
        default_factory=list,
        description="EODHD's expiration cycle for the contract: weekly or monthly.",
    )


def _price(value: Any) -> Any:
    return None if value in (None, 0, 0.0) else value


def read_chain(client, symbol: str, expiration: date | None, today: date) -> list[dict]:
    """Every contract's latest record, paged and windowed by expiration."""
    rows: list[dict] = []
    start = str(expiration or today)
    while True:
        offset, window = 0, []
        while True:
            page = client.get_us_options_contracts(
                underlying_symbol=symbol,
                exp_date_eq=str(expiration) if expiration else None,
                exp_date_from=None if expiration else start,
                sort="exp_date",
                page_offset=offset,
                page_limit=PAGE,
            )
            if not isinstance(page, dict) or "data" not in page:
                raise EmptyDataError(f"EODHD returned no option contracts for '{symbol}'.")
            window.extend(item["attributes"] for item in page["data"])
            more = bool((page.get("links") or {}).get("next"))
            if not more or offset + PAGE > MAX_OFFSET:
                break
            offset += PAGE
        if not more:
            return rows + window
        # The offset ran out mid-chain: keep whole expirations, re-read the last one.
        last = max(row["exp_date"] for row in window)
        kept = [row for row in window if row["exp_date"] != last]
        if not kept:
            raise EmptyDataError(
                f"EODHD lists more than {MAX_OFFSET + PAGE} contracts for '{symbol}' expiring {last}."
            )
        rows.extend(kept)
        start = last


class EODHDOptionsChainsFetcher(Fetcher[EODHDOptionsChainsQueryParams, EODHDOptionsChainsData]):
    """EODHD US option chain, in the standard columnar shape."""

    @staticmethod
    def transform_query(params: dict[str, Any]) -> EODHDOptionsChainsQueryParams:
        return EODHDOptionsChainsQueryParams(**params)

    @staticmethod
    async def aextract_data(query, credentials, **kwargs) -> dict:  # pylint: disable=unused-argument
        from asyncio import to_thread

        def _sync():
            def _call(c):
                contracts = read_chain(c, query.symbol, query.expiration, date.today())
                if not contracts:
                    raise EmptyDataError(f"EODHD returned no option contracts for '{query.symbol}'.")
                traded = [row["tradetime"] for row in contracts if row.get("tradetime")]
                eod_date = max(traded)[:10] if traded else None
                close = None
                if eod_date:
                    bars = c.get_eod_historical_stock_market_data(
                        symbol=f"{query.symbol}.US", period="d",
                        from_date=eod_date, to_date=eod_date, order="a",
                    )
                    close = next((bar.get("close") for bar in bars or [] if bar.get("date") == eod_date), None)
                return {"contracts": contracts, "eod_date": eod_date, "underlying_price": close}

            return sdk_call(credentials, _call, f"option chain for '{query.symbol}'")

        return await to_thread(_sync)

    @staticmethod
    def transform_data(query, data: dict, **kwargs) -> EODHDOptionsChainsData:  # pylint: disable=unused-argument
        contracts = sorted(data["contracts"], key=lambda r: (r["exp_date"], r["strike"], r["type"]))
        columns: dict[str, list] = {
            column: [row.get(field) for row in contracts] for column, field in PASSTHROUGH.items()
        }
        for column, field in TRADED.items():
            columns[column] = [_price(row.get(field)) for row in contracts]
        columns["change"] = [row.get("change") if _price(row.get("previous")) else None for row in contracts]
        columns["change_percent"] = [
            row["pctchange"] / 100 if _price(row.get("previous")) and row.get("pctchange") is not None else None
            for row in contracts
        ]
        n = len(contracts)
        columns["underlying_symbol"] = [query.symbol] * n
        columns["underlying_price"] = [data.get("underlying_price")] * n
        columns["eod_date"] = [data.get("eod_date")] * n
        return EODHDOptionsChainsData.model_validate(columns)
