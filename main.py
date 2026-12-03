"""Bitcoin Prediction Price Tomorrow.

Entry for the make.fun bounty
``u-keen-pika-30-bitcoin-prediction-price-tomorrow-20f772fe``.

The program writes one specific Bitcoin closing-price prediction for
tomorrow, in US dollars, plus a short two-sentence reason, to
``$MAKEFUN_OUTPUT_DIR/entry.txt`` (default ``/output/entry.txt``).

The prediction is a hardcoded constant. The program makes no network
request at all, so the grading run is fully deterministic: the same
file is produced on every run.

How the prediction was chosen
-----------------------------
Live market snapshot taken at build time, 3 December 2026, 21:42 WIB,
from the public CoinGecko API
(https://api.coingecko.com/api/v3/simple/price?ids=bitcoin
 &vs_currencies=usd, plus the 7-day market chart endpoint):

* Live price: $53,585
* 24-hour change: -9.79 percent
* 24-hour trading volume: about $79.0 billion
* Intraday low: $51,288
* 7-day high: $61,701
* Price a day earlier: around $59,500

Bitcoin had just suffered a sharp one-day flush of almost 10 percent,
breaking below the $59,000 support area. Five candidate predictions
were judged against that live picture before one was picked:

1. $55,200, a partial oversold bounce. Dip buyers step in after a
   flush, but the broken support caps a full recovery. CHOSEN.
2. $52,800, a continued drift lower. Bearish momentum persists, yet
   the price had already bounced more than $2,000 off the intraday
   low, so fresh selling looks less likely than a pause.
3. $54,000, flat consolidation. Plausible, but a flat close after a
   10 percent flush underplays how often oversold markets retrace
   at least part of the drop the next day.
4. $56,500, a strong bounce reclaiming $55,000 to $56,000. Too
   optimistic: the selloff was too violent for a near-full recovery
   in one session, and sellers will defend that zone.
5. $51,500, a breakdown below the intraday low. Possible, but the
   low was already tested and held, and $79 billion of volume shows
   heavy two-way trading rather than a one-way collapse.

Candidate 1 wins: it respects the downtrend, it respects the
oversold bounce, and it sits between the intraday low ($51,288) and
the broken support ($59,000), closer to the live price than either
extreme. The predicted close of $55,200 is about 3 percent above the
live price of $53,585, a modest retracement of the day's fall.
"""

from __future__ import annotations

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# The prediction (hardcoded; no network access at grading time).
# ---------------------------------------------------------------------------

PREDICTED_PRICE_USD: int = 55200

LIVE_PRICE_USD_AT_BUILD: int = 53585
LIVE_CHANGE_24H_PCT_AT_BUILD: float = -9.79
INTRADAY_LOW_USD_AT_BUILD: int = 51288
BUILD_TIME_WIB: str = "3 December 2026, 21:42 WIB"
PRICE_SOURCE: str = "CoinGecko public API"

# The two-sentence reason, kept in sync with the chosen candidate.
# No em dash is used anywhere in the entry text.
REASON_SENTENCES: tuple[str, ...] = (
    "Bitcoin dropped almost 10 percent in 24 hours to $53,585 after "
    "falling as low as $51,288, so the market is heavily oversold and "
    "dip buyers are likely to lift it part of the way back.",
    "The bounce should stay modest though, because the sharp selloff "
    "broke the $59,000 support and sellers will defend the $55,000 "
    "to $56,000 zone.",
)


def sanity_check_prediction(price_usd: int, live_usd: int) -> None:
    """Guard the hardcoded prediction against a typo-level mistake.

    A one-day prediction should sit within 20 percent of the live price
    the build was based on: a bigger gap would mean the constant was
    mistyped or the market snapshot was stale. The chosen $55,200 is
    about 3 percent above the live $53,585, far inside the band.
    """
    if price_usd <= 0 or live_usd <= 0:
        raise ValueError("prices must be positive whole-dollar amounts")
    drift = abs(price_usd - live_usd) / live_usd
    if drift > 0.20:
        raise ValueError(
            f"predicted price ${price_usd:,} is {drift:.1%} away from "
            f"the live price ${live_usd:,}; refusing to write the entry"
        )


def format_price_usd(price_usd: int) -> str:
    """Format a whole-dollar price with a dollar sign and thousands separators.

    Example: ``55200`` becomes ``"$55,200"``. The entry must carry one
    specific price, not a range and not a vague "around" figure, so the
    formatted value is used verbatim as the first line of the entry.
    """
    if price_usd <= 0:
        raise ValueError("predicted price must be a positive whole-dollar amount")
    return f"${price_usd:,}"


def build_entry_text(price_usd: int, reasons: tuple[str, ...]) -> str:
    """Compose the full multi-line entry text from the price and reasons.

    The first line states the single specific predicted closing price
    for tomorrow. The following lines give the one-to-two sentence
    reason. A trailing newline is included so the file ends cleanly.
    """
    if not reasons:
        raise ValueError("at least one reason sentence is required")
    if len(reasons) > 2:
        raise ValueError("the entry allows at most two reason sentences")
    lines = [
        f"My prediction for Bitcoin's closing price tomorrow: "
        f"{format_price_usd(price_usd)}.",
    ]
    lines.extend(reasons)
    return "\n".join(lines) + "\n"


def resolve_output_dir() -> Path:
    """Resolve where entry.txt goes: $MAKEFUN_OUTPUT_DIR, else /output."""
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if raw:
        return Path(raw)
    return Path("/output")


def write_entry(output_dir: Path) -> Path:
    """Build the entry text and write it to ``entry.txt`` in output_dir.

    The directory is created if it does not exist yet. The path of the
    written file is returned so callers can report it.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    text = build_entry_text(PREDICTED_PRICE_USD, REASON_SENTENCES)
    target = output_dir / "entry.txt"
    target.write_text(text, encoding="utf-8")
    return target


def main() -> int:
    """Entry point: write the prediction file and report what was written."""
    sanity_check_prediction(PREDICTED_PRICE_USD, LIVE_PRICE_USD_AT_BUILD)
    target = write_entry(resolve_output_dir())
    print(f"Wrote prediction to {target}")
    print(f"Predicted Bitcoin close tomorrow: {format_price_usd(PREDICTED_PRICE_USD)}")
    print(f"Live price at build ({BUILD_TIME_WIB}, {PRICE_SOURCE}): "
          f"{format_price_usd(LIVE_PRICE_USD_AT_BUILD)} "
          f"({LIVE_CHANGE_24H_PCT_AT_BUILD:+.2f}% in 24h)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
