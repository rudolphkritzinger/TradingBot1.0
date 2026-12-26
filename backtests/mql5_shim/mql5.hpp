// A small stand-in for MetaTrader 5, so the bot's real MQL5 code can be compiled and run on old prices without MT5.
// It covers only what our bot uses. It is a test tool: passing here does not replace compiling in MetaEditor.
#pragma once
#include <algorithm>
#include <climits>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <deque>
#include <fstream>
#include <map>
#include <string>
#include <type_traits>
#include <vector>

typedef long datetime;
typedef unsigned long ulong;
typedef unsigned int uint;

//--- strings
class string {
public:
  std::string s;
  string() {}
  string(const char *c) : s(c ? c : "") {}
  string(const std::string &x) : s(x) {}
  string &operator+=(const string &o) { s += o.s; return *this; }
  friend string operator+(const string &a, const string &b) { return string(a.s + b.s); }
  friend bool operator==(const string &a, const string &b) { return a.s == b.s; }
  friend bool operator!=(const string &a, const string &b) { return a.s != b.s; }
  friend bool operator<(const string &a, const string &b) { return a.s < b.s; }
};

template <class T> auto fmtArg(const T &x) {
  if constexpr (std::is_floating_point_v<T>) return (double)x;
  else if constexpr (std::is_same_v<T, string>) return x.s.c_str();
  else if constexpr (std::is_convertible_v<T, const char *>) return (const char *)x;
  else return (long long)x;
}
inline std::string fixFmt(const char *f) {        // every whole number is passed as long long
  std::string o;
  for (const char *p = f; *p; p++) {
    if (*p != '%') { o += *p; continue; }
    o += *p++;
    if (*p == '%') { o += *p; continue; }
    while (*p && !isalpha(*p)) o += *p++;
    while (*p == 'l' || *p == 'I') p++;
    if (*p == 'd' || *p == 'u' || *p == 'i') o += "ll";
    o += *p;
  }
  return o;
}
template <class... A> string StringFormat(const char *f, const A &...a) {
  char b[4096];
  std::string g = fixFmt(f);
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wformat-nonliteral"
#pragma GCC diagnostic ignored "-Wformat-security"
  snprintf(b, sizeof b, g.c_str(), fmtArg(a)...);
#pragma GCC diagnostic pop
  return string(b);
}
inline bool g_echo = false;
inline string toStr(const string &x) { return x; }
inline string toStr(const char *x) { return x; }
template <class T> string toStr(const T &x) { return string(std::to_string(x)); }
template <class... A> void Print(const A &...a) { if (g_echo) { std::string o; ((o += toStr(a).s), ...); puts(o.c_str()); } }
template <class... A> void Alert(const A &...a) { Print("ALERT ", a...); }
template <class... A> void PrintFormat(const char *f, const A &...a) { if (g_echo) puts(StringFormat(f, a...).s.c_str()); }
inline string IntegerToString(long x) { return std::to_string(x); }
inline string DoubleToString(double x, int d = 8) { char b[64]; snprintf(b, sizeof b, "%.*f", d, x); return b; }
inline int StringFind(const string &a, const string &b, int from = 0) { auto p = a.s.find(b.s, from); return p == std::string::npos ? -1 : (int)p; }
inline string StringSubstr(const string &a, int from, int n = -1) { return a.s.substr(from, n < 0 ? std::string::npos : n); }
inline int StringReplace(string &a, const string &f, const string &t) {
  int n = 0;
  for (size_t p = 0; (p = a.s.find(f.s, p)) != std::string::npos; p += t.s.size(), n++) a.s.replace(p, f.s.size(), t.s);
  return n;
}
inline void StringTrimLeft(string &a) { a.s.erase(0, a.s.find_first_not_of(" \t\r\n")); }
inline void StringTrimRight(string &a) { a.s.erase(a.s.find_last_not_of(" \t\r\n") + 1); }

