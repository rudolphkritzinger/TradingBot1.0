//+------------------------------------------------------------------+
//| TradingBot/Core/MarketProfile.mqh                                |
//| Fixed facts per market. The numbers you may want to change       |
//| (risk %, caps, filters) live in the .set file in                 |
//| config/profiles/ instead.                                        |
//| Only US500 is active. BTC and USOIL are parked (project doc).    |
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
   // BTC and USOIL: parked until the US500 workflow is proven. Add their profile here later.
   return(false);
  }

#endif
//+------------------------------------------------------------------+
