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
//|   Core/     time maths, sizing, orders, filters, logging         |
//|   Guard/    portfolio guard: limits across all markets           |
//|   Strategies/  swappable strategy modules (ORB placeholder, drill)|
//|   config/profiles/US500_risk.set  the confirmed risk settings    |
//+------------------------------------------------------------------+
#property copyright   "TradingBot1.0"
#property version     "0.10"
#property description "US500 walking-skeleton bot. DEMO ONLY: refuses live accounts."
#property description "Strategy is a PLACEHOLDER with NO tested edge (ORB failed its backtest)."

#include <TradingBot\Core\Common.mqh>
#include <TradingBot\Core\TimeUtils.mqh>
#include <TradingBot\Core\Logger.mqh>
#include <TradingBot\Core\RiskSizer.mqh>
#include <TradingBot\Core\MarketProfile.mqh>
#include <TradingBot\Core\SpreadFilter.mqh>
#include <TradingBot\Core\NewsFilter.mqh>
#include <TradingBot\Core\OrderManager.mqh>
#include <TradingBot\Guard\PortfolioGuard.mqh>
#include <TradingBot\Strategies\StrategyBase.mqh>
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
input int    InpFlatBeforeRolloverMin       = 30;    // Flat and no trades +/- N min around rollover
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
CTimeUtils        g_time;
CLogger           g_log;
CSpreadFilter     g_spread;
CNewsFilter       g_news;
CPortfolioGuard   g_guard;
COrderManager     g_orders;
TBMarketProfile   g_profile;
CStrategyBase    *g_strategy = NULL;
CStrategyORBPlaceholder *g_orb = NULL;
bool              g_ready = false;
datetime          g_lastHeartbeat = 0;
int               g_blockDay = 0;

//+------------------------------------------------------------------+
bool IsDemoOrTester()
  {
   if(MQLInfoInteger(MQL_TESTER) != 0)
      return(true);           // the Strategy Tester never touches real money
   return((ENUM_ACCOUNT_TRADE_MODE)AccountInfoInteger(ACCOUNT_TRADE_MODE) == ACCOUNT_TRADE_MODE_DEMO);
  }

//+------------------------------------------------------------------+
bool InputsValid(string &why)
  {
   if(InpRiskPerTradePct <= 0.0 || InpRiskPerTradePct > 0.5)
     {
      why = "risk per trade must be above 0 and at most 0.5% (confirmed value 0.25%)";
      return(false);
     }
   if(InpDailyLossCapPct <= 0.0 || InpWeeklyLossCapPct <= 0.0 || InpKillSwitchDDPct <= 0.0)
     {
      why = "loss caps and kill switch must all be above 0";
      return(false);
     }
   if(InpMaxTradesTotal < 1 || InpMaxTradesPerSymbol < 1 || InpMaxNewTradesPerDay < 1)
     {
      why = "position limits must be at least 1";
      return(false);
     }
   if(!TB_IsBotMagic(InpMagic))
     {
      why = StringFormat("magic number must be between %d and %d", TB_MAGIC_MIN, TB_MAGIC_MAX);
      return(false);
     }
   if(InpORBBoxMinutes < 5 || InpORBEntryCutoffMin <= InpORBBoxMinutes || InpORBExitMin < InpORBEntryCutoffMin)
     {
      why = "ORB times must be box < cut-off <= exit";
      return(false);
     }
   return(true);
  }

