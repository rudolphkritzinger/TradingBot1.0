//+------------------------------------------------------------------+
//| TradingBot/Strategies/ETH_TrendH4.mqh                            |
//| ETH 4-hour trend breakout: the Bitcoin bot's rules, unchanged.   |
//| It runs the same code (BTC_TrendH4.mqh) and only changes the     |
//| names in the log, so the two bots cannot drift apart.            |
//|                                                                  |
//| Evidence, Feb 2018 - Dec 2025, Binance prices, assumed costs:    |
//| 406 trades, PF 1.79, +176.8R, worst drop 19.6R. It missed three  |
//| lines of the fixed bar (drop, 95% random, always-long) and was   |
//| the best of eight coins, so the numbers flatter it.              |
//| DEMO ONLY.                                                       |
//+------------------------------------------------------------------+
#ifndef TB_ETH_TRENDH4_MQH
#define TB_ETH_TRENDH4_MQH

#include "BTC_TrendH4.mqh"

class CStrategyETHTrendH4 : public CStrategyBTCTrendH4
  {
public:
   virtual string    Name(void) { return("ETH trend breakout H4 (Bitcoin bot's rules, n20_k4_sma200)"); }
   virtual bool      HasTestedEdge(void) { return(false); }   // missed the fixed bar on its own; the demo decides

   virtual string    SettingsText(void)
     {
      string s = CStrategyBTCTrendH4::SettingsText();
      int cut = StringFind(s, "Backtest");        // drop the Bitcoin backtest numbers
      if(cut > 0)
         s = StringSubstr(s, 0, cut);
      return(s + "ETH backtest 2018-25: PF 1.79 on 406 trades, but it missed the fixed bar");
     }

   virtual bool      CheckEntry(TBSignal &sig)
     {
      if(!CStrategyBTCTrendH4::CheckEntry(sig))
         return(false);
      StringReplace(sig.reason, "BTC break", "ETH break");
      return(true);
     }
  };

#endif
//+------------------------------------------------------------------+
