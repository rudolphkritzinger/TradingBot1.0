//+------------------------------------------------------------------+
//| TradingBot/TB_SelfTest.mq5                                       |
//| A script (runs once, never trades). Checks the bot's maths:      |
//| New York time and DST, rollover time, lot sizing, loss caps and  |
//| kill-switch thresholds. Drag it onto any chart; results appear   |
//| in the Experts tab. Every line should say PASS.                  |
//+------------------------------------------------------------------+
#property copyright "TradingBot1.0"
#property version   "0.10"

#include <TradingBot\Core\Common.mqh>
#include <TradingBot\Core\TimeUtils.mqh>
#include <TradingBot\Core\RiskSizer.mqh>
#include <TradingBot\Core\MarketProfile.mqh>
#include <TradingBot\Guard\PortfolioGuard.mqh>

int g_pass = 0;
int g_fail = 0;

void Check(const string name, const bool ok, const string detail = "")
  {
   if(ok)
      g_pass++;
   else
      g_fail++;
   PrintFormat("%s  %s %s", ok ? "PASS" : "FAIL", name, detail);
  }

void CheckNear(const string name, const double got, const double want, const double tol = 1e-6)
  {
   Check(name, MathAbs(got - want) <= tol, StringFormat("(got %.4f, want %.4f)", got, want));
  }