//+------------------------------------------------------------------+
int OnInit()
  {
   g_time.Init(InpServerUTCOffsetHours);
   g_log.Init(_Symbol, InpMagic, GetPointer(g_time));

   //--- 1. DEMO LOCK
   if(!IsDemoOrTester())
     {
      g_log.Event("START", "FAIL", "NOT A DEMO ACCOUNT: this bot only runs on demo until roadmap step 9 passes. Removed.");
      Alert("TradingBot: NOT a demo account. The skeleton bot refuses to run on live/real accounts.");
      return(INIT_FAILED);
     }

   //--- 2. market profile
   if(!TB_LoadProfile(_Symbol, g_profile))
     {
      g_log.Event("START", "FAIL", "no market profile for " + _Symbol + ": attach to a US500m chart");
      return(INIT_FAILED);
     }

   //--- 3. inputs
   string why;
   if(!InputsValid(why))
     {
      g_log.Event("START", "FAIL", "bad input: " + why);
      return(INIT_PARAMETERS_INCORRECT);
     }

   //--- tester runs start clean (no kill switch or streak left over from another test)
   if(MQLInfoInteger(MQL_TESTER) != 0)
      GlobalVariablesDeleteAll(TB_GV_PREFIX);

   //--- 4. modules
   g_spread.Init(_Symbol, InpSpreadLookbackDays);
   g_news.Init(g_profile.newsCurrency);
   g_orders.Init(_Symbol, InpMagic, InpMaxSlippagePoints, GetPointer(g_log));

   TBRiskSettings s;
   s.riskPct = InpRiskPerTradePct;
   s.dailyCapPct = InpDailyLossCapPct;
   s.weeklyCapPct = InpWeeklyLossCapPct;
   s.killPct = InpKillSwitchDDPct;
   s.maxLossStreak = InpMaxLossStreak;
   s.maxTotal = InpMaxTradesTotal;
   s.maxPerSymbol = InpMaxTradesPerSymbol;
   s.maxNewPerDay = InpMaxNewTradesPerDay;
   s.maxExposureX = InpMaxExposureX;
   s.maxSpreadMult = InpMaxSpreadMult;
   s.rolloverMin = InpFlatBeforeRolloverMin;
   s.eiaPauseMin = g_profile.eiaRelevant ? InpEIANewsPauseMin : 0;
   s.newsPauseMin = InpUSNewsPauseMin;
   s.skipOpenMin = InpSkipUSOpenMin;
   s.flatByFriday = InpFlatByFriday && g_profile.flatForWeekend;
   s.fridayFlatHourUTC = InpFridayFlatHourUTC;
   s.maxLeverage = InpMaxLeverage;
   s.correlatedGroup = InpCorrelatedSymbols;
   s.blockIfNoNews = InpBlockIfNoNewsData;
   g_guard.Init(s, GetPointer(g_time), GetPointer(g_log), GetPointer(g_spread), GetPointer(g_news));

   //--- 5. strategy (swappable)
   if(InpStrategy == TB_STRAT_DRILL)
     {
      CStrategyDrill *d = new CStrategyDrill();
      d.Configure(InpDrillStopPoints, InpDrillHoldMin);
      g_strategy = d;
     }
   else
     {
      g_orb = new CStrategyORBPlaceholder();
      g_orb.Configure(InpORBBoxMinutes, InpORBEntryCutoffMin, InpORBExitMin, InpORBUseBoxFilter,
                      InpORBMinBoxMult, InpORBMaxBoxMult, InpORBSkipFirstFriday);
      g_strategy = g_orb;
     }
   g_strategy.Init(_Symbol, GetPointer(g_time), GetPointer(g_log));

   //--- 6. start-up log: everything needed to compare with the backtest later
   long lev = AccountInfoInteger(ACCOUNT_LEVERAGE);
   g_log.Event("START", "INFO", "TradingBot " + TB_VERSION + " on " + _Symbol + (MQLInfoInteger(MQL_TESTER) ? " (Strategy Tester)" : " (DEMO account)"),
               StringFormat("strategy: %s; tested edge: %s; %s", g_strategy.Name(), g_strategy.HasTestedEdge() ? "yes" : "NO", g_strategy.SettingsText()));
   g_log.Event("START", "INFO", "risk settings",
               StringFormat("risk %.2f%%, day cap %.1f%%, week cap %.1f%%, kill %.1f%%, streak %d, open %d total / %d per market, new %d/day, exposure %.1fx, leverage max 1:%d (account 1:%d), spread %.1fx, rollover +/-%d min, news +/-%d min, skip open %d min, Friday flat %s at %02d:00 UTC",
                            InpRiskPerTradePct, InpDailyLossCapPct, InpWeeklyLossCapPct, InpKillSwitchDDPct, InpMaxLossStreak,
                            InpMaxTradesTotal, InpMaxTradesPerSymbol, InpMaxNewTradesPerDay, InpMaxExposureX, InpMaxLeverage, (int)lev,
                            InpMaxSpreadMult, InpFlatBeforeRolloverMin, InpUSNewsPauseMin, InpSkipUSOpenMin, s.flatByFriday ? "on" : "off", InpFridayFlatHourUTC));
   if(MQLInfoInteger(MQL_TESTER) == 0)
     {
      long detected = (long)(TimeTradeServer() - TimeGMT());
      int detectedH = (int)MathRound((double)detected / 3600.0);
      if(detectedH != InpServerUTCOffsetHours)
         g_log.Event("START", "INFO", StringFormat("WARNING: server clock looks like UTC%+d but input says UTC%+d. NY times may be off.", detectedH, InpServerUTCOffsetHours));
      if(!TerminalInfoInteger(TERMINAL_TRADE_ALLOWED))
         g_log.Event("START", "INFO", "WARNING: Algo Trading button is off in MT5: the bot cannot trade until you turn it on");
     }
   if(lev > InpMaxLeverage)
      g_log.Event("START", "INFO", StringFormat("WARNING: account leverage 1:%d is above 1:%d. The guard will block every trade until you change it.", (int)lev, InpMaxLeverage));

   g_guard.Update();
   g_log.Event("START", "INFO", "guard status", g_guard.StatusText());

   EventSetTimer(5);
   g_ready = true;
   return(INIT_SUCCEEDED);
  }