//--- arrays
template <class T> struct MqlArr {
  std::conditional_t<std::is_same_v<T, bool>, std::deque<T>, std::vector<T>> v;
  bool series = false;
  T &operator[](long i) { return v.at(i); }
  const T &operator[](long i) const { return v.at(i); }
};
template <class T> int ArraySize(const MqlArr<T> &a) { return (int)a.v.size(); }
template <class T> int ArrayResize(MqlArr<T> &a, int n) { a.v.resize(n); return n; }
template <class T> void ArraySetAsSeries(MqlArr<T> &a, bool f) { a.series = f; }
template <class T> void ArraySort(MqlArr<T> &a) { std::sort(a.v.begin(), a.v.end()); }
template <class T> int ArrayMaximum(const MqlArr<T> &a) { return (int)(std::max_element(a.v.begin(), a.v.end()) - a.v.begin()); }
template <class T> int ArrayMinimum(const MqlArr<T> &a) { return (int)(std::min_element(a.v.begin(), a.v.end()) - a.v.begin()); }
inline int StringSplit(const string &a, char sep, MqlArr<string> &out) {
  out.v.clear();
  if (a.s.empty()) return 0;
  size_t i = 0, p;
  while ((p = a.s.find(sep, i)) != std::string::npos) { out.v.push_back(a.s.substr(i, p - i)); i = p + 1; }
  out.v.push_back(a.s.substr(i));
  return (int)out.v.size();
}
template <class T> T *GetPointer(T &x) { return &x; }

//--- maths
template <class A, class B> auto MathMax(A a, B b) { using C = std::common_type_t<A, B>; return (C)a > (C)b ? (C)a : (C)b; }
template <class A, class B> auto MathMin(A a, B b) { using C = std::common_type_t<A, B>; return (C)a < (C)b ? (C)a : (C)b; }
inline double MathAbs(double x) { return std::fabs(x); }
inline double MathFloor(double x) { return std::floor(x); }
inline double MathRound(double x) { return std::round(x); }
inline double NormalizeDouble(double x, int d) { double k = std::pow(10, d); return std::round(x * k) / k; }

//--- time
struct MqlDateTime { int year, mon, day, hour, min, sec, day_of_week, day_of_year; };
template <class T> void ZeroMemory(T &x) { memset(&x, 0, sizeof x); }
inline bool TimeToStruct(datetime t, MqlDateTime &m) {
  long d = t / 86400, r = t % 86400, z = d + 719468, era = z / 146097, doe = z - era * 146097;
  long yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365, doy = doe - (365 * yoe + yoe / 4 - yoe / 100), mp = (5 * doy + 2) / 153;
  m.day = (int)(doy - (153 * mp + 2) / 5 + 1); m.mon = (int)(mp < 10 ? mp + 3 : mp - 9); m.year = (int)(yoe + era * 400 + (m.mon <= 2));
  m.hour = (int)(r / 3600); m.min = (int)(r / 60 % 60); m.sec = (int)(r % 60); m.day_of_week = (int)((d + 4) % 7); m.day_of_year = 0;
  return true;
}
inline datetime StructToTime(const MqlDateTime &m) {
  long y = m.year - (m.mon <= 2), era = y / 400, yoe = y - era * 400, doy = (153 * (m.mon + (m.mon > 2 ? -3 : 9)) + 2) / 5 + m.day - 1;
  long doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
  return (era * 146097 + doe - 719468) * 86400 + m.hour * 3600 + m.min * 60 + m.sec;
}
enum { TIME_DATE = 1, TIME_MINUTES = 2, TIME_SECONDS = 4 };
inline string TimeToString(datetime t, int f = TIME_DATE | TIME_MINUTES) {
  MqlDateTime m; TimeToStruct(t, m);
  char d[16] = "", h[16] = "";
  if (f & TIME_DATE) snprintf(d, sizeof d, "%04d.%02d.%02d", m.year % 10000, m.mon % 100, m.day % 100);
  if (f & TIME_SECONDS) snprintf(h, sizeof h, "%02d:%02d:%02d", m.hour % 100, m.min % 100, m.sec % 100);
  else if (f & TIME_MINUTES) snprintf(h, sizeof h, "%02d:%02d", m.hour % 100, m.min % 100);
  return std::string(d) + (*d && *h ? " " : "") + h;
}

