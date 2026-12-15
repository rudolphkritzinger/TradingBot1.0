//+------------------------------------------------------------------+
//| TradingBot/Core/SpreadFilter.mqh                                 |
//| "Skip if the spread is over 1.5x normal for that hour."          |
//| Normal = median spread of the 1-minute bars in that server hour  |
//| over the last N days. Rebuilt once a day.                        |
//+------------------------------------------------------------------+
#ifndef TB_SPREADFILTER_MQH
#define TB_SPREADFILTER_MQH

#include "Common.mqh"

class CSpreadFilter
  {
private:
   string            m_symbol;
   int               m_lookbackDays;
   double            m_normal[24];
   int               m_samples[24];
   double            m_overall;
   int               m_builtDay;

   static double     Median(double &a[], const int n)
     {
      if(n <= 0)
         return(0.0);
      ArrayResize(a, n);              // drop unused slots before sorting
      ArraySort(a);
      if(n % 2 == 1)
         return(a[n / 2]);
      return((a[n / 2 - 1] + a[n / 2]) / 2.0);
     }

public:
                     CSpreadFilter(void) : m_lookbackDays(20), m_overall(0.0), m_builtDay(0) {}

   void              Init(const string sym, const int lookbackDays)
     {
      m_symbol = sym;
      m_lookbackDays = MathMax(lookbackDays, 2);
      m_builtDay = 0;
     }

   // Rebuild the hourly table if it is a new day. Returns false if no history yet.
   bool              Refresh(void)
     {
      int today = TB_DayKey(TimeCurrent());
      if(today == m_builtDay && m_overall > 0.0)
         return(true);
      MqlRates r[];
      int n = CopyRates(m_symbol, PERIOD_M1, 0, m_lookbackDays * 1440, r);
      if(n <= 0)
         return(false);
      double all[];
      ArrayResize(all, n);
      int na = 0;
      for(int h = 0; h < 24; h++)
        {
         double tmp[];
         ArrayResize(tmp, n);
         int k = 0;
         for(int i = 0; i < n; i++)
           {
            if(r[i].spread <= 0)
               continue;
            MqlDateTime t;
            TimeToStruct(r[i].time, t);
            if(t.hour == h)
               tmp[k++] = (double)r[i].spread;
           }
         m_samples[h] = k;
         m_normal[h] = Median(tmp, k);
         for(int j = 0; j < k; j++)
            all[na++] = tmp[j];
        }
      m_overall = Median(all, na);
      m_builtDay = today;
      return(m_overall > 0.0);
     }

   // Normal spread (in points) for the server hour of `t`
   double            NormalFor(const datetime t)
     {
      MqlDateTime s;
      TimeToStruct(t, s);
      if(m_samples[s.hour] >= 30 && m_normal[s.hour] > 0.0)
         return(m_normal[s.hour]);
      return(m_overall);
     }

   // true = spread OK. `why` explains a block.
   bool              Check(const double maxMult, string &why)
     {
      why = "";
      if(!Refresh())
        {
         why = "no spread history yet to compare against";
         return(false);
        }
      double pt = SymbolInfoDouble(m_symbol, SYMBOL_POINT);
      if(pt <= 0.0)
        {
         why = "symbol point size unknown";
         return(false);
        }
      double now = (SymbolInfoDouble(m_symbol, SYMBOL_ASK) - SymbolInfoDouble(m_symbol, SYMBOL_BID)) / pt;
      double normal = NormalFor(TimeCurrent());
      if(normal <= 0.0)
        {
         why = "normal spread unknown";
         return(false);
        }
      if(now > normal * maxMult)
        {
         why = StringFormat("spread %.0f pts > %.1fx normal %.0f pts", now, maxMult, normal);
         return(false);
        }
      return(true);
     }
  };

#endif
//+------------------------------------------------------------------+