//+------------------------------------------------------------------+
void OnDeinit(const int reason)
  {
   EventKillTimer();
   g_log.Event("STOP", "INFO", "bot stopped, reason code " + IntegerToString(reason));
   if(g_strategy != NULL)
     {
      delete g_strategy;
      g_strategy = NULL;
      g_orb = NULL;
     }
   g_ready = false;
  }

//+------------------------------------------------------------------+
void Heartbeat()
  {
   if(InpHeartbeatMin <= 0)
      return;
   datetime now = TimeCurrent();
   if(g_lastHeartbeat != 0 && now - g_lastHeartbeat < InpHeartbeatMin * 60)
      return;
   g_lastHeartbeat = now;
   g_log.Event("HEARTBEAT", "INFO", "status", g_guard.StatusText());
  }

//+------------------------------------------------------------------+
//| The main loop: brakes first, then exits, then (maybe) an entry.  |
//+------------------------------------------------------------------+
void Process()
  {
   if(!g_ready)
      return;
   if(!IsDemoOrTester())
     {
      g_log.EventOnce("demo", "GUARD", "BLOCK", "account is not demo: doing nothing");
      return;
     }
   string why;
   g_guard.Update();
   Heartbeat();

   int today = TB_DayKey(TimeCurrent());
   if(today != g_blockDay)
     {
      g_blockDay = today;
      g_log.ClearOnce("entry-block");
     }

   //--- 1. brakes and time rules: close everything that must close
   ulong pos = g_orders.OwnPosition();
   if(g_guard.MustFlatten(why))
     {
      g_log.EventOnce("flatten", "GUARD", "FLAT", why);
      if(g_guard.KillActive() || StringFind(why, "loss cap") >= 0)
        {
         // account-wide brake: close every TradingBot position (try at most every 30 s)
         static datetime lastCloseAll = 0;
         if(TimeCurrent() - lastCloseAll >= 30 || pos != 0)
           {
            lastCloseAll = TimeCurrent();
            g_orders.CloseAllBot(why);
           }
        }
      else
         if(pos != 0)
            g_orders.CloseOwn(why);
      return;
     }
   g_log.ClearOnce("flatten");

   //--- 2. open position: make sure it has a stop, then ask the strategy about exits
   if(pos != 0)
     {
      if(PositionSelectByTicket(pos))
        {
         if(PositionGetDouble(POSITION_SL) <= 0.0)
           {
            g_log.Event("ORDER", "FAIL", "open position found WITHOUT stop-loss: closing for safety");
            g_orders.Close(pos, "missing stop-loss");
            return;
           }
         datetime opened = (datetime)PositionGetInteger(POSITION_TIME);
         if(g_strategy.ShouldExit(opened, why))
            g_orders.Close(pos, why);
        }
      return;
     }

   //--- 3. no position: holiday check, then ask the strategy for an entry
   if(g_orb != NULL && g_news.Refresh() && g_news.IsHolidayToday())
      g_orb.SkipToday("US holiday (economic calendar)");

   TBSignal sig;
   sig.dir = TB_FLAT;
   sig.sl = 0.0;
   sig.reason = "";
   if(!g_strategy.CheckEntry(sig))
      return;
   if(sig.dir != TB_BUY && sig.dir != TB_SELL)
      return;
   if(sig.sl <= 0.0)
     {
      g_log.Event("SIGNAL", "BLOCK", "strategy gave no stop-loss: refused", sig.reason);
      g_strategy.OnEntryResult(false, true);
      return;
     }

   double entry = (sig.dir == TB_BUY) ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double base = MathMin(AccountInfoDouble(ACCOUNT_EQUITY), AccountInfoDouble(ACCOUNT_BALANCE));
   double riskMoney = base * InpRiskPerTradePct / 100.0;
   double lots = TB_LotsForRisk(_Symbol, riskMoney, entry, sig.sl, why);
   if(lots <= 0.0)
     {
      g_log.EventOnce("entry-block", "GUARD", "BLOCK", "sizing: " + why, sig.reason);
      g_strategy.OnEntryResult(false, true);
      return;
     }
   if(!g_orders.StopValid(sig.dir, sig.sl, why))
     {
      g_log.EventOnce("entry-block", "GUARD", "BLOCK", "stop: " + why, sig.reason);
      g_strategy.OnEntryResult(false, true);
      return;
     }
   if(!g_guard.CanOpen(_Symbol, sig.dir, lots, entry, sig.sl, why))
     {
      g_log.EventOnce("entry-block", "GUARD", "BLOCK", why, sig.reason);
      g_strategy.OnEntryResult(false, true);
      return;
     }
   g_log.ClearOnce("entry-block");
   g_log.Event("GUARD", "ALLOW", StringFormat("%s %.2f lots, entry ~%.2f, stop %.2f, risk %.2f", TB_DirText(sig.dir), lots, entry, sig.sl, riskMoney), sig.reason);

   string comment = (InpStrategy == TB_STRAT_DRILL) ? "TB drill" : "TB ORB placeholder";
   ulong ticket = g_orders.Open(sig.dir, lots, sig.sl, comment);
   g_strategy.OnEntryResult(ticket != 0, false);
   g_guard.Invalidate();
  }

