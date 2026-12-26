"""Translate the bot's MQL5 files to C++ and compile them with the stand-in MetaTrader (mql5.hpp).

Plain English: MetaTrader's own compiler isn't available here, so this turns the bot's real code into a program we can run on
old prices. Only spelling changes (pointers, open arrays, inputs); no rule is rewritten.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
MQL = HERE.parents[1] / "mql5"
# names that hold a pointer in each file: MQL5 writes p.f(), C++ writes p->f()
POINTERS = {"BotEngine.mqh": "m_strategy", "PortfolioGuard.mqh": "m_time|m_log|m_spread|m_news", "OrderManager.mqh": "m_log", "Logger.mqh": "m_time"}


def translate(text: str, name: str, folder: str) -> str:
    ptr = POINTERS.get(name, "m_time|m_log" if folder == "Strategies" else "d|t" if name.endswith(".mq5") else "")
    out = []
    for line in text.replace("\r\n", "\n").split("\n"):
        code = line.lstrip()
        if code.startswith("#include"):
            line = re.sub(r"<Trade.*>", '"mql5.hpp"', line.replace("\\", "/")).replace("<", '"').replace(">", '"')
        elif code.startswith("#property") or code.startswith("input group"):
            continue
        line = re.sub(r'^(#define\s+\w+\s+)(".*?")', r"\1string(\2)", line)                   # so that text can be added up with +
        line = re.sub(r"^input\s+", "", line)
        line = re.sub(r"(\w+)\s*&\s*(\w+)\[\]", r"MqlArr<\1> &\2", line)                       # open array as a parameter
        line = re.sub(r"^(\s*)(\w+)(\s+)(\w+\[\](?:\s*,\s*\w+\[\])*);", lambda m: f"{m[1]}MqlArr<{m[2]}>{m[3]}{m[4].replace('[]', '')};", line)
        if ptr:
            line = re.sub(rf"\b({ptr})\.(?=[A-Za-z])", r"\1->", line)
        out.append(line)
    return "\n".join(out)


def build(bot: str, work: Path) -> Path:
    """Returns the compiled program for mql5/Experts/TradingBot/<bot>.mq5."""
    for f in (MQL / "Include").rglob("*.mqh"):
        to = work / f.relative_to(MQL / "Include")
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_text(translate(f.read_text(encoding="utf-8"), f.name, f.parent.name))
    src = (MQL / "Experts/TradingBot" / f"{bot}.mq5").read_text(encoding="utf-8")
    sets = []
    for kind, name in re.findall(r"^input\s+(\w+)\s+(Inp\w+)", src, re.M):
        if kind == "group":
            continue
        value = {"string": "string(v)", "bool": 'v == "true" || v == "1"', "double": "atof(v.c_str())"}.get(kind, f"({kind})atol(v.c_str())")
        sets.append(f'  if (k == "{name}") {{ {name} = {value}; return true; }}')
    code = translate(src, f"{bot}.mq5", "") + "\n#include <cstdlib>\nbool setInput(const std::string &k, const std::string &v) {\n" + "\n".join(sets) + "\n  return false;\n}\n"
    (work / f"{bot}.cpp.inc").write_text(code)
    exe = work / bot
    r = subprocess.run(["g++", "-std=c++20", "-O2", "-Wall", "-Wno-unused-variable", f"-I{HERE}", f"-I{work}", f'-DBOT="{bot}.cpp.inc"', str(HERE / "driver.cpp"), "-o", str(exe)],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("The bot does not compile:\n" + r.stderr[:6000])
    if r.stderr:
        print(r.stderr[:3000])
    return exe


def settings(path: Path) -> list[str]:
    """A .set file as name=value arguments."""
    return re.findall(r"^(Inp\w+=.*?)\s*$", path.read_text(encoding="utf-8"), re.M)


if __name__ == "__main__":
    import sys
    work = Path("/tmp/shim")
    work.mkdir(exist_ok=True)
    print(build(sys.argv[1], work))