//--- the pretend market
struct MqlRates { datetime time; double open, high, low, close; long tick_volume; int spread; long real_volume; };
struct Market {
  string name;
  double point = 0.01, minLot = 0.01, step = 0.01, maxLot = 1000;
  int digits = 2;
  std::vector<MqlRates> m1, h4;
  double bid = 0, ask = 0;
};
struct Deal { long time, magic, entry, type, reason, pos; string sym, comment; double price, vol, profit, sl; };
struct Position { ulong ticket; string sym; long magic, type, time; double vol, open, sl; };
struct World {
  std::vector<Market> mk;
  std::vector<Deal> deals;
  std::vector<Position> pos;
  std::map<string, double> gv;
  std::map<string, std::ofstream> files;
  std::vector<string> handles;
  std::vector<ulong> queue;            // deals the bot still has to be told about
  std::vector<std::pair<datetime, string>> news;
  string outDir = ".";
  datetime now = 0;
  double balance = 25000;
  long login = 1, leverage = 100;
  bool demo = true, tester = false, calendarDown = false;
  size_t from = 0;                     // HistorySelect window
  long sel = -1;                       // selected position
  Market *find(const string &n) { for (auto &m : mk) if (m.name == n) return &m; return nullptr; }
  double floating() {
    double f = 0;
    for (auto &p : pos) { Market *m = find(p.sym); f += p.vol * (p.type == 0 ? m->bid - p.open : p.open - m->ask); }
    return f;
  }
  ulong addDeal(const Deal &d) { deals.push_back(d); queue.push_back(deals.size()); return deals.size(); }
  void closePos(size_t i, double price, long reason, const string &comment) {
    Position p = pos[i];
    double pr = std::round(p.vol * (p.type == 0 ? price - p.open : p.open - price) * 100) / 100;
    balance += pr;
    pos.erase(pos.begin() + i);
    sel = -1;
    addDeal({now, p.magic, 1, p.type == 0 ? 1L : 0L, reason, (long)p.ticket, p.sym, comment, price, p.vol, pr, p.sl});
  }
};
inline World W;
#define _Symbol W.mk[0].name           // the chart the bot is attached to

