//+------------------------------------------------------------------+
//| TradingBot/Guard/PortfolioGuard.mqh                              |
//| The referee. A strategy can only ASK for a trade; the guard can  |
//| always say no. Limits count across every market on the account.  |
//|                                                                  |
//| Loss caps are rebuilt from the account's own deal history every  |
//| time, so they survive a restart of MT5 or of the bot. The kill   |
//| switch and the losing-streak pause are kept in MT5 global        |
//| variables (Tools > Global Variables, F3) shared by all bots.     |
//+------------------------------------------------------------------+
#ifndef TB_PORTFOLIOGUARD_MQH
#define TB_PORTFOLIOGUARD_MQH

#include "..\Core\Common.mqh"
#include "..\Core\TimeUtils.mqh"
#include "..\Core\Logger.mqh"
#include "..\Core\RiskSizer.mqh"
#include "..\Core\SpreadFilter.mqh"
#include "..\Core\NewsFilter.mqh"

#define TB_GV_KILL          "TB_KillSwitch"
#define TB_GV_KILL_TIME     "TB_KillSwitchTime"
#define TB_GV_PEAK          "TB_PeakEquity"
#define TB_GV_STREAK_DAY    "TB_StreakPauseDay"
#define TB_GV_STREAK_RESET  "TB_StreakResetTime"

struct TBRiskSettings
  {
   double            riskPct;            // 0.25
   double            dailyCapPct;        // 1.0
   double            weeklyCapPct;       // 3.0
   double            killPct;            // 12.0
   int               maxLossStreak;      // 4
   int               maxTotal;           // 2
   int               maxPerSymbol;       // 1
   int               maxNewPerDay;       // 3
   double            maxExposureX;       // 3.0
   double            maxSpreadMult;      // 1.5
   int               rolloverMin;        // 30
   bool              rolloverFlatten;    // true: close positions in the rollover window; false: only block new trades
   int               eiaPauseMin;        // 0 for US500
   int               newsPauseMin;       // 15
   int               skipOpenMin;        // 15
   bool              flatByFriday;       // true
   int               fridayFlatHourUTC;  // 19 = 21:00 SA time
   int               maxLeverage;        // 100
   string            correlatedGroup;    // symbols that count as one open trade
   bool              blockIfNoNews;      // live/demo: block if the calendar is down
  };

//--- pure checks, used by the guard and by the self-test script ---
// Loss as % of the starting equity (positive number = loss)
double TB_LossPct(const double startEquity, const double pnl)
  {
   if(startEquity <= 0.0)
      return(0.0);
   return(MathMax(0.0, -pnl) / startEquity * 100.0);
  }

bool TB_KillTriggered(const double peak, const double equity, const double killPct)
  {
   return(peak > 0.0 && equity <= peak * (1.0 - killPct / 100.0));
  }

// Would loss so far + money still at risk + this new trade break the cap?
bool TB_CapWouldBreak(const double lossPct, const double openRiskPct, const double newRiskPct, const double capPct)
  {
   return(lossPct + openRiskPct + newRiskPct > capPct + 1e-9);
  }

