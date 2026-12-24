//+------------------------------------------------------------------+
//| TradingBot/Core/MarketProfile.mqh                                |
//| Fixed facts per market. The numbers you may want to change       |
//| (risk %, caps, filters) live in the .set file in                 |
//| config/profiles/ instead.                                        |
//| Active: US500 (skeleton), BTC and ETH (trend). USOIL parked.     |
//+------------------------------------------------------------------+
#ifndef TB_MARKETPROFILE_MQH
#define TB_MARKETPROFILE_MQH

#include "Common.mqh"

struct TBMarketProfile
  {
   string            name;              // "US500"
   string            symbols;           // chart symbols this profile accepts
   string            newsCurrency;      // calendar currency for the news pause
   int               sessionOpenNYMin;  // minutes after midnight NY (570 = 09:30)
   int               sessionCloseNYMin; // 960 = 16:00
   bool              flatForWeekend;    // must be flat before the weekend
   bool              eiaRelevant;       // pause for the EIA oil report (oil only)
  };

bool TB_LoadProfile(const string symbol, TBMarketProfile &p)
  {
   // --- S&P 500 CFD (Exness symbol US500m on the Standard account) ---
   if(TB_InList(symbol, "US500m,US500,US500.,US500c"))
     {
      p.name = "US500";
      p.symbols = "US500m,US500,US500.,US500c";
      p.newsCurrency = "USD";
      p.sessionOpenNYMin = 570;
      p.sessionCloseNYMin = 960;
      p.flatForWeekend = true;
      p.eiaRelevant = false;
      return(true);
     }
   // --- Bitcoin CFD (Exness symbol BTCUSDm). Trades 24/7; held over weekends. ---
   if(TB_InList(symbol, "BTCUSDm,BTCUSD,BTCUSD.,BTCUSDc"))
     {
      p.name = "BTC";
      p.symbols = "BTCUSDm,BTCUSD,BTCUSD.,BTCUSDc";
      p.newsCurrency = "USD";        // CPI, Fed and other high-impact USD news
      p.sessionOpenNYMin = 0;
      p.sessionCloseNYMin = 1440;
      p.flatForWeekend = false;
      p.eiaRelevant = false;
      return(true);
     }
   // --- Ethereum CFD (Exness symbol ETHUSDm). Trades 24/7; held over weekends. ---
   if(TB_InList(symbol, "ETHUSDm,ETHUSD,ETHUSD.,ETHUSDc"))
     {
      p.name = "ETH";
      p.symbols = "ETHUSDm,ETHUSD,ETHUSD.,ETHUSDc";
      p.newsCurrency = "USD";
      p.sessionOpenNYMin = 0;
      p.sessionCloseNYMin = 1440;
      p.flatForWeekend = false;
      p.eiaRelevant = false;
      return(true);
     }
   // USOIL: parked. Add its profile here later.
   return(false);
  }

#endif
//+------------------------------------------------------------------+
