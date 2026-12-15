//+------------------------------------------------------------------+
//| TradingBot/Strategies/Drill.mqh                                  |
//| Plumbing drill, DEMO ONLY. Not a strategy.                       |
//| Asks for one small BUY per server day as soon as the guard       |
//| allows it, with a stop a fixed distance away, and closes it      |
//| after a few minutes. Use it to watch sizing, the hard stop, the  |
//| guard and the log work without waiting for the ORB to fire.      |
//+------------------------------------------------------------------+
#ifndef TB_DRILL_MQH
#define TB_DRILL_MQH

#include "StrategyBase.mqh"

class CStrategyDrill : public CStrategyBase
  {
private:
   double            m_stopDist;   // price units (index points)
   int               m_holdMin;
   int               m_doneDay;
   uint              m_lastTryMs;

public:
                     CStrategyDrill(void) : m_stopDist(10.0), m_holdMin(10), m_doneDay(0), m_lastTryMs(0) {}

   void              Configure(const double stopDist, const int holdMin)
     {
      m_stopDist = stopDist;
      m_holdMin = holdMin;
     }

   virtual string    Name(void) { return("DRILL (plumbing test, not a strategy)"); }
   virtual bool      HasTestedEdge(void) { return(false); }
   virtual string    SettingsText(void) { return(StringFormat("one BUY per day, stop %.2f points away, close after %d min", m_stopDist, m_holdMin)); }

   virtual bool      CheckEntry(TBSignal &sig)
     {
      int today = TB_DayKey(TimeCurrent());
      if(m_doneDay == today)
         return(false);
      // ask at most once a minute, so a guard "no" is not repeated on every tick
      if(m_lastTryMs != 0 && GetTickCount() - m_lastTryMs < 60000)
         return(false);
      m_lastTryMs = GetTickCount();
      double bid = SymbolInfoDouble(m_symbol, SYMBOL_BID);
      if(bid <= 0.0)
         return(false);
      sig.dir = TB_BUY;
      sig.sl = bid - m_stopDist;
      sig.reason = StringFormat("drill buy, stop %.2f below bid", m_stopDist);
      return(true);
     }

   virtual void      OnEntryResult(const bool opened, const bool refusedByGuard)
     {
      if(opened)
         m_doneDay = TB_DayKey(TimeCurrent());
     }

   virtual bool      ShouldExit(const datetime openTimeServer, string &why)
     {
      if(TimeCurrent() - openTimeServer >= m_holdMin * 60)
        {
         why = StringFormat("drill hold time %d min reached", m_holdMin);
         return(true);
        }
      return(false);
     }
  };

#endif
//+------------------------------------------------------------------+
