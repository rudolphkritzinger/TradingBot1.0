//+------------------------------------------------------------------+
//| TradingBot/Core/RiskSizer.mqh                                    |
//| Turns "risk 0.25% of the account" into a lot size.               |
//| Always rounds DOWN. If even the smallest lot would risk too      |
//| much, the trade is refused (never rounded up).                   |
//+------------------------------------------------------------------+
#ifndef TB_RISKSIZER_MQH
#define TB_RISKSIZER_MQH

#include "Common.mqh"

// Highest risk per trade the bot accepts, whatever the settings file says.
// Bitcoin: 2.5% (the Extreme profile, results/2026-12-24_BTC_risk_limits_sweep.md). Every other market: 0.5%.
double TB_MaxRiskPct(const string market)
  {
   return((market == "BTC") ? 2.5 : 0.5);
  }

bool TB_RiskPctAllowed(const string market, const double riskPct)
  {
   return(riskPct > 0.0 && riskPct <= TB_MaxRiskPct(market) + 1e-9);
  }

// Pure maths, no broker calls, so the self-test script can check it.
// Returns 0 and fills `why` when no valid size exists.
double TB_LotsFromRisk(const double riskMoney, const double stopDistance,
                       const double tickSize, const double tickValue,
                       const double step, const double minVol, const double maxVol, string &why)
  {
   why = "";
   if(riskMoney <= 0.0)
     {
      why = "risk money is zero";
      return(0.0);
     }
   if(stopDistance <= 0.0)
     {
      why = "stop distance is zero";
      return(0.0);
     }
   if(tickSize <= 0.0 || tickValue <= 0.0 || step <= 0.0)
     {
      why = "symbol tick size/value/step not available";
      return(0.0);
     }
   double lossPerLot = stopDistance / tickSize * tickValue;
   double raw = riskMoney / lossPerLot;
   double lots = MathFloor(raw / step + 1e-9) * step;
   if(lots < minVol - 1e-12)
     {
      why = StringFormat("smallest lot %.2f would risk %.2f, more than allowed %.2f", minVol, minVol * lossPerLot, riskMoney);
      return(0.0);
     }
   if(lots > maxVol)
      lots = MathFloor(maxVol / step + 1e-9) * step;
   return(NormalizeDouble(lots, TB_VolumeDigits(step)));
  }

// Money lost per lot if price moves `distance` against us
double TB_MoneyForDistance(const string sym, const double distance, const double lots)
  {
   double ts = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_SIZE);
   double tv = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE_LOSS);
   if(tv <= 0.0)
      tv = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE);
   if(ts <= 0.0 || tv <= 0.0)
      return(0.0);
   return(MathAbs(distance) / ts * tv * lots);
  }

// Trade size in account money (for the 3x exposure limit)
double TB_Notional(const string sym, const double lots, const double price)
  {
   double ts = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_SIZE);
   double tv = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE);
   if(ts <= 0.0 || tv <= 0.0)
      return(0.0);
   return(lots * price / ts * tv);
  }

// Lot size for this symbol, entry and stop
double TB_LotsForRisk(const string sym, const double riskMoney, const double entry, const double sl, string &why)
  {
   double ts = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_SIZE);
   double tv = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE_LOSS);
   if(tv <= 0.0)
      tv = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE);
   return(TB_LotsFromRisk(riskMoney, MathAbs(entry - sl), ts, tv,
                          SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP),
                          SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN),
                          SymbolInfoDouble(sym, SYMBOL_VOLUME_MAX), why));
  }

#endif
//+------------------------------------------------------------------+
