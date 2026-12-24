//+------------------------------------------------------------------+
//| TradingBot/ETH_TrendH4.mq5                                       |
//| ETH 4-hour trend breakout bot (Exness symbol ETHUSDm).           |
//|                                                                  |
//| DEMO ONLY. It refuses to start on a live/real account, and on    |
//| the Bitcoin bot's demo account (the two would share the brakes). |
//| Strategy: the Bitcoin bot's exact rules (n20_k4_sma200), run by  |
//| the same code. No setting was chosen for ETH.                    |
//| Evidence: results/2026-12-23_Coins_TrendH4_stage1.md. On its own |
//| ETH missed three lines of the fixed bar, and it was the best of  |
//| eight coins, so expect less than the backtest shows.             |
//|                                                                  |
//| Attach to an ETHUSDm chart in its OWN MT5 terminal and load      |
//| config/profiles/ETH_trend.set. Guide: docs/eth-trend-bot.md      |
//+------------------------------------------------------------------+
#property copyright   "TradingBot1.0"
#property version     "0.10"
#property description "ETH trend breakout H4 (the Bitcoin bot's rules, n20_k4_sma200). DEMO ONLY: refuses live accounts."
#property description "Long losing streaks are normal: ~1 in 3 trades wins, winners average about +3R."

#include <TradingBot\Core\BotEngine.mqh>
#include <TradingBot\Strategies\ETH_TrendH4.mqh>
#include <TradingBot\Strategies\Drill.mqh>

// Strategy choice for the ETH bot
enum ENUM_TB_ETH_STRATEGY
  {
   TB_ETH_TREND_H4 = 0,  // ETH trend breakout H4 (Bitcoin bot's rules; demo test pending)
   TB_ETH_DRILL    = 1   // Plumbing drill: one small test trade per day, then exit
  };

//==================================================================
// Inputs. Same names as the Bitcoin bot; values in config/profiles/ETH_trend.set
//==================================================================
input group "=== DEMO ONLY ==="
input ENUM_TB_ETH_STRATEGY InpStrategy      = TB_ETH_TREND_H4; // Strategy module
input long   InpBitcoinBotAccount           = 492047911; // Refuse to run on this account (the Bitcoin bot's demo)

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
input string InpCorrelatedSymbols           = "US500m,US500,BTCUSDm,BTCUSD,ETHUSDm,ETHUSD"; // These count as ONE open trade
input group "Filters"
input double InpMaxSpreadMult               = 1.5;   // Skip if spread > N x normal for the hour
input int    InpFlatBeforeRolloverMin       = 30;    // No new trades +/- N min around rollover
input bool   InpRolloverFlatten             = false; // Also close open trades at rollover (false = hold, like the backtest)
input int    InpEIANewsPauseMin             = 0;     // EIA oil report pause, min (oil only; ignored for ETH)
input int    InpUSNewsPauseMin              = 15;    // High-impact USD news pause, min either side
input int    InpSkipUSOpenMin               = 0;     // No new trades in first N min after 09:30 NY (0 for ETH)
input bool   InpFlatByFriday                = false; // Flat before the weekend (ETH: no, ignored)
input int    InpFridayFlatHourUTC           = 19;    // Friday cut-off hour, UTC (unused for ETH)
input bool   InpBlockIfNoNewsData           = true;  // Demo/live: block trades if the news calendar is down
input int    InpSpreadLookbackDays          = 20;    // Days of history for "normal spread"

input group "ETH trend breakout H4 (frozen, same as the Bitcoin bot: change = new test)"
input int    InpTrendLookbackBars           = 20;    // Breakout of the previous N H4 bars
input int    InpTrendSMABars                = 200;   // Direction filter: SMA of the previous N closes
input int    InpTrendATRBars                = 20;    // ATR length, H4 bars
input double InpTrendInitStopATR            = 2.0;   // Initial stop, x ATR
input double InpTrendTrailATR               = 4.0;   // Trailing stop, x ATR behind the best price
input int    InpTrendNoEntryHourUTC         = 20;    // No entries in the H4 bar starting at this UTC hour

input group "Drill (plumbing test only)"
input double InpDrillStopPoints             = 15.0;  // Drill stop distance, USD per ETH
input int    InpDrillHoldMin                = 10;    // Drill closes after N min

input group "Technical"
input long   InpMagic                       = 2612200; // Bot ID on orders (2612000-2612999)
input int    InpServerUTCOffsetHours        = 0;     // Broker server clock minus UTC (Exness = 0)
input int    InpMaxSlippagePoints           = 100;   // Max slippage, points (100 = 1 USD if a point is 0.01)
input int    InpHeartbeatMin                = 60;    // Write a status line every N min (0 = off)

//==================================================================
CBotEngine g_bot;

int OnInit()
  {
   if(MQLInfoInteger(MQL_TESTER) == 0 && AccountInfoInteger(ACCOUNT_LOGIN) == InpBitcoinBotAccount)
     {
      Print("TradingBot: this is the Bitcoin bot's demo account. The ETH bot needs its own account in its own MT5. Removed.");
      Alert("TradingBot: the ETH bot refuses to run on the Bitcoin bot's account.");
      return(INIT_FAILED);
     }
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
   if(InpStrategy == TB_ETH_DRILL)
     {
      CStrategyDrill *d = new CStrategyDrill();
      d.Configure(InpDrillStopPoints, InpDrillHoldMin);
      strategy = d;
      e.orderComment = "TB drill";
     }
   else
     {
      CStrategyETHTrendH4 *t = new CStrategyETHTrendH4();
      t.Configure(InpTrendLookbackBars, InpTrendInitStopATR, InpTrendTrailATR, InpTrendSMABars, InpTrendATRBars, InpTrendNoEntryHourUTC);
      strategy = t;
      e.orderComment = "TB ETH trend H4";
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
