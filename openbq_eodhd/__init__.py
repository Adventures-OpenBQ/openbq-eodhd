# Copyright 2026 SecretoftheUniverse.com LLC. Licensed under the Apache License, Version 2.0.
# SPDX-License-Identifier: Apache-2.0

"""EODHD provider module for OpenBB."""

from openbb_core.provider.abstract.provider import Provider
from openbq_eodhd.transport import instrument_provider as _instrument_provider
from openbq_eodhd.capture import configured_bridge as _configured_capture_bridge

from openbq_eodhd.models.commodity import EODHDCommoditySpotPricesFetcher
from openbq_eodhd.models.credit import (
    EODHDHighQualityMarketCorporateBondFetcher,
    EODHDRiskPremiumFetcher,
)
from openbq_eodhd.models.filings import (
    EODHDCompanyFilingsFetcher,
    EODHDRevenueBusinessLineFetcher,
    EODHDRevenueGeographicFetcher,
)
from openbq_eodhd.models.rates import (
    EODHDEuropeanCentralBankInterestRatesFetcher,
    EODHDEuroShortTermRateFetcher,
    EODHDFederalFundsRateFetcher,
    EODHDOvernightBankFundingRateFetcher,
    EODHDSOFRFetcher,
    EODHDSONIAFetcher,
)
from openbq_eodhd.models.real_estate import EODHDHousePriceIndexFetcher
from openbq_eodhd.models.calendar import (
    EODHDCalendarEarningsFetcher,
    EODHDCalendarIpoFetcher,
    EODHDCalendarSplitsFetcher,
    EODHDEconomicCalendarFetcher,
)
from openbq_eodhd.models.corporate_actions import (
    EODHDHistoricalDividendsFetcher,
    EODHDHistoricalSplitsFetcher,
)
from openbq_eodhd.models.crypto_historical import EODHDCryptoHistoricalFetcher
from openbq_eodhd.models.currency import (
    EODHDCurrencyPairsFetcher,
    EODHDCurrencySnapshotsFetcher,
)
from openbq_eodhd.models.currency_historical import EODHDCurrencyHistoricalFetcher
from openbq_eodhd.models.dividend_yield import EODHDTrailingDivYieldFetcher
from openbq_eodhd.models.equity_historical import EODHDEquityHistoricalFetcher
from openbq_eodhd.models.esg import EODHDEsgScoreFetcher
from openbq_eodhd.models.etf import (
    EODHDEtfCountriesFetcher,
    EODHDEtfHoldingsFetcher,
    EODHDEtfInfoFetcher,
    EODHDEtfSectorsFetcher,
)
from openbq_eodhd.models.earnings_vs_estimates import EODHDEarningsVsEstimatesFetcher
from openbq_eodhd.models.estimates import (
    EODHDAnalystEstimatesFetcher,
    EODHDForwardEpsEstimatesFetcher,
    EODHDHistoricalEpsFetcher,
    EODHDPriceTargetConsensusFetcher,
)
from openbq_eodhd.models.fundamental import (
    EODHDBalanceSheetFetcher,
    EODHDCashFlowStatementFetcher,
    EODHDIncomeStatementFetcher,
)
from openbq_eodhd.models.government import EODHDGovernmentTradesFetcher
from openbq_eodhd.models.index import (
    EODHDAvailableIndicesFetcher,
    EODHDIndexConstituentsFetcher,
    EODHDIndexHistoricalFetcher,
)
from openbq_eodhd.models.insider import EODHDInsiderTradingFetcher
from openbq_eodhd.models.macro import (
    EODHDConsumerPriceIndexFetcher,
    EODHDCountryProfileFetcher,
    EODHDEconomicIndicatorsFetcher,
    EODHDGdpNominalFetcher,
    EODHDGdpRealFetcher,
    EODHDUnemploymentFetcher,
)
from openbq_eodhd.models.market_cap import EODHDHistoricalMarketCapFetcher
from openbq_eodhd.models.options import EODHDOptionsChainsFetcher
from openbq_eodhd.models.metrics import (
    EODHDFinancialRatiosFetcher,
    EODHDKeyMetricsFetcher,
)
from openbq_eodhd.models.news import (
    EODHDCompanyNewsFetcher,
    EODHDWorldNewsFetcher,
)
from openbq_eodhd.models.profile import (
    EODHDEquityInfoFetcher,
    EODHDKeyExecutivesFetcher,
    EODHDShareStatisticsFetcher,
)
from openbq_eodhd.models.quote import EODHDEquityQuoteFetcher
from openbq_eodhd.models.ownership import (
    EODHDEquityOwnershipFetcher,
    EODHDInstitutionalOwnershipFetcher,
)
from openbq_eodhd.models.screener import EODHDEquityScreenerFetcher
from openbq_eodhd.models.search import (
    EODHDCryptoSearchFetcher,
    EODHDEquitySearchFetcher,
    EODHDEtfSearchFetcher,
)
from openbq_eodhd.models.treasury import (
    EODHDTipsYieldsFetcher,
    EODHDTreasuryRatesFetcher,
    EODHDYieldCurveFetcher,
)

