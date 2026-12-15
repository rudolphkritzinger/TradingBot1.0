//+------------------------------------------------------------------+
//| TradingBot/Core/NewsFilter.mqh                                   |
//| "No new trades from 15 min before to 15 min after high-impact    |
//| news for that market." Uses MT5's built-in Economic Calendar.    |
//| For US500 every HIGH-importance USD event counts (CPI, jobs      |
//| report, Fed, and a few more). That is stricter than the doc's    |
//| list, on purpose.                                                |
//|                                                                  |
//| The calendar does NOT work in the Strategy Tester. There the     |
//| filter reports "unavailable" and the bot logs that once.         |
//+------------------------------------------------------------------+
#ifndef TB_NEWSFILTER_MQH
#define TB_NEWSFILTER_MQH

#include "Common.mqh"

class CNewsFilter
  {
private:
   string            m_currency;
   datetime          m_times[];
   string            m_names[];
   bool              m_isEIA[];
   datetime          m_holidays[];     // server-day start of US holidays
   datetime          m_lastRefresh;
   bool              m_available;
   bool              m_tester;

public:
                     CNewsFilter(void) : m_lastRefresh(0), m_available(false), m_tester(false) {}

   void              Init(const string currency)
     {
      m_currency = currency;
      m_tester = (MQLInfoInteger(MQL_TESTER) != 0);
      m_lastRefresh = 0;
      m_available = false;
     }

   bool              Available(void) const { return(m_available); }

   // Reload events every 10 minutes. Returns true if the calendar answered.
   bool              Refresh(void)
     {
      datetime now = TimeTradeServer();
      if(m_lastRefresh != 0 && now - m_lastRefresh < 600)
         return(m_available);
      m_lastRefresh = now;
      if(m_tester)
        {
         m_available = false;
         return(false);
        }
      MqlCalendarValue vals[];
      ResetLastError();
      bool ok = CalendarValueHistory(vals, now - 2 * 86400, now + 2 * 86400, NULL, m_currency);
      int err = GetLastError();
      int n = ArraySize(vals);
      // "false with an error code" = calendar not reachable. "false/0 with no error" = no events.
      if(!ok && err != 0)
        {
         m_available = false;
         return(false);
        }
      ArrayResize(m_times, 0);
      ArrayResize(m_names, 0);
      ArrayResize(m_isEIA, 0);
      ArrayResize(m_holidays, 0);
      for(int i = 0; i < n; i++)
        {
         MqlCalendarEvent ev;
         if(!CalendarEventById(vals[i].event_id, ev))
            continue;
         if(ev.type == CALENDAR_TYPE_HOLIDAY)
           {
            int h = ArraySize(m_holidays);
            ArrayResize(m_holidays, h + 1);
            m_holidays[h] = TB_DayStart(vals[i].time);
            continue;
           }
         bool eia = (StringFind(ev.name, "EIA") >= 0 || StringFind(ev.name, "Crude Oil Inventories") >= 0);
         if(ev.importance != CALENDAR_IMPORTANCE_HIGH && !eia)
            continue;
         int k = ArraySize(m_times);
         ArrayResize(m_times, k + 1);
         ArrayResize(m_names, k + 1);
         ArrayResize(m_isEIA, k + 1);
         m_times[k] = vals[i].time;
         m_names[k] = ev.name;
         m_isEIA[k] = eia;
        }
      m_available = true;
      return(true);
     }

   // true = inside a news pause. pauseMin applies to high-impact events,
   // eiaPauseMin to EIA oil reports (0 = ignore them).
   bool              Blocked(const int pauseMin, const int eiaPauseMin, string &why)
     {
      why = "";
      datetime now = TimeTradeServer();
      int n = ArraySize(m_times);
      for(int i = 0; i < n; i++)
        {
         int win = m_isEIA[i] ? eiaPauseMin : pauseMin;
         if(m_isEIA[i] && eiaPauseMin <= 0)
            continue;
         if(win <= 0)
            continue;
         if(now >= m_times[i] - win * 60 && now <= m_times[i] + win * 60)
           {
            why = StringFormat("news pause: %s at %s", m_names[i], TimeToString(m_times[i], TIME_DATE | TIME_MINUTES));
            return(true);
           }
        }
      return(false);
     }

   bool              IsHolidayToday(void)
     {
      datetime today = TB_DayStart(TimeTradeServer());
      for(int i = 0; i < ArraySize(m_holidays); i++)
         if(m_holidays[i] == today)
            return(true);
      return(false);
     }
  };

#endif
//+------------------------------------------------------------------+
