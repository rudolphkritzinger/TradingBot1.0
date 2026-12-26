//+------------------------------------------------------------------+
//| TradingBot/TeamC_H4.mq5                                          |
//| Team C demo bot: the Bitcoin rules and the ETH rules side by     |
//| side on ONE account, with one shared set of loss brakes.         |
//|                                                                  |
//| DEMO ONLY. It refuses to start on a live/real account, and on an |
//| account where another TradingBot bot has ever traded.            |
//| Strategies: BTC_TrendH4.mqh and ETH_TrendH4.mqh, unchanged, with |
//| the same frozen settings as BTC_trend.set and ETH_trend.set.     |
//| Left out of team C: the funding fees (Exness has none) and index |
//| dips (failed, results/2026-12-26_TeamC_bot_checks.md).           |
//|                                                                  |
//| Shared by the account: daily cap, weekly cap, kill switch.       |
//| Per coin: losing-streak pause, new trades a day, one open trade. |
//|                                                                  |
//| Attach ONCE, to a BTCUSDm chart, in its OWN MT5 terminal and     |
//| load config/profiles/TeamC.set. It trades both coins from that   |
//| one chart. Guide: docs/team-c-bot.md                             |
//+------------------------------------------------------------------+
#property copyright   "TradingBot1.0"
#property version     "0.10"
#property description "Team C: Bitcoin and ETH trend breakout H4 on one account with shared brakes. DEMO ONLY: refuses live accounts."
#property description "Attach once, to a BTCUSDm chart. It trades both coins."

#include <TradingBot\Core\BotEngine.mqh>
#include <TradingBot\Strategies\BTC_TrendH4.mqh>
#include <TradingBot\Strategies\ETH_TrendH4.mqh>
#include <TradingBot\Strategies\Drill.mqh>

enum ENUM_TB_TEAM_MODE
  {
   TB_TEAM_REAL  = 0,  // The two trend strategies
   TB_TEAM_DRILL = 1   // Plumbing drill: one small test trade per coin per day, then exit
  };

//==================================================================
// Inputs. Values in config/profiles/TeamC.set
//==================================================================
input group "=== DEMO ONLY ==="
input ENUM_TB_TEAM_MODE InpMode             = TB_TEAM_REAL; // What to run
input bool   InpRunBTC                      = true;  // Player 1: Bitcoin
input bool   InpRunETH                      = true;  // Player 2: ETH
input string InpBTCSymbol                   = "BTCUSDm"; // Bitcoin symbol
input string InpETHSymbol                   = "ETHUSDm"; // ETH symbol
input long   InpBitcoinBotAccount           = 492047911; // Refuse to run on this account (the Bitcoin bot's demo)

input group "Per trade"
input double InpRiskPerTradePct             = 0.25;  // Risk per trade, % of equity (on the initial 2 ATR stop)
input group "Loss brakes (whole account, both coins together)"
input double InpDailyLossCapPct             = 1.0;   // Daily loss cap, %
input double InpWeeklyLossCapPct            = 3.0;   // Weekly loss cap, %
input double InpKillSwitchDDPct             = 12.0;  // Kill switch: % below equity peak
input group "Limits per coin"
input int    InpMaxLossStreak               = 4;     // Losses in a row on one coin, then that coin stops for the day
input int    InpMaxTradesPerSymbol          = 1;     // Max open trades per coin
input int    InpMaxNewTradesPerDay          = 3;     // Max new trades per day, per coin
input group "Position limits"
input int    InpMaxTradesTotal              = 2;     // Max open trades, both coins
input double InpMaxExposureX                = 3.0;   // Max total trade size, x account equity
input int    InpMaxLeverage                 = 100;   // Refuse to trade if account leverage is above 1:N
input string InpCorrelatedSymbols           = "";    // These count as ONE open trade (empty: BTC and ETH may both be open)
input group "Filters"
input double InpMaxSpreadMult               = 1.5;   // Skip if spread > N x normal for the hour
input int    InpFlatBeforeRolloverMin       = 30;    // No new trades +/- N min around rollover
input bool   InpRolloverFlatten             = false; // Also close open trades at rollover (false = hold, like the backtest)
input int    InpUSNewsPauseMin              = 15;    // High-impact USD news pause, min either side
input bool   InpBlockIfNoNewsData           = true;  // Demo/live: block trades if the news calendar is down
input int    InpSpreadLookbackDays          = 20;    // Days of history for "normal spread"