__all__ = [
    "EODHDEquityHistoricalFetcher",
    "EODHDCryptoHistoricalFetcher",
    "EODHDCurrencyHistoricalFetcher",
    "EODHDIncomeStatementFetcher",
    "EODHDBalanceSheetFetcher",
    "EODHDCashFlowStatementFetcher",
    "EODHDHistoricalDividendsFetcher",
    "EODHDHistoricalSplitsFetcher",
    "EODHDInstitutionalOwnershipFetcher",
    "EODHDEquityOwnershipFetcher",
    "EODHDInsiderTradingFetcher",
    "EODHDHistoricalEpsFetcher",
    "EODHDAnalystEstimatesFetcher",
    "EODHDForwardEpsEstimatesFetcher",
    "EODHDEarningsVsEstimatesFetcher",
    "EODHDPriceTargetConsensusFetcher",
    "EODHDCalendarEarningsFetcher",
    "EODHDCalendarIpoFetcher",
    "EODHDCalendarSplitsFetcher",
    "EODHDEconomicCalendarFetcher",
    "EODHDEquitySearchFetcher",
    "EODHDEtfSearchFetcher",
    "EODHDCryptoSearchFetcher",
    "EODHDEquityScreenerFetcher",
    "EODHDCurrencyPairsFetcher",
    "EODHDCurrencySnapshotsFetcher",
    "EODHDAvailableIndicesFetcher",
    "EODHDIndexHistoricalFetcher",
    "EODHDHistoricalMarketCapFetcher",
    "EODHDWorldNewsFetcher",
    "EODHDTreasuryRatesFetcher",
    "EODHDYieldCurveFetcher",
    "EODHDGovernmentTradesFetcher",
    "EODHDEtfInfoFetcher",
    "EODHDEtfHoldingsFetcher",
    "EODHDEtfSectorsFetcher",
    "EODHDEtfCountriesFetcher",
    "EODHDTrailingDivYieldFetcher",
    "EODHDEquityInfoFetcher",
    "EODHDEquityQuoteFetcher",
    "EODHDKeyMetricsFetcher",
    "EODHDFinancialRatiosFetcher",
    "EODHDShareStatisticsFetcher",
    "EODHDKeyExecutivesFetcher",
    "EODHDCompanyNewsFetcher",
    "EODHDEsgScoreFetcher",
    "EODHDEconomicIndicatorsFetcher",
    "EODHDGdpRealFetcher",
    "EODHDGdpNominalFetcher",
    "EODHDConsumerPriceIndexFetcher",
    "EODHDUnemploymentFetcher",
    "EODHDCountryProfileFetcher",
    "EODHDOptionsChainsFetcher",
    "EODHDCompanyFilingsFetcher",
    "EODHDRevenueBusinessLineFetcher",
    "EODHDRevenueGeographicFetcher",
    "EODHDIndexConstituentsFetcher",
    "EODHDSOFRFetcher",
    "EODHDFederalFundsRateFetcher",
    "EODHDOvernightBankFundingRateFetcher",
    "EODHDSONIAFetcher",
    "EODHDEuroShortTermRateFetcher",
    "EODHDEuropeanCentralBankInterestRatesFetcher",
    "EODHDTipsYieldsFetcher",
    "EODHDHighQualityMarketCorporateBondFetcher",
    "EODHDRiskPremiumFetcher",
    "EODHDCommoditySpotPricesFetcher",
    "EODHDHousePriceIndexFetcher",
    "eodhd_provider",
]

