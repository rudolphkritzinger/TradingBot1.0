//+------------------------------------------------------------------+
//| TradingBot/Core/TimeUtils.mqh                                    |
//| Clock maths. Exness server time is UTC+0 all year (no DST), so   |
//| the bot works out New York time itself with the US DST rule:     |
//| DST runs from the 2nd Sunday of March 02:00 NY (07:00 UTC)       |
//| to the 1st Sunday of November 02:00 NY (06:00 UTC).              |
//+------------------------------------------------------------------+
#ifndef TB_TIMEUTILS_MQH
#define TB_TIMEUTILS_MQH

#include "Common.mqh"

class CTimeUtils
  {
private:
   int               m_serverOffsetHours;   // server clock minus UTC, in hours (Exness = 0)

public:
                     CTimeUtils(void) : m_serverOffsetHours(0) {}
   void              Init(const int serverOffsetHours) { m_serverOffsetHours = serverOffsetHours; }
   int               ServerOffsetHours(void) const { return(m_serverOffsetHours); }

   datetime          ServerToUTC(const datetime s) const { return((datetime)((long)s - (long)m_serverOffsetHours * 3600)); }
   datetime          UTCToServer(const datetime u) const { return((datetime)((long)u + (long)m_serverOffsetHours * 3600)); }
   datetime          NowUTC(void) const { return(ServerToUTC(TimeCurrent())); }

   //--- pure helpers (static so the self-test script can call them) ---
   static datetime   MakeTime(const int y, const int mo, const int d, const int h = 0, const int mi = 0)
     {
      MqlDateTime t;
      ZeroMemory(t);
      t.year = y;
      t.mon = mo;
      t.day = d;
      t.hour = h;
      t.min = mi;
      t.sec = 0;
      return(StructToTime(t));
     }

   static int        DayOfWeek(const int y, const int mo, const int d)
     {
      MqlDateTime t;
      TimeToStruct(MakeTime(y, mo, d), t);
      return(t.day_of_week);             // 0 = Sunday
     }

   // Day of month of the n-th Sunday (n = 1, 2, ...)
   static int        NthSunday(const int y, const int mo, const int n)
     {
      int dow = DayOfWeek(y, mo, 1);
      int first = 1 + (7 - dow) % 7;
      return(first + 7 * (n - 1));
     }

   // Is US daylight saving time in force at this UTC instant?
   static bool       IsUSDSTUtc(const datetime utc)
     {
      MqlDateTime t;
      TimeToStruct(utc, t);
      datetime start = MakeTime(t.year, 3, NthSunday(t.year, 3, 2), 7, 0);
      datetime end   = MakeTime(t.year, 11, NthSunday(t.year, 11, 1), 6, 0);
      return(utc >= start && utc < end);
     }

   // Is US DST in force on this New York calendar day (after 02:00)?
   static bool       IsUSDSTDate(const int y, const int mo, const int d)
     {
      datetime day   = MakeTime(y, mo, d);
      datetime start = MakeTime(y, 3, NthSunday(y, 3, 2));
      datetime end   = MakeTime(y, 11, NthSunday(y, 11, 1));
      return(day >= start && day < end);
     }

   // New York offset from UTC in hours: -4 in summer, -5 in winter
   static int        NYOffsetHours(const datetime utc) { return(IsUSDSTUtc(utc) ? -4 : -5); }

   static datetime   UTCToNY(const datetime utc) { return((datetime)((long)utc + (long)NYOffsetHours(utc) * 3600)); }

   // New York wall-clock time on a NY date -> UTC
   static datetime   NYLocalToUTC(const int y, const int mo, const int d, const int h, const int mi)
     {
      datetime local = MakeTime(y, mo, d, h, mi);
      int off = IsUSDSTDate(y, mo, d) ? -4 : -5;
      return((datetime)((long)local - (long)off * 3600));
     }

   // Minutes since 09:30 New York on the current NY day (negative before the open)
   static int        MinutesSinceNYOpen(const datetime utc)
     {
      MqlDateTime t;
      TimeToStruct(UTCToNY(utc), t);
      return(t.hour * 60 + t.min - 570);
     }

   // Daily rollover (swap time) in UTC for the UTC day containing `utc`.
   // It follows 17:00 New York: 21:00 UTC in US summer, 22:00 UTC in winter.
   static datetime   RolloverUTC(const datetime utc)
     {
      MqlDateTime t;
      TimeToStruct(utc, t);
      datetime noon = MakeTime(t.year, t.mon, t.day, 12, 0);
      int hour = IsUSDSTUtc(noon) ? 21 : 22;
      return(MakeTime(t.year, t.mon, t.day, hour, 0));
     }
  };

#endif
//+------------------------------------------------------------------+
