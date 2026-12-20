//+------------------------------------------------------------------+
//| TradingBot/US500_Skeleton.mq5                                    |
//| Walking-skeleton bot for US500 (Exness symbol US500m).           |
//|                                                                  |
//| DEMO ONLY. It refuses to start on a live/real account.           |
//| The built-in strategy is a PLACEHOLDER with NO tested edge.      |
//| Purpose: prove the plumbing end to end (sizing, hard stops,      |
//| loss caps, kill switch, filters, logging), not to make money.    |
//|                                                                  |
//| Layout:                                                          |
//|   Core/     bot loop (BotEngine), time maths, sizing, orders,    |
//|             filters, logging                                     |
//|   Guard/    portfolio guard: limits across all markets           |
//|   Strategies/  swappable strategy modules (ORB placeholder, drill)|
//|   config/profiles/US500_risk.set  the confirmed risk settings    |
//+------------------------------------------------------------------+
#property copyright   "TradingBot1.0"
#property version     "0.10"
#property description "US500 walking-skeleton bot. DEMO ONLY: refuses live accounts."
#property description "Strategy is a PLACEHOLDER with NO tested edge (ORB failed its backtest)."

#include <TradingBot\Core\BotEngine.mqh>
#include <TradingBot\Strategies\US500_ORB_Placeholder.mqh>
#include <TradingBot\Strategies\Drill.mqh>

//==================================================================
// Inputs. Names of the risk inputs match config/profiles/US500_risk.set
//==================================================================
input group "=== DEMO ONLY. Strategy has NO tested edge. ==="
input ENUM_TB_STRATEGY InpStrategy          = TB_STRAT_ORB_PLACEHOLDER; // Strategy module

input group "Per trade"
input double InpRiskPerTradePct             = 0.25;  // Risk per trade, % of equity
input group "Loss brakes (account-wide, all markets together)"
input double InpDailyLossCapPct             = 1.0;   // Daily loss cap, %
input double InpWeeklyLossCapPct            = 3.0;   // Weekly loss cap, %
input double InpKillSwitchDDPct             = 12.0;  // Kill switch: % below equity peak
input int    InpMaxLossStreak               = 4;     // Losses in a row, then stop for the day
input group "Position limits"
input int    InpMaxTradesTotal              = 2;     // Max open trades, all markets
input int    InpMaxTradesPerSymbol          = 1;     // Max open trades per market
input int    InpMaxNewTradesPerDay          = 3;     // Max new trades per day, this market
input double InpMaxExposureX                = 3.0;   // Max total trade size, x account equity
input int    InpMaxLeverage                 = 100;   // Refuse to trade if account leverage is above 1:N
input string InpCorrelatedSymbols           = "US500m,US500,BTCUSDm,BTCUSD"; // These count as ONE open trade
input group "Filters"
input double InpMaxSpreadMult               = 1.5;   // Skip if spread > N x normal for the hour
input int    InpFlatBeforeRolloverMin       = 30;    // No new trades +/- N min around rollover
input bool   InpRolloverFlatten             = true;  // Also close open trades in the rollover window
input int    InpEIANewsPauseMin             = 0;     // EIA oil report pause, min (0 = off; US500)
input int    InpUSNewsPauseMin              = 15;    // High-impact news pause, min either side
input int    InpSkipUSOpenMin               = 15;    // No new trades in first N min after 09:30 NY
input bool   InpFlatByFriday                = true;  // Flat before the weekend
input int    InpFridayFlatHourUTC           = 19;    // Friday cut-off hour, UTC (19 = 21:00 SA time)
input bool   InpBlockIfNoNewsData           = true;  // Demo/live: block trades if the news calendar is down
input int    InpSpreadLookbackDays          = 20;    // Days of history for "normal spread"

input group "ORB placeholder (NO tested edge)"
input int    InpORBBoxMinutes               = 30;    // Box length from 09:30 NY, min
input int    InpORBEntryCutoffMin           = 120;   // Last entry, min after 09:30 NY (120 = 11:30)
input int    InpORBExitMin                  = 150;   // Time exit, min after 09:30 NY (150 = 12:00)
input bool   InpORBUseBoxFilter             = true;  // Skip unusually small/large boxes
input double InpORBMinBoxMult               = 0.5;   // Min box vs 20-day median
input double InpORBMaxBoxMult               = 2.0;   // Max box vs 20-day median
input bool   InpORBSkipFirstFriday          = true;  // Skip first Friday (US jobs report)

