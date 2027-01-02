"""100% synthetic E*TRADE-shaped fixtures. No real accounts, names, or tickers."""

from __future__ import annotations

VIEW_SUMMARY_ALL_POSITIONS_CSV = """Account Summary
Account,Net Account Value,Total Gain $,Total Gain %,Day's Gain Unrealized $,Day's Gain Unrealized %,Available For Withdrawal,Cash Purchasing Power
"Demo Brokerage - x9001",15000.00,2000.00,15.38,70.00,0.47,2500.00,2500.00

View Summary - All Positions
Filters applied:
Symbol,Security type(s),Sort by,Sort order,
,All,Symbol,Asc,

Symbol,Last Price $,Change $,Change %,Quantity,Price Paid $,Day's Gain $,Total Gain $,Total Gain %,Value $
SYNTH1,100.00,1.00,1.01,50.0000,90.00,50.00,500.00,11.11,5000.00
,09/01/2020,,,20.0000,80.00,,,400.00,2000.00
,03/15/2022,,,30.0000,96.67,,,100.00,3000.00
SYNTH2,25.00,0.10,0.40,200.0000,20.00,20.00,1000.00,25.00,5000.00
,01/10/2021,,,200.0000,20.00,,,1000.00,5000.00
DEMOETF,50.00,0.00,0.00,50.0000,40.00,0.00,500.00,25.00,2500.00
CASH,,,,,,,,,2500.00,
TOTAL,,,,300.0000,,,,,15000.00,

Generated at Jul 01 2026 10:00 AM ET
"""

# Real E*TRADE quirk: CASH value cell is empty; PortfolioCashOnDeposit is the next
# line immediately before TOTAL. Account label uses "<Type> -NNNN" (no x prefix).
VIEW_SUMMARY_TWO_LINE_CASH_CSV = """Account Summary
Account,Net Account Value,Total Gain $,Total Gain %,Day's Gain Unrealized $,Day's Gain Unrealized %,Available For Withdrawal,Cash Purchasing Power
"Traditional IRA -9001",15000.00,2000.00,15.38,70.00,0.47,2500.00,2500.00

View Summary - All Positions
Filters applied:
Symbol,Security type(s),Sort by,Sort order,
,All,Symbol,Asc,

Symbol,Last Price $,Change $,Change %,Quantity,Price Paid $,Day's Gain $,Total Gain $,Total Gain %,Value $
SYNTH1,100.00,1.00,1.01,50.0000,90.00,50.00,500.00,11.11,5000.00
,09/01/2020,,,20.0000,80.00,,,400.00,2000.00
,03/15/2022,,,30.0000,96.67,,,100.00,3000.00
SYNTH2,25.00,0.10,0.40,200.0000,20.00,20.00,1000.00,25.00,5000.00
,01/10/2021,,,200.0000,20.00,,,1000.00,5000.00
DEMOETF,50.00,0.00,0.00,50.0000,40.00,0.00,500.00,25.00,2500.00
CASH,,,,,,,,,
,,,,,,,,,2500.00
TOTAL,,,,300.0000,,,,,15000.00,

Generated at Jul 01 2026 10:00 AM ET
"""

VIEW_SUMMARY_EMPTY_HOLDINGS_CSV = """Account Summary
Account,Net Account Value,Total Gain $,Total Gain %,Day's Gain Unrealized $,Day's Gain Unrealized %,Available For Withdrawal,Cash Purchasing Power
"Demo Brokerage - x9001",2500.00,0.00,0.00,0.00,0.00,2500.00,2500.00

View Summary - All Positions
Filters applied:
Symbol,Security type(s),Sort by,Sort order,
,All,Symbol,Asc,

Symbol,Last Price $,Change $,Change %,Quantity,Price Paid $,Day's Gain $,Total Gain $,Total Gain %,Value $
CASH,,,,,,,,,2500.00,
TOTAL,,,,,,,,,0.00,

Generated at Jul 01 2026 10:00 AM ET
"""

LEGACY_LOT_LEVEL_CSV = """Account 900001001 Positions, as of 07/01/26 at 10:00 AM EST
Position,Qty,Date Acquired,Term,Cost Basis,UL Price,UL Change,Mark,Mark Change,Net Cost Basis,Today's Net Gain,Open Net Gain,Market Value,Bid,Ask,Earnings Date
Demo Brokerage - x9001,--,--,--,--,--,--,--,--,--,--,--,--,--,--,--
    SYNTH1 +50 Shares (2 lots),50,09/01/2020,LT,4500,100,1,100,1,4500,50,500,5000,--,--,--
    20  09/01/2020,20,09/01/2020,LT,1600,100,1,100,1,1600,20,400,2000,--,--,--
    30  03/15/2022,30,03/15/2022,LT,2900,100,1,100,1,2900,30,100,3000,--,--,--
Cash on Deposit: $2500.00,--,--,--,--,--,--,--,--,--,--,--,--,--,--,--
"""

EXPECTED_SYMBOL_MV = {
    "SYNTH1": 5000.00,
    "SYNTH2": 5000.00,
    "DEMOETF": 2500.00,
}
EXPECTED_TOTAL_MV = 12500.00
EXPECTED_CASH_DEPOSIT = 2500.00
EXPECTED_NAV = 15000.00