//--- constants the bot names
enum ENUM_ACCOUNT_TRADE_MODE { ACCOUNT_TRADE_MODE_DEMO, ACCOUNT_TRADE_MODE_CONTEST, ACCOUNT_TRADE_MODE_REAL };
enum { MQL_TESTER };
enum ENUM_AI { ACCOUNT_TRADE_MODE, ACCOUNT_LEVERAGE, ACCOUNT_LOGIN };
enum ENUM_AD { ACCOUNT_EQUITY, ACCOUNT_BALANCE, ACCOUNT_MARGIN_FREE };
enum ENUM_SD { SYMBOL_BID, SYMBOL_ASK, SYMBOL_POINT, SYMBOL_TRADE_TICK_SIZE, SYMBOL_TRADE_TICK_VALUE, SYMBOL_TRADE_TICK_VALUE_LOSS, SYMBOL_VOLUME_STEP, SYMBOL_VOLUME_MIN, SYMBOL_VOLUME_MAX };
enum ENUM_SI { SYMBOL_DIGITS, SYMBOL_TRADE_STOPS_LEVEL };
enum { TERMINAL_TRADE_ALLOWED };
enum ENUM_PI { POSITION_TIME, POSITION_TYPE, POSITION_MAGIC };
enum ENUM_PD { POSITION_SL, POSITION_TP, POSITION_VOLUME, POSITION_PRICE_OPEN, POSITION_PRICE_CURRENT };
enum ENUM_PS { POSITION_SYMBOL };
enum { POSITION_TYPE_BUY, POSITION_TYPE_SELL };
enum ENUM_DI { DEAL_MAGIC, DEAL_ENTRY, DEAL_TYPE, DEAL_POSITION_ID, DEAL_TIME, DEAL_REASON };
enum ENUM_DD { DEAL_PRICE, DEAL_VOLUME, DEAL_PROFIT, DEAL_SWAP, DEAL_COMMISSION, DEAL_FEE, DEAL_SL };
enum ENUM_DS { DEAL_SYMBOL, DEAL_COMMENT };
enum { DEAL_ENTRY_IN, DEAL_ENTRY_OUT, DEAL_ENTRY_INOUT, DEAL_ENTRY_OUT_BY };
enum { DEAL_TYPE_BUY, DEAL_TYPE_SELL, DEAL_TYPE_BALANCE, DEAL_TYPE_CREDIT, DEAL_TYPE_CHARGE, DEAL_TYPE_CORRECTION, DEAL_TYPE_BONUS };
enum { DEAL_REASON_CLIENT, DEAL_REASON_MOBILE, DEAL_REASON_WEB, DEAL_REASON_EXPERT, DEAL_REASON_SL, DEAL_REASON_TP, DEAL_REASON_SO };
enum ENUM_ORDER_TYPE { ORDER_TYPE_BUY, ORDER_TYPE_SELL };
enum { TRADE_RETCODE_PLACED = 10008, TRADE_RETCODE_DONE = 10009, TRADE_RETCODE_DONE_PARTIAL = 10010 };
enum { TRADE_TRANSACTION_DEAL_ADD = 6 };
enum { INIT_SUCCEEDED = 0, INIT_FAILED = 1, INIT_PARAMETERS_INCORRECT = 32767 };
enum { LOG_LEVEL_ERRORS = 1 };
enum ENUM_TIMEFRAMES { PERIOD_M1 = 60, PERIOD_H4 = 14400 };
enum { FILE_READ = 1, FILE_WRITE = 2, FILE_TXT = 4, FILE_ANSI = 8, FILE_SHARE_READ = 16, FILE_SHARE_WRITE = 32 };
enum { INVALID_HANDLE = -1 };
enum { CALENDAR_TYPE_EVENT, CALENDAR_TYPE_HOLIDAY = 2, CALENDAR_IMPORTANCE_HIGH = 3 };

//--- account, symbols, clock
inline datetime TimeCurrent() { return W.now; }
inline datetime TimeTradeServer() { return W.now; }
inline datetime TimeGMT() { return W.now; }
inline uint GetTickCount() { return (uint)(W.now * 1000); }
inline long MQLInfoInteger(int) { return W.tester; }
inline bool TerminalInfoInteger(int) { return true; }
inline long AccountInfoInteger(ENUM_AI k) { return k == ACCOUNT_LOGIN ? W.login : k == ACCOUNT_LEVERAGE ? W.leverage : (W.demo ? 0 : 2); }
inline double AccountInfoDouble(ENUM_AD k) { return k == ACCOUNT_BALANCE ? W.balance : W.balance + W.floating(); }
inline bool SymbolSelect(const string &s, bool) { return W.find(s) != nullptr; }
inline double SymbolInfoDouble(const string &s, ENUM_SD k) {
  Market *m = W.find(s);
  if (!m) return 0;
  switch (k) {
    case SYMBOL_BID: return m->bid;
    case SYMBOL_ASK: return m->ask;
    case SYMBOL_VOLUME_STEP: return m->step;
    case SYMBOL_VOLUME_MIN: return m->minLot;
    case SYMBOL_VOLUME_MAX: return m->maxLot;
    default: return m->point;            // 1 lot = 1 coin, so a tick is worth its own size
  }
}
inline long SymbolInfoInteger(const string &s, ENUM_SI k) { return k == SYMBOL_DIGITS ? W.find(s)->digits : 0; }
inline bool OrderCalcMargin(ENUM_ORDER_TYPE, const string &, double lots, double price, double &margin) { margin = lots * price / W.leverage; return true; }
inline void EventSetTimer(int) {}
inline void EventKillTimer() {}
inline int GetLastError() { return W.calendarDown ? 1 : 0; }
inline void ResetLastError() {}

