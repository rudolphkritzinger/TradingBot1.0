//+------------------------------------------------------------------+
//| TradingBot/Core/BotEngine.mqh                                    |
//| The shared bot loop used by every market's .mq5 file:            |
//|   demo lock -> brakes -> exits/trailing stop -> entry via guard  |
//|   -> order with hard stop -> trade log.                          |
//| Each market's .mq5 only declares its inputs and picks a strategy.|
//+------------------------------------------------------------------+
#ifndef TB_BOTENGINE_MQH
#define TB_BOTENGINE_MQH

#include "Common.mqh"
#include "TimeUtils.mqh"
#include "Logger.mqh"
#include "RiskSizer.mqh"
#include "MarketProfile.mqh"
#include "SpreadFilter.mqh"
#include "NewsFilter.mqh"
#include "OrderManager.mqh"
#include "..\Guard\PortfolioGuard.mqh"
#include "..\Strategies\StrategyBase.mqh"

struct TBEngineSettings
  {
   long              magic;
   int               serverOffsetHours;
   int               maxSlippagePoints;
   int               heartbeatMin;
   int               spreadLookbackDays;
   string            orderComment;
  };

class CBotEngine
  {
private:
   CTimeUtils        m_time;
   CLogger           m_log;
   CSpreadFilter     m_spread;
   CNewsFilter       m_news;
   CPortfolioGuard   m_guard;
   COrderManager     m_orders;
   TBMarketProfile   m_profile;
   TBEngineSettings  m_e;
   TBRiskSettings    m_r;
   CStrategyBase    *m_strategy;
   string            m_symbol;
   bool              m_ready;
   datetime          m_lastHeartbeat;
   datetime          m_lastCloseAll;
   int               m_blockDay;
   int               m_holidayDay;

   static bool       IsDemoOrTester(void)
     {
      if(MQLInfoInteger(MQL_TESTER) != 0)
         return(true);           // the Strategy Tester never touches real money
      return((ENUM_ACCOUNT_TRADE_MODE)AccountInfoInteger(ACCOUNT_TRADE_MODE) == ACCOUNT_TRADE_MODE_DEMO);
     }

   void              Heartbeat(void)
     {
      if(m_e.heartbeatMin <= 0)
         return;
      datetime now = TimeCurrent();
      if(m_lastHeartbeat != 0 && now - m_lastHeartbeat < m_e.heartbeatMin * 60)
         return;
      m_lastHeartbeat = now;
      m_log.Event("HEARTBEAT", "INFO", "status", m_guard.StatusText());
     }

public:
                     CBotEngine(void) : m_strategy(NULL), m_ready(false), m_lastHeartbeat(0), m_lastCloseAll(0), m_blockDay(0), m_holidayDay(0) {}

   //--- several engines on one account: this one pauses only after its own losing streak
   void              OwnStreakOnly(const long magic) { m_guard.SetPlayer(magic); }

   //--- returns INIT_SUCCEEDED or a failure code. Takes ownership of `strategy`.
   int               Init(const string symbol, const TBEngineSettings &e, const TBRiskSettings &r, CStrategyBase *strategy)
     {
      m_symbol = symbol;
      m_e = e;
      m_r = r;
      m_strategy = strategy;
      m_time.Init(e.serverOffsetHours);
      m_log.Init(symbol, e.magic, GetPointer(m_time));

      //--- 1. DEMO LOCK (no input can switch this off)
      if(!IsDemoOrTester())
        {
         m_log.Event("START", "FAIL", "NOT A DEMO ACCOUNT: this bot only runs on demo until roadmap step 9 passes. Removed.");
         Alert("TradingBot: NOT a demo account. The bot refuses to run on live/real accounts.");
         return(INIT_FAILED);
        }
      //--- 2. market profile
      if(!TB_LoadProfile(symbol, m_profile))
        {
         m_log.Event("START", "FAIL", "no market profile for " + symbol);
         return(INIT_FAILED);
        }
      //--- 3. basic input checks
      if(!TB_RiskPctAllowed(m_profile.name, r.riskPct))
        {
         m_log.Event("START", "FAIL", StringFormat("bad input: risk per trade must be above 0 and at most %.1f%% on %s", TB_MaxRiskPct(m_profile.name), m_profile.name));
         return(INIT_PARAMETERS_INCORRECT);
        }
      if(r.dailyCapPct <= 0.0 || r.weeklyCapPct <= 0.0 || r.killPct <= 0.0 || r.maxTotal < 1 || r.maxPerSymbol < 1 || r.maxNewPerDay < 1)
        {
         m_log.Event("START", "FAIL", "bad input: caps, kill switch and position limits must all be above 0");
         return(INIT_PARAMETERS_INCORRECT);
        }
      if(!TB_IsBotMagic(e.magic))
        {
         m_log.Event("START", "FAIL", StringFormat("bad input: magic number must be between %d and %d", TB_MAGIC_MIN, TB_MAGIC_MAX));
         return(INIT_PARAMETERS_INCORRECT);
        }
      if(m_strategy == NULL)
        {
         m_log.Event("START", "FAIL", "no strategy");
         return(INIT_FAILED);
        }
      //--- tester runs start clean (no kill switch or streak left over from another test)
      if(MQLInfoInteger(MQL_TESTER) != 0)
         GlobalVariablesDeleteAll(TB_GV_PREFIX);

      //--- 4. modules
      if(!m_profile.flatForWeekend)
         m_r.flatByFriday = false;
      if(!m_profile.eiaRelevant)
         m_r.eiaPauseMin = 0;
      m_spread.Init(symbol, e.spreadLookbackDays);
      m_news.Init(m_profile.newsCurrency);
      m_orders.Init(symbol, e.magic, e.maxSlippagePoints, GetPointer(m_log));
      m_guard.Init(m_r, GetPointer(m_time), GetPointer(m_log), GetPointer(m_spread), GetPointer(m_news));
      m_strategy.Init(symbol, GetPointer(m_time), GetPointer(m_log));

      //--- 5. start-up log: everything needed to compare with the backtest later
      long lev = AccountInfoInteger(ACCOUNT_LEVERAGE);
      m_log.Event("START", "INFO", "TradingBot " + TB_VERSION + " on " + symbol + " [" + m_profile.name + "]" +
                  (MQLInfoInteger(MQL_TESTER) ? " (Strategy Tester)" : " (DEMO account)"),
                  StringFormat("strategy: %s; tested edge: %s; %s", m_strategy.Name(), m_strategy.HasTestedEdge() ? "yes" : "NO",
                               m_strategy.SettingsText()));
      m_log.Event("START", "INFO", "risk settings",
                  StringFormat("risk %.2f%%, day cap %.1f%%, week cap %.1f%%, kill %.1f%%, streak %d, open %d total / %d per market, new %d/day, exposure %.1fx, leverage max 1:%d (account 1:%d), spread %.1fx, rollover +/-%d min (%s), news +/-%d min, skip open %d min, Friday flat %s at %02d:00 UTC",
                               m_r.riskPct, m_r.dailyCapPct, m_r.weeklyCapPct, m_r.killPct, m_r.maxLossStreak,
                               m_r.maxTotal, m_r.maxPerSymbol, m_r.maxNewPerDay, m_r.maxExposureX, m_r.maxLeverage, (int)lev,
                               m_r.maxSpreadMult, m_r.rolloverMin, m_r.rolloverFlatten ? "flat" : "no new trades only",
                               m_r.newsPauseMin, m_r.skipOpenMin, m_r.flatByFriday ? "on" : "off", m_r.fridayFlatHourUTC));
      if(MQLInfoInteger(MQL_TESTER) == 0)
        {
         long detected = (long)(TimeTradeServer() - TimeGMT());
         int detectedH = (int)MathRound((double)detected / 3600.0);
         if(detectedH != e.serverOffsetHours)
            m_log.Event("START", "INFO", StringFormat("WARNING: server clock looks like UTC%+d but input says UTC%+d. Times may be off.", detectedH, e.serverOffsetHours));
         if(!TerminalInfoInteger(TERMINAL_TRADE_ALLOWED))
            m_log.Event("START", "INFO", "WARNING: Algo Trading button is off in MT5: the bot cannot trade until you turn it on");
        }
      if(lev > m_r.maxLeverage)
         m_log.Event("START", "INFO", StringFormat("WARNING: account leverage 1:%d is above 1:%d. The guard will block every trade until you change it.", (int)lev, m_r.maxLeverage));

      m_guard.Update();
      m_log.Event("START", "INFO", "guard status", m_guard.StatusText());
      m_ready = true;
      return(INIT_SUCCEEDED);
     }

   void              Deinit(const int reason)
     {
      m_log.Event("STOP", "INFO", "bot stopped, reason code " + IntegerToString(reason));
      if(m_strategy != NULL)
        {
         delete m_strategy;
         m_strategy = NULL;
        }
      m_ready = false;
     }

   //--- the main loop: brakes first, then exits, then (maybe) an entry
   void              Process(void)
     {
      if(!m_ready)
         return;
      if(!IsDemoOrTester())
        {
         m_log.EventOnce("demo", "GUARD", "BLOCK", "account is not demo: doing nothing");
         return;
        }
      string why;
      m_guard.Update();
      Heartbeat();

      int today = TB_DayKey(TimeCurrent());
      if(today != m_blockDay)
        {
         m_blockDay = today;
         m_log.ClearOnce("entry-block");
        }

      //--- 1. brakes and time rules: close everything that must close
      ulong pos = m_orders.OwnPosition();
      if(m_guard.MustFlatten(why))
        {
         m_log.EventOnce("flatten", "GUARD", "FLAT", why);
         if(m_guard.KillActive() || StringFind(why, "loss cap") >= 0)
           {
            // account-wide brake: close every TradingBot position (try at most every 30 s)
            if(TimeCurrent() - m_lastCloseAll >= 30 || pos != 0)
              {
               m_lastCloseAll = TimeCurrent();
               m_orders.CloseAllBot(why);
              }
           }
         else
            if(pos != 0)
               m_orders.CloseOwn(why);
         return;
        }
      m_log.ClearOnce("flatten");

      //--- 2. open position: stop must exist; trailing stop; strategy exits
      if(pos != 0)
        {
         if(!PositionSelectByTicket(pos))
            return;
         if(PositionGetDouble(POSITION_SL) <= 0.0)
           {
            m_log.Event("ORDER", "FAIL", "open position found WITHOUT stop-loss: closing for safety");
            m_orders.Close(pos, "missing stop-loss");
            return;
           }
         double newSl = 0.0;
         if(m_strategy.TrailStop(pos, newSl) && newSl > 0.0)
           {
            m_orders.TightenStop(pos, newSl, "trailing stop");
            m_guard.Invalidate();
            if(!PositionSelectByTicket(pos))
               return;            // closed by the trailing step
           }
         datetime opened = (datetime)PositionGetInteger(POSITION_TIME);
         if(m_strategy.ShouldExit(opened, why))
            m_orders.Close(pos, why);
         return;
        }

      //--- 3. no position: holiday notice, then ask the strategy for an entry
      if(today != m_holidayDay && m_news.Refresh() && m_news.IsHolidayToday())
        {
         m_holidayDay = today;
         m_strategy.OnHoliday();
        }

      TBSignal sig;
      sig.dir = TB_FLAT;
      sig.sl = 0.0;
      sig.reason = "";
      if(!m_strategy.CheckEntry(sig))
         return;
      if(sig.dir != TB_BUY && sig.dir != TB_SELL)
         return;
      if(sig.sl <= 0.0)
        {
         m_log.Event("SIGNAL", "BLOCK", "strategy gave no stop-loss: refused", sig.reason);
         m_strategy.OnEntryResult(false, true);
         return;
        }

      double entry = (sig.dir == TB_BUY) ? SymbolInfoDouble(m_symbol, SYMBOL_ASK) : SymbolInfoDouble(m_symbol, SYMBOL_BID);
      double base = MathMin(AccountInfoDouble(ACCOUNT_EQUITY), AccountInfoDouble(ACCOUNT_BALANCE));
      double riskMoney = base * m_r.riskPct / 100.0;
      double lots = TB_LotsForRisk(m_symbol, riskMoney, entry, sig.sl, why);
      if(lots <= 0.0)
        {
         m_log.EventOnce("entry-block", "GUARD", "BLOCK", "sizing: " + why, sig.reason);
         m_strategy.OnEntryResult(false, true);
         return;
        }
      if(!m_orders.StopValid(sig.dir, sig.sl, why))
        {
         m_log.EventOnce("entry-block", "GUARD", "BLOCK", "stop: " + why, sig.reason);
         m_strategy.OnEntryResult(false, true);
         return;
        }
      if(!m_guard.CanOpen(m_symbol, sig.dir, lots, entry, sig.sl, why))
        {
         m_log.EventOnce("entry-block", "GUARD", "BLOCK", why, sig.reason);
         m_strategy.OnEntryResult(false, true);
         return;
        }
      m_log.ClearOnce("entry-block");
      m_log.Event("GUARD", "ALLOW", StringFormat("%s %.2f lots, entry ~%.2f, stop %.2f, risk %.2f", TB_DirText(sig.dir), lots, entry, sig.sl, riskMoney), sig.reason);

      ulong ticket = m_orders.Open(sig.dir, lots, sig.sl, m_e.orderComment);
      m_strategy.OnEntryResult(ticket != 0, false);
      m_guard.Invalidate();
     }

   //--- every deal of this bot goes into the trades log
   void              OnTradeTx(const MqlTradeTransaction &trans)
     {
      if(trans.type != TRADE_TRANSACTION_DEAL_ADD)
         return;
      m_guard.Invalidate();
      if(!HistoryDealSelect(trans.deal))
         return;
      if(HistoryDealGetInteger(trans.deal, DEAL_MAGIC) != m_e.magic)
         return;
      if(HistoryDealGetString(trans.deal, DEAL_SYMBOL) != m_symbol)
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
         double risk = (sl > 0.0) ? TB_MoneyForDistance(m_symbol, price - sl, vol) : 0.0;
         GlobalVariableSet(gvRisk, risk);
         m_log.Trade(trans.deal, posId, "IN", (type == DEAL_TYPE_BUY) ? "BUY" : "SELL", vol, price, sl,
                     profit, swap, comm, risk, "", comment);
         return;
        }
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
      m_log.Trade(trans.deal, posId, "OUT", (type == DEAL_TYPE_SELL) ? "BUY" : "SELL", vol, price,
                  HistoryDealGetDouble(trans.deal, DEAL_SL), profit, swap, comm, risk, why, comment);
      if(!PositionSelectByTicket((ulong)posId))
         GlobalVariableDel(gvRisk);
     }
  };

#endif
//+------------------------------------------------------------------+