input group "Drill (plumbing test only)"
input double InpDrillStopPoints             = 10.0;  // Drill stop distance, index points
input int    InpDrillHoldMin                = 10;    // Drill closes after N min

input group "Technical"
input long   InpMagic                       = 2612500; // Bot ID on orders (2612000-2612999)
input int    InpServerUTCOffsetHours        = 0;     // Broker server clock minus UTC (Exness = 0)
input int    InpMaxSlippagePoints           = 50;    // Max slippage, points (50 = 0.50 index points)
input int    InpHeartbeatMin                = 60;    // Write a status line every N min (0 = off)

//==================================================================
CBotEngine g_bot;

int OnInit()
  {
   if(InpORBBoxMinutes < 5 || InpORBEntryCutoffMin <= InpORBBoxMinutes || InpORBExitMin < InpORBEntryCutoffMin)
     {
      Print("TradingBot: bad input: ORB times must be box < cut-off <= exit");
      return(INIT_PARAMETERS_INCORRECT);
     }
   TBRiskSettings r;
   r.riskPct = InpRiskPerTradePct;
   r.dailyCapPct = InpDailyLossCapPct;
   r.weeklyCapPct = InpWeeklyLossCapPct;
   r.killPct = InpKillSwitchDDPct;
   r.maxLossStreak = InpMaxLossStreak;
   r.maxTotal = InpMaxTradesTotal;
   r.maxPerSymbol = InpMaxTradesPerSymbol;
   r.maxNewPerDay = InpMaxNewTradesPerDay;
   r.maxExposureX = InpMaxExposureX;
   r.maxSpreadMult = InpMaxSpreadMult;
   r.rolloverMin = InpFlatBeforeRolloverMin;
   r.rolloverFlatten = InpRolloverFlatten;
   r.eiaPauseMin = InpEIANewsPauseMin;
   r.newsPauseMin = InpUSNewsPauseMin;
   r.skipOpenMin = InpSkipUSOpenMin;
   r.flatByFriday = InpFlatByFriday;
   r.fridayFlatHourUTC = InpFridayFlatHourUTC;
   r.maxLeverage = InpMaxLeverage;
   r.correlatedGroup = InpCorrelatedSymbols;
   r.blockIfNoNews = InpBlockIfNoNewsData;

   TBEngineSettings e;
   e.magic = InpMagic;
   e.serverOffsetHours = InpServerUTCOffsetHours;
   e.maxSlippagePoints = InpMaxSlippagePoints;
   e.heartbeatMin = InpHeartbeatMin;
   e.spreadLookbackDays = InpSpreadLookbackDays;

   CStrategyBase *strategy = NULL;
   if(InpStrategy == TB_STRAT_DRILL)
     {
      CStrategyDrill *d = new CStrategyDrill();
      d.Configure(InpDrillStopPoints, InpDrillHoldMin);
      strategy = d;
      e.orderComment = "TB drill";
     }
   else
     {
      CStrategyORBPlaceholder *orb = new CStrategyORBPlaceholder();
      orb.Configure(InpORBBoxMinutes, InpORBEntryCutoffMin, InpORBExitMin, InpORBUseBoxFilter,
                    InpORBMinBoxMult, InpORBMaxBoxMult, InpORBSkipFirstFriday);
      strategy = orb;
      e.orderComment = "TB ORB placeholder";
     }
   int rc = g_bot.Init(_Symbol, e, r, strategy);   // the bot now owns `strategy` and deletes it on exit
   if(rc != INIT_SUCCEEDED)
      return(rc);
   EventSetTimer(5);
   return(INIT_SUCCEEDED);
  }

void OnDeinit(const int reason)
  {
   EventKillTimer();
   g_bot.Deinit(reason);
  }

void OnTick()  { g_bot.Process(); }
void OnTimer() { g_bot.Process(); }

void OnTradeTransaction(const MqlTradeTransaction &trans, const MqlTradeRequest &request, const MqlTradeResult &result)
  {
   g_bot.OnTradeTx(trans);
  }
//+------------------------------------------------------------------+
