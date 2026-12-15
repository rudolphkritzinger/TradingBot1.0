//+------------------------------------------------------------------+
//| TradingBot/Core/OrderManager.mqh                                 |
//| Sends and closes orders. Every order carries its hard stop-loss  |
//| in the same request. If the broker ever leaves a position        |
//| without a stop, the bot sets it at once, and if that fails it    |
//| closes the position. Stops are never moved further away.         |
//+------------------------------------------------------------------+
#ifndef TB_ORDERMANAGER_MQH
#define TB_ORDERMANAGER_MQH

#include <Trade\Trade.mqh>
#include "Common.mqh"
#include "Logger.mqh"

class COrderManager
  {
private:
   CTrade            m_trade;
   string            m_symbol;
   long              m_magic;
   CLogger          *m_log;

public:
                     COrderManager(void) : m_magic(0), m_log(NULL) {}

   void              Init(const string sym, const long magic, const int maxSlippagePoints, CLogger *log)
     {
      m_symbol = sym;
      m_magic = magic;
      m_log = log;
      m_trade.SetExpertMagicNumber((ulong)magic);
      m_trade.SetDeviationInPoints((ulong)maxSlippagePoints);
      m_trade.SetTypeFillingBySymbol(sym);
      m_trade.SetAsyncMode(false);
      m_trade.LogLevel(LOG_LEVEL_ERRORS);
     }

   // Ticket of this bot's open position on this symbol, 0 if none
   ulong             OwnPosition(void)
     {
      for(int i = PositionsTotal() - 1; i >= 0; i--)
        {
         ulong t = PositionGetTicket(i);
         if(t == 0)
            continue;
         if(PositionGetString(POSITION_SYMBOL) == m_symbol && PositionGetInteger(POSITION_MAGIC) == m_magic)
            return(t);
        }
      return(0);
     }

   // Is the stop on the right side of price and far enough for the broker?
   bool              StopValid(const int dir, const double sl, string &why)
     {
      why = "";
      double bid = SymbolInfoDouble(m_symbol, SYMBOL_BID);
      double ask = SymbolInfoDouble(m_symbol, SYMBOL_ASK);
      double pt = SymbolInfoDouble(m_symbol, SYMBOL_POINT);
      long lvl = SymbolInfoInteger(m_symbol, SYMBOL_TRADE_STOPS_LEVEL);
      double minDist = (double)lvl * pt;
      if(sl <= 0.0)
        {
         why = "no stop-loss price";
         return(false);
        }
      if(dir == TB_BUY && sl >= bid - minDist)
        {
         why = StringFormat("buy stop %.2f not below bid %.2f by broker minimum %.2f", sl, bid, minDist);
         return(false);
        }
      if(dir == TB_SELL && sl <= ask + minDist)
        {
         why = StringFormat("sell stop %.2f not above ask %.2f by broker minimum %.2f", sl, ask, minDist);
         return(false);
        }
      return(true);
     }

   // Market order with the stop attached. Returns the position ticket, 0 on failure.
   ulong             Open(const int dir, const double lots, const double sl, const string comment)
     {
      string why;
      if(!StopValid(dir, sl, why))
        {
         m_log.Event("ORDER", "FAIL", why);
         return(0);
        }
      int digits = (int)SymbolInfoInteger(m_symbol, SYMBOL_DIGITS);
      double slN = NormalizeDouble(sl, digits);
      bool sent = (dir == TB_BUY) ? m_trade.Buy(lots, m_symbol, 0.0, slN, 0.0, comment)
                  : m_trade.Sell(lots, m_symbol, 0.0, slN, 0.0, comment);
      uint rc = m_trade.ResultRetcode();
      if(!sent || (rc != TRADE_RETCODE_DONE && rc != TRADE_RETCODE_PLACED && rc != TRADE_RETCODE_DONE_PARTIAL))
        {
         m_log.Event("ORDER", "FAIL", StringFormat("%s %.2f lots rejected: %u %s", TB_DirText(dir), lots, rc, m_trade.ResultRetcodeDescription()));
         return(0);
        }
      ulong pos = OwnPosition();
      if(pos == 0)
        {
         m_log.Event("ORDER", "FAIL", "order accepted but no position found");
         return(0);
        }
      EnsureStop(pos, slN);
      m_log.Event("ORDER", "DONE", StringFormat("%s %.2f lots at %.2f stop %.2f", TB_DirText(dir), lots,
                  PositionGetDouble(POSITION_PRICE_OPEN), PositionGetDouble(POSITION_SL)), comment);
      return(pos);
     }

   // Make sure the position has a stop. If not, set it; if that fails, close it.
   bool              EnsureStop(const ulong ticket, const double sl)
     {
      if(!PositionSelectByTicket(ticket))
         return(false);
      if(PositionGetDouble(POSITION_SL) > 0.0)
         return(true);
      m_log.Event("ORDER", "INFO", "position has no stop-loss, setting it now");
      if(m_trade.PositionModify(ticket, sl, 0.0) && PositionSelectByTicket(ticket) && PositionGetDouble(POSITION_SL) > 0.0)
         return(true);
      m_log.Event("ORDER", "FAIL", "could not set stop-loss: closing position for safety");
      Close(ticket, "no stop-loss could be set");
      return(false);
     }

   // Move the stop CLOSER only. If the new stop is already past the price, close now
   // (the backtest exits at the next bar's open in that case).
   bool              TightenStop(const ulong ticket, const double newSl, const string reason)
     {
      if(!PositionSelectByTicket(ticket))
         return(false);
      long type = PositionGetInteger(POSITION_TYPE);
      double cur = PositionGetDouble(POSITION_SL);
      int digits = (int)SymbolInfoInteger(m_symbol, SYMBOL_DIGITS);
      double sl = NormalizeDouble(newSl, digits);
      bool isBuy = (type == POSITION_TYPE_BUY);
      if(cur > 0.0 && ((isBuy && sl <= cur) || (!isBuy && sl >= cur)))
         return(false);                       // not tighter: never move a stop further away
      int dir = isBuy ? TB_BUY : TB_SELL;
      double bid = SymbolInfoDouble(m_symbol, SYMBOL_BID);
      double ask = SymbolInfoDouble(m_symbol, SYMBOL_ASK);
      if((isBuy && sl >= bid) || (!isBuy && sl <= ask))
        {
         m_log.Event("ORDER", "INFO", StringFormat("trailing stop %.2f already passed by price: closing", sl), reason);
         return(Close(ticket, "trailing stop passed: " + reason));
        }
      string why;
      if(!StopValid(dir, sl, why))
        {
         m_log.Event("ORDER", "INFO", "trailing stop not moved: " + why, reason);
         return(false);
        }
      if(m_trade.PositionModify(ticket, sl, PositionGetDouble(POSITION_TP)))
        {
         m_log.Event("ORDER", "DONE", StringFormat("stop tightened %.2f -> %.2f", cur, sl), reason);
         return(true);
        }
      m_log.Event("ORDER", "FAIL", StringFormat("stop move to %.2f failed: %u %s", sl, m_trade.ResultRetcode(), m_trade.ResultRetcodeDescription()), reason);
      return(false);
     }

   bool              Close(const ulong ticket, const string reason)
     {
      if(!PositionSelectByTicket(ticket))
         return(true);
      string sym = PositionGetString(POSITION_SYMBOL);
      bool ok = m_trade.PositionClose(ticket);
      uint rc = m_trade.ResultRetcode();
      if(ok && (rc == TRADE_RETCODE_DONE || rc == TRADE_RETCODE_PLACED))
        {
         m_log.Event("ORDER", "DONE", "closed " + sym + " #" + IntegerToString((long)ticket), reason);
         return(true);
        }
      m_log.Event("ORDER", "FAIL", StringFormat("close %s #%s failed: %u %s", sym, IntegerToString((long)ticket), rc, m_trade.ResultRetcodeDescription()), reason);
      return(false);
     }

   // Close this bot's position on this symbol
   int               CloseOwn(const string reason)
     {
      int closed = 0;
      ulong t = OwnPosition();
      if(t != 0 && Close(t, reason))
         closed++;
      return(closed);
     }

   // Close every TradingBot position (any market) this terminal can close
   int               CloseAllBot(const string reason)
     {
      int closed = 0;
      for(int i = PositionsTotal() - 1; i >= 0; i--)
        {
         ulong t = PositionGetTicket(i);
         if(t == 0)
            continue;
         if(!TB_IsBotMagic(PositionGetInteger(POSITION_MAGIC)))
            continue;
         if(Close(t, reason))
            closed++;
        }
      return(closed);
     }
  };

#endif
//+------------------------------------------------------------------+