//+------------------------------------------------------------------+
void OnTick()  { Process(); }
void OnTimer() { Process(); }

//+------------------------------------------------------------------+
//| Every deal of this bot goes into the trades log.                 |
//+------------------------------------------------------------------+
void OnTradeTransaction(const MqlTradeTransaction &trans, const MqlTradeRequest &request, const MqlTradeResult &result)
  {
   if(trans.type != TRADE_TRANSACTION_DEAL_ADD)
      return;
   g_guard.Invalidate();
   if(!HistoryDealSelect(trans.deal))
      return;
   if(HistoryDealGetInteger(trans.deal, DEAL_MAGIC) != InpMagic)
      return;
   if(HistoryDealGetString(trans.deal, DEAL_SYMBOL) != _Symbol)
      return;

   long entry = HistoryDealGetInteger(trans.deal, DEAL_ENTRY);
   long type = HistoryDealGetInteger(trans.deal, DEAL_TYPE);
   long posId = HistoryDealGetInteger(trans.deal, DEAL_POSITION_ID);
   double price = HistoryDealGetDouble(trans.deal, DEAL_PRICE);
   double vol = HistoryDealGetDouble(trans.deal, DEAL_VOLUME);
   double profit = HistoryDealGetDouble(trans.deal, DEAL_PROFIT);
   double swap = HistoryDealGetDouble(trans.deal, DEAL_SWAP);
   double comm = HistoryDealGetDouble(trans.deal, DEAL_COMMISSION) + HistoryDealGetDouble(trans.deal, DEAL_FEE);
   string comment = HistoryDealGetString(trans.deal, DEAL_COMMENT);
   string gvRisk = TB_GV_PREFIX + "R_" + IntegerToString(posId);

   if(entry == DEAL_ENTRY_IN)
     {
      double sl = 0.0;
      if(PositionSelectByTicket((ulong)posId))
         sl = PositionGetDouble(POSITION_SL);
      if(sl <= 0.0)
         sl = HistoryDealGetDouble(trans.deal, DEAL_SL);
      double risk = (sl > 0.0) ? TB_MoneyForDistance(_Symbol, price - sl, vol) : 0.0;
      GlobalVariableSet(gvRisk, risk);
      g_log.Trade(trans.deal, posId, "IN", (type == DEAL_TYPE_BUY) ? "BUY" : "SELL", vol, price, sl,
                  profit, swap, comm, risk, "", comment);
     }
   else
     {
      double risk = GlobalVariableCheck(gvRisk) ? GlobalVariableGet(gvRisk) : 0.0;
      long r = HistoryDealGetInteger(trans.deal, DEAL_REASON);
      string why = "other";
      if(r == DEAL_REASON_SL)
         why = "stop-loss";
      else
         if(r == DEAL_REASON_TP)
            why = "take-profit";
         else
            if(r == DEAL_REASON_EXPERT)
               why = "bot";
            else
               if(r == DEAL_REASON_SO)
                  why = "broker stop-out";
               else
                  if(r == DEAL_REASON_CLIENT || r == DEAL_REASON_MOBILE || r == DEAL_REASON_WEB)
                     why = "manual";
      // the closing deal's type is the opposite of the position: a SELL deal closes a BUY
      g_log.Trade(trans.deal, posId, "OUT", (type == DEAL_TYPE_SELL) ? "BUY" : "SELL", vol, price,
                  HistoryDealGetDouble(trans.deal, DEAL_SL), profit, swap, comm, risk, why, comment);
      if(!PositionSelectByTicket((ulong)posId))
         GlobalVariableDel(gvRisk);
     }
  }
//+------------------------------------------------------------------+