input group "Trend breakout H4, both coins (frozen: change = new test)"
input int    InpTrendLookbackBars           = 20;    // Breakout of the previous N H4 bars
input int    InpTrendSMABars                = 200;   // Direction filter: SMA of the previous N closes
input int    InpTrendATRBars                = 20;    // ATR length, H4 bars
input double InpTrendInitStopATR            = 2.0;   // Initial stop, x ATR
input double InpTrendTrailATR               = 4.0;   // Trailing stop, x ATR behind the best price
input int    InpTrendNoEntryHourUTC         = 20;    // No entries in the H4 bar starting at this UTC hour

input group "Drill (plumbing test only)"
input double InpDrillStopBTC                = 300.0; // Drill stop distance, USD per BTC
input double InpDrillStopETH                = 15.0;  // Drill stop distance, USD per ETH
input int    InpDrillHoldMin                = 10;    // Drill closes after N min

input group "Technical"
input long   InpMagicBTC                    = 2612310; // Bot ID on Bitcoin orders (2612000-2612999)
input long   InpMagicETH                    = 2612320; // Bot ID on ETH orders (2612000-2612999)
input int    InpServerUTCOffsetHours        = 0;     // Broker server clock minus UTC (Exness = 0)
input int    InpMaxSlippagePointsBTC        = 2000;  // Max slippage Bitcoin, points (2000 = 20 USD)
input int    InpMaxSlippagePointsETH        = 100;   // Max slippage ETH, points (100 = 1 USD if a point is 0.01)
input int    InpHeartbeatMin                = 60;    // Write a status line every N min (0 = off)

//==================================================================
CBotEngine g_btc;
CBotEngine g_eth;
bool g_btcOn = false;
bool g_ethOn = false;

bool IsForeignMagic(const long magic)
  {
   return(TB_IsBotMagic(magic) && magic != InpMagicBTC && magic != InpMagicETH);
  }

// Has another TradingBot bot (e.g. the ETH bot) ever traded on this account?
bool OtherBotOnAccount(void)
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      if(PositionGetTicket(i) != 0 && IsForeignMagic(PositionGetInteger(POSITION_MAGIC)))
         return(true);
     }
   if(!HistorySelect(0, TimeCurrent() + 60))
      return(false);
   for(int i = HistoryDealsTotal() - 1; i >= 0; i--)
     {
      ulong d = HistoryDealGetTicket(i);
      if(d != 0 && IsForeignMagic(HistoryDealGetInteger(d, DEAL_MAGIC)))
         return(true);
     }
   return(false);
  }

// Start one player: its own engine, its own bot ID, the same risk settings.
int StartPlayer(CBotEngine &bot, const string symbol, const long magic, const int slippage, const string comment,
                CStrategyBase *strategy, const TBRiskSettings &r)
  {
   TBEngineSettings e;
   e.magic = magic;
   e.serverOffsetHours = InpServerUTCOffsetHours;
   e.maxSlippagePoints = slippage;
   e.heartbeatMin = InpHeartbeatMin;
   e.spreadLookbackDays = InpSpreadLookbackDays;
   e.orderComment = comment;
   bot.OwnStreakOnly(magic);
   return(bot.Init(symbol, e, r, strategy));   // the engine now owns `strategy` and deletes it on exit
  }

CStrategyBase *MakeDrill(const double stopDistance)
  {
   CStrategyDrill *d = new CStrategyDrill();
   d.Configure(stopDistance, InpDrillHoldMin);
   return(d);
  }

