//+------------------------------------------------------------------+
//| TradingBot/Strategies/StrategyBase.mqh                           |
//| The plug every strategy fits. A strategy only decides WHEN to    |
//| buy or sell and where the stop goes. It never sizes trades,      |
//| never sends orders and cannot skip the guard.                    |
//+------------------------------------------------------------------+
#ifndef TB_STRATEGYBASE_MQH
#define TB_STRATEGYBASE_MQH

#include "..\Core\Common.mqh"
#include "..\Core\TimeUtils.mqh"
#include "..\Core\Logger.mqh"

class CStrategyBase
  {
protected:
   string            m_symbol;
   CTimeUtils       *m_time;
   CLogger          *m_log;

public:
                     CStrategyBase(void) : m_time(NULL), m_log(NULL) {}
   virtual          ~CStrategyBase(void) {}

   virtual void      Init(const string sym, CTimeUtils *tu, CLogger *log)
     {
      m_symbol = sym;
      m_time = tu;
      m_log = log;
     }

   virtual string    Name(void) = 0;
   // false until a strategy passes steps 4-7 of the roadmap
   virtual bool      HasTestedEdge(void) = 0;
   // true = wants to open a trade now; fills `sig` (direction, hard stop, reason)
   virtual bool      CheckEntry(TBSignal &sig) = 0;
   // true = the open position should be closed now (time exit etc.)
   virtual bool      ShouldExit(const datetime openTimeServer, string &why) = 0;
   // Told what happened to its last signal: opened, refused by the guard, or a technical failure
   virtual void      OnEntryResult(const bool opened, const bool refusedByGuard) {}
   // Trailing stop: return true with a new stop price to move the stop CLOSER.
   // The core ignores anything that would move it further away.
   virtual bool      TrailStop(const ulong ticket, double &newSl) { return(false); }
   // The economic calendar says today is a US holiday (only some strategies care)
   virtual void      OnHoliday(void) {}
   // Called once at start, so the log shows the settings in use
   virtual string    SettingsText(void) { return(""); }
  };

#endif
//+------------------------------------------------------------------+