void OnStart()
  {
   Print("===== TradingBot self-test ", TB_VERSION, " =====");

   //--- US DST start/end dates
   Check("DST 2024 starts 10 Mar", CTimeUtils::NthSunday(2024, 3, 2) == 10);
   Check("DST 2024 ends 3 Nov", CTimeUtils::NthSunday(2024, 11, 1) == 3);
   Check("DST 2025 starts 9 Mar", CTimeUtils::NthSunday(2025, 3, 2) == 9);
   Check("DST 2025 ends 2 Nov", CTimeUtils::NthSunday(2025, 11, 1) == 2);
   Check("DST 2026 starts 8 Mar", CTimeUtils::NthSunday(2026, 3, 2) == 8);
   Check("DST 2026 ends 1 Nov", CTimeUtils::NthSunday(2026, 11, 1) == 1);
   Check("DST 2027 starts 14 Mar", CTimeUtils::NthSunday(2027, 3, 2) == 14);
   Check("DST 2027 ends 7 Nov", CTimeUtils::NthSunday(2027, 11, 1) == 7);

   //--- DST switch instants (UTC)
   Check("8 Mar 2026 06:59 UTC is winter", !CTimeUtils::IsUSDSTUtc(CTimeUtils::MakeTime(2026, 3, 8, 6, 59)));
   Check("8 Mar 2026 07:00 UTC is summer", CTimeUtils::IsUSDSTUtc(CTimeUtils::MakeTime(2026, 3, 8, 7, 0)));
   Check("1 Nov 2026 05:59 UTC is summer", CTimeUtils::IsUSDSTUtc(CTimeUtils::MakeTime(2026, 11, 1, 5, 59)));
   Check("1 Nov 2026 06:00 UTC is winter", !CTimeUtils::IsUSDSTUtc(CTimeUtils::MakeTime(2026, 11, 1, 6, 0)));

   //--- 09:30 New York in UTC (= Exness server time)
   Check("15 Jul 2026 09:30 NY = 13:30 UTC",
         CTimeUtils::NYLocalToUTC(2026, 7, 15, 9, 30) == CTimeUtils::MakeTime(2026, 7, 15, 13, 30));
   Check("15 Dec 2026 09:30 NY = 14:30 UTC",
         CTimeUtils::NYLocalToUTC(2026, 12, 15, 9, 30) == CTimeUtils::MakeTime(2026, 12, 15, 14, 30));
   Check("9 Mar 2026 (day after switch) 09:30 NY = 13:30 UTC",
         CTimeUtils::NYLocalToUTC(2026, 3, 9, 9, 30) == CTimeUtils::MakeTime(2026, 3, 9, 13, 30));
   Check("6 Mar 2026 (before switch) 09:30 NY = 14:30 UTC",
         CTimeUtils::NYLocalToUTC(2026, 3, 6, 9, 30) == CTimeUtils::MakeTime(2026, 3, 6, 14, 30));
   Check("14:45 UTC on 15 Dec 2026 is 15 min after the open",
         CTimeUtils::MinutesSinceNYOpen(CTimeUtils::MakeTime(2026, 12, 15, 14, 45)) == 15);
   Check("13:45 UTC on 15 Jul 2026 is 15 min after the open",
         CTimeUtils::MinutesSinceNYOpen(CTimeUtils::MakeTime(2026, 7, 15, 13, 45)) == 15);

   //--- rollover
   Check("rollover 15 Jul 2026 = 21:00 UTC",
         CTimeUtils::RolloverUTC(CTimeUtils::MakeTime(2026, 7, 15, 10, 0)) == CTimeUtils::MakeTime(2026, 7, 15, 21, 0));
   Check("rollover 15 Dec 2026 = 22:00 UTC",
         CTimeUtils::RolloverUTC(CTimeUtils::MakeTime(2026, 12, 15, 10, 0)) == CTimeUtils::MakeTime(2026, 12, 15, 22, 0));

   //--- day/week keys
   Check("week of Tue 15 Dec 2026 starts Mon 14 Dec",
         TB_WeekStart(CTimeUtils::MakeTime(2026, 12, 15, 9, 0)) == CTimeUtils::MakeTime(2026, 12, 14));
   Check("week of Sun 20 Dec 2026 starts Mon 14 Dec",
         TB_WeekStart(CTimeUtils::MakeTime(2026, 12, 20, 9, 0)) == CTimeUtils::MakeTime(2026, 12, 14));
   Check("US500m counts with BTC", TB_InList("US500m", "US500m,US500,BTCUSDm,BTCUSD"));
   Check("USOILm does not", !TB_InList("USOILm", "US500m,US500,BTCUSDm,BTCUSD"));

   string why;

   //--- market profiles
   TBMarketProfile prof;
   Check("US500m has a profile that goes flat for the weekend", TB_LoadProfile("US500m", prof) && prof.flatForWeekend);
   Check("BTCUSDm has a profile that holds over the weekend", TB_LoadProfile("BTCUSDm", prof) && !prof.flatForWeekend);
   Check("ETHUSDm has a profile that holds over the weekend", TB_LoadProfile("ETHUSDm", prof) && !prof.flatForWeekend && prof.name == "ETH");
   Check("USOILm has no profile yet (parked)", !TB_LoadProfile("USOILm", prof));

   //--- H4 bar start (BTC strategy): bars open at 00/04/08/12/16/20 UTC
   datetime t1337 = CTimeUtils::MakeTime(2026, 12, 15, 13, 37);
   Check("13:37 UTC is in the 12:00 H4 bar", (datetime)((long)t1337 - (long)t1337 % 14400) == CTimeUtils::MakeTime(2026, 12, 15, 12, 0));

   //--- BTC sizing: 1 lot = 1 BTC, tick 0.01 worth 0.01 USD. Equity 10,000 -> risk 25 USD.
   CheckNear("BTC: risk $25, stop 2,500 USD -> 0.01 lot",
             TB_LotsFromRisk(25.0, 2500.0, 0.01, 0.01, 0.01, 0.01, 100.0, why), 0.01);
   CheckNear("BTC: risk $12.50 (5,000 account), stop 2,500 -> refused",
             TB_LotsFromRisk(12.5, 2500.0, 0.01, 0.01, 0.01, 0.01, 100.0, why), 0.0);

   //--- ETH sizing: 1 lot = 1 ETH, tick 0.01 worth 0.01 USD. Equity 25,000 -> risk 62.50 USD.
   CheckNear("ETH: risk $62.50, stop 60 USD -> 1.04 lots",
             TB_LotsFromRisk(62.5, 60.0, 0.01, 0.01, 0.01, 0.01, 100.0, why), 1.04);
   CheckNear("ETH: the same with a smallest lot of 0.1 -> 1.0 lot",
             TB_LotsFromRisk(62.5, 60.0, 0.01, 0.01, 0.1, 0.1, 100.0, why), 1.0);

   //--- lot sizing (US500-like: tick 0.01 worth 0.01 USD per lot, step 0.01)
   CheckNear("risk $25, stop 15 pts -> 1.66 lots (rounded down)",
             TB_LotsFromRisk(25.0, 15.0, 0.01, 0.01, 0.01, 0.01, 100.0, why), 1.66);
   CheckNear("risk $25, stop 10 pts -> 2.50 lots",
             TB_LotsFromRisk(25.0, 10.0, 0.01, 0.01, 0.01, 0.01, 100.0, why), 2.50);
   CheckNear("risk $0.10, stop 15 pts -> refused (0)",
             TB_LotsFromRisk(0.10, 15.0, 0.01, 0.01, 0.01, 0.01, 100.0, why), 0.0);
   Check("refusal explains itself", why != "", why);
   CheckNear("zero stop distance -> refused",
             TB_LotsFromRisk(25.0, 0.0, 0.01, 0.01, 0.01, 0.01, 100.0, why), 0.0);
   CheckNear("max lot cap applies",
             TB_LotsFromRisk(25000.0, 1.0, 0.01, 0.01, 0.01, 0.01, 100.0, why), 100.0);

   //--- loss caps and kill switch
   CheckNear("loss $100 on $10,000 = 1.00%", TB_LossPct(10000.0, -100.0), 1.0);
   CheckNear("profit counts as 0% loss", TB_LossPct(10000.0, 50.0), 0.0);
   Check("kill switch fires at 12% down", TB_KillTriggered(10000.0, 8800.0, 12.0));
   Check("kill switch quiet at 11.99% down", !TB_KillTriggered(10000.0, 8801.0, 12.0));
   Check("daily cap: 0.75% lost + 0.25% new is allowed", !TB_CapWouldBreak(0.75, 0.0, 0.25, 1.0));
   Check("daily cap: 0.76% lost + 0.25% new is refused", TB_CapWouldBreak(0.76, 0.0, 0.25, 1.0));
   Check("daily cap: open risk counts too", TB_CapWouldBreak(0.50, 0.30, 0.25, 1.0));
   Check("weekly cap: 2.75% + 0.25% allowed", !TB_CapWouldBreak(2.75, 0.0, 0.25, 3.0));

   //--- risk profiles: Bitcoin up to 4%, every other market up to 0.5%
   Check("BTC: 0.25%, 0.5%, 1%, 2% and 4% risk are accepted",
         TB_RiskPctAllowed("BTC", 0.25) && TB_RiskPctAllowed("BTC", 0.5) &&
         TB_RiskPctAllowed("BTC", 1.0) && TB_RiskPctAllowed("BTC", 2.0) && TB_RiskPctAllowed("BTC", 4.0));
   Check("BTC: 4.01% and 0% risk are refused", !TB_RiskPctAllowed("BTC", 4.01) && !TB_RiskPctAllowed("BTC", 0.0));
   Check("US500: 0.5% is accepted, 1% is refused", TB_RiskPctAllowed("US500", 0.5) && !TB_RiskPctAllowed("US500", 1.0));
   Check("Bold: 2% lost today + 1% new is allowed (3% cap)", !TB_CapWouldBreak(2.0, 0.0, 1.0, 3.0));
   Check("Bold: 2.1% lost today + 1% new is refused (3% cap)", TB_CapWouldBreak(2.1, 0.0, 1.0, 3.0));
   Check("Bold: kill switch fires at 30.1% down, not at 29.9%",
         TB_KillTriggered(10000.0, 6990.0, 30.0) && !TB_KillTriggered(10000.0, 7010.0, 30.0));
   Check("Extra Bold: a first 2% trade is allowed, a second after a full loss is refused (4% cap)",
         !TB_CapWouldBreak(0.0, 0.0, 2.0, 4.0) && TB_CapWouldBreak(2.1, 0.0, 2.0, 4.0));
   Check("Extra Bold: kill switch fires at 50.1% down, not at 49.9%",
         TB_KillTriggered(10000.0, 4990.0, 50.0) && !TB_KillTriggered(10000.0, 5010.0, 50.0));
   Check("Extreme: a third 4% trade is allowed after 8% lost, a fourth after 12.1% is refused (12% cap)",
         !TB_CapWouldBreak(8.0, 0.0, 4.0, 12.0) && TB_CapWouldBreak(12.1, 0.0, 4.0, 12.0));
   Check("Extreme: kill switch fires at 80.1% down, not at 79.9%",
         TB_KillTriggered(10000.0, 1990.0, 80.0) && !TB_KillTriggered(10000.0, 2010.0, 80.0));

   //--- account check (information only)
   bool demo = ((ENUM_ACCOUNT_TRADE_MODE)AccountInfoInteger(ACCOUNT_TRADE_MODE) == ACCOUNT_TRADE_MODE_DEMO);
   PrintFormat("INFO  account is %s, leverage 1:%d, server clock UTC%+d",
               demo ? "DEMO (bot will run)" : "NOT demo (bot will refuse to start)",
               (int)AccountInfoInteger(ACCOUNT_LEVERAGE),
               (int)MathRound((double)(TimeTradeServer() - TimeGMT()) / 3600.0));

   PrintFormat("===== %d passed, %d failed =====", g_pass, g_fail);
   if(g_fail > 0)
      Alert("TradingBot self-test: ", g_fail, " check(s) FAILED. See the Experts tab.");
  }
//+------------------------------------------------------------------+