class CPortfolioGuard
  {
private:
   TBRiskSettings    m_s;
   CTimeUtils       *m_time;
   CLogger          *m_log;
   CSpreadFilter    *m_spread;
   CNewsFilter      *m_news;
   bool              m_tester;
   long              m_player;       // 0 = the losing streak counts every TradingBot trade; else only this magic number's

   uint              m_lastCalcMs;
   bool              m_dirty;
   double            m_dayStartEq;
   double            m_weekStartEq;
   double            m_dayLossPct;
   double            m_weekLossPct;
   double            m_peak;
   double            m_ddPct;
   int               m_streak;
   bool              m_kill;
   bool              m_streakPaused;

   //--- closed trading P&L and deposits since `from`, all markets
   void              PnLSince(const datetime from, double &closedPnl, double &deposits)
     {
      closedPnl = 0.0;
      deposits = 0.0;
      if(!HistorySelect(from, TimeCurrent() + 60))
         return;
      int n = HistoryDealsTotal();
      for(int i = 0; i < n; i++)
        {
         ulong d = HistoryDealGetTicket(i);
         if(d == 0)
            continue;
         long type = HistoryDealGetInteger(d, DEAL_TYPE);
         double v = HistoryDealGetDouble(d, DEAL_PROFIT) + HistoryDealGetDouble(d, DEAL_SWAP) +
                    HistoryDealGetDouble(d, DEAL_COMMISSION) + HistoryDealGetDouble(d, DEAL_FEE);
         if(type == DEAL_TYPE_BALANCE || type == DEAL_TYPE_CREDIT || type == DEAL_TYPE_BONUS)
            deposits += v;
         else
            closedPnl += v;
        }
     }

   //--- losing trades in a row (TradingBot trades only, or one player's) since `from`
   int               LossStreakSince(const datetime from)
     {
      if(!HistorySelect(from, TimeCurrent() + 60))
         return(0);
      int streak = 0;
      int n = HistoryDealsTotal();
      for(int i = 0; i < n; i++)
        {
         ulong d = HistoryDealGetTicket(i);
         if(d == 0)
            continue;
         long magic = HistoryDealGetInteger(d, DEAL_MAGIC);
         if(!TB_IsBotMagic(magic) || (m_player != 0 && magic != m_player))
            continue;
         long entry = HistoryDealGetInteger(d, DEAL_ENTRY);
         if(entry != DEAL_ENTRY_OUT && entry != DEAL_ENTRY_OUT_BY && entry != DEAL_ENTRY_INOUT)
            continue;
         double net = HistoryDealGetDouble(d, DEAL_PROFIT) + HistoryDealGetDouble(d, DEAL_SWAP) +
                      HistoryDealGetDouble(d, DEAL_COMMISSION) + HistoryDealGetDouble(d, DEAL_FEE);
         if(net < 0.0)
            streak++;
         else
            streak = 0;
        }
      return(streak);
     }

   //--- money lost if every open position hit its stop from here; -1 if one has no stop
   double            OpenRiskMoney(void)
     {
      double total = 0.0;
      for(int i = PositionsTotal() - 1; i >= 0; i--)
        {
         ulong t = PositionGetTicket(i);
         if(t == 0)
            continue;
         string sym = PositionGetString(POSITION_SYMBOL);
         double sl = PositionGetDouble(POSITION_SL);
         double vol = PositionGetDouble(POSITION_VOLUME);
         long type = PositionGetInteger(POSITION_TYPE);
         if(sl <= 0.0)
            return(-1.0);
         double px = (type == POSITION_TYPE_BUY) ? SymbolInfoDouble(sym, SYMBOL_BID) : SymbolInfoDouble(sym, SYMBOL_ASK);
         double dist = (type == POSITION_TYPE_BUY) ? (px - sl) : (sl - px);
         if(dist > 0.0)
            total += TB_MoneyForDistance(sym, dist, vol);
        }
      return(total);
     }

   // Name of a losing-streak variable: shared by all bots, or one per player
   string            StreakGV(const string name)
     {
      return((m_player == 0) ? name : name + "_" + IntegerToString(m_player));
     }

   double            GVGet(const string name, const double def)
     {
      if(GlobalVariableCheck(name))
         return(GlobalVariableGet(name));
      return(def);
     }

public:
                     CPortfolioGuard(void) : m_time(NULL), m_log(NULL), m_spread(NULL), m_news(NULL), m_tester(false), m_player(0),
                     m_lastCalcMs(0), m_dirty(true), m_dayStartEq(0), m_weekStartEq(0), m_dayLossPct(0), m_weekLossPct(0),
                     m_peak(0), m_ddPct(0), m_streak(0), m_kill(false), m_streakPaused(false) {}

   void              Init(const TBRiskSettings &s, CTimeUtils *tu, CLogger *log, CSpreadFilter *sp, CNewsFilter *nf)
     {
      m_s = s;
      m_time = tu;
      m_log = log;
      m_spread = sp;
      m_news = nf;
      m_tester = (MQLInfoInteger(MQL_TESTER) != 0);
      m_dirty = true;
     }

   void              Invalidate(void) { m_dirty = true; }

   // Several strategies on one account: each keeps its own losing-streak pause.
   // The daily cap, weekly cap and kill switch always count the whole account.
   void              SetPlayer(const long magic) { m_player = magic; m_dirty = true; }

   //--- recompute every limit (at most twice a second unless a trade happened)
   void              Update(void)
     {
      uint nowMs = GetTickCount();
      if(!m_dirty && nowMs - m_lastCalcMs < 500)
         return;
      m_dirty = false;
      m_lastCalcMs = nowMs;

      datetime now = TimeCurrent();
      double eq = AccountInfoDouble(ACCOUNT_EQUITY);
      double bal = AccountInfoDouble(ACCOUNT_BALANCE);
      double floating = eq - bal;

      double closed, dep;
      PnLSince(TB_DayStart(now), closed, dep);
      m_dayStartEq = bal - closed - dep;
      m_dayLossPct = TB_LossPct(m_dayStartEq, closed + floating);

      PnLSince(TB_WeekStart(now), closed, dep);
      m_weekStartEq = bal - closed - dep;
      m_weekLossPct = TB_LossPct(m_weekStartEq, closed + floating);

      //--- peak equity and kill switch (persist across restarts)
      m_peak = GVGet(TB_GV_PEAK, 0.0);
      if(m_peak <= 0.0 || eq > m_peak)
        {
         m_peak = eq;
         GlobalVariableSet(TB_GV_PEAK, m_peak);
        }
      m_ddPct = (m_peak > 0.0) ? (m_peak - eq) / m_peak * 100.0 : 0.0;
      m_kill = (GVGet(TB_GV_KILL, 0.0) > 0.5);
      if(!m_kill && TB_KillTriggered(m_peak, eq, m_s.killPct))
        {
         m_kill = true;
         GlobalVariableSet(TB_GV_KILL, 1.0);
         GlobalVariableSet(TB_GV_KILL_TIME, (double)now);
         m_log.Event("GUARD", "KILL", StringFormat("KILL SWITCH: equity %.2f is %.2f%% below peak %.2f (limit %.1f%%). Restart by hand.", eq, m_ddPct, m_peak, m_s.killPct));
        }

      //--- losing streak: pause for the rest of the server day
      int today = TB_DayKey(now);
      m_streakPaused = ((int)GVGet(StreakGV(TB_GV_STREAK_DAY), 0.0) == today);
      datetime since = (datetime)MathMax((double)(now - 30 * 86400), GVGet(StreakGV(TB_GV_STREAK_RESET), 0.0));
      m_streak = LossStreakSince(since);
      if(!m_streakPaused && m_s.maxLossStreak > 0 && m_streak >= m_s.maxLossStreak)
        {
         m_streakPaused = true;
         GlobalVariableSet(StreakGV(TB_GV_STREAK_DAY), (double)today);
         GlobalVariableSet(StreakGV(TB_GV_STREAK_RESET), (double)now);   // the next day starts a fresh count
         m_log.Event("GUARD", "PAUSE", StringFormat("%d losses in a row: no new trades until tomorrow", m_streak));
        }
     }

   //--- getters for the log
   double            DayLossPct(void) const { return(m_dayLossPct); }
   double            WeekLossPct(void) const { return(m_weekLossPct); }
   double            DrawdownPct(void) const { return(m_ddPct); }
   double            PeakEquity(void) const { return(m_peak); }
   int               Streak(void) const { return(m_streak); }
   bool              KillActive(void) const { return(m_kill); }

   string            StatusText(void)
     {
      return(StringFormat("day loss %.2f%% / %.1f%%, week loss %.2f%% / %.1f%%, drop from peak %.2f%% / %.1f%% (peak %.2f), streak %d / %d%s%s",
                          m_dayLossPct, m_s.dailyCapPct, m_weekLossPct, m_s.weeklyCapPct, m_ddPct, m_s.killPct, m_peak,
                          m_streak, m_s.maxLossStreak, m_kill ? ", KILL SWITCH ON" : "", m_streakPaused ? ", streak pause" : ""));
     }

   //--- must every open position be closed right now? (account-wide brakes and time rules)
   bool              MustFlatten(string &why)
     {
      why = "";
      if(m_kill)
        {
         why = "kill switch is on";
         return(true);
        }
      if(m_weekLossPct >= m_s.weeklyCapPct)
        {
         why = StringFormat("weekly loss cap hit (%.2f%% >= %.1f%%)", m_weekLossPct, m_s.weeklyCapPct);
         return(true);
        }
      if(m_dayLossPct >= m_s.dailyCapPct)
        {
         why = StringFormat("daily loss cap hit (%.2f%% >= %.1f%%)", m_dayLossPct, m_s.dailyCapPct);
         return(true);
        }
      return(TimeFlatten(why));
     }

   //--- time rules: rollover window, Friday cut-off, weekend
   bool              TimeFlatten(string &why)
     {
      why = "";
      datetime utc = m_time.NowUTC();
      MqlDateTime t;
      TimeToStruct(utc, t);
      if(m_s.flatByFriday)
        {
         if(t.day_of_week == 6 || t.day_of_week == 0)
           {
            why = "weekend: stay flat";
            return(true);
           }
         if(t.day_of_week == 5 && t.hour >= m_s.fridayFlatHourUTC)
           {
            why = StringFormat("Friday cut-off %02d:00 UTC passed: flat for the weekend", m_s.fridayFlatHourUTC);
            return(true);
           }
        }
      if(m_s.rolloverFlatten && InRollover(why))
         return(true);
      return(false);
     }

   //--- inside the +/- N min window around the daily rollover?
   bool              InRollover(string &why)
     {
      why = "";
      if(m_s.rolloverMin <= 0)
         return(false);
      datetime utc = m_time.NowUTC();
      datetime r = CTimeUtils::RolloverUTC(utc);
      if(utc >= r - m_s.rolloverMin * 60 && utc < r + m_s.rolloverMin * 60)
        {
         why = StringFormat("rollover window (%s UTC +/- %d min)", TimeToString(r, TIME_MINUTES), m_s.rolloverMin);
         return(true);
        }
      return(false);
     }

   //--- may this new trade be opened? First failing check wins and is returned in `why`.
   bool              CanOpen(const string sym, const int dir, const double lots, const double entry, const double sl, string &why)
     {
      why = "";
      Update();
      double eq = AccountInfoDouble(ACCOUNT_EQUITY);

      //--- 1. account-wide brakes
      if(m_kill)
        {
         why = "kill switch is on (restart by hand)";
         return(false);
        }
      if(m_streakPaused)
        {
         why = StringFormat("losing-streak pause (%d in a row)", m_streak);
         return(false);
        }
      double openRisk = OpenRiskMoney();
      if(openRisk < 0.0)
        {
         why = "an open position has NO stop-loss: no new trades until fixed";
         return(false);
        }
      double newRisk = TB_MoneyForDistance(sym, MathAbs(entry - sl), lots);
      double openRiskPctDay = (m_dayStartEq > 0) ? openRisk / m_dayStartEq * 100.0 : 0.0;
      double newRiskPctDay = (m_dayStartEq > 0) ? newRisk / m_dayStartEq * 100.0 : 0.0;
      if(TB_CapWouldBreak(m_dayLossPct, openRiskPctDay, newRiskPctDay, m_s.dailyCapPct))
        {
         why = StringFormat("daily cap: loss %.2f%% + open risk %.2f%% + this trade %.2f%% > %.1f%%", m_dayLossPct, openRiskPctDay, newRiskPctDay, m_s.dailyCapPct);
         return(false);
        }
      double openRiskPctWk = (m_weekStartEq > 0) ? openRisk / m_weekStartEq * 100.0 : 0.0;
      double newRiskPctWk = (m_weekStartEq > 0) ? newRisk / m_weekStartEq * 100.0 : 0.0;
      if(TB_CapWouldBreak(m_weekLossPct, openRiskPctWk, newRiskPctWk, m_s.weeklyCapPct))
        {
         why = StringFormat("weekly cap: loss %.2f%% + open risk %.2f%% + this trade %.2f%% > %.1f%%", m_weekLossPct, openRiskPctWk, newRiskPctWk, m_s.weeklyCapPct);
         return(false);
        }
      if(eq > 0.0 && newRisk / eq * 100.0 > m_s.riskPct * 1.05)
        {
         why = StringFormat("trade risks %.3f%%, above %.2f%% per trade", newRisk / eq * 100.0, m_s.riskPct);
         return(false);
        }

      //--- 2. account settings
      long lev = AccountInfoInteger(ACCOUNT_LEVERAGE);
      if(m_s.maxLeverage > 0 && lev > m_s.maxLeverage)
        {
         why = StringFormat("account leverage 1:%d is above 1:%d: set it to 1:%d in the Exness Personal Area", (int)lev, m_s.maxLeverage, m_s.maxLeverage);
         return(false);
        }

      //--- 3. time rules
      if(TimeFlatten(why))
         return(false);
      if(InRollover(why))
         return(false);
      if(m_s.flatByFriday)
        {
         MqlDateTime t;
         TimeToStruct(m_time.NowUTC(), t);
         if(t.day_of_week == 5 && t.hour * 60 + t.min >= m_s.fridayFlatHourUTC * 60 - m_s.rolloverMin)
           {
            why = "too close to the Friday cut-off";
            return(false);
           }
        }
      int sinceOpen = CTimeUtils::MinutesSinceNYOpen(m_time.NowUTC());
      if(m_s.skipOpenMin > 0 && sinceOpen >= 0 && sinceOpen < m_s.skipOpenMin)
        {
         why = StringFormat("first %d min after the US open", m_s.skipOpenMin);
         return(false);
        }

      //--- 4. news
      if(!m_news.Refresh())
        {
         if(m_tester)
            m_log.EventOnce("news-tester", "GUARD", "INFO", "news calendar does not work in the Strategy Tester: news pause NOT applied in this test");
         else
            if(m_s.blockIfNoNews)
              {
               why = "news calendar unavailable: blocking to be safe";
               return(false);
              }
        }
      else
         if(m_news.Blocked(m_s.newsPauseMin, m_s.eiaPauseMin, why))
            return(false);

      //--- 5. spread
      if(!m_spread.Check(m_s.maxSpreadMult, why))
         return(false);

      //--- 6. position limits
      int total = 0, onSym = 0, inGroup = 0;
      bool symInGroup = TB_InList(sym, m_s.correlatedGroup);
      double notional = 0.0;
      for(int i = PositionsTotal() - 1; i >= 0; i--)
        {
         ulong tk = PositionGetTicket(i);
         if(tk == 0)
            continue;
         string ps = PositionGetString(POSITION_SYMBOL);
         total++;
         if(ps == sym)
            onSym++;
         if(symInGroup && TB_InList(ps, m_s.correlatedGroup))
            inGroup++;
         notional += TB_Notional(ps, PositionGetDouble(POSITION_VOLUME), PositionGetDouble(POSITION_PRICE_CURRENT));
        }
      if(onSym >= m_s.maxPerSymbol)
        {
         why = StringFormat("already %d open on %s (max %d)", onSym, sym, m_s.maxPerSymbol);
         return(false);
        }
      if(symInGroup && inGroup >= 1)
        {
         why = "BTC and US500 count as one: one is already open";
         return(false);
        }
      if(total >= m_s.maxTotal)
        {
         why = StringFormat("already %d open in total (max %d)", total, m_s.maxTotal);
         return(false);
        }

      //--- 7. new trades today in this market
      int newToday = 0;
      if(HistorySelect(TB_DayStart(TimeCurrent()), TimeCurrent() + 60))
        {
         for(int i = HistoryDealsTotal() - 1; i >= 0; i--)
           {
            ulong d = HistoryDealGetTicket(i);
            if(d == 0)
               continue;
            if(HistoryDealGetString(d, DEAL_SYMBOL) != sym)
               continue;
            if(!TB_IsBotMagic(HistoryDealGetInteger(d, DEAL_MAGIC)))
               continue;
            if(HistoryDealGetInteger(d, DEAL_ENTRY) == DEAL_ENTRY_IN)
               newToday++;
           }
        }
      if(newToday >= m_s.maxNewPerDay)
        {
         why = StringFormat("%d new trades today on %s (max %d)", newToday, sym, m_s.maxNewPerDay);
         return(false);
        }

      //--- 8. exposure and margin
      double addNotional = TB_Notional(sym, lots, entry);
      if(eq > 0.0 && (notional + addNotional) > m_s.maxExposureX * eq)
        {
         why = StringFormat("exposure %.1fx would exceed %.1fx the account", (notional + addNotional) / eq, m_s.maxExposureX);
         return(false);
        }
      double margin = 0.0;
      ENUM_ORDER_TYPE ot = (dir == TB_BUY) ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
      if(!OrderCalcMargin(ot, sym, lots, entry, margin) || margin > AccountInfoDouble(ACCOUNT_MARGIN_FREE))
        {
         why = StringFormat("not enough free margin (needs %.2f)", margin);
         return(false);
        }
      return(true);
     }
  };

#endif
//+------------------------------------------------------------------+
