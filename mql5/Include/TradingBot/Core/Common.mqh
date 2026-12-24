//+------------------------------------------------------------------+
//| TradingBot/Core/Common.mqh                                       |
//| Shared constants, enums and small helpers used by every file.    |
//+------------------------------------------------------------------+
#ifndef TB_COMMON_MQH
#define TB_COMMON_MQH

#define TB_VERSION      "0.2.2"

// Every TradingBot bot uses a magic number (its ID on each order) in this range.
// The portfolio guard treats any position in this range as "one of ours".
#define TB_MAGIC_MIN    2612000
#define TB_MAGIC_MAX    2612999

// Prefix for terminal-wide global variables (shared by all bots in one MT5 terminal).
#define TB_GV_PREFIX    "TB_"

#define TB_BUY          1
#define TB_SELL        -1
#define TB_FLAT         0

// Which strategy module the bot plugs in.
enum ENUM_TB_STRATEGY
  {
   TB_STRAT_ORB_PLACEHOLDER = 0, // ORB 30-min box: PLACEHOLDER, NO tested edge (failed backtest)
   TB_STRAT_DRILL           = 1  // Plumbing drill: one small test trade per day, then exit
  };

// Strategy choice for the BTC bot
enum ENUM_TB_BTC_STRATEGY
  {
   TB_BTC_TREND_H4 = 0,  // BTC trend breakout H4 v1b (passed 2026 hold-out; demo test pending)
   TB_BTC_DRILL    = 1   // Plumbing drill: one small test trade per day, then exit
  };

// What a strategy hands to the core when it wants a trade.
struct TBSignal
  {
   int               dir;     // TB_BUY or TB_SELL
   double            sl;      // hard stop-loss price (required, never 0)
   string            reason;  // plain-text reason, goes into the log
  };

bool TB_IsBotMagic(const long magic)
  {
   return(magic >= TB_MAGIC_MIN && magic <= TB_MAGIC_MAX);
  }

string TB_DirText(const int dir)
  {
   if(dir == TB_BUY)
      return("BUY");
   if(dir == TB_SELL)
      return("SELL");
   return("FLAT");
  }

// yyyymmdd as an integer, handy as a day key
int TB_DayKey(const datetime t)
  {
   MqlDateTime s;
   TimeToStruct(t, s);
   return(s.year * 10000 + s.mon * 100 + s.day);
  }

// Midnight (00:00) of the day that contains t
datetime TB_DayStart(const datetime t)
  {
   return((datetime)(((long)t / 86400) * 86400));
  }

// Monday 00:00 of the week that contains t
datetime TB_WeekStart(const datetime t)
  {
   MqlDateTime s;
   TimeToStruct(t, s);
   int back = (s.day_of_week + 6) % 7;          // Sunday=0 -> 6 days back
   return((datetime)((long)TB_DayStart(t) - (long)back * 86400));
  }

// Is `sym` in a comma-separated list such as "US500m,US500,BTCUSDm"?
bool TB_InList(const string sym, const string csv)
  {
   string parts[];
   int n = StringSplit(csv, ',', parts);
   for(int i = 0; i < n; i++)
     {
      string p = parts[i];
      StringTrimLeft(p);
      StringTrimRight(p);
      if(p != "" && p == sym)
         return(true);
     }
   return(false);
  }

// Volume digits for a lot step, e.g. 0.01 -> 2
int TB_VolumeDigits(const double step)
  {
   if(step <= 0.0)
      return(2);
   int d = 0;
   double s = step;
   while(d < 8 && MathAbs(s - MathRound(s)) > 1e-9)
     {
      s *= 10.0;
      d++;
     }
   return(d);
  }

#endif
//+------------------------------------------------------------------+