eodhd_provider = Provider(
    name="eodhd",
    website="https://eodhd.com",
    description=(
        "EOD Historical Data (EODHD) APIs. Historical pricing for equities/ETFs, "
        "crypto, and forex (end-of-day + intraday); fundamentals (income, balance "
        "sheet, cash flow); corporate actions (dividends, splits); ownership "
        "(institutional and fund holders) and insider transactions; company "
        "profiles, quotes, key metrics/ratios, share statistics, executives "
        "and company news; analyst "
        "estimates (historical EPS, forward estimates, price-target consensus); "
        "calendars (upcoming earnings, IPOs, splits, economic events); search, "
        "screener and index/forex reference data; ETF profiles and holdings; "
        "world news; US Treasury rates and yield curve; congressional trades; "
        "historical market cap; macro indicators (GDP, CPI, unemployment, "
        "country profiles); reference and policy rates (SOFR, EFFR, OBFR, SONIA, "
        "ESTR, ECB), real yields and the HQM corporate curve; country risk "
        "premiums; house prices; commodity spot prices; SEC filings and revenue "
        "segments; index constituents; and end-of-day US options chains "
        "(marketplace subscription)."
    ),
    # Becomes the credential field `eodhd_api_key` (env: EODHD_API_KEY).
    credentials=["api_key"],
    fetcher_dict={
        "EquityHistorical": EODHDEquityHistoricalFetcher,
        "EtfHistorical": EODHDEquityHistoricalFetcher,
        "CryptoHistorical": EODHDCryptoHistoricalFetcher,
        "CurrencyHistorical": EODHDCurrencyHistoricalFetcher,
        "IncomeStatement": EODHDIncomeStatementFetcher,
        "BalanceSheet": EODHDBalanceSheetFetcher,
        "CashFlowStatement": EODHDCashFlowStatementFetcher,
        "HistoricalDividends": EODHDHistoricalDividendsFetcher,
        "HistoricalSplits": EODHDHistoricalSplitsFetcher,
        "InstitutionalOwnership": EODHDInstitutionalOwnershipFetcher,
        "EquityOwnership": EODHDEquityOwnershipFetcher,
        "InsiderTrading": EODHDInsiderTradingFetcher,
        "HistoricalEps": EODHDHistoricalEpsFetcher,
        "AnalystEstimates": EODHDAnalystEstimatesFetcher,
        "ForwardEpsEstimates": EODHDForwardEpsEstimatesFetcher,
        "PriceTargetConsensus": EODHDPriceTargetConsensusFetcher,
        "EarningsVsEstimates": EODHDEarningsVsEstimatesFetcher,  # non-standard: eodhd-only route
        "CalendarEarnings": EODHDCalendarEarningsFetcher,
        "CalendarIpo": EODHDCalendarIpoFetcher,
        "CalendarSplits": EODHDCalendarSplitsFetcher,
        "EconomicCalendar": EODHDEconomicCalendarFetcher,
        "EquitySearch": EODHDEquitySearchFetcher,
        "EtfSearch": EODHDEtfSearchFetcher,
        "CryptoSearch": EODHDCryptoSearchFetcher,
        "EquityScreener": EODHDEquityScreenerFetcher,
        "CurrencyPairs": EODHDCurrencyPairsFetcher,
        "CurrencySnapshots": EODHDCurrencySnapshotsFetcher,
        "AvailableIndices": EODHDAvailableIndicesFetcher,
        "IndexHistorical": EODHDIndexHistoricalFetcher,
        "HistoricalMarketCap": EODHDHistoricalMarketCapFetcher,
        "WorldNews": EODHDWorldNewsFetcher,
        "TreasuryRates": EODHDTreasuryRatesFetcher,
        "YieldCurve": EODHDYieldCurveFetcher,
        "GovernmentTrades": EODHDGovernmentTradesFetcher,
        "EtfInfo": EODHDEtfInfoFetcher,
        "EtfHoldings": EODHDEtfHoldingsFetcher,
        "EtfSectors": EODHDEtfSectorsFetcher,
        "EtfCountries": EODHDEtfCountriesFetcher,
        "TrailingDividendYield": EODHDTrailingDivYieldFetcher,
        "EquityInfo": EODHDEquityInfoFetcher,
        "EquityQuote": EODHDEquityQuoteFetcher,
        "KeyMetrics": EODHDKeyMetricsFetcher,
        "FinancialRatios": EODHDFinancialRatiosFetcher,
        "ShareStatistics": EODHDShareStatisticsFetcher,
        "KeyExecutives": EODHDKeyExecutivesFetcher,
        "CompanyNews": EODHDCompanyNewsFetcher,
        "EsgScore": EODHDEsgScoreFetcher,  # deprecated: stale 2019 beta feed
        "EconomicIndicators": EODHDEconomicIndicatorsFetcher,
        "GdpReal": EODHDGdpRealFetcher,
        "GdpNominal": EODHDGdpNominalFetcher,
        "ConsumerPriceIndex": EODHDConsumerPriceIndexFetcher,
        "Unemployment": EODHDUnemploymentFetcher,
        "CountryProfile": EODHDCountryProfileFetcher,
        "OptionsChains": EODHDOptionsChainsFetcher,  # Marketplace add-on: US Stock Options
        # All-In-One endpoints, wired after 9.0.1.
        "CompanyFilings": EODHDCompanyFilingsFetcher,
        "RevenueBusinessLine": EODHDRevenueBusinessLineFetcher,
        "RevenueGeographic": EODHDRevenueGeographicFetcher,
        "IndexConstituents": EODHDIndexConstituentsFetcher,
        "SOFR": EODHDSOFRFetcher,
        "FederalFundsRate": EODHDFederalFundsRateFetcher,
        "OvernightBankFundingRate": EODHDOvernightBankFundingRateFetcher,
        "SONIA": EODHDSONIAFetcher,
        "EuroShortTermRate": EODHDEuroShortTermRateFetcher,
        "EuropeanCentralBankInterestRates": EODHDEuropeanCentralBankInterestRatesFetcher,
        "TipsYields": EODHDTipsYieldsFetcher,
        "HighQualityMarketCorporateBond": EODHDHighQualityMarketCorporateBondFetcher,
        "RiskPremium": EODHDRiskPremiumFetcher,
        "CommoditySpotPrices": EODHDCommoditySpotPricesFetcher,
        "HousePriceIndex": EODHDHousePriceIndexFetcher,
    },
    repr_name="EOD Historical Data (EODHD)",
)

# --- obb.eodhd.* mirror namespace -------------------------------------------
# Register every fetcher under a SECOND, eodhd-only model key `Eodhd<Std>`, so
# the mirror commands generated in eodhd_router.py have a model that no other
# provider offers -- their provider choice is therefore exactly eodhd. This is
# the FINRA source-package pattern (openbb_finra._key), made unconditional: our
# images always install the standard routers, so a "mirror only when absent"
# rule would leave obb.eodhd.* empty. Registering the alias for EVERY key
# (including the non-standard EquityTicks) is deliberate: the extra model is
# invisible without a router command, and the generator only mounts commands
# for keys that have a row in its MIRRORS table (i.e. a standard path), so
# EquityTicks gets an EodhdEquityTicks model but no route.
for _std_key, _fetcher in list(eodhd_provider.fetcher_dict.items()):
    eodhd_provider.fetcher_dict[f"Eodhd{_std_key}"] = _fetcher

# Managed deployments fail startup without their shared durable bridge.
_configured_capture_bridge()

_instrument_provider(eodhd_provider)
