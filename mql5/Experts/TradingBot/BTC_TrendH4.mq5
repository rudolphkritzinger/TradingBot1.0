//+------------------------------------------------------------------+
//| TradingBot/BTC_TrendH4.mq5                                       |
//| BTC 4-hour trend breakout bot (Exness symbol BTCUSDm).           |
//|                                                                  |
//| DEMO ONLY. It refuses to start on a live/real account.           |
//| Strategy: frozen setting n20_k4_sma200 from the v1b backtest     |
//| (backtests/btc_trend_v1b.py). Passed the 2026 hold-out once      |
//| (PF 1.21, 62 trades); the demo forward test (step 9) decides     |
//| whether it ever goes near the live account.                      |
//|                                                                  |
//| Attach to a BTCUSDm chart (any timeframe; H4 is easiest to watch)|
//| and load config/profiles/BTC_trend.set.                          |
//+------------------------------------------------------------------+
#property copyright   "TradingBot1.0"
#property version     "0.20"
#property description "BTC trend breakout H4 (v1b, n20_k4_sma200). DEMO ONLY: refuses live accounts."
#property description "Long losing streaks are normal: ~1 in 3 trades wins, winners average about +3R."

#include <TradingBot\Core\BotEngine.mqh>
#include <TradingBot\Strategies\BTC_TrendH4.mqh>
#include <TradingBot\Strategies\Drill.mqh>

//==================================================================
// Inputs. Same names as the US500 bot; values in config/profiles/BTC_trend.set
//==================================================================
input group "=== DEMO ONLY ==="
input ENUM_TB_BTC_STRATEGY InpStrategy      = TB_BTC_TREND_H4; // Strategy module

input group "Per trade"
input double InpRiskPerTradePct             = 0.25;  // Risk per trade, % of equity (on the initial 2 ATR stop)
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
input bool   InpRolloverFlatten             = false; // Also close open trades at rollover (false = hold, like the backtest)
input int    InpEIANewsPauseMin             = 0;     // EIA oil report pause, min (oil only; ignored for BTC)
input int    InpUSNewsPauseMin              = 15;    // High-impact USD news pause, min either side
input int    InpSkipUSOpenMin               = 0;     // No new trades in first N min after 09:30 NY (0 for BTC)
input bool   InpFlatByFriday                = false; // Flat before the weekend (BTC: no, ignored)
input int    InpFridayFlatHourUTC           = 19;    // Friday cut-off hour, UTC (unused for BTC)
input bool   InpBlockIfNoNewsData           = true;  // Demo/live: block trades if the news calendar is down
input int    InpSpreadLookbackDays          = 20;    // Days of history for "normal spread"

input group "BTC trend breakout H4 (frozen v1b settings: change = new test)"
input int    InpTrendLookbackBars           = 20;    // Breakout of the previous N H4 bars
input int    InpTrendSMABars                = 200;   // Direction filter: SMA of the previous N closes
input int    InpTrendATRBars                = 20;    // ATR length, H4 bars
input double InpTrendInitStopATR            = 2.0;   // Initial stop, x ATR
input double InpTrendTrailATR               = 4.0;   // Trailing stop, x ATR behind the best price
input int    InpTrendNoEntryHourUTC         = 20;    // No entries in the H4 bar starting at this UTC hour

input group "Drill (plumbing test only)"
input double InpDrillStopPoints             = 300.0; // Drill stop distance, USD per BTC
input int    InpDrillHoldMin                = 10;    // Drill closes after N min

input group "Technical"
input long   InpMagic                       = 2612100; // Bot ID on orders (2612000-2612999)
input int    InpServerUTCOffsetHours        = 0;     // Broker server clock minus UTC (Exness = 0)
input int    InpMaxSlippagePoints           = 2000;  // Max slippage, points (2000 = 20 USD)
input int    InpHeartbeatMin                = 60;    // Write a status line every N min (0 = off)

//==================================================================
CBotEngine g_bot;

int OnInit()
  {
   if(InpTrendLookbackBars < 2 || InpTrendSMABars < 2 || InpTrendATRBars < 2 || InpTrendInitStopATR <= 0.0 || InpTrendTrailATR <= 0.0)
     {
      Print("TradingBot: bad input: trend settings must be positive");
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
   if(InpStrategy == TB_BTC_DRILL)
     {
      CStrategyDrill *d = new CStrategyDrill();
      d.Configure(InpDrillStopPoints, InpDrillHoldMin);
      strategy = d;
      e.orderComment = "TB drill";
     }
   else
     {
      CStrategyBTCTrendH4 *t = new CStrategyBTCTrendH4();
      t.Configure(InpTrendLookbackBars, InpTrendInitStopATR, InpTrendTrailATR, InpTrendSMABars, InpTrendATRBars, InpTrendNoEntryHourUTC);
      strategy = t;
      e.orderComment = "TB BTC trend H4 v1b";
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
