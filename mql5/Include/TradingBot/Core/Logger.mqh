//+------------------------------------------------------------------+
//| TradingBot/Core/Logger.mqh                                       |
//| Writes two CSV files in MQL5/Files/TradingBot/:                  |
//|   <symbol>_<magic>_events.csv  every guard decision and event    |
//|   <symbol>_<magic>_trades.csv  every deal (entry and exit)       |
//| In the Strategy Tester they land in the tester agent's own       |
//| MQL5/Files folder instead.                                       |
//+------------------------------------------------------------------+
#ifndef TB_LOGGER_MQH
#define TB_LOGGER_MQH

#include "Common.mqh"
#include "TimeUtils.mqh"

class CLogger
  {
private:
   string            m_symbol;
   long              m_magic;
   string            m_eventsFile;
   string            m_tradesFile;
   CTimeUtils       *m_time;
   string            m_onceKeys[];
   string            m_onceVals[];

   string            Clean(string s)
     {
      StringReplace(s, ",", ";");
      StringReplace(s, "\r", " ");
      StringReplace(s, "\n", " ");
      return(s);
     }

   void              Append(const string file, const string header, const string line)
     {
      int h = FileOpen(file, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);
      if(h == INVALID_HANDLE)
        {
         Print("TradingBot log: cannot open ", file, " error ", GetLastError());
         return;
        }
      if(FileSize(h) == 0)
         FileWriteString(h, header + "\r\n");
      FileSeek(h, 0, SEEK_END);
      FileWriteString(h, line + "\r\n");
      FileClose(h);
     }

   string            Stamp(void)
     {
      datetime srv = TimeCurrent();
      datetime ny = CTimeUtils::UTCToNY(m_time.ServerToUTC(srv));
      return(TimeToString(srv, TIME_DATE | TIME_SECONDS) + "," + TimeToString(ny, TIME_DATE | TIME_SECONDS));
     }

public:
                     CLogger(void) : m_magic(0), m_time(NULL) {}

   void              Init(const string symbol, const long magic, CTimeUtils *tu)
     {
      m_symbol = symbol;
      m_magic = magic;
      m_time = tu;
      FolderCreate("TradingBot");
      m_eventsFile = "TradingBot\\" + symbol + "_" + IntegerToString(magic) + "_events.csv";
      m_tradesFile = "TradingBot\\" + symbol + "_" + IntegerToString(magic) + "_trades.csv";
     }

   // category: START, GUARD, SIGNAL, ORDER, FLATTEN, STRATEGY, HEARTBEAT, ERROR ...
   // decision: ALLOW, BLOCK, INFO, DONE, FAIL ...
   void              Event(const string category, const string decision, const string reason, const string details = "")
     {
      double spreadPts = 0.0;
      double pt = SymbolInfoDouble(m_symbol, SYMBOL_POINT);
      if(pt > 0.0)
         spreadPts = (SymbolInfoDouble(m_symbol, SYMBOL_ASK) - SymbolInfoDouble(m_symbol, SYMBOL_BID)) / pt;
      string line = Stamp() + "," + m_symbol + "," + IntegerToString(m_magic) + "," +
                    Clean(category) + "," + Clean(decision) + "," + Clean(reason) + "," +
                    DoubleToString(AccountInfoDouble(ACCOUNT_EQUITY), 2) + "," +
                    DoubleToString(AccountInfoDouble(ACCOUNT_BALANCE), 2) + "," +
                    DoubleToString(spreadPts, 0) + "," + Clean(details);
      Append(m_eventsFile, "time_server,time_ny,symbol,magic,category,decision,reason,equity,balance,spread_points,details", line);
      PrintFormat("[TB %s] %s %s: %s %s", m_symbol, category, decision, reason, details);
     }

   // Same as Event, but only writes when the text for this key changes (stops log spam)
   void              EventOnce(const string key, const string category, const string decision, const string reason, const string details = "")
     {
      string val = category + "|" + decision + "|" + reason;
      int n = ArraySize(m_onceKeys);
      for(int i = 0; i < n; i++)
        {
         if(m_onceKeys[i] == key)
           {
            if(m_onceVals[i] == val)
               return;
            m_onceVals[i] = val;
            Event(category, decision, reason, details);
            return;
           }
        }
      ArrayResize(m_onceKeys, n + 1);
      ArrayResize(m_onceVals, n + 1);
      m_onceKeys[n] = key;
      m_onceVals[n] = val;
      Event(category, decision, reason, details);
     }

   void              ClearOnce(const string key)
     {
      int n = ArraySize(m_onceKeys);
      for(int i = 0; i < n; i++)
         if(m_onceKeys[i] == key)
            m_onceVals[i] = "";
     }

   void              Trade(const ulong deal, const long positionId, const string entry, const string dir,
                           const double volume, const double price, const double sl,
                           const double profit, const double swap, const double commission,
                           const double riskMoney, const string exitReason, const string comment)
     {
      double net = profit + swap + commission;
      string r = "";
      if(entry == "OUT" && riskMoney > 0.0)
         r = DoubleToString(net / riskMoney, 2);
      string line = Stamp() + "," + m_symbol + "," + IntegerToString(m_magic) + "," +
                    IntegerToString((long)deal) + "," + IntegerToString(positionId) + "," + entry + "," + dir + "," +
                    DoubleToString(volume, 2) + "," + DoubleToString(price, 2) + "," + DoubleToString(sl, 2) + "," +
                    DoubleToString(profit, 2) + "," + DoubleToString(swap, 2) + "," + DoubleToString(commission, 2) + "," +
                    DoubleToString(net, 2) + "," + DoubleToString(riskMoney, 2) + "," + r + "," +
                    Clean(exitReason) + "," + Clean(comment);
      Append(m_tradesFile, "time_server,time_ny,symbol,magic,deal,position_id,entry,direction,volume,price,stop_loss,profit,swap,commission,net,risk_money,r_multiple,exit_reason,comment", line);
     }
  };

#endif
//+------------------------------------------------------------------+
