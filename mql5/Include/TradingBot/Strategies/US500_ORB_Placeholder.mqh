//+------------------------------------------------------------------+
//| TradingBot/Strategies/US500_ORB_Placeholder.mqh                  |
//|                                                                  |
//|   *** PLACEHOLDER. NO TESTED EDGE. ***                           |
//|   ORB v1 FAILED its backtest on 14 Dec 2026 (0 of 24 settings    |
//|   passed; this setting: PF 1.16, +1R in 2025). It is here only   |
//|   so the skeleton bot has something to trade on DEMO while we    |
//|   prove the plumbing. Do not expect it to make money.            |
//|                                                                  |
//| Rules (same as the best ORB v1 row in results/):                 |
//| - Box: high and low of 09:30-10:00 New York (30 min).            |
//| - Entry: first touch through the box between 10:00 and 11:30 NY. |
//|   Buy when bid reaches the box high, sell when bid reaches the   |
//|   box low. Market order. One signal per day; if the guard says   |
//|   no, the day is over (same as the backtest).                    |
//| - Stop: the other side of the box. No target.                    |
//| - Exit: anything still open closes at 12:00 NY.                  |
//| - Skip: box under 0.5x or over 2x the median box of the previous |
//|   20 full sessions; first Friday of the month (jobs report);     |
//|   US holidays when the calendar can tell.                        |
//+------------------------------------------------------------------+
#ifndef TB_US500_ORB_PLACEHOLDER_MQH
#define TB_US500_ORB_PLACEHOLDER_MQH

#include "StrategyBase.mqh"