//--- price history: the last bar is the one still forming
inline std::vector<MqlRates> &bars(const string &s, int tf) { Market *m = W.find(s); return tf == PERIOD_M1 ? m->m1 : m->h4; }
inline datetime iTime(const string &s, int tf, int shift) { auto &b = bars(s, tf); return (int)b.size() > shift ? b[b.size() - 1 - shift].time : 0; }
inline int CopyRates(const string &s, int tf, int start, int n, MqlArr<MqlRates> &out) {
  auto &b = bars(s, tf);
  long hi = (long)b.size() - start, lo = std::max(0L, hi - n);
  if (hi <= 0) return -1;
  out.v.assign(b.begin() + lo, b.begin() + hi);
  if (out.series) std::reverse(out.v.begin(), out.v.end());
  return (int)out.v.size();
}
inline int copyField(const string &s, int tf, datetime a, datetime z, MqlArr<double> &out, double MqlRates::*f) {
  auto &b = bars(s, tf);
  auto i = std::lower_bound(b.begin(), b.end(), a, [](const MqlRates &r, datetime t) { return r.time < t; });
  out.v.clear();
  for (; i != b.end() && i->time <= z; ++i) out.v.push_back((*i).*f);
  return out.v.empty() ? -1 : (int)out.v.size();
}
inline int CopyHigh(const string &s, int tf, datetime a, datetime z, MqlArr<double> &o) { return copyField(s, tf, a, z, o, &MqlRates::high); }
inline int CopyLow(const string &s, int tf, datetime a, datetime z, MqlArr<double> &o) { return copyField(s, tf, a, z, o, &MqlRates::low); }

//--- positions
inline int PositionsTotal() { return (int)W.pos.size(); }
inline ulong PositionGetTicket(int i) { if (i < 0 || i >= PositionsTotal()) return 0; W.sel = i; return W.pos[i].ticket; }
inline bool PositionSelectByTicket(ulong t) { for (size_t i = 0; i < W.pos.size(); i++) if (W.pos[i].ticket == t) { W.sel = i; return true; } return false; }
inline long PositionGetInteger(ENUM_PI k) { auto &p = W.pos.at(W.sel); return k == POSITION_TIME ? p.time : k == POSITION_TYPE ? p.type : p.magic; }
inline string PositionGetString(ENUM_PS) { return W.pos.at(W.sel).sym; }
inline double PositionGetDouble(ENUM_PD k) {
  auto &p = W.pos.at(W.sel);
  Market *m = W.find(p.sym);
  return k == POSITION_SL ? p.sl : k == POSITION_TP ? 0 : k == POSITION_VOLUME ? p.vol : k == POSITION_PRICE_OPEN ? p.open : (p.type == 0 ? m->bid : m->ask);
}

//--- deal history
inline bool HistorySelect(datetime a, datetime) {
  size_t i = W.deals.size();
  while (i > 0 && W.deals[i - 1].time >= a) i--;
  W.from = i;
  return true;
}
inline int HistoryDealsTotal() { return (int)(W.deals.size() - W.from); }
inline ulong HistoryDealGetTicket(int i) { return W.from + i + 1; }
inline bool HistoryDealSelect(ulong d) { return d >= 1 && d <= W.deals.size(); }
inline long HistoryDealGetInteger(ulong t, ENUM_DI k) {
  auto &d = W.deals.at(t - 1);
  switch (k) {
    case DEAL_MAGIC: return d.magic;
    case DEAL_ENTRY: return d.entry;
    case DEAL_TYPE: return d.type;
    case DEAL_POSITION_ID: return d.pos;
    case DEAL_TIME: return d.time;
    default: return d.reason;
  }
}
inline double HistoryDealGetDouble(ulong t, ENUM_DD k) {
  auto &d = W.deals.at(t - 1);
  return k == DEAL_PRICE ? d.price : k == DEAL_VOLUME ? d.vol : k == DEAL_PROFIT ? d.profit : k == DEAL_SL ? d.sl : 0.0;
}
inline string HistoryDealGetString(ulong t, ENUM_DS k) { auto &d = W.deals.at(t - 1); return k == DEAL_SYMBOL ? d.sym : d.comment; }

