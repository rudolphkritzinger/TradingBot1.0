// Feeds old 1-minute prices to the bot tick by tick and plays the broker. BOT is the translated .mq5 file.
#include "mql5.hpp"
#include BOT
#include <cstdlib>

struct Bar { long t; double o, h, l, c, spr; };
static std::vector<Bar> readBars(const std::string &f) {
  std::ifstream in(f, std::ios::binary | std::ios::ate);
  std::vector<Bar> b(in.tellg() / sizeof(Bar));
  in.seekg(0);
  in.read((char *)b.data(), b.size() * sizeof(Bar));
  return b;
}
static void tellBot() {
  while (!W.queue.empty()) {
    ulong d = W.queue.front();
    W.queue.erase(W.queue.begin());
    OnTradeTransaction({d, TRADE_TRANSACTION_DEAL_ADD}, {}, {});
  }
}
static void stops(bool open) {          // a stop fills at its own price, or at the open when the minute starts past it
  for (size_t i = W.pos.size(); i-- > 0;) {
    auto &p = W.pos[i];
    Market *m = W.find(p.sym);
    if (p.sl > 0 && (p.type == 0 ? m->bid <= p.sl : m->ask >= p.sl))
      W.closePos(i, open ? (p.type == 0 ? m->bid : m->ask) : p.sl, DEAL_REASON_SL, "sl");
  }
}

int main(int argc, char **argv) {
  std::vector<std::vector<Bar>> px;
  long start = 0, stop = LONG_MAX, later = LONG_MAX;     // later=<unix time>:<name>=<value> restarts the bot with one changed setting
  std::string laterName, laterValue;
  for (int i = 1; i < argc; i++) {
    std::string a = argv[i], k = a.substr(0, a.find('=')), v = a.substr(a.find('=') + 1);
    if (k == "market") { Market m; m.name = v.substr(0, v.find(':')); W.mk.push_back(m); px.push_back(readBars(v.substr(v.find(':') + 1))); }
    else if (k == "out") W.outDir = v;
    else if (k == "echo") g_echo = true;
    else if (k == "start") start = atol(v.c_str());
    else if (k == "stop") stop = atol(v.c_str());
    else if (k == "later") {
      size_t c = v.find(':'), e = v.find('=');
      later = atol(v.c_str()); laterName = v.substr(c + 1, e - c - 1); laterValue = v.substr(e + 1);
    }
    else if (k == "tester") W.tester = true;
    else if (k == "real") W.demo = false;
    else if (k == "login") W.login = atol(v.c_str());
    else if (k == "leverage") W.leverage = atol(v.c_str());
    else if (k == "calendarDown") W.calendarDown = true;
    else if (k == "news") W.news.push_back({atol(v.c_str()), "Test news"});
    else if (k == "otherBot") W.deals.push_back({1, atol(v.c_str()), 0, 0, DEAL_REASON_EXPERT, 1, "ETHUSDm", "", 1, 1, 0, 1});
    else if (k == "gv") W.gv[v.substr(0, v.find(':'))] = atof(v.substr(v.find(':') + 1).c_str());
    else if (!setInput(k, v)) { fprintf(stderr, "unknown setting %s\n", k.c_str()); return 2; }
  }
  size_t n = px.size();
  std::vector<size_t> at(n, 0);
  std::vector<std::pair<double, double>> lev(n, {0, 0});   // each coin's 20-bar high and low: only used to add ticks near them
  bool started = false;
  double peak = 0, worst = 0, worstDay = 0, dayStart = 0;
  long day = -1;
  size_t mostOpen = 0;
  while (true) {
    long t = LONG_MAX;
    for (size_t s = 0; s < n; s++) if (at[s] < px[s].size()) t = std::min(t, px[s][at[s]].t);
    if (t == LONG_MAX || t >= stop) break;
    std::vector<const Bar *> cur(n, nullptr);
    bool fine = false;
    for (size_t s = 0; s < n; s++) {
      if (at[s] >= px[s].size() || px[s][at[s]].t != t) continue;
      const Bar &b = *(cur[s] = &px[s][at[s]++]);
      Market &m = W.mk[s];
      long bt = t * 60 - (t * 60) % 14400;
      if (m.h4.empty() || m.h4.back().time != bt) {
        double hh = 0, ll = 1e18;
        for (size_t i = m.h4.size() > 20 ? m.h4.size() - 20 : 0; i < m.h4.size(); i++) hh = std::max(hh, m.h4[i].high), ll = std::min(ll, m.h4[i].low);
        lev[s] = {hh, ll};
        m.h4.push_back({bt, b.o, b.o, b.o, b.o, 0, 0, 0});
      }
      m.m1.push_back({t * 60, b.o, b.o, b.o, b.o, 0, (int)std::lround(b.spr / m.point), 0});
      if (b.h > lev[s].first || b.l < lev[s].second) fine = true;
    }
    int K = !started ? 1 : fine ? 60 : 4;
    for (int k = 0; k < K; k++) {
      W.now = t * 60 + k * 60 / K;
      for (size_t s = 0; s < n; s++) {
        if (!cur[s]) continue;
        const Bar &b = *cur[s];
        Market &m = W.mk[s];
        double p[4] = {b.o, b.c >= b.o ? b.l : b.h, b.c >= b.o ? b.h : b.l, b.c}, u = K == 1 ? 0 : 3.0 * k / (K - 1);
        int g = std::min(2, (int)u);
        m.bid = p[g] + (p[g + 1] - p[g]) * (u - g);
        if (K == 60 && (k == 20 || k == 40)) m.bid = p[k / 20];      // always touch the exact high and low
        m.ask = m.bid + b.spr;
        for (MqlRates *r : {&m.m1.back(), &m.h4.back()}) { r->high = std::max(r->high, m.bid); r->low = std::min(r->low, m.bid); r->close = m.bid; }
      }
      if (!started) continue;
      if (W.now >= later) {
        later = LONG_MAX;
        OnDeinit(5);
        if (!setInput(laterName, laterValue) || OnInit() != INIT_SUCCEEDED) { fprintf(stderr, "restart failed\n"); return 3; }
      }
      stops(k == 0);
      tellBot();
      OnTick();
      tellBot();
      mostOpen = std::max(mostOpen, W.pos.size());
      double eq = W.balance + W.floating();
      if (W.now / 86400 != day) { day = W.now / 86400; dayStart = eq; }
      worstDay = std::max(worstDay, 1 - eq / dayStart);
      peak = std::max(peak, eq);
      worst = std::max(worst, 1 - eq / peak);
    }
    if (!started)
      for (size_t s = 0; s < n; s++) if (cur[s]) for (MqlRates *r : {&W.mk[s].m1.back(), &W.mk[s].h4.back()}) {
        r->high = std::max(r->high, cur[s]->h); r->low = std::min(r->low, cur[s]->l); r->close = cur[s]->c;
      }
    if (!started && t >= start) {
      started = true;
      W.now = t * 60 + 59;
      int rc = OnInit();
      tellBot();
      printf("init %d\n", rc);
      if (rc != INIT_SUCCEEDED) { OnDeinit(8); return 0; }
    }
  }
  printf("balance %.2f\nequity %.2f\nworst_drop_pct %.3f\nworst_day_pct %.3f\nmost_open %zu\n", W.balance, W.balance + W.floating(), worst * 100, worstDay * 100, mostOpen);
  for (auto &g : W.gv) printf("gv %s %.0f\n", g.first.s.c_str(), g.second);
  OnDeinit(1);
  return 0;
}