class CStrategyORBPlaceholder : public CStrategyBase
  {
private:
   int               m_boxMin;      // 30
   int               m_cutoffMin;   // 120 = 11:30 NY
   int               m_exitMin;     // 150 = 12:00 NY
   bool              m_useFilter;
   double            m_minMult;
   double            m_maxMult;
   bool              m_skipFirstFriday;
   int               m_retriesLeft;

   int               m_day;         // NY yyyymmdd of the current state
   bool              m_boxReady;
   bool              m_dayDone;
   double            m_hi;
   double            m_lo;

   // 09:30 NY on a NY date, as server time
   datetime          OpenServer(const int y, const int mo, const int d)
     {
      return(m_time.UTCToServer(CTimeUtils::NYLocalToUTC(y, mo, d, 9, 30)));
     }

   // Box high/low for a NY date. Returns false if bars are missing.
   bool              BoxFor(const int y, const int mo, const int d, double &hi, double &lo)
     {
      datetime s = OpenServer(y, mo, d);
      MqlRates r[];
      int n = CopyRates(m_symbol, PERIOD_M1, s, (datetime)((long)s + m_boxMin * 60 - 1), r);
      if(n < m_boxMin - 2)
         return(false);
      hi = r[0].high;
      lo = r[0].low;
      for(int i = 1; i < n; i++)
        {
         hi = MathMax(hi, r[i].high);
         lo = MathMin(lo, r[i].low);
        }
      return(hi > lo);
     }

   // Was this a full session (a bar exists at 15:58 NY)? Filters out holidays and half days.
   bool              FullSession(const int y, const int mo, const int d)
     {
      datetime t = (datetime)((long)OpenServer(y, mo, d) + 388 * 60);
      MqlRates r[];
      if(CopyRates(m_symbol, PERIOD_M1, t, 1, r) != 1)
         return(false);
      return(r[0].time >= t - 60);
     }

   // Median box of the previous 20 full sessions; 0 if not enough history
   double            MedianBox(const datetime nyToday)
     {
      double sizes[];
      ArrayResize(sizes, 0);
      for(int back = 1; back <= 45 && ArraySize(sizes) < 20; back++)
        {
         datetime day = (datetime)((long)nyToday - (long)back * 86400);
         MqlDateTime t;
         TimeToStruct(day, t);
         if(t.day_of_week == 0 || t.day_of_week == 6)
            continue;
         if(!FullSession(t.year, t.mon, t.day))
            continue;
         double h = 0.0, l = 0.0;
         if(!BoxFor(t.year, t.mon, t.day, h, l))
            continue;
         int k = ArraySize(sizes);
         ArrayResize(sizes, k + 1);
         sizes[k] = h - l;
        }
      int n = ArraySize(sizes);
      if(n < 20)
         return(0.0);
      ArraySort(sizes);
      return((sizes[n / 2 - 1] + sizes[n / 2]) / 2.0);
     }

   void              EndDay(const string reason)
     {
      if(!m_dayDone)
         m_log.Event("STRATEGY", "INFO", "ORB day over: " + reason);
      m_dayDone = true;
     }

public:
                     CStrategyORBPlaceholder(void) : m_boxMin(30), m_cutoffMin(120), m_exitMin(150), m_useFilter(true),
                     m_minMult(0.5), m_maxMult(2.0), m_skipFirstFriday(true), m_retriesLeft(2), m_day(0), m_boxReady(false),
                     m_dayDone(false), m_hi(0), m_lo(0) {}

   void              Configure(const int boxMin, const int cutoffMin, const int exitMin, const bool useFilter,
                               const double minMult, const double maxMult, const bool skipFirstFriday)
     {
      m_boxMin = boxMin;
      m_cutoffMin = cutoffMin;
      m_exitMin = exitMin;
      m_useFilter = useFilter;
      m_minMult = minMult;
      m_maxMult = maxMult;
      m_skipFirstFriday = skipFirstFriday;
     }

   virtual string    Name(void) { return("US500 ORB 30-min PLACEHOLDER (no tested edge)"); }
   virtual bool      HasTestedEdge(void) { return(false); }

   virtual string    SettingsText(void)
     {
      return(StringFormat("box %d min from 09:30 NY, entries until +%d min, time exit +%d min, box filter %s (%.1fx-%.1fx of 20-day median), skip first Friday %s",
                          m_boxMin, m_cutoffMin, m_exitMin, m_useFilter ? "on" : "off", m_minMult, m_maxMult, m_skipFirstFriday ? "on" : "off"));
     }

   // Called by the bot when the calendar says today is a US holiday
   virtual void      OnHoliday(void)
     {
      EndDay("US holiday (economic calendar)");
     }

   virtual bool      CheckEntry(TBSignal &sig)
     {
      datetime utc = m_time.NowUTC();
      datetime ny = CTimeUtils::UTCToNY(utc);
      MqlDateTime t;
      TimeToStruct(ny, t);
      int key = t.year * 10000 + t.mon * 100 + t.day;
      if(key != m_day)
        {
         m_day = key;
         m_boxReady = false;
         m_dayDone = false;
         m_retriesLeft = 2;
         if(t.day_of_week == 0 || t.day_of_week == 6)
            m_dayDone = true;
         else
            if(m_skipFirstFriday && t.day_of_week == 5 && t.day <= 7)
               EndDay("first Friday of the month (jobs report)");
        }
      if(m_dayDone)
         return(false);

      int mins = CTimeUtils::MinutesSinceNYOpen(utc);
      if(mins < m_boxMin)
         return(false);
      if(mins >= m_cutoffMin)
        {
         EndDay("no break of the box before the entry cut-off");
         return(false);
        }

      if(!m_boxReady)
        {
         if(!BoxFor(t.year, t.mon, t.day, m_hi, m_lo))
           {
            EndDay("box bars missing (holiday or data gap)");
            return(false);
           }
         double size = m_hi - m_lo;
         string info = StringFormat("box %.2f - %.2f (size %.2f)", m_lo, m_hi, size);
         if(m_useFilter)
           {
            double med = MedianBox(TB_DayStart(ny));
            if(med > 0.0)
              {
               double ratio = size / med;
               info += StringFormat(", 20-day median %.2f, ratio %.2f", med, ratio);
               if(ratio < m_minMult || ratio > m_maxMult)
                 {
                  m_log.Event("STRATEGY", "INFO", "ORB box ready", info);
                  EndDay(StringFormat("box size %.2fx median is outside %.1fx-%.1fx", ratio, m_minMult, m_maxMult));
                  return(false);
                 }
              }
            else
               info += ", not enough history for the median filter (filter skipped)";
           }
         m_boxReady = true;
         m_log.Event("STRATEGY", "INFO", "ORB box ready", info);
        }

      double bid = SymbolInfoDouble(m_symbol, SYMBOL_BID);
      if(bid <= 0.0)
         return(false);
      if(bid >= m_hi)
        {
         sig.dir = TB_BUY;
         sig.sl = m_lo;
         sig.reason = StringFormat("ORB break up: bid %.2f >= box high %.2f, stop at box low %.2f", bid, m_hi, m_lo);
         return(true);
        }
      if(bid <= m_lo)
        {
         sig.dir = TB_SELL;
         sig.sl = m_hi;
         sig.reason = StringFormat("ORB break down: bid %.2f <= box low %.2f, stop at box high %.2f", bid, m_lo, m_hi);
         return(true);
        }
      return(false);
     }

   virtual void      OnEntryResult(const bool opened, const bool refusedByGuard)
     {
      if(opened)
        {
         m_dayDone = true;
         return;
        }
      if(refusedByGuard)
        {
         EndDay("first break refused by the guard (backtest also trades only the first break)");
         return;
        }
      // technical failure (requote, connection): try again a couple of times
      m_retriesLeft--;
      if(m_retriesLeft <= 0)
         EndDay("order failed 3 times");
     }

   virtual bool      ShouldExit(const datetime openTimeServer, string &why)
     {
      datetime utc = m_time.NowUTC();
      int mins = CTimeUtils::MinutesSinceNYOpen(utc);
      int openDay = TB_DayKey(CTimeUtils::UTCToNY(m_time.ServerToUTC(openTimeServer)));
      int today = TB_DayKey(CTimeUtils::UTCToNY(utc));
      if(openDay != today)
        {
         why = "position from an earlier day";
         return(true);
        }
      if(mins >= m_exitMin)
        {
         why = "ORB time exit (12:00 NY)";
         return(true);
        }
      return(false);
     }
  };

#endif
//+------------------------------------------------------------------+