//--- orders
class CTrade {
  ulong magic = 0;
  uint rc = 0;
  bool open(long type, double lots, const string &sym, double sl, const string &comment) {
    Market *m = W.find(sym);
    double px = type == 0 ? m->ask : m->bid;
    ulong ticket = W.deals.size() + 1;
    W.pos.push_back({ticket, sym, (long)magic, type, W.now, lots, px, sl});
    W.addDeal({W.now, (long)magic, 0, type, DEAL_REASON_EXPERT, (long)ticket, sym, comment, px, lots, 0, sl});
    rc = TRADE_RETCODE_DONE;
    return true;
  }
public:
  void SetExpertMagicNumber(ulong m) { magic = m; }
  void SetDeviationInPoints(ulong) {}
  void SetTypeFillingBySymbol(const string &) {}
  void SetAsyncMode(bool) {}
  void LogLevel(int) {}
  bool Buy(double lots, const string &s, double, double sl, double, const string &c) { return open(0, lots, s, sl, c); }
  bool Sell(double lots, const string &s, double, double sl, double, const string &c) { return open(1, lots, s, sl, c); }
  bool PositionModify(ulong t, double sl, double) { rc = TRADE_RETCODE_DONE; if (!PositionSelectByTicket(t)) return false; W.pos[W.sel].sl = sl; return true; }
  bool PositionClose(ulong t) {
    if (!PositionSelectByTicket(t)) return false;
    Market *m = W.find(W.pos[W.sel].sym);
    W.closePos(W.sel, W.pos[W.sel].type == 0 ? m->bid : m->ask, DEAL_REASON_EXPERT, "");
    rc = TRADE_RETCODE_DONE;
    return true;
  }
  uint ResultRetcode() { return rc; }
  string ResultRetcodeDescription() { return "done"; }
};
struct MqlTradeTransaction { ulong deal; int type; };
struct MqlTradeRequest {};
struct MqlTradeResult {};

//--- terminal variables
inline bool GlobalVariableCheck(const string &n) { return W.gv.count(n) > 0; }
inline double GlobalVariableGet(const string &n) { return W.gv[n]; }
inline datetime GlobalVariableSet(const string &n, double v) { W.gv[n] = v; return W.now; }
inline bool GlobalVariableDel(const string &n) { return W.gv.erase(n) > 0; }
inline int GlobalVariablesDeleteAll(const string &prefix) {
  int n = 0;
  for (auto i = W.gv.begin(); i != W.gv.end();) if (i->first.s.rfind(prefix.s, 0) == 0) { i = W.gv.erase(i); n++; } else ++i;
  return n;
}

//--- files: appended to outDir, folder names flattened
inline bool FolderCreate(const string &) { return true; }
inline int FileOpen(const string &n, int) {
  for (size_t i = 0; i < W.handles.size(); i++) if (W.handles[i] == n) return (int)i;
  std::string base = n.s.substr(n.s.find_last_of("\\/") + 1);
  W.files[n].open(W.outDir.s + "/" + base, std::ios::trunc);
  W.handles.push_back(n);
  return (int)W.handles.size() - 1;
}
inline long FileSize(int h) { return (long)W.files[W.handles[h]].tellp(); }
inline void FileSeek(int, long, int) {}
inline void FileWriteString(int h, const string &s) { W.files[W.handles[h]] << s.s; }
inline void FileClose(int) {}

//--- news calendar
struct MqlCalendarValue { ulong event_id; datetime time; };
struct MqlCalendarEvent { int type, importance; string name; };
inline bool CalendarValueHistory(MqlArr<MqlCalendarValue> &v, datetime a, datetime z, const char *, const string &) {
  v.v.clear();
  if (W.calendarDown) return false;
  for (size_t i = 0; i < W.news.size(); i++) if (W.news[i].first >= a && W.news[i].first <= z) v.v.push_back({(ulong)i, W.news[i].first});
  return true;
}
inline bool CalendarEventById(ulong id, MqlCalendarEvent &e) { e = {CALENDAR_TYPE_EVENT, CALENDAR_IMPORTANCE_HIGH, W.news[id].second}; return true; }