int OnInit()
  {
   bool tester = (MQLInfoInteger(MQL_TESTER) != 0);
   if(!tester && (AccountInfoInteger(ACCOUNT_LOGIN) == InpBitcoinBotAccount || OtherBotOnAccount()))
     {
      Print("TradingBot: another TradingBot bot uses this account. Team C needs its own account in its own MT5. Removed.");
      Alert("TradingBot: the team C bot refuses to run on another bot's account.");
      return(INIT_FAILED);
     }
   if(!InpRunBTC && !InpRunETH)
     {
      Print("TradingBot: bad input: both players are switched off");
      return(INIT_PARAMETERS_INCORRECT);
     }
   if(InpBTCSymbol == InpETHSymbol || InpMagicBTC == InpMagicETH)
     {
      Print("TradingBot: bad input: the two players need different symbols and different bot IDs");
      return(INIT_PARAMETERS_INCORRECT);
     }
   if(InpTrendLookbackBars < 2 || InpTrendSMABars < 2 || InpTrendATRBars < 2 || InpTrendInitStopATR <= 0.0 || InpTrendTrailATR <= 0.0)
     {
      Print("TradingBot: bad input: trend settings must be positive");
      return(INIT_PARAMETERS_INCORRECT);
     }
   if((InpRunBTC && !SymbolSelect(InpBTCSymbol, true)) || (InpRunETH && !SymbolSelect(InpETHSymbol, true)))
     {
      Print("TradingBot: symbol not found: check InpBTCSymbol and InpETHSymbol");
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
   r.eiaPauseMin = 0;                 // oil only
   r.newsPauseMin = InpUSNewsPauseMin;
   r.skipOpenMin = 0;                 // US500 only
   r.flatByFriday = false;            // coins are held over weekends
   r.fridayFlatHourUTC = 19;
   r.maxLeverage = InpMaxLeverage;
   r.correlatedGroup = InpCorrelatedSymbols;
   r.blockIfNoNews = InpBlockIfNoNewsData;

   bool drill = (InpMode == TB_TEAM_DRILL);
   if(InpRunBTC)
     {
      CStrategyBase *s = NULL;
      if(drill)
         s = MakeDrill(InpDrillStopBTC);
      else
        {
         CStrategyBTCTrendH4 *t = new CStrategyBTCTrendH4();
         t.Configure(InpTrendLookbackBars, InpTrendInitStopATR, InpTrendTrailATR, InpTrendSMABars, InpTrendATRBars, InpTrendNoEntryHourUTC);
         s = t;
        }
      g_btcOn = true;
      int rc = StartPlayer(g_btc, InpBTCSymbol, InpMagicBTC, InpMaxSlippagePointsBTC, drill ? "TB team drill" : "TB team BTC H4", s, r);
      if(rc != INIT_SUCCEEDED)
         return(rc);
     }
   if(InpRunETH)
     {
      CStrategyBase *s = NULL;
      if(drill)
         s = MakeDrill(InpDrillStopETH);
      else
        {
         CStrategyETHTrendH4 *t = new CStrategyETHTrendH4();
         t.Configure(InpTrendLookbackBars, InpTrendInitStopATR, InpTrendTrailATR, InpTrendSMABars, InpTrendATRBars, InpTrendNoEntryHourUTC);
         s = t;
        }
      g_ethOn = true;
      int rc = StartPlayer(g_eth, InpETHSymbol, InpMagicETH, InpMaxSlippagePointsETH, drill ? "TB team drill" : "TB team ETH H4", s, r);
      if(rc != INIT_SUCCEEDED)
         return(rc);
     }
   EventSetTimer(1);                  // the chart only ticks for its own symbol, so the timer serves the other coin
   return(INIT_SUCCEEDED);
  }

void OnDeinit(const int reason)
  {
   EventKillTimer();
   if(g_btcOn)
      g_btc.Deinit(reason);
   if(g_ethOn)
      g_eth.Deinit(reason);
   g_btcOn = false;
   g_ethOn = false;
  }

// One after the other, never at the same time, so both always see the same account state.
void RunPlayers(void)
  {
   if(g_btcOn)
      g_btc.Process();
   if(g_ethOn)
      g_eth.Process();
  }

void OnTick()  { RunPlayers(); }
void OnTimer() { RunPlayers(); }

void OnTradeTransaction(const MqlTradeTransaction &trans, const MqlTradeRequest &request, const MqlTradeResult &result)
  {
   if(g_btcOn)
      g_btc.OnTradeTx(trans);
   if(g_ethOn)
      g_eth.OnTradeTx(trans);
  }
//+------------------------------------------------------------------+
