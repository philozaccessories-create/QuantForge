# QuantForge Collector Source Audit

Source files identified: 235

## /Users/philipkwesiga/Downloads/Mt5Collector.mqh

### File writing

- Line 78: `int h = FileOpen(rel, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);`
- Line 100: `int h = FileOpen(Rel("state\\" + m_sym[i] + ".state"), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);`
- Line 115: `int h = FileOpen(p, FILE_READ | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);`
- Line 171: `int h = FileOpen(Rel("meta\\heartbeat.txt"), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);`

### Price history

- Line 192: `int n = CopyTicks(sym, t, COPY_TICKS_ALL, (ulong)m_lastMsc[i], (uint)m_batch);`
- Line 275: `bool     WriteBars(const int i, MqlRates &r[], const int n)`
- Line 329: `MqlRates r[];`
- Line 340: `n = CopyRates(sym, PERIOD_M1, 1, m_initialBars, r);`
- Line 347: `n = CopyRates(sym, PERIOD_M1, m_lastBar[i] + 60, lastComplete, r);`

### Time handling

- Line 29: `datetime m_lastBar[];`
- Line 55: `double d = (double)(TimeTradeServer() - TimeGMT());`
- Line 59: `string   Ts(const datetime t) { return TimeToString(t, TIME_DATE | TIME_SECONDS); }`
- Line 61: `string   DayStr(const datetime t)`
- Line 68: `string   MonthStr(const datetime t)`
- Line 93: `string line = Ts(TimeGMT()) + "," + Ts(TimeTradeServer()) + "," + ev + "," + sym + "," + detail + "\n";`
- Line 125: `m_lastBar[i] = (datetime)StringToInteger(f[2]);`
- Line 142: `body += Ts(TimeGMT()) + "," + s + "," +`
- Line 174: `FileWriteString(h, Ts(TimeGMT()) + "\n" + Ts(TimeTradeServer()) + "\n" + (m_connected ? "connected" : "disconnected") + "\n");`
- Line 184: `m_lastMsc[i] = (long)TimeCurrent() * 1000;`
- Line 225: `string day = DayStr((datetime)(t[k].time_msc / 1000));`
- Line 283: `datetime newest = m_lastBar[i];`
- Line 325: `datetime cur = iTime(sym, PERIOD_M1, 0);`
- Line 328: `datetime lastComplete = cur - 60;`
- Line 412: `LogEvent("RESUME", s, "last_saved_tick_server_time=" + Ts((datetime)(m_lastMsc[i] / 1000)) +`
- Line 413: `";gap_s=" + IntegerToString((long)TimeCurrent() - m_lastMsc[i] / 1000));`
- Line 442: `TimeToStruct(TimeGMT(), g);`

### Duplicate prevention

- Line 81: `FileSeek(h, 0, SEEK_END);`
- Line 82: `if(FileSize(h) == 0 && header != "")`

### State tracking

- Line 412: `LogEvent("RESUME", s, "last_saved_tick_server_time=" + Ts((datetime)(m_lastMsc[i] / 1000)) +`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Mt5DataCollector.mq5

### CSV output

- Line 131: `string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";`
- Line 136: `LogEvent("ERROR", symbol, "Cannot open m1_bars.csv for backfill");`
- Line 188: `string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";`
- Line 216: `string path = InpBaseDir + "/" + symbol + "/ticks.csv";`

### File writing

- Line 66: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);`
- Line 82: `int handle = FileOpen(path, FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ, ',');`
- Line 89: `FileWrite(handle,`
- Line 95: `FileWrite(handle,`
- Line 133: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 142: `FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");`
- Line 163: `FileWrite(handle,`
- Line 190: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 195: `FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");`
- Line 199: `FileWrite(handle,`
- Line 218: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 223: `FileWrite(handle, "timestamp_utc", "bid", "ask", "last", "volume", "flags");`
- Line 231: `FileWrite(handle,`

### Price history

- Line 122: `MqlRates rates[];`
- Line 124: `int copied = CopyRates(symbol, PERIOD_M1, 1, barsCount, rates);`
- Line 127: `LogEvent("ERROR", symbol, StringFormat("BackfillM1 CopyRates failed, err=%d", GetLastError()));`
- Line 186: `void AppendM1Bar(string symbol, datetime barUtc, const MqlRates &rate, int digits)`
- Line 258: `MqlRates latestBar[];`
- Line 259: `if(CopyRates(sym, PERIOD_M1, 1, 1, latestBar) == 1)`
- Line 277: `int tickCount = CopyTicks(sym, ticks, COPY_TICKS_ALL, fromMsc, 1000);`

### Time handling

- Line 19: `datetime       g_lastBarTime[];`
- Line 26: `string FormatUtcIso(datetime timeUtc)`
- Line 39: `datetime sec = (datetime)(timeMsc / 1000);`
- Line 52: `datetime srv = TimeTradeServer();`
- Line 53: `datetime gmt = TimeGMT();`
- Line 71: `FormatUtcIso(TimeGMT()), level, symbol, message);`
- Line 96: `FormatUtcIso(TimeGMT()),`
- Line 151: `datetime prevBar = 0;`
- Line 155: `datetime barUtc = rates[i].time + offsetSec;`
- Line 186: `void AppendM1Bar(string symbol, datetime barUtc, const MqlRates &rate, int digits)`
- Line 263: `datetime barUtc = latestBar[0].time + offsetSec;`
- Line 275: `long fromMsc = (g_lastTickTimeMsc[i] > 0) ? (g_lastTickTimeMsc[i] + 1) : ((long)(TimeTradeServer() - 5) * 1000);`

### Duplicate prevention

- Line 69: `FileSeek(handle, 0, SEEK_END);`
- Line 140: `if(!fileExists || FileSize(handle) == 0)`
- Line 146: `FileSeek(handle, 0, SEEK_END);`
- Line 194: `if(!fileExists || FileSize(handle) == 0)`
- Line 197: `FileSeek(handle, 0, SEEK_END);`
- Line 222: `if(!fileExists || FileSize(handle) == 0)`
- Line 225: `FileSeek(handle, 0, SEEK_END);`

### Timer and repeated execution

- Line 352: `void OnTick()`
- Line 360: `void OnTimer()`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/my bot.mq5

### Timer and repeated execution

- Line 57: `void OnTick()`
- Line 65: `void OnTimer()`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Mt5Collector.mqh

### File writing

- Line 78: `int h = FileOpen(rel, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);`
- Line 100: `int h = FileOpen(Rel("state\\" + m_sym[i] + ".state"), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);`
- Line 115: `int h = FileOpen(p, FILE_READ | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);`
- Line 171: `int h = FileOpen(Rel("meta\\heartbeat.txt"), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);`

### Price history

- Line 192: `int n = CopyTicks(sym, t, COPY_TICKS_ALL, (ulong)m_lastMsc[i], (uint)m_batch);`
- Line 275: `bool     WriteBars(const int i, MqlRates &r[], const int n)`
- Line 329: `MqlRates r[];`
- Line 340: `n = CopyRates(sym, PERIOD_M1, 1, m_initialBars, r);`
- Line 347: `n = CopyRates(sym, PERIOD_M1, m_lastBar[i] + 60, lastComplete, r);`

### Time handling

- Line 29: `datetime m_lastBar[];`
- Line 55: `double d = (double)(TimeTradeServer() - TimeGMT());`
- Line 59: `string   Ts(const datetime t) { return TimeToString(t, TIME_DATE | TIME_SECONDS); }`
- Line 61: `string   DayStr(const datetime t)`
- Line 68: `string   MonthStr(const datetime t)`
- Line 93: `string line = Ts(TimeGMT()) + "," + Ts(TimeTradeServer()) + "," + ev + "," + sym + "," + detail + "\n";`
- Line 125: `m_lastBar[i] = (datetime)StringToInteger(f[2]);`
- Line 142: `body += Ts(TimeGMT()) + "," + s + "," +`
- Line 174: `FileWriteString(h, Ts(TimeGMT()) + "\n" + Ts(TimeTradeServer()) + "\n" + (m_connected ? "connected" : "disconnected") + "\n");`
- Line 184: `m_lastMsc[i] = (long)TimeCurrent() * 1000;`
- Line 225: `string day = DayStr((datetime)(t[k].time_msc / 1000));`
- Line 283: `datetime newest = m_lastBar[i];`
- Line 325: `datetime cur = iTime(sym, PERIOD_M1, 0);`
- Line 328: `datetime lastComplete = cur - 60;`
- Line 412: `LogEvent("RESUME", s, "last_saved_tick_server_time=" + Ts((datetime)(m_lastMsc[i] / 1000)) +`
- Line 413: `";gap_s=" + IntegerToString((long)TimeCurrent() - m_lastMsc[i] / 1000));`
- Line 442: `TimeToStruct(TimeGMT(), g);`

### Duplicate prevention

- Line 81: `FileSeek(h, 0, SEEK_END);`
- Line 82: `if(FileSize(h) == 0 && header != "")`

### State tracking

- Line 412: `LogEvent("RESUME", s, "last_saved_tick_server_time=" + Ts((datetime)(m_lastMsc[i] / 1000)) +`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Mt5DataCollector.mq5

### CSV output

- Line 131: `string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";`
- Line 136: `LogEvent("ERROR", symbol, "Cannot open m1_bars.csv for backfill");`
- Line 188: `string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";`
- Line 216: `string path = InpBaseDir + "/" + symbol + "/ticks.csv";`

### File writing

- Line 66: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);`
- Line 82: `int handle = FileOpen(path, FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ, ',');`
- Line 89: `FileWrite(handle,`
- Line 95: `FileWrite(handle,`
- Line 133: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 142: `FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");`
- Line 163: `FileWrite(handle,`
- Line 190: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 195: `FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");`
- Line 199: `FileWrite(handle,`
- Line 218: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 223: `FileWrite(handle, "timestamp_utc", "bid", "ask", "last", "volume", "flags");`
- Line 231: `FileWrite(handle,`

### Price history

- Line 122: `MqlRates rates[];`
- Line 124: `int copied = CopyRates(symbol, PERIOD_M1, 1, barsCount, rates);`
- Line 127: `LogEvent("ERROR", symbol, StringFormat("BackfillM1 CopyRates failed, err=%d", GetLastError()));`
- Line 186: `void AppendM1Bar(string symbol, datetime barUtc, const MqlRates &rate, int digits)`
- Line 258: `MqlRates latestBar[];`
- Line 259: `if(CopyRates(sym, PERIOD_M1, 1, 1, latestBar) == 1)`
- Line 277: `int tickCount = CopyTicks(sym, ticks, COPY_TICKS_ALL, fromMsc, 1000);`

### Time handling

- Line 19: `datetime       g_lastBarTime[];`
- Line 26: `string FormatUtcIso(datetime timeUtc)`
- Line 39: `datetime sec = (datetime)(timeMsc / 1000);`
- Line 52: `datetime srv = TimeTradeServer();`
- Line 53: `datetime gmt = TimeGMT();`
- Line 71: `FormatUtcIso(TimeGMT()), level, symbol, message);`
- Line 96: `FormatUtcIso(TimeGMT()),`
- Line 151: `datetime prevBar = 0;`
- Line 155: `datetime barUtc = rates[i].time + offsetSec;`
- Line 186: `void AppendM1Bar(string symbol, datetime barUtc, const MqlRates &rate, int digits)`
- Line 263: `datetime barUtc = latestBar[0].time + offsetSec;`
- Line 275: `long fromMsc = (g_lastTickTimeMsc[i] > 0) ? (g_lastTickTimeMsc[i] + 1) : ((long)(TimeTradeServer() - 5) * 1000);`

### Duplicate prevention

- Line 69: `FileSeek(handle, 0, SEEK_END);`
- Line 140: `if(!fileExists || FileSize(handle) == 0)`
- Line 146: `FileSeek(handle, 0, SEEK_END);`
- Line 194: `if(!fileExists || FileSize(handle) == 0)`
- Line 197: `FileSeek(handle, 0, SEEK_END);`
- Line 222: `if(!fileExists || FileSize(handle) == 0)`
- Line 225: `FileSeek(handle, 0, SEEK_END);`

### Timer and repeated execution

- Line 352: `void OnTick()`
- Line 360: `void OnTimer()`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Advisors/ExpertMAMA.mq5

### Timer and repeated execution

- Line 157: `void OnTick(void)`
- Line 159: `ExtExpert.OnTick();`
- Line 171: `void OnTimer(void)`
- Line 173: `ExtExpert.OnTimer();`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Advisors/ExpertMAPSARSizeOptimized.mq5

### Timer and repeated execution

- Line 158: `void OnTick(void)`
- Line 160: `ExtExpert.OnTick();`
- Line 172: `void OnTimer(void)`
- Line 174: `ExtExpert.OnTimer();`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Advisors/ExpertMAPSAR.mq5

### Timer and repeated execution

- Line 153: `void OnTick(void)`
- Line 155: `ExtExpert.OnTick();`
- Line 167: `void OnTimer(void)`
- Line 169: `ExtExpert.OnTimer();`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Advisors/ExpertMACD.mq5

### Timer and repeated execution

- Line 150: `void OnTick(void)`
- Line 152: `ExtExpert.OnTick();`
- Line 164: `void OnTimer(void)`
- Line 166: `ExtExpert.OnTimer();`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish Harami MFI.mq5

### Price history

- Line 465: `MqlRates bars[];`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 468: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 355: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 440: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 456: `int BarsHold(datetime open_time)`
- Line 459: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`
- Line 560: `if((Close(1)<Open(1))               && // last completed bar is bearish (black day)`
- Line 574: `if((Close(1)>Open(1))               && // the last completed bar is bullish (white day)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BlackCrows_WhiteSoldiers_Stoch.mq5

### Price history

- Line 464: `MqlRates bars[];`
- Line 465: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 467: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 92: `static datetime next_bar_open=0;`
- Line 95: `if(TimeCurrent()>=next_bar_open)`
- Line 107: `next_bar_open=TimeCurrent();`
- Line 327: `void CloseByTime(datetime next_bar_time)`
- Line 333: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 354: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 439: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 455: `int BarsHold(datetime open_time)`
- Line 458: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 465: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 89: `void OnTick()`

### State tracking

- Line 92: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_MeetingLines_Stoch.mq5

### Price history

- Line 465: `MqlRates bars[];`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 468: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 92: `static datetime next_bar_open=0;`
- Line 95: `if(TimeCurrent()>=next_bar_open)`
- Line 107: `next_bar_open=TimeCurrent();`
- Line 327: `void CloseByTime(datetime next_bar_time)`
- Line 333: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 354: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 439: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 456: `int BarsHold(datetime open_time)`
- Line 459: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 89: `void OnTick()`

### State tracking

- Line 92: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BlackCrows_WhiteSoldiers_CCI.mq5

### Price history

- Line 461: `MqlRates bars[];`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 464: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 324: `void CloseByTime(datetime next_bar_time)`
- Line 330: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 351: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 436: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 452: `int BarsHold(datetime open_time)`
- Line 455: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_Harami_RSI.mq5

### Price history

- Line 472: `MqlRates bars[];`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 475: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 335: `void CloseByTime(datetime next_bar_time)`
- Line 341: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 362: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 463: `int BarsHold(datetime open_time)`
- Line 466: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`
- Line 567: `if((Close(1)<Open(1))               && // last completed bar is bearish (black day)`
- Line 581: `if((Close(1)>Open(1))               && // the last completed bar is bullish (white day)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BlackCrows WhiteSoldiers CCI.mq5

### Price history

- Line 454: `MqlRates bars[];`
- Line 455: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 457: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 344: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 429: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 445: `int BarsHold(datetime open_time)`
- Line 448: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 455: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/HangingMan_Hammer_CCI.mq5

### Price history

- Line 472: `MqlRates bars[];`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 475: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 335: `void CloseByTime(datetime next_bar_time)`
- Line 341: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 362: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 463: `int BarsHold(datetime open_time)`
- Line 466: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish Engulfing MFI.mq5

### Price history

- Line 465: `MqlRates bars[];`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 468: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 355: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 440: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 456: `int BarsHold(datetime open_time)`
- Line 459: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_Harami_MFI.mq5

### Price history

- Line 472: `MqlRates bars[];`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 475: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 335: `void CloseByTime(datetime next_bar_time)`
- Line 341: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 362: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 463: `int BarsHold(datetime open_time)`
- Line 466: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`
- Line 567: `if((Close(1)<Open(1))               && // last completed bar is bearish (black day)`
- Line 581: `if((Close(1)>Open(1))               && // the last completed bar is bullish (white day)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_Engulfing_Stoch.mq5

### Price history

- Line 476: `MqlRates bars[];`
- Line 477: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 479: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 103: `static datetime next_bar_open=0;`
- Line 106: `if(TimeCurrent()>=next_bar_open)`
- Line 118: `next_bar_open=TimeCurrent();`
- Line 338: `void CloseByTime(datetime next_bar_time)`
- Line 344: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 365: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 450: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 467: `int BarsHold(datetime open_time)`
- Line 470: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 477: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 100: `void OnTick()`

### State tracking

- Line 103: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish Engulfing RSI.mq5

### Price history

- Line 465: `MqlRates bars[];`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 468: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 355: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 440: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 456: `int BarsHold(datetime open_time)`
- Line 459: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/HangingMan Hammer Stoch.mq5

### Price history

- Line 467: `MqlRates bars[];`
- Line 468: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 470: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 102: `static datetime next_bar_open=0;`
- Line 105: `if(TimeCurrent()>=next_bar_open)`
- Line 117: `next_bar_open=TimeCurrent();`
- Line 357: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 442: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 458: `int BarsHold(datetime open_time)`
- Line 461: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 468: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 99: `void OnTick()`

### State tracking

- Line 102: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/DarkCloud PiercingLine CCI.mq5

### Price history

- Line 463: `MqlRates bars[];`
- Line 464: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 466: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 99: `static datetime next_bar_open=0;`
- Line 102: `if(TimeCurrent()>=next_bar_open)`
- Line 114: `next_bar_open=TimeCurrent();`
- Line 354: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 439: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 454: `int BarsHold(datetime open_time)`
- Line 457: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 464: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 96: `void OnTick()`

### State tracking

- Line 99: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_MeetingLines_CCI.mq5

### Price history

- Line 461: `MqlRates bars[];`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 464: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 324: `void CloseByTime(datetime next_bar_time)`
- Line 330: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 351: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 436: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 452: `int BarsHold(datetime open_time)`
- Line 455: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish Harami RSI.mq5

### Price history

- Line 465: `MqlRates bars[];`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 468: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 355: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 440: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 456: `int BarsHold(datetime open_time)`
- Line 459: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`
- Line 560: `if((Close(1)<Open(1))               && // last completed bar is bearish (black day)`
- Line 574: `if((Close(1)>Open(1))               && // the last completed bar is bullish (white day)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_Harami_Stoch.mq5

### Price history

- Line 473: `MqlRates bars[];`
- Line 474: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 476: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 103: `static datetime next_bar_open=0;`
- Line 106: `if(TimeCurrent()>=next_bar_open)`
- Line 118: `next_bar_open=TimeCurrent();`
- Line 337: `void CloseByTime(datetime next_bar_time)`
- Line 343: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 364: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 448: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 464: `int BarsHold(datetime open_time)`
- Line 467: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 474: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 100: `void OnTick()`

### State tracking

- Line 103: `static datetime next_bar_open=0;`
- Line 568: `if((Close(1)<Open(1))               && // last completed bar is bearish (black day)`
- Line 582: `if((Close(1)>Open(1))               && // the last completed bar is bullish (white day)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/HangingMan Hammer CCI.mq5

### Price history

- Line 464: `MqlRates bars[];`
- Line 465: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 467: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 99: `static datetime next_bar_open=0;`
- Line 102: `if(TimeCurrent()>=next_bar_open)`
- Line 114: `next_bar_open=TimeCurrent();`
- Line 354: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 439: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 455: `int BarsHold(datetime open_time)`
- Line 458: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 465: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 96: `void OnTick()`

### State tracking

- Line 99: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_MeetingLines_RSI.mq5

### Price history

- Line 462: `MqlRates bars[];`
- Line 463: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 465: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 324: `void CloseByTime(datetime next_bar_time)`
- Line 330: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 351: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 436: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 453: `int BarsHold(datetime open_time)`
- Line 456: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 463: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish Harami CCI.mq5

### Price history

- Line 465: `MqlRates bars[];`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 468: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 355: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 440: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 456: `int BarsHold(datetime open_time)`
- Line 459: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`
- Line 560: `if((Close(1)<Open(1))               && // last completed bar is bearish (black day)`
- Line 574: `if((Close(1)>Open(1))               && // the last completed bar is bullish (white day)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/HangingMan Hammer RSI.mq5

### Price history

- Line 464: `MqlRates bars[];`
- Line 465: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 467: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 99: `static datetime next_bar_open=0;`
- Line 102: `if(TimeCurrent()>=next_bar_open)`
- Line 114: `next_bar_open=TimeCurrent();`
- Line 354: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 439: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 455: `int BarsHold(datetime open_time)`
- Line 458: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 465: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 96: `void OnTick()`

### State tracking

- Line 99: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/MorningEvening_StarDoji_Stoch.mq5

### Price history

- Line 464: `MqlRates bars[];`
- Line 465: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 467: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 92: `static datetime next_bar_open=0;`
- Line 95: `if(TimeCurrent()>=next_bar_open)`
- Line 107: `next_bar_open=TimeCurrent();`
- Line 327: `void CloseByTime(datetime next_bar_time)`
- Line 333: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 354: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 439: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 455: `int BarsHold(datetime open_time)`
- Line 458: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 465: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 89: `void OnTick()`

### State tracking

- Line 92: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BlackCrows_WhiteSoldiers_MFI.mq5

### Price history

- Line 461: `MqlRates bars[];`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 464: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 324: `void CloseByTime(datetime next_bar_time)`
- Line 330: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 351: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 436: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 452: `int BarsHold(datetime open_time)`
- Line 455: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/DarkCloud PiercingLine RSI.mq5

### Price history

- Line 464: `MqlRates bars[];`
- Line 465: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 467: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 99: `static datetime next_bar_open=0;`
- Line 102: `if(TimeCurrent()>=next_bar_open)`
- Line 114: `next_bar_open=TimeCurrent();`
- Line 354: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 439: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 455: `int BarsHold(datetime open_time)`
- Line 458: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 465: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 96: `void OnTick()`

### State tracking

- Line 99: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/HangingMan_Hammer_MFI.mq5

### Price history

- Line 473: `MqlRates bars[];`
- Line 474: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 476: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 335: `void CloseByTime(datetime next_bar_time)`
- Line 341: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 362: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 464: `int BarsHold(datetime open_time)`
- Line 467: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 474: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BlackCrows WhiteSoldiers MFI.mq5

### Price history

- Line 454: `MqlRates bars[];`
- Line 455: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 457: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 344: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 429: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 445: `int BarsHold(datetime open_time)`
- Line 448: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 455: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish Engulfing CCI.mq5

### Price history

- Line 465: `MqlRates bars[];`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 468: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 355: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 440: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 456: `int BarsHold(datetime open_time)`
- Line 459: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BlackCrows_WhiteSoldiers_RSI.mq5

### Price history

- Line 461: `MqlRates bars[];`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 464: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 324: `void CloseByTime(datetime next_bar_time)`
- Line 330: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 351: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 436: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 452: `int BarsHold(datetime open_time)`
- Line 455: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_Harami_CCI.mq5

### Price history

- Line 472: `MqlRates bars[];`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 475: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 335: `void CloseByTime(datetime next_bar_time)`
- Line 341: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 362: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 463: `int BarsHold(datetime open_time)`
- Line 466: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`
- Line 567: `if((Close(1)<Open(1))               && // last completed bar is bearish (black day)`
- Line 581: `if((Close(1)>Open(1))               && // the last completed bar is bullish (white day)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/DarkCloud PiercingLine MFI.mq5

### Price history

- Line 462: `MqlRates bars[];`
- Line 463: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 465: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 99: `static datetime next_bar_open=0;`
- Line 102: `if(TimeCurrent()>=next_bar_open)`
- Line 114: `next_bar_open=TimeCurrent();`
- Line 353: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 438: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 453: `int BarsHold(datetime open_time)`
- Line 456: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 463: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 96: `void OnTick()`

### State tracking

- Line 99: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/HangingMan_Hammer_RSI.mq5

### Price history

- Line 472: `MqlRates bars[];`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 475: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 335: `void CloseByTime(datetime next_bar_time)`
- Line 341: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 362: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 463: `int BarsHold(datetime open_time)`
- Line 466: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BlackCrows WhiteSoldiers RSI.mq5

### Price history

- Line 454: `MqlRates bars[];`
- Line 455: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 457: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 344: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 429: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 445: `int BarsHold(datetime open_time)`
- Line 448: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 455: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/DarkCloud_PiercingLine__CCI.mq5

### Price history

- Line 471: `MqlRates bars[];`
- Line 472: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 474: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 335: `void CloseByTime(datetime next_bar_time)`
- Line 341: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 362: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 462: `int BarsHold(datetime open_time)`
- Line 465: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 472: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_MeetingLines_MFI.mq5

### Price history

- Line 461: `MqlRates bars[];`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 464: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 324: `void CloseByTime(datetime next_bar_time)`
- Line 330: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 351: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 436: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 452: `int BarsHold(datetime open_time)`
- Line 455: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BlackCrows WhiteSoldiers Stoch.mq5

### Price history

- Line 456: `MqlRates bars[];`
- Line 457: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 459: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 91: `static datetime next_bar_open=0;`
- Line 94: `if(TimeCurrent()>=next_bar_open)`
- Line 106: `next_bar_open=TimeCurrent();`
- Line 346: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 431: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `int BarsHold(datetime open_time)`
- Line 450: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 457: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 88: `void OnTick()`

### State tracking

- Line 91: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/HangingMan Hammer MFI.mq5

### Price history

- Line 465: `MqlRates bars[];`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 468: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 99: `static datetime next_bar_open=0;`
- Line 102: `if(TimeCurrent()>=next_bar_open)`
- Line 114: `next_bar_open=TimeCurrent();`
- Line 354: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 439: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 456: `int BarsHold(datetime open_time)`
- Line 459: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 466: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 96: `void OnTick()`

### State tracking

- Line 99: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish MeetingLines Stoch.mq5

### Price history

- Line 457: `MqlRates bars[];`
- Line 458: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 460: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 91: `static datetime next_bar_open=0;`
- Line 94: `if(TimeCurrent()>=next_bar_open)`
- Line 106: `next_bar_open=TimeCurrent();`
- Line 346: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 431: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 448: `int BarsHold(datetime open_time)`
- Line 451: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 458: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 88: `void OnTick()`

### State tracking

- Line 91: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/MorningEvening StarDoji CCI.mq5

### Price history

- Line 452: `MqlRates bars[];`
- Line 453: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 455: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 88: `static datetime next_bar_open=0;`
- Line 91: `if(TimeCurrent()>=next_bar_open)`
- Line 103: `next_bar_open=TimeCurrent();`
- Line 343: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 428: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 443: `int BarsHold(datetime open_time)`
- Line 446: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 453: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 85: `void OnTick()`

### State tracking

- Line 88: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/DarkCloud_PiercingLine_MFI.mq5

### Price history

- Line 470: `MqlRates bars[];`
- Line 471: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 473: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 334: `void CloseByTime(datetime next_bar_time)`
- Line 340: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 361: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 446: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 461: `int BarsHold(datetime open_time)`
- Line 464: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 471: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish MeetingLines MFI.mq5

### Price history

- Line 453: `MqlRates bars[];`
- Line 454: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 456: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 88: `static datetime next_bar_open=0;`
- Line 91: `if(TimeCurrent()>=next_bar_open)`
- Line 103: `next_bar_open=TimeCurrent();`
- Line 343: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 428: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 444: `int BarsHold(datetime open_time)`
- Line 447: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 454: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 85: `void OnTick()`

### State tracking

- Line 88: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/MorningEvening_StarDoji_RSI.mq5

### Price history

- Line 461: `MqlRates bars[];`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 464: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 324: `void CloseByTime(datetime next_bar_time)`
- Line 330: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 351: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 436: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 452: `int BarsHold(datetime open_time)`
- Line 455: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_Engulfing_RSI.mq5

### Price history

- Line 472: `MqlRates bars[];`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 475: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 335: `void CloseByTime(datetime next_bar_time)`
- Line 341: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 362: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 463: `int BarsHold(datetime open_time)`
- Line 466: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/MorningEvening_StarDoji_MFI.mq5

### Price history

- Line 461: `MqlRates bars[];`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 464: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 324: `void CloseByTime(datetime next_bar_time)`
- Line 330: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 351: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 436: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 452: `int BarsHold(datetime open_time)`
- Line 455: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 462: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_Engulfing_MFI.mq5

### Price history

- Line 472: `MqlRates bars[];`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 475: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 335: `void CloseByTime(datetime next_bar_time)`
- Line 341: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 362: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 463: `int BarsHold(datetime open_time)`
- Line 466: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/DarkCloud PiercingLine Stoch.mq5

### Price history

- Line 466: `MqlRates bars[];`
- Line 467: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 469: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 102: `static datetime next_bar_open=0;`
- Line 105: `if(TimeCurrent()>=next_bar_open)`
- Line 117: `next_bar_open=TimeCurrent();`
- Line 357: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 442: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 457: `int BarsHold(datetime open_time)`
- Line 460: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 467: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 99: `void OnTick()`

### State tracking

- Line 102: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish MeetingLines RSI.mq5

### Price history

- Line 454: `MqlRates bars[];`
- Line 455: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 457: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 88: `static datetime next_bar_open=0;`
- Line 91: `if(TimeCurrent()>=next_bar_open)`
- Line 103: `next_bar_open=TimeCurrent();`
- Line 343: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 428: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 445: `int BarsHold(datetime open_time)`
- Line 448: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 455: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 85: `void OnTick()`

### State tracking

- Line 88: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/MorningEvening StarDoji Stoch.mq5

### Price history

- Line 456: `MqlRates bars[];`
- Line 457: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 459: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 91: `static datetime next_bar_open=0;`
- Line 94: `if(TimeCurrent()>=next_bar_open)`
- Line 106: `next_bar_open=TimeCurrent();`
- Line 346: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 431: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `int BarsHold(datetime open_time)`
- Line 450: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 457: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 88: `void OnTick()`

### State tracking

- Line 91: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish Engulfing Stoch.mq5

### Price history

- Line 469: `MqlRates bars[];`
- Line 470: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 472: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 103: `static datetime next_bar_open=0;`
- Line 106: `if(TimeCurrent()>=next_bar_open)`
- Line 118: `next_bar_open=TimeCurrent();`
- Line 358: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 443: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 460: `int BarsHold(datetime open_time)`
- Line 463: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 470: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 100: `void OnTick()`

### State tracking

- Line 103: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/DarkCloud_PiercingLine_RSI.mq5

### Price history

- Line 472: `MqlRates bars[];`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 475: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 335: `void CloseByTime(datetime next_bar_time)`
- Line 341: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 362: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 463: `int BarsHold(datetime open_time)`
- Line 466: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/MorningEvening StarDoji MFI.mq5

### Price history

- Line 453: `MqlRates bars[];`
- Line 454: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 456: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 88: `static datetime next_bar_open=0;`
- Line 91: `if(TimeCurrent()>=next_bar_open)`
- Line 103: `next_bar_open=TimeCurrent();`
- Line 343: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 428: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 444: `int BarsHold(datetime open_time)`
- Line 447: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 454: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 85: `void OnTick()`

### State tracking

- Line 88: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish MeetingLines CCI.mq5

### Price history

- Line 454: `MqlRates bars[];`
- Line 455: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 457: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 344: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 429: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 445: `int BarsHold(datetime open_time)`
- Line 448: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 455: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/DarkCloud_PiercingLine_Stoch.mq5

### Price history

- Line 474: `MqlRates bars[];`
- Line 475: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 477: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 103: `static datetime next_bar_open=0;`
- Line 106: `if(TimeCurrent()>=next_bar_open)`
- Line 118: `next_bar_open=TimeCurrent();`
- Line 338: `void CloseByTime(datetime next_bar_time)`
- Line 344: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 365: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 450: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 465: `int BarsHold(datetime open_time)`
- Line 468: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 475: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 100: `void OnTick()`

### State tracking

- Line 103: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish_Engulfing_CCI.mq5

### Price history

- Line 472: `MqlRates bars[];`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 475: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 100: `static datetime next_bar_open=0;`
- Line 103: `if(TimeCurrent()>=next_bar_open)`
- Line 115: `next_bar_open=TimeCurrent();`
- Line 335: `void CloseByTime(datetime next_bar_time)`
- Line 341: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 362: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 447: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 463: `int BarsHold(datetime open_time)`
- Line 466: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 473: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 97: `void OnTick()`

### State tracking

- Line 100: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/MorningEvening_StarDoji_CCI.mq5

### Price history

- Line 460: `MqlRates bars[];`
- Line 461: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 463: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 89: `static datetime next_bar_open=0;`
- Line 92: `if(TimeCurrent()>=next_bar_open)`
- Line 104: `next_bar_open=TimeCurrent();`
- Line 324: `void CloseByTime(datetime next_bar_time)`
- Line 330: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 351: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 436: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 451: `int BarsHold(datetime open_time)`
- Line 454: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 461: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 86: `void OnTick()`

### State tracking

- Line 89: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/HangingMan_Hammer_Stoch.mq5

### Price history

- Line 475: `MqlRates bars[];`
- Line 476: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 478: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 103: `static datetime next_bar_open=0;`
- Line 106: `if(TimeCurrent()>=next_bar_open)`
- Line 118: `next_bar_open=TimeCurrent();`
- Line 338: `void CloseByTime(datetime next_bar_time)`
- Line 344: `datetime max_date=iTime(_Symbol, _Period, InpDuration);`
- Line 365: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 450: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 466: `int BarsHold(datetime open_time)`
- Line 469: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 476: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 100: `void OnTick()`

### State tracking

- Line 103: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/BullishBearish Harami Stoch.mq5

### Price history

- Line 466: `MqlRates bars[];`
- Line 467: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 469: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 103: `static datetime next_bar_open=0;`
- Line 106: `if(TimeCurrent()>=next_bar_open)`
- Line 118: `next_bar_open=TimeCurrent();`
- Line 357: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 441: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 457: `int BarsHold(datetime open_time)`
- Line 460: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 467: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 100: `void OnTick()`

### State tracking

- Line 103: `static datetime next_bar_open=0;`
- Line 561: `if((Close(1)<Open(1))               && // last completed bar is bearish (black day)`
- Line 575: `if((Close(1)>Open(1))               && // the last completed bar is bullish (white day)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Free Robots/MorningEvening StarDoji RSI.mq5

### Price history

- Line 453: `MqlRates bars[];`
- Line 454: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`
- Line 456: `Print("Error. CopyRates() failed, error = ", GetLastError());`

### Time handling

- Line 88: `static datetime next_bar_open=0;`
- Line 91: `if(TimeCurrent()>=next_bar_open)`
- Line 103: `next_bar_open=TimeCurrent();`
- Line 343: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 428: `datetime open_time=(datetime)PositionGetInteger(POSITION_TIME);`
- Line 444: `int BarsHold(datetime open_time)`
- Line 447: `if(TimeCurrent()-open_time<PeriodSeconds(_Period))`
- Line 454: `if(CopyRates(_Symbol, _Period, open_time, TimeCurrent(), bars)==-1)`

### Timer and repeated execution

- Line 85: `void OnTick()`

### State tracking

- Line 88: `static datetime next_bar_open=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Examples/Moving Average/Moving Average.mq5

### Price history

- Line 91: `MqlRates rt[2];`
- Line 93: `if(CopyRates(_Symbol,_Period,0,2,rt)!=2)`
- Line 95: `Print("CopyRates of ",_Symbol," failed, no history");`
- Line 132: `MqlRates rt[2];`
- Line 134: `if(CopyRates(_Symbol,_Period,0,2,rt)!=2)`
- Line 136: `Print("CopyRates of ",_Symbol," failed, no history");`

### Time handling

- Line 42: `HistorySelect(0,TimeCurrent());`

### Duplicate prevention

- Line 42: `HistorySelect(0,TimeCurrent());`

### Timer and repeated execution

- Line 218: `void OnTick(void)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Examples/Correlation Matrix 3D/Correlation Matrix 3D.mq5

### Price history

- Line 31: `MqlRates          rates[];`
- Line 183: `bool              CopyRatesTimeSynchronized(string symbol,ENUM_TIMEFRAMES timeframe,datetime time1,datetime time2,MqlRates &rates[])`
- Line 193: `MqlRates server_rates[];`
- Line 195: `int rates_copied=CopyRates(symbol,timeframe,time1,time2,server_rates);`
- Line 198: `PrintFormat("CopyRates error, rates_copied=%d   Error=%d",rates_copied,GetLastError());`

### Time handling

- Line 20: `input datetime InpStartDate   = D'01.01.2015';`
- Line 21: `input datetime InpFinishDate  = D'01.11.2019';`
- Line 35: `datetime          returns_times[];`
- Line 40: `datetime          history_first_date;`
- Line 76: `datetime          m_date_start;          // start date`
- Line 77: `datetime          m_date_finish;         // finish date`
- Line 79: `datetime          m_date_current;        // date of data at current index`
- Line 183: `bool              CopyRatesTimeSynchronized(string symbol,ENUM_TIMEFRAMES timeframe,datetime time1,datetime time2,MqlRates &rates[])`
- Line 210: `datetime time=time1;`
- Line 374: `bool              SymbolsDataReady(datetime start_date)`
- Line 378: `datetime first_date               = start_date;`
- Line 402: `datetime tmp[1];`
- Line 426: `bool              PrepareData(string symbols, datetime start_date,datetime finish_date)`

### Timer and repeated execution

- Line 849: `void              OnTimer(void)`
- Line 912: `//| OnTick function                                                  |`
- Line 914: `void OnTick()`
- Line 945: `void OnTimer()`
- Line 947: `ExtAppWindow.OnTimer();`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Examples/MACD/MACD Sample.mq5

### Time handling

- Line 438: `static datetime limit_time=0; // last trade processing time + timeout`
- Line 440: `if(TimeCurrent()>=limit_time)`
- Line 447: `limit_time=TimeCurrent()+ExtTimeOut;`

### Timer and repeated execution

- Line 436: `void OnTick(void)`

### State tracking

- Line 438: `static datetime limit_time=0; // last trade processing time + timeout`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Examples/Controls/ControlsDialog.mqh

### Time handling

- Line 258: `m_date.Value(TimeCurrent());`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Examples/Math 3D/Functions.mqh

### State tracking

- Line 194: `static double   k=5.0;`
- Line 195: `static double   p=6.0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Examples/Math 3D Morpher/Functions.mqh

### State tracking

- Line 180: `static double   k=5.0;`
- Line 181: `static double   p=6.0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Examples/Math 3D Morpher/Math 3D Morpher.mq5

### Timer and repeated execution

- Line 342: `void              OnTimer(void)`
- Line 429: `void OnTimer()`
- Line 431: `ExtAppWindow.OnTimer();`

### State tracking

- Line 92: `//--- last frame time`
- Line 252: `static int pos=left;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Scripts/Examples/ObjectChart/ObjChartSample.mq5

### State tracking

- Line 452: `static color yellow_on_black[]={clrBlack,clrWhite,clrLightSlateGray,clrYellow,clrYellow,clrBlack,clrWhite,clrYellow,clrLimeGreen,clrLightSlateGray,clrRed,C'0,192,0',clrRed};`
- Line 453: `static color green_on_black[] ={clrBlack,clrWhite,clrLightSlateGray,clrLime,clrLime,clrBlack,clrWhite,clrLime,clrLimeGreen,clrLightSlateGray,clrRed,C'0,192,0',clrRed};`
- Line 454: `static color black_on_white[] ={clrWhite,clrBlack,clrSilver,clrBlack,clrBlack,clrWhite,clrBlack,clrBlack,clrGreen,clrSilver,clrSilver,clrSilver,clrOrangeRed};`
- Line 455: `static int   color_id[]=`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Scripts/Examples/Remnant 3D/Remnant 3D.mq5

### State tracking

- Line 16: `static const DXVertexLayout s_layout[1];`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Scripts/Examples/OpenCL/Float/FFT.mq5

### State tracking

- Line 64: `static const float TWO_PI=(float)(2*M_PI);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Scripts/Examples/OpenCL/Double/FFT.mq5

### State tracking

- Line 64: `static const double TWO_PI=(double)(2*M_PI);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Scripts/UnitTests/Alglib/TestClasses.mq5

### Time handling

- Line 60: `datetime start_time=TimeLocal();`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Scripts/UnitTests/Alglib/TestClasses.mqh

### State tracking

- Line 46: `static bool       TestHQRnd(const bool silent);`
- Line 49: `static void       CalculateMV(double &x[],const int n,double &mean,double &means,double &stddev,double &stddevs);`
- Line 50: `static void       UnsetState(CHighQualityRandState &state);`
- Line 347: `static bool       TestTSort(const bool silent);`
- Line 350: `static void       Unset2D(CMatrixComplex &a);`
- Line 351: `static void       Unset1D(double &a[]);`
- Line 352: `static void       Unset1DI(int &a[]);`
- Line 353: `static void       TestSortResults(double &asorted[],int &p1[],int &p2[],double &aoriginal[],const int n,bool &waserrors);`
- Line 649: `static bool       TestNearestNeighbor(const bool silent);`
- Line 650: `static void       Unset2D(CMatrixComplex &a);`
- Line 651: `static void       Unset1D(double &a[]);`
- Line 652: `static bool       KDTResultsDifferent(CMatrixDouble &refxy,const int ntotal,CMatrixDouble &qx,CMatrixDouble &qxy,int &qt[],const int n,const int nx,const int ny);`
- Line 653: `static double     VNorm(double &x[],const int n,const int normtype);`
- Line 654: `static void       TestKDTUniform(CMatrixDouble &xy,const int n,const int nx,const int ny,const int normtype,bool &kdterrors);`
- Line 657: `static void       TestKDTreeSerialization(bool &err);`
- Line 1469: `static bool       TestAblas(const bool silent);`
- Line 1472: `static void       NaiveMatrixMatrixMultiply(CMatrixDouble &a,const int ai1,const int ai2,const int aj1,const int aj2,const bool transa,CMatrixDouble &b,const int bi1,const int bi2,const int bj1,const int bj2,const bool transb,const double alpha,CMatrixDouble &c,const int ci1,const int ci2,const int cj1,const int cj2,const double beta);`
- Line 1473: `static bool       TestTrsM(const int minn,const int maxn);`
- Line 1474: `static bool       TestSyrk(const int minn,const int maxn);`
- Line 1475: `static bool       TestGemm(const int minn,const int maxn);`
- Line 1476: `static bool       TestTrans(const int minn,const int maxn);`
- Line 1477: `static bool       TestRank1(const int minn,const int maxn);`
- Line 1478: `static bool       TestMV(const int minn,const int maxn);`
- Line 1479: `static bool       TestCopy(const int minn,const int maxn);`
- Line 1480: `static void       RefCMatrixRightTrsM(const int m,const int n,CMatrixComplex &a,const int i1,const int j1,const bool isupper,const bool isunit,const int optype,CMatrixComplex &x,const int i2,const int j2);`
- Line 1481: `static void       RefCMatrixLeftTrsM(const int m,const int n,CMatrixComplex &a,const int i1,const int j1,const bool isupper,const bool isunit,const int optype,CMatrixComplex &x,const int i2,const int j2);`
- Line 1482: `static void       RefRMatrixRightTrsM(const int m,const int n,CMatrixDouble &a,const int i1,const int j1,const bool isupper,const bool isunit,const int optype,CMatrixDouble &x,const int i2,const int j2);`
- Line 1483: `static void       RefRMatrixLeftTrsM(const int m,const int n,CMatrixDouble &a,const int i1,const int j1,const bool isupper,const bool isunit,const int optype,CMatrixDouble &x,const int i2,const int j2);`
- Line 1484: `static bool       InternalCMatrixTrInverse(CMatrixComplex &a,const int n,const bool isupper,const bool isunittriangular);`
- Line 1485: `static bool       InternalRMatrixTrInverse(CMatrixDouble &a,const int n,const bool isupper,const bool isunittriangular);`
- Line 1486: `static void       RefCMatrixSyrk(const int n,const int k,const double alpha,CMatrixComplex &a,const int ia,const int ja,const int optypea,const double beta,CMatrixComplex &c,const int ic,const int jc,const bool isupper);`
- Line 1487: `static void       RefRMatrixSyrk(const int n,const int k,const double alpha,CMatrixDouble &a,const int ia,const int ja,const int optypea,const double beta,CMatrixDouble &c,const int ic,const int jc,const bool isupper);`
- Line 1488: `static void       RefCMatrixGemm(const int m,const int n,const int k,complex &alpha,CMatrixComplex &a,const int ia,const int ja,const int optypea,CMatrixComplex &b,const int ib,const int jb,const int optypeb,complex &beta,CMatrixComplex &c,const int ic,const int jc);`
- Line 1489: `static void       RefRMatrixGemm(const int m,const int n,const int k,const double alpha,CMatrixDouble &a,const int ia,const int ja,const int optypea,CMatrixDouble &b,const int ib,const int jb,const int optypeb,const double beta,CMatrixDouble &c,const int ic,const int jc);`
- Line 3769: `static bool       TestBaseStat(const bool silent);`
- Line 4050: `static bool       TestBdSS(const bool silent);`
- Line 4053: `static void       Unset2D(CMatrixComplex &a);`
- Line 4054: `static void       Unset1D(double &a[]);`
- Line 4055: `static void       Unset1DI(int &a[]);`
- Line 4056: `static void       TestSortResults(double &asorted[],int &p1[],int &p2[],double &aoriginal[],const int n,bool &waserrors);`
- Line 4962: `static bool       TestDForest(const bool silent);`
- Line 4965: `static void       TestProcessing(bool &err);`
- Line 4966: `static void       BasicTest1(const int nvars,const int nclasses,const int passcount,bool &err);`
- Line 4967: `static void       BasicTest2(bool &err);`
- Line 4968: `static void       BasicTest3(bool &err);`
- Line 4969: `static void       BasicTest4(bool &err);`
- Line 4970: `static void       BasicTest5(bool &err);`
- Line 4971: `static double     RNormal(void);`
- Line 4972: `static void       RSphere(CMatrixDouble &xy,const int n,const int i);`
- Line 4973: `static void       UnsetDF(CDecisionForest &df);`
- Line 5821: `static bool       TestBlas(const bool silent);`
- Line 5824: `static void       NaiveMatrixMatrixMultiply(CMatrixDouble &a,const int ai1,const int ai2,const int aj1,const int aj2,const bool transa,CMatrixDouble &b,const int bi1,const int bi2,const int bj1,const int bj2,const bool transb,const double alpha,CMatrixDouble &c,const int ci1,const int ci2,const int cj1,const int cj2,const double beta);`
- Line 6324: `static bool       TestKMeans(const bool silent);`
- Line 6327: `static void       SimpleTest1(const int nvars,const int nc,int passcount,bool &converrors,bool &othererrors,bool &simpleerrors);`
- Line 6328: `static void       RestartsTest(bool &converrors,bool &restartserrors);`
- Line 6329: `static double     RNormal(void);`
- Line 6330: `static void       RSphere(CMatrixDouble &xy,const int n,const int i);`
- Line 6698: `static bool       TestHblas(const bool silent);`
- Line 6848: `static bool       TestReflections(const bool silent);`
- Line 7119: `static bool       TestCReflections(const bool silent);`
- Line 7346: `static bool       TestSblas(const bool silent);`
- Line 7487: `static bool       TestOrtFac(const bool silent);`
- Line 7490: `static double     RMatrixDiff(CMatrixDouble &a,CMatrixDouble &b,const int m,const int n);`
- Line 7491: `static void       RMatrixMakeACopy(CMatrixDouble &a,const int m,const int n,CMatrixDouble &b);`
- Line 7492: `static void       CMatrixMakeACopy(CMatrixComplex &a,const int m,const int n,CMatrixComplex &b);`
- Line 7493: `static void       RMatrixFillSparseA(CMatrixDouble &a,const int m,const int n,const double sparcity);`
- Line 7494: `static void       CMatrixFillSparseA(CMatrixComplex &a,const int m,const int n,const double sparcity);`
- Line 7495: `static void       InternalMatrixMatrixMultiply(CMatrixDouble &a,const int ai1,const int ai2,const int aj1,const int aj2,const bool transa,CMatrixDouble &b,const int bi1,const int bi2,const int bj1,const int bj2,const bool transb,CMatrixDouble &c,const int ci1,const int ci2,const int cj1,const int cj2);`
- Line 7496: `static void       TestRQRProblem(CMatrixDouble &a,const int m,const int n,const double threshold,bool &qrerrors);`
- Line 7497: `static void       TestCQRProblem(CMatrixComplex &a,const int m,const int n,const double threshold,bool &qrerrors);`
- Line 7498: `static void       TestRLQProblem(CMatrixDouble &a,const int m,const int n,const double threshold,bool &lqerrors);`
- Line 7499: `static void       TestCLQProblem(CMatrixComplex &a,const int m,const int n,const double threshold,bool &lqerrors);`
- Line 7500: `static void       TestRBdProblem(CMatrixDouble &a,const int m,const int n,const double threshold,bool &bderrors);`
- Line 7501: `static void       TestRHessProblem(CMatrixDouble &a,const int n,const double threshold,bool &hesserrors);`
- Line 7502: `static void       TestRTdProblem(CMatrixDouble &a,const int n,const double threshold,bool &tderrors);`
- Line 7503: `static void       TestCTdProblem(CMatrixComplex &a,const int n,const double threshold,bool &tderrors);`
- Line 8797: `static bool       TestEVD(const bool silent);`
- Line 8800: `static void       RMatrixFillSparseA(CMatrixDouble &a,const int m,const int n,const double sparcity);`
- Line 8801: `static void       CMatrixFillSparseA(CMatrixComplex &a,const int m,const int n,const double sparcity);`
- Line 8802: `static void       RMatrixSymmetricSplit(CMatrixDouble &a,const int n,CMatrixDouble &al,CMatrixDouble &au);`
- Line 8803: `static void       CMatrixHermitianSplit(CMatrixComplex &a,const int n,CMatrixComplex &al,CMatrixComplex &au);`
- Line 8804: `static void       Unset2D(CMatrixDouble &a);`
- Line 8805: `static void       CUnset2D(CMatrixComplex &a);`
- Line 8806: `static void       Unset1D(double &a[]);`
- Line 8807: `static void       CUnset1D(complex &a[]);`
- Line 8808: `static double     TdTestProduct(double &d[],double &e[],const int n,CMatrixDouble &z,double &lambdav[]);`
- Line 8809: `static double     TestProduct(CMatrixDouble &a,const int n,CMatrixDouble &z,double &lambdav[]);`
- Line 8810: `static double     TestOrt(CMatrixDouble &z,const int n);`
- Line 8811: `static double     TestCProduct(CMatrixComplex &a,const int n,CMatrixComplex &z,double &lambdav[]);`
- Line 8812: `static double     TestCOrt(CMatrixComplex &z,const int n);`
- Line 8813: `static void       TestSEVDProblem(CMatrixDouble &a,CMatrixDouble &al,CMatrixDouble &au,const int n,const double threshold,bool &serrors,int &failc,int &runs);`
- Line 8814: `static void       TestHEVDProblem(CMatrixComplex &a,CMatrixComplex &al,CMatrixComplex &au,const int n,const double threshold,bool &herrors,int &failc,int &runs);`
- Line 8815: `static void       TestSEVDBiProblem(CMatrixDouble &afull,CMatrixDouble &al,CMatrixDouble &au,const int n,const bool distvals,const double threshold,bool &serrors,int &failc,int &runs);`
- Line 8816: `static void       TestHEVDBiProblem(CMatrixComplex &afull,CMatrixComplex &al,CMatrixComplex &au,const int n,const bool distvals,const double threshold,bool &herrors,int &failc,int &runs);`
- Line 8817: `static void       TestTdEVDProblem(double &d[],double &e[],const int n,const double threshold,bool &tderrors,int &failc,int &runs);`
- Line 8818: `static void       TestTdEVDBiProblem(double &d[],double &e[],const int n,const bool distvals,const double threshold,bool &serrors,int &failc,int &runs);`
- Line 8819: `static void       TestNSEVDProblem(CMatrixDouble &a,const int n,const double threshold,bool &nserrors,int &failc,int &runs);`
- Line 8820: `static void       TestEVDSet(const int n,const double threshold,double bithreshold,int &failc,int &runs,bool &nserrors,bool &serrors,bool &herrors,bool &tderrors,bool &sbierrors,bool &hbierrors,bool &tdbierrors);`
- Line 10977: `static const int  m_maxsvditerations;`
- Line 10979: `static bool       TestMatGen(const bool silent);`
- Line 10982: `static void       Unset2D(CMatrixDouble &a);`
- Line 10983: `static void       Unset2DC(CMatrixComplex &a);`
- Line 10984: `static bool       IsSPD(CMatrixDouble &ca,const int n,const bool isupper);`
- Line 10985: `static bool       IsHPD(CMatrixComplex &ca,const int n);`
- Line 10986: `static double     SVDCond(CMatrixDouble &a,const int n);`
- Line 10987: `static bool       ObsoleteSVDDecomposition(CMatrixDouble &a,const int m,const int n,double &w[],CMatrixDouble &v);`
- Line 10988: `static double     ExtSign(const double a,const double b);`
- Line 10989: `static double     MyMax(const double a,const double b);`
- Line 10990: `static double     PyThag(const double a,const double b);`
- Line 12215: `static bool       TestTrFac(const bool silent);`
- Line 12218: `static void       TestCLUProblem(CMatrixComplex &a,const int m,const int n,const double threshold,bool &err,bool &properr);`
- Line 12219: `static void       TestRLUProblem(CMatrixDouble &a,const int m,const int n,const double threshold,bool &err,bool &properr);`
- Line 12824: `static bool       TestTrLinSolve(const bool silent);`
- Line 12827: `static void       MakeACopy(CMatrixDouble &a,const int m,const int n,CMatrixDouble &b);`
- Line 13030: `static bool       TestSafeSolve(const bool silent);`
- Line 13033: `static void       RMatrixMakeACopy(CMatrixDouble &a,const int m,const int n,CMatrixDouble &b);`
- Line 13034: `static void       CMatrixMakeACopy(CMatrixComplex &a,const int m,const int n,CMatrixComplex &b);`
- Line 13387: `static const double m_threshold50;`
- Line 13388: `static const double m_threshold90;`
- Line 13390: `static bool       TestRCond(const bool silent);`
- Line 13393: `static void       RMatrixMakeACopy(CMatrixDouble &a,const int m,const int n,CMatrixDouble &b);`
- Line 13394: `static void       RMatrixDropHalf(CMatrixDouble &a,const int n,const bool droplower);`
- Line 13395: `static void       CMatrixDropHalf(CMatrixComplex &a,const int n,const bool droplower);`
- Line 13396: `static void       RMatrixGenZero(CMatrixDouble &a0,const int n);`
- Line 13397: `static bool       RMatrixInvMatTr(CMatrixDouble &a,const int n,const bool isupper,const bool isunittriangular);`
- Line 13398: `static bool       RMatrixInvMatLU(CMatrixDouble &a,int &pivots[],const int n);`
- Line 13399: `static bool       RMatrixInvMat(CMatrixDouble &a,const int n);`
- Line 13400: `static void       RMatrixRefRCond(CMatrixDouble &a,const int n,double &rc1,double &rcinf);`
- Line 13401: `static void       CMatrixMakeACopy(CMatrixComplex &a,const int m,const int n,CMatrixComplex &b);`
- Line 13402: `static void       CMatrixGenZero(CMatrixComplex &a0,const int n);`
- Line 13403: `static bool       CMatrixInvMatTr(CMatrixComplex &a,const int n,const bool isupper,const bool isunittriangular);`
- Line 13404: `static bool       CMatrixInvMatLU(CMatrixComplex &a,int &pivots[],const int n);`
- Line 13405: `static bool       CMatrixInvMat(CMatrixComplex &a,const int n);`
- Line 13406: `static void       CMatrixRefRCond(CMatrixComplex &a,const int n,double &rc1,double &rcinf);`
- Line 13407: `static bool       TestRMatrixTrRCond(const int maxn,const int passcount);`
- Line 13408: `static bool       TestCMatrixTrRCond(const int maxn,const int passcount);`
- Line 13409: `static bool       TestRMatrixRCond(const int maxn,const int passcount);`
- Line 13410: `static bool       TestSPDMatrixRCond(const int maxn,const int passcount);`
- Line 13411: `static bool       TestCMatrixRCond(const int maxn,const int passcount);`
- Line 13412: `static bool       TestHPDMatrixRCond(const int maxn,const int passcount);`
- Line 14979: `static bool       TestMatInv(const bool silent);`
- Line 14982: `static void       RMatrixMakeACopy(CMatrixDouble &a,const int m,const int n,CMatrixDouble &b);`
- Line 14983: `static void       CMatrixMakeACopy(CMatrixComplex &a,const int m,const int n,CMatrixComplex &b);`
- Line 14984: `static bool       RMatrixCheckInverse(CMatrixDouble &a,CMatrixDouble &inva,const int n,const double threshold,const int info,CMatInvReport &rep);`
- Line 14985: `static bool       SPDMatrixCheckInverse(CMatrixDouble &ca,CMatrixDouble &cinva,const bool isupper,const int n,const double threshold,const int info,CMatInvReport &rep);`
- Line 14986: `static bool       HPDMatrixCheckInverse(CMatrixComplex &ca,CMatrixComplex &cinva,const bool isupper,const int n,const double threshold,const int info,CMatInvReport &rep);`
- Line 14987: `static bool       RMatrixCheckInverseSingular(CMatrixDouble &inva,const int n,const double threshold,const int info,CMatInvReport &rep);`
- Line 14988: `static bool       CMatrixCheckInverse(CMatrixComplex &a,CMatrixComplex &inva,const int n,const double threshold,const int info,CMatInvReport &rep);`
- Line 14989: `static bool       CMatrixCheckInverseSingular(CMatrixComplex &inva,const int n,const double threshold,const int info,CMatInvReport &rep);`
- Line 14990: `static void       RMatrixDropHalf(CMatrixDouble &a,const int n,const bool droplower);`
- Line 14991: `static void       CMatrixDropHalf(CMatrixComplex &a,const int n,const bool droplower);`
- Line 14992: `static void       TestRTRInv(const int maxn,const int passcount,const double threshold,bool &rtrerrors);`
- Line 14993: `static void       TestCTRInv(const int maxn,const int passcount,const double threshold,bool &ctrerrors);`
- Line 14994: `static void       TesTrInv(const int maxn,const int passcount,const double threshold,bool &rerrors);`
- Line 14995: `static void       TestCInv(const int maxn,const int passcount,const double threshold,bool &cerrors);`
- Line 14996: `static void       TestSPDInv(const int maxn,const int passcount,const double threshold,bool &spderrors);`
- Line 14997: `static void       TestHPDInv(const int maxn,const int passcount,const double threshold,bool &hpderrors);`
- Line 14998: `static void       Unset2D(CMatrixDouble &x);`
- Line 14999: `static void       Unset1D(double &x[]);`
- Line 15000: `static void       CUnset2D(CMatrixComplex &x);`
- Line 15001: `static void       CUnset1D(double &x[]);`
- Line 15002: `static void       UnsetRep(CMatInvReport &r);`
- Line 16363: `static bool       TestLDA(const bool silent);`
- Line 16366: `static void       GenSimpleSet(const int nfeatures,const int nclasses,const int nsamples,const int axis,CMatrixDouble &xy);`
- Line 16367: `static void       GenDeg1Set(const int nfeatures,const int nclasses,const int nsamples,int axis,CMatrixDouble &xy);`
- Line 16368: `static double     GenerateNormal(const double mean,const double sigma);`
- Line 16369: `static bool       TestWN(CMatrixDouble &xy,CMatrixDouble &wn,const int ns,const int nf,const int nc,const int ndeg);`
- Line 16370: `static double     CalcJ(const int nf,CMatrixDouble &st,CMatrixDouble &sw,double &w[],double &p,double &q);`
- Line 16371: `static void       Fishers(CMatrixDouble &xy,int npoints,const int nfeatures,const int nclasses,CMatrixDouble &st,CMatrixDouble &sw);`
- Line 16811: `static bool       TestGammaFunc(const bool silent);`
- Line 16863: `static bool       TestBdSVD(const bool silent);`
- Line 16866: `static void       FillIdentity(CMatrixDouble &a,const int n);`
- Line 16867: `static void       FillSparseDE(double &d[],double &e[],const int n,const double sparcity);`
- Line 16868: `static void       GetBdSVDError(double &d[],double &e[],const int n,const bool isupper,CMatrixDouble &u,CMatrixDouble &c,double &w[],CMatrixDouble &vt,double &materr,double &orterr,bool &wsorted);`
- Line 16869: `static void       TestBdSVDProblem(double &d[],double &e[],const int n,double &materr,double &orterr,bool &wsorted,bool &wfailed,int &failcount,int &succcount);`
- Line 17248: `static bool       TestSVD(const bool silent);`
- Line 17251: `static void       FillsParseA(CMatrixDouble &a,const int m,const int n,const double sparcity);`
- Line 17252: `static void       GetSVDError(CMatrixDouble &a,const int m,const int n,CMatrixDouble &u,double &w[],CMatrixDouble &vt,double &materr,double &orterr,bool &wsorted);`
- Line 17253: `static void       TestSVDProblem(CMatrixDouble &a,const int m,const int n,double &materr,double &orterr,double &othererr,bool &wsorted,bool &wfailed,int &failcount,int &succcount);`
- Line 17556: `static bool       TestLinReg(const bool silent);`
- Line 17557: `static void       GenerateRandomTask(const double xl,const double xr,const bool randomx,const double ymin,const double ymax,const double smin,const double smax,const int n,CMatrixDouble &xy,double &s[]);`
- Line 17558: `static void       GenerateTask(const double a,const double b,const double xl,const double xr,const bool randomx,const double smin,const double smax,const int n,CMatrixDouble &xy,double &s[]);`
- Line 17559: `static void       FillTaskWithY(const double a,const double b,const int n,CMatrixDouble &xy,double &s[]);`
- Line 17560: `static double     GenerateNormal(const double mean,const double sigma);`
- Line 17561: `static void       CalculateMV(double &x[],const int n,double &mean,double &means,double &stddev,double &stddevs);`
- Line 17562: `static void       UnsetLR(CLinearModel &lr);`
- Line 18595: `static bool       TestXBlas(const bool silent);`
- Line 18821: `static bool       TestDenseSolver(const bool silent);`
- Line 18824: `static bool       RMatrixCheckSolutionM(CMatrixDouble &xe,const int n,const int m,const double threshold,const int info,CDenseSolverReport &rep,CMatrixDouble &xs);`
- Line 18825: `static bool       RMatrixCheckSolution(CMatrixDouble &xe,const int n,const double threshold,const int info,CDenseSolverReport &rep,double &xs[]);`
- Line 18826: `static bool       RMatrixCheckSingularM(const int n,const int m,const int info,CDenseSolverReport &rep,CMatrixDouble &xs);`
- Line 18827: `static bool       RMatrixCheckSingular(const int n,const int info,CDenseSolverReport &rep,double &xs[]);`
- Line 18828: `static bool       CMatrixCheckSolutionM(CMatrixComplex &xe,const int n,const int m,const double threshold,const int info,CDenseSolverReport &rep,CMatrixComplex &xs);`
- Line 18829: `static bool       CMatrixCheckSolution(CMatrixComplex &xe,const int n,const double threshold,const int info,CDenseSolverReport &rep,complex &xs[]);`
- Line 18830: `static bool       CMatrixCheckSingularM(const int n,const int m,const int info,CDenseSolverReport &rep,CMatrixComplex &xs);`
- Line 18831: `static bool       CMatrixCheckSingular(const int n,const int info,CDenseSolverReport &rep,complex &xs[]);`
- Line 18832: `static void       RMatrixMakeACopy(CMatrixDouble &a,const int m,const int n,CMatrixDouble &b);`
- Line 18833: `static void       CMatrixMakeACopy(CMatrixComplex &a,const int m,const int n,CMatrixComplex &b);`
- Line 18834: `static void       RMatrixDropHalf(CMatrixDouble &a,const int n,const bool droplower);`
- Line 18835: `static void       CMatrixDropHalf(CMatrixComplex &a,const int n,const bool droplower);`
- Line 18836: `static void       TestRSolver(const int maxn,const int maxm,const int passcount,const double threshold,bool &rerrors,bool &rfserrors);`
- Line 18837: `static void       TestSPDSolver(const int maxn,const int maxm,const int passcount,const double threshold,bool &spderrors,bool &rfserrors);`
- Line 18838: `static void       TestCSolver(const int maxn,const int maxm,const int passcount,const double threshold,bool &cerrors,bool &rfserrors);`
- Line 18839: `static void       TestHPDSolver(const int maxn,const int maxm,const int passcount,const double threshold,bool &hpderrors,bool &rfserrors);`
- Line 18840: `static void       Unset2D(CMatrixDouble &x);`
- Line 18841: `static void       Unset1D(double &x[]);`
- Line 18842: `static void       CUnset2D(CMatrixComplex &x);`
- Line 18843: `static void       CUnset1D(complex &x[]);`
- Line 18844: `static void       UnsetRep(CDenseSolverReport &r);`
- Line 18845: `static void       UnsetLSRep(CDenseSolverLSReport &r);`
- Line 20776: `static bool TestLinMin(const bool silent)`
- Line 20795: `static bool       TestMinCG(const bool silent);`
- Line 20796: `static void       TestOther(bool &err);`
- Line 20799: `static void       TestFunc1(CMinCGState &state);`
- Line 20800: `static void       TestFunc2(CMinCGState &state);`
- Line 20801: `static void       TestFunc3(CMinCGState &state);`
- Line 20802: `static void       CalcIIP2(CMinCGState &state,const int n);`
- Line 20803: `static void       CalcLowRank(CMinCGState &state,const int n,const int vcnt,double &d[],CMatrixDouble &v,double &vd[],double &x0[]);`
- Line 20804: `static void       TestPreconditioning(bool &err);`
- Line 21976: `static bool       TestMinBLEIC(const bool silent);`
- Line 21979: `static void       CheckBounds(double &x[],double &bndl[],double &bndu[],const int n,bool &err);`
- Line 21980: `static void       CalcIIP2(CMinBLEICState &state,const int n,const int fk);`
- Line 21981: `static void       TestFeasibility(bool &feaserr,bool &converr,bool &interr);`
- Line 21982: `static void       TestOther(bool &err);`
- Line 21983: `static void       TestConv(bool &err);`
- Line 21984: `static void       TestPreconditioning(bool &err);`
- Line 21985: `static void       SetRandomPreconditioner(CMinBLEICState &state,const int n,const int preckind);`
- Line 23568: `static bool       TestMCPD(const bool silent);`
- Line 23571: `static void       TestSimple(bool &err);`
- Line 23572: `static void       TestEntryExit(bool &err);`
- Line 23573: `static void       TestEC(bool &err);`
- Line 23574: `static void       TestBC(bool &err);`
- Line 23575: `static void       TestLC(bool &err);`
- Line 23576: `static void       CreateEE(const int n,const int entrystate,const int exitstate,CMCPDState &s);`
- Line 24773: `static bool       TestFbls(const bool silent);`
- Line 24932: `static bool       TestMinLBFGS(const bool silent);`
- Line 24935: `static void       TestFunc1(CMinLBFGSState &state);`
- Line 24936: `static void       TestFunc2(CMinLBFGSState &state);`
- Line 24937: `static void       TestFunc3(CMinLBFGSState &state);`
- Line 24938: `static void       CalcIIP2(CMinLBFGSState &state,const int n);`
- Line 24939: `static void       TestPreconditioning(bool &err);`
- Line 24940: `static void       TestOther(bool &err);`
- Line 26096: `static bool       TestMLPTrain(const bool silent);`
- Line 26099: `static void       CreateNetwork(CMultilayerPerceptron &network,const int nkind,const double a1,const double a2,const int nin,const int nhid1,const int nhid2,const int nout);`
- Line 26100: `static void       UnsetNetwork(CMultilayerPerceptron &network);`
- Line 26101: `static void       TestInformational(const int nkind,const int nin,const int nhid1,const int nhid2,const int nout,const int passcount,bool &err);`
- Line 26102: `static void       TestProcessing(const int nkind,const int nin,const int nhid1,const int nhid2,const int nout,const int passcount,bool &err);`
- Line 26103: `static void       TestGradient(const int nkind,const int nin,const int nhid1,const int nhid2,const int nout,const int passcount,bool &err);`
- Line 26104: `static void       TestHessian(const int nkind,const int nin,const int nhid1,const int nhid2,const int nout,const int passcount,bool &err);`
- Line 27753: `static bool       TestMLPE(const bool silent);`
- Line 27756: `static bool       TestMLPTrainES(void);`
- Line 27757: `static bool       TestMLPTrainRegr(void);`
- Line 27758: `static bool       TestMLPXORRegr(void);`
- Line 27759: `static bool       TestMLPTrainClass(void);`
- Line 27760: `static bool       TestMLPXORCls(void);`
- Line 27761: `static bool       TestMLPZeroWeights(void);`
- Line 27762: `static bool       TestMLPRestarts(void);`
- Line 27763: `static bool       TestMLPTrainEns(void);`
- Line 27764: `static bool       TestMLPTrainEnsRegr(void);`
- Line 27765: `static bool       TestMLPTrainEnsCls(void);`
- Line 29099: `static bool       TestPCA(const bool silent);`
- Line 29102: `static void       CalculateMV(double &x[],const int n,double &mean,double &means,double &stddev,double &stddevs);`
- Line 29361: `static bool       TestODESolver(const bool silent);`
- Line 29364: `static void       Unset2D(CMatrixDouble &x);`
- Line 29365: `static void       Unset1D(double &x[]);`
- Line 29366: `static void       UnsetRep(CODESolverReport &rep);`
- Line 29568: `static bool       TestFFT(const bool silent);`
- Line 29571: `static void       RefFFTC1D(complex &a[],const int n);`
- Line 29572: `static void       RefFFTC1DInv(complex &a[],const int n);`
- Line 29573: `static void       RefInternalCFFT(double &a[],const int nn,const bool inversefft);`
- Line 29574: `static void       RefInternalRFFT(double &a[],const int nn,complex &f[]);`
- Line 29972: `static bool       TestConv(const bool silent);`
- Line 29975: `static void       RefConvC1D(complex &a[],const int m,complex &b[],const int n,complex &r[]);`
- Line 29976: `static void       RefConvC1DCircular(complex &a[],const int m,complex &b[],const int n,complex &r[]);`
- Line 29977: `static void       RefConvR1D(double &a[],const int m,double &b[],const int n,double &r[]);`
- Line 29978: `static void       RefConvR1DCircular(double &a[],const int m,double &b[],const int n,double &r[]);`
- Line 30368: `static bool       TestCorr(const bool silent);`
- Line 30371: `static void       RefCorrC1D(complex &signal[],const int n,complex &pattern[],const int m,complex &r[]);`
- Line 30372: `static void       RefCorrC1DCircular(complex &signal[],const int n,complex &pattern[],const int m,complex &r[]);`
- Line 30373: `static void       RefCorrR1D(double &signal[],const int n,double &pattern[],const int m,double &r[]);`
- Line 30374: `static void       RefCorrR1DCircular(double &signal[],const int n,double &pattern[],const int m,double &r[]);`
- Line 30375: `static void       RefConvC1D(complex &a[],const int m,complex &b[],const int n,complex &r[]);`
- Line 30376: `static void       RefConvC1DCircular(complex &a[],const int m,complex &b[],const int n,complex &r[]);`
- Line 30377: `static void       RefConvR1D(double &a[],const int m,double &b[],const int n,double &r[]);`
- Line 30378: `static void       RefConvR1DCircular(double &a[],const int m,double &b[],const int n,double &r[]);`
- Line 30757: `static bool       TestFHT(const bool silent);`
- Line 30760: `static void       RefFHTR1D(double &a[],const int n);`
- Line 30761: `static void       RefFHTR1DInv(double &a[],const int n);`
- Line 30914: `static bool       TestGQ(const bool silent);`
- Line 30917: `static double     MapKind(const int k);`
- Line 30918: `static void       BuildGaussLegendreQuadrature(const int n,double &x[],double &w[]);`
- Line 30919: `static void       BuildGaussJacobiQuadrature(const int n,const double alpha,const double beta,double &x[],double &w[]);`
- Line 30920: `static void       BuildGaussLaguerreQuadrature(const int n,const double alpha,double &x[],double &w[]);`
- Line 30921: `static void       BuildGaussHermiteQuadrature(const int n,double &x[],double &w[]);`
- Line 31778: `static bool       TestGKQ(const bool silent);`
- Line 31781: `static double     MapKind(const int k);`
- Line 31994: `static bool       TestAutoGK(const bool silent);`
- Line 32225: `static bool       TestIDWInt(const bool silent);`
- Line 32228: `static void       TestContinuity(CIDWModel &model,int nx,int ny,CRowDouble &x0,CRowDouble &x1,int nsteps,int d,bool &err);`
- Line 32229: `static void       TestCommon(bool &err);`
- Line 32230: `static void       TestMSTAB(bool &err);`
- Line 33056: `static bool       TestRatInt(const bool silent);`
- Line 33059: `static void       PolDiff2(double &x[],double &cf[],int n,double t,double &p,double &dp,double &d2p);`
- Line 33060: `static void       BRCunSet(CBarycentricInterpolant &b);`
- Line 33061: `static bool       Is1DSolution(const int n,double &y[],double &w[],double c);`
- Line 33642: `static bool       TestPolInt(const bool silent);`
- Line 33645: `static double     InternalPolInt(double &x[],double &cf[],int n,const double t);`
- Line 33646: `static void       BRCunSet(CBarycentricInterpolant &b);`
- Line 34023: `static bool       TestSpline1D(const bool silent);`
- Line 34026: `static void       LConst(const double a,const double b,CSpline1DInterpolant &c,const double lstep,double &l0,double &l1,double &l2);`
- Line 34027: `static bool       TestUnpack(CSpline1DInterpolant &c,double &x[]);`
- Line 34028: `static void       UnsetSpline1D(CSpline1DInterpolant &c);`
- Line 34029: `static void       Unset1D(double &x[]);`
- Line 34030: `static bool       Is1DSolution(const int n,double &y[],double &w[],const double c);`
- Line 35038: `static bool       TestMinLM(const bool silent);`
- Line 35041: `static void       TestU(bool &errorflag,bool &statefieldsconsistencyflag);`
- Line 35042: `static void       TestBC(bool &errorflag);`
- Line 35043: `static void       TestLC(bool &errorflag);`
- Line 35044: `static void       TestOther(bool &errorflag,bool &statefieldsconsistencyflag);`
- Line 35045: `static void       TestOptGuard(bool &waserrors);`
- Line 35046: `static bool       RKindVSStateCheck(int rkind,CMinLMState &state);`
- Line 35047: `static void       AXMB(CMinLMState &state,CMatrixDouble &a,CRowDouble &b,int n);`
- Line 35048: `static void       TryReproduceFixedBugs(bool &err);`
- Line 35049: `static void       TestFunc1(int n,int m,CMatrixDouble &c,CRowDouble &x,double &f,bool needf,CRowDouble &fi,bool needfi,CMatrixDouble &jac,bool needjac);`
- Line 36801: `static bool       TestLSFit(const bool silent);`
- Line 36804: `static void       TestPolynomialFitting(bool &fiterrors);`
- Line 36805: `static void       TestRationalFitting(bool &fiterrors);`
- Line 36806: `static void       TestSplineFitting(bool &fiterrors);`
- Line 36807: `static void       TestGeneralFitting(bool &llserrors,bool &nlserrors);`
- Line 36808: `static bool       IsGLSSolution(const int n,const int m,const int k,double &y[],double &w[],CMatrixDouble &fmatrix,CMatrixDouble &cmatrix,double &cc[]);`
- Line 36809: `static double     GetGLSError(const int n,const int m,double &y[],double &w[],CMatrixDouble &fmatrix,double &c[]);`
- Line 36810: `static void       FitLinearNonlinear(const int m,const int deravailable,CMatrixDouble &xy,CLSFitState &state,bool &nlserrors);`
- Line 38794: `static bool       TestPSpline(const bool silent);`
- Line 38797: `static void       UnsetP2(CPSpline2Interpolant &p);`
- Line 38798: `static void       UnsetP3(CPSpline3Interpolant &p);`
- Line 38799: `static void       Unset1D(double &x[]);`
- Line 39328: `static bool       TestSpline2D(const bool silent);`
- Line 39329: `static void       LConst(CSpline2DInterpolant &c,double &lx[],double &ly[],const int m,const int n,const double lstep,double &lc,double &lcx,double &lcy,double &lcxy);`
- Line 39330: `static void       TwodNumder(CSpline2DInterpolant &c,const double x,const double y,const double h,double &f,double &fx,double &fy,double &fxy);`
- Line 39331: `static bool       TestUnpack(CSpline2DInterpolant &c,double &lx[],double &ly[]);`
- Line 39332: `static bool       TestLinTrans(CSpline2DInterpolant &c,const double ax,const double bx,const double ay,const double by);`
- Line 39333: `static void       UnsetSpline2D(CSpline2DInterpolant &c);`
- Line 40027: `static bool       TestSpdGEVD(const bool silent);`
- Line 40270: `static bool       TestInverseUpdate(const bool silent);`
- Line 40273: `static void       MakeACopy(CMatrixDouble &a,const int m,const int n,CMatrixDouble &b);`
- Line 40274: `static void       MatLU(CMatrixDouble &a,const int m,const int n,int &pivots[]);`
- Line 40275: `static void       GenerateRandomOrthogonalMatrix(CMatrixDouble &a0,const int n);`
- Line 40276: `static void       GenerateRandomMatrixCond(CMatrixDouble &a0,const int n,const double c);`
- Line 40277: `static bool       InvMatTr(CMatrixDouble &a,const int n,const bool isupper,const bool isunittriangular);`
- Line 40278: `static bool       InvMatLU(CMatrixDouble &a,int &pivots[],const int n);`
- Line 40279: `static bool       InvMat(CMatrixDouble &a,const int n);`
- Line 40280: `static double     MatrixDiff(CMatrixDouble &a,CMatrixDouble &b,const int m,const int n);`
- Line 40281: `static bool       UpdAndInv(CMatrixDouble &a,double &u[],double &v[],const int n);`
- Line 40924: `static bool       TestSchur(const bool silent);`
- Line 40927: `static void       FillsParseA(CMatrixDouble &a,const int n,const double sparcity);`
- Line 40928: `static void       TestSchurProblem(CMatrixDouble &a,const int n,double &materr,double &orterr,bool &errstruct,bool &wfailed);`
- Line 41153: `static bool       TestNlEq(const bool silent);`
- Line 41156: `static void       TestFuncHBM(CNlEqState &state);`
- Line 41157: `static void       TestFuncHB1(CNlEqState &state);`
- Line 41158: `static void       TestFuncSHBM(CNlEqState &state);`
- Line 41585: `static bool       TestChebyshev(const bool silent);`
- Line 41789: `static bool       TestHermite(const bool silent);`
- Line 41917: `static bool       TestLaguerre(const bool silent);`
- Line 42051: `static bool       TestLegendre(const bool silent);`
- Line 42213: `static void       Rec4SerializationAlloc(CSerializer &s,CRec4Serialization &v);`
- Line 42214: `static void       Rec4SerializationSerialize(CSerializer &s,CRec4Serialization &v);`
- Line 42215: `static void       Rec4SerializationUnserialize(CSerializer &s,CRec4Serialization &v);`
- Line 42216: `static bool       TestAlglibBasics(const bool silent);`
- Line 42219: `static bool       TestComplexArithmetics(const bool silent);`
- Line 42220: `static bool       TestIEEESpecial(const bool silent);`
- Line 42221: `static bool       TestSwapFunctions(const bool silent);`
- Line 42222: `static bool       TestSerializationFunctions(const bool silent);`
- Line 43113: `static const int  m_maxtype;`
- Line 43115: `static bool       TestSparse(bool silent);`
- Line 43116: `static bool       SKSTest(void);`
- Line 43117: `static void       CRSTest(bool errorflag);`
- Line 43118: `static void       TestSerialize(bool errorflag);`
- Line 43119: `static bool       BasicFuncTest(void);`
- Line 43120: `static bool       TestLevel2Unsymmetric(void);`
- Line 43121: `static bool       TestLevel2Triangular(void);`
- Line 43122: `static bool       TestLevel3Unsymmetric(void);`
- Line 43123: `static bool       TestLevel2Symmetric(void);`
- Line 43124: `static bool       TestLevel3Symmetric(void);`
- Line 43125: `static bool       TestSymmetricPerm(void);`
- Line 43126: `static bool       BasicFuncRandomTest(void);`
- Line 43127: `static bool       LinearFunctionsTest(void);`
- Line 43128: `static bool       LinearFunctionSSTest(void);`
- Line 43129: `static bool       LinearFunctionSMMTest(void);`
- Line 43130: `static bool       LinearFunctionsSMMTest(void);`
- Line 43131: `static bool       BasicCopyFuncTest(bool silent);`
- Line 43132: `static bool       CopyFuncTest(bool silent);`
- Line 43135: `static void       InitGenerator(int m,int n,int matkind,int triangle,CSparseGenerator &g);`
- Line 43136: `static bool       GenerateNext(CSparseGenerator &g,CMatrixDouble &da,CSparseMatrix &sa);`
- Line 43137: `static void       CreateRandom(int m,int n,int pkind,int ckind,int p0,int p1,CMatrixDouble &da,CSparseMatrix &sa);`
- Line 43138: `static bool       EnumerateTest(void);`
- Line 43139: `static bool       RewriteExistingTest(void);`
- Line 43140: `static void       TestGetRow(bool &err);`
- Line 43141: `static bool       TestConvertSM(void);`
- Line 43142: `static bool       TestGCMatrixType(void);`
- Line 46339: `static bool       TestAblasF(bool silent);`
- Line 46340: `static double     RefRDotV(int n,CRowDouble &x,CRowDouble &y);`
- Line 46341: `static double     RefRDotVR(int n,CRowDouble &x,CMatrixDouble &a,int i);`
- Line 46342: `static double     RefRDotRR(int n,CMatrixDouble &a,int ia,CMatrixDouble &b,int ib);`
- Line 46343: `static double     RefRDotV2(int n,CRowDouble &x);`
- Line 46344: `static void       RefRAddV(int n,double alpha,CRowDouble &y,CRowDouble &x);`
- Line 46345: `static void       RefRAddVX(int n,double alpha,CRowDouble &y,int offsy,CRowDouble &x,int offsx);`
- Line 46346: `static void       RefRAddVC(int n,double alpha,CRowDouble &y,CMatrixDouble &x,int colidx);`
- Line 46347: `static void       RefRAddVR(int n,double alpha,CRowDouble &y,CMatrixDouble &x,int rowidx);`
- Line 46348: `static void       RefRAddRV(int n,double alpha,CMatrixDouble &y,int ridx,CRowDouble &x);`
- Line 46349: `static void       RefRAddRR(int n,double alpha,CMatrixDouble &y,int ridxsrc,CMatrixDouble &x,int ridxdst);`
- Line 46350: `static void       RefRSetV(int n,double v,CRowDouble &x);`
- Line 46351: `static void       RefRSetVX(int n,double v,CRowDouble &x,int offsx);`
- Line 46352: `static void       RefISetV(int n,int v,CRowInt &x);`
- Line 46353: `static void       RefBSetV(int n,bool v,bool &x[]);`
- Line 46354: `static void       RefRSetM(int m,int n,double v,CMatrixDouble &a);`
- Line 46355: `static void       RefRSetR(int n,double v,CMatrixDouble &a,int i);`
- Line 46356: `static void       RefRSetC(int n,double v,CMatrixDouble &a,int j);`
- Line 46357: `static void       RefRCopyV(int n,CRowDouble &x,CRowDouble &y);`
- Line 46358: `static void       RefBCopyV(int n,bool &x[],bool &y[]);`
- Line 46359: `static void       RefRCopyVX(int n,CRowDouble &x,int offsx,CRowDouble &y,int offsy);`
- Line 46360: `static void       RefICopyV(int n,CRowInt &x,CRowInt &y);`
- Line 46361: `static void       RefICopyVX(int n,CRowInt &x,int offsx,CRowInt &y,int offsy);`
- Line 46362: `static void       RefRCopyVR(int n,CRowDouble &x,CMatrixDouble &a,int i);`
- Line 46363: `static void       RefRCopyRV(int n,CMatrixDouble &a,int i,CRowDouble &x);`
- Line 46364: `static void       RefRCopyRR(int n,CMatrixDouble &a,int i,CMatrixDouble &b,int k);`
- Line 46365: `static void       RefRCopyVC(int n,CRowDouble &x,CMatrixDouble &a,int j);`
- Line 46366: `static void       RefRCopyCV(int n,CMatrixDouble &a,int j,CRowDouble &x);`
- Line 46367: `static void       RefRCopyMulV(int n,double v,CRowDouble &x,CRowDouble &y);`
- Line 46368: `static void       RefRCopyMulVR(int n,double v,CRowDouble &x,CMatrixDouble &y,int ridx);`
- Line 46369: `static void       RefRCopyMulVC(int n,double v,CRowDouble &x,CMatrixDouble &y,int cidx);`
- Line 46370: `static void       RefRMulV(int n,double v,CRowDouble &x);`
- Line 46371: `static void       RefRMulR(int n,double v,CMatrixDouble &x,int rowidx);`
- Line 46372: `static void       RefRSqrtV(int n,CRowDouble &x);`
- Line 46373: `static void       RefRSqrtR(int n,CMatrixDouble &x,int rowidx);`
- Line 46374: `static void       RefRMulVX(int n,double v,CRowDouble &x,int offsx);`
- Line 46375: `static void       RefRMergeMulV(int n,CRowDouble &y,CRowDouble &x);`
- Line 46376: `static void       RefRMergeMulVR(int n,CRowDouble &y,CMatrixDouble &x,int rowidx);`
- Line 46377: `static void       RefRMergeMulRV(int n,CMatrixDouble &y,int rowidx,CRowDouble &x);`
- Line 46378: `static void       RefRMergeDivV(int n,CRowDouble &y,CRowDouble &x);`
- Line 46379: `static void       RefRMergeDivVR(int n,CRowDouble &y,CMatrixDouble &x,int rowidx);`
- Line 46380: `static void       RefRMergeDivRV(int n,CMatrixDouble &y,int rowidx,CRowDouble &x);`
- Line 46381: `static void       RefRMergeMaxV(int n,CRowDouble &y,CRowDouble &x);`
- Line 46382: `static void       RefRMergeMaxVR(int n,CRowDouble &y,CMatrixDouble &x,int rowidx);`
- Line 46383: `static void       RefRMergeMaxRV(int n,CMatrixDouble &y,int rowidx,CRowDouble &x);`
- Line 46384: `static void       RefRMergeMinV(int n,CRowDouble &y,CRowDouble &x);`
- Line 46385: `static void       RefRMergeMinVR(int n,CRowDouble &y,CMatrixDouble &x,int rowidx);`
- Line 46386: `static void       RefRMergeMinRV(int n,CMatrixDouble &y,int rowidx,CRowDouble &x);`
- Line 46387: `static double     RefRMaxV(int n,CRowDouble &x);`
- Line 46388: `static double     RefRMaxAbsV(int n,CRowDouble &x);`
- Line 46389: `static double     RefRMaxR(int n,CMatrixDouble &x,int rowidx);`
- Line 46390: `static double     RefRMaxAbsR(int n,CMatrixDouble &x,int rowidx);`
- Line 46391: `static void       RefRGemVX(int m,int n,double alpha,CMatrixDouble &a,int ia,int ja,int opa,CRowDouble &x,int ix,double beta,CRowDouble &y,int iy);`
- Line 46392: `static void       RefTrsVX(int n,CMatrixDouble &a,int ia,int ja,bool isupper,bool isunit,int optype,CRowDouble &x,int ix);`
- Line 46395: `static bool       TestXDot(int maxn,double tol);`
- Line 46396: `static bool       TestXSet(int maxn,double tol);`
- Line 46397: `static bool       TestXAdd(int maxn,double tol);`
- Line 46398: `static bool       TestXMulAdd(int maxn,double tol);`
- Line 46399: `static bool       TestXMul(int maxn,double tol);`
- Line 46400: `static bool       TestXSqrt(int maxn,double tol);`
- Line 46401: `static bool       TestXMax(int maxn,double tol);`
- Line 46402: `static bool       TestXMerge(int maxn,double tol);`
- Line 46403: `static bool       TestXCopy(int maxn,double tol);`
- Line 46404: `static bool       TestXGemV(int maxn,double tol);`
- Line 46405: `static bool       TestXGer(int maxn,double tol);`
- Line 46406: `static bool       TestXTrsV(int maxn,double tol);`
- Line 46407: `static void       InitPlayground(int minlen,int iseed,CAblasFPlayground &s);`
- Line 46408: `static double     ComparePlaygrounds(CAblasFPlayground &s0,CAblasFPlayground &s1);`
- Line 46409: `static int        PseudoRandomInit1(CRowDouble &x,int iseed);`
- Line 46410: `static int        PseudoRandomInit1I(CRowInt &x,int iseed);`
- Line 46411: `static int        PseudoRandomInit1B(bool &x[],int iseed);`
- Line 46412: `static int        PseudoRandomInit2(CMatrixDouble &x,int iseed);`
- Line 46413: `static double     rmx3(double r0,double r1,double r2);`
- Line 46414: `static double     rcmp1(CRowDouble &x,CRowDouble &y);`
- Line 46415: `static double     icmp1(CRowInt &x,CRowInt &y);`
- Line 46416: `static double     bcmp1(bool &x[],bool &y[]);`
- Line 46417: `static double     rcmp2(CMatrixDouble &x,CMatrixDouble &y);`
- Line 46418: `static void       RefRMulAddV(int n,CRowDouble &y,CRowDouble &z,CRowDouble &x);`
- Line 46419: `static void       RefRNegMulAddV(int n,CRowDouble &y,CRowDouble &z,CRowDouble &x);`
- Line 46420: `static void       RefRCopyMulAddV(int n,CRowDouble &y,CRowDouble &z,CRowDouble &x,CRowDouble &r);`
- Line 46421: `static void       RefRCopyNegMulAddV(int n,CRowDouble &y,CRowDouble &z,CRowDouble &x,CRowDouble &r);`
- Line 46422: `static void       RefGerX(int m,int n,CMatrixDouble &a,int ia,int ja,double alpha,CRowDouble &u,int iu,CRowDouble &v,int iv);`
- Line 48175: `static bool       TestPolynomialSolver(bool silent);`
- Line 48274: `static bool       TestDirectSparseSolvers(bool silent);`
- Line 48277: `static void       TestSKS(bool &errorflag);`
- Line 48278: `static void       TestCholesky(bool &errorflag);`
- Line 48279: `static void       TestGen(bool &errorflag);`
- Line 48586: `static bool              TestIterativeSparse(bool silent);`
- Line 48589: `static void       TestGMRES(int maxn,bool &err);`
- Line 48961: `static const double m_e0;`
- Line 48962: `static const double m_maxcond;`
- Line 48964: `static bool       TestLinCG(bool silent);`
- Line 48967: `static bool       ComplexTest(bool silent);`
- Line 48968: `static bool       ComplexRes(bool silent);`
- Line 48969: `static bool       BasicTestX(bool silent);`
- Line 48970: `static bool       TestRCorrectness(bool silent);`
- Line 48971: `static bool       BasicTestIters(bool silent);`
- Line 48972: `static bool       KrylovSubspaceTest(bool silent);`
- Line 48973: `static bool       SparseTest(bool silent);`
- Line 48974: `static bool       PrecondTest(bool silent);`
- Line 48975: `static void       GramShmidtOrtnorm(CMatrixDouble &a,int n,int k,double eps,CMatrixDouble &b,int &k2);`
- Line 48976: `static bool       FromBasis(CRowDouble &x,CMatrixDouble  &basis,int n,int k,double eps);`
- Line 50324: `static bool       TestNormEstimator(bool silent);`
- Line 50483: `static const double m_e0;`
- Line 50484: `static const double m_tolort;`
- Line 50485: `static const double m_emergencye0;`
- Line 50487: `static bool       TestLinLSQR(bool silent);`
- Line 50490: `static bool       SVDTest(bool silent);`
- Line 50491: `static bool       MWCRankSVDTest(bool silent);`
- Line 50492: `static bool       MWICRankSVDTest(bool silent);`
- Line 50493: `static bool       BiDiagonalTest(bool silent);`
- Line 50494: `static bool       ZeroMatrixTest(bool silent);`
- Line 50495: `static bool       ReportCorrectnessTest(bool silent);`
- Line 50496: `static bool       StopPingCriteriaTest(bool silent);`
- Line 50497: `static bool       AnalyticTest(bool silent);`
- Line 50498: `static void       TestTerminationRequests(bool &err);`
- Line 50499: `static bool       IsItGoodSolution(CMatrixDouble &a,CRowDouble &b,int m,int n,double lambdav,CRowDouble &x,double epserr,double epsort);`
- Line 50500: `static bool       PreconditionerTest(void);`
- Line 51959: `static bool       TestOptserv(bool silent);`
- Line 51962: `static void       TestPrec(bool &waserrors);`
- Line 52264: `static bool       TestCQModels(bool silent);`
- Line 52915: `static bool       TestSNNLS(bool silent);`
- Line 53264: `static bool       TestSActiveSets(bool silent);`
- Line 53267: `static void       CTestSActiveSetsUnit::TestSpecProperties(bool &err);`
- Line 53483: `static bool       TestMinQP(bool silent);`
- Line 53484: `static bool       SimpleTest(void);`
- Line 53485: `static bool       FuncTest1(void);`
- Line 53486: `static bool       FuncTest2(void);`
- Line 53487: `static bool       ConsoleTest(void);`
- Line 53488: `static bool       QuickQPTests(void);`
- Line 53489: `static bool       BLEICTests(void);`
- Line 53492: `static void       BCQPTest(bool &waserrors);`
- Line 53493: `static bool       ECQPTest(void);`
- Line 53494: `static void       ICQPTest(bool &err);`
- Line 53495: `static void       GeneralLCQPTest(bool &errorflag);`
- Line 53496: `static bool       SpecialICQPTests(void);`
- Line 53497: `static void       DenseAULTests(bool &errorflag);`
- Line 53498: `static void       IPMTests(bool &errorflag);`
- Line 53499: `static void       SpecTests(bool &errorflag);`
- Line 53500: `static double     ProjectedAntiGradNorm(int n,CRowDouble &x,CRowDouble &g,CRowDouble &bndl,CRowDouble &bndu);`
- Line 53501: `static void       TestBCGradAndFeasibility(CMatrixDouble &a,CRowDouble &b,CRowDouble &bndl,CRowDouble &bndu,int n,CRowDouble &x,double eps,bool &errorflag);`
- Line 53502: `static int        SetRandomAlgoAllModern(CMinQPState &s,double &bctol,double &lctol);`
- Line 53503: `static void       SetRandomAlgoNonConvex(CMinQPState &s);`
- Line 53504: `static void       SetRandomAlgoSemiDefinite(CMinQPState &s,double &bctol,double &lctol);`
- Line 53505: `static void       SetRandomAlgoBC(CMinQPState &s);`
- Line 53506: `static void       SetRandomAlgoConvexLC(CMinQPState &s);`
- Line 53507: `static void       SetRandomAlgoNonConvexLC(CMinQPState &s);`
- Line 53508: `static void       DenseToSparse(CMatrixDouble &a,int n,CSparseMatrix &s);`
- Line 53509: `static void       RandomlySplitLC(CMatrixDouble &rawc,CRowInt &rawct,int rawccnt,int n,CSparseMatrix &sparsec,CRowInt &sparsect,int &sparseccnt,CMatrixDouble &densec,CRowInt &densect,int &denseccnt,CHighQualityRandState &rs);`
- Line 53510: `static void       RandomlySplitAndSetLCLegacy(CMatrixDouble &rawc,CRowInt &rawct,int rawccnt,int n,CMinQPState &state,CHighQualityRandState &rs);`
- Line 53511: `static void       RandomlySplitAndSetLC2(CMatrixDouble &rawc,CRowDouble &rawcl,CRowDouble &rawcu,int rawccnt,int n,CMinQPState &state,CHighQualityRandState &rs);`
- Line 53512: `static void       RandomlySelectConvertAndSetQuadraticTerm(CMatrixDouble &a,int n,CMinQPState &state,CHighQualityRandState &rs);`
- Line 53513: `static double     GetConstraintRCond(CMatrixDouble &c,int k,int n);`
- Line 53514: `static double     QuadraticTarget(CMatrixDouble &a,CRowDouble &b,int n,CRowDouble &x);`
- Line 61112: `static const int  m_solverscount;`
- Line 61114: `static bool       TestMinLP(bool silent);`
- Line 61117: `static void       BasicTests(bool &err);`
- Line 61118: `static void       SingleCallTests(bool &err);`
- Line 61119: `static void       ValidateSolution(CRowDouble &c,CRowDouble &bndl,CRowDouble &bndu,int n,CMatrixDouble &a,CRowDouble &al,CRowDouble &au,int m,CRowDouble &xcand,CMinLPReport &rep,int solvertype,double &errprim,double &errdual,double &errslack);`
- Line 61120: `static void       GenerateLPProblem(CHighQualityRandState &rs,int n,CRowDouble &c,CRowDouble &bndl,CRowDouble &bndu,CMatrixDouble &a,CRowDouble &al,CRowDouble &au,int &m);`
- Line 61121: `static void       GenerateUnboundedLPProblem(CHighQualityRandState &rs,int n,CRowDouble &c,CRowDouble &bndl,CRowDouble &bndu,CMatrixDouble &a,CRowDouble &al,CRowDouble &au,int &m);`
- Line 61122: `static void       GenerateInfeasibleLPProblem(CHighQualityRandState &rs,int n,CRowDouble &c,CRowDouble &bndl,CRowDouble &bndu,CMatrixDouble &a,CRowDouble &al,CRowDouble &au,int &m);`
- Line 61123: `static void       GenerateCABXD(CHighQualityRandState &rs,int n,int m,CRowDouble &c,CMatrixDouble &a,CRowDouble &xx,CRowDouble &d,CRowInt &basicnonbasic);`
- Line 61124: `static void       GenerateBounds(CHighQualityRandState &rs,int n,int m,CRowDouble &xx,CRowDouble &d,CRowInt &basicnonbasic,CRowDouble &bndl,CRowDouble &bndu,CRowDouble &al,CRowDouble &au);`
- Line 61125: `static void       ModifyAndSendConstraintsTo(int n,CMatrixDouble &a,CRowDouble &al,CRowDouble &au,int m,CHighQualityRandState &rs,CMinLPState &state);`
- Line 61126: `static void       SelectRandomSolver(CMinLPState &state);`
- Line 61127: `static void       SelectSolver(CMinLPState &state,int st);`
- Line 61128: `static void       ShiftFromZero(CRowDouble &c,int n,double s);`
- Line 62703: `static const int  m_maxsolvertype;`
- Line 62704: `static const int  m_maxoptguardlevel;`
- Line 62706: `static bool       CTestMinNLCUnit::TestMinNLC(bool silent);`
- Line 62709: `static void       TestBC(bool &waserrors);`
- Line 62710: `static void       TestLC(bool &waserrors);`
- Line 62711: `static void       TestNLC(bool &waserrors);`
- Line 62712: `static void       TestOther(bool &waserrors);`
- Line 62713: `static void       TestOptGuard(bool &waserrors);`
- Line 62714: `static void       TestBugs(bool &waserrors);`
- Line 62715: `static void       TestOptGuardC1Test0ReportForTask0(bool &err,COptGuardNonC1Test0Report &rep,CMatrixDouble &a,int n);`
- Line 62716: `static void       TestOptGuardC1Test1ReportForTask0(bool &err,COptGuardNonC1Test1Report &rep,CMatrixDouble &a,int n);`
- Line 62717: `static void       TestOptGuardC1Test0ReportForTask1(bool &err,COptGuardNonC1Test0Report &rep,CMatrixDouble &a,int n,int goodidx);`
- Line 62718: `static void       TestOptGuardC1Test1ReportForTask1(bool &err,COptGuardNonC1Test1Report &rep,CMatrixDouble &a,int n,int goodidx);`
- Line 67541: `//--- * last time solve same problem, but with default settings`
- Line 67991: `static const double m_scalingtesttol;`
- Line 67992: `static const int  m_scalingtestcnt;`
- Line 67994: `static bool              TestMinNS(bool silent);`
- Line 67997: `static void       BasicTest0UC(bool &errors);`
- Line 67998: `static void       BasicTest1UC(bool &errors);`
- Line 67999: `static void       BasicTest0BC(bool &errors);`
- Line 68000: `static void       BasicTest1BC(bool &errors);`
- Line 68001: `static void       BasicTest0LC(bool &errors);`
- Line 68002: `static void       BasicTest1LC(bool &errors);`
- Line 68003: `static void       BasicTest0NLC(bool &errors);`
- Line 68004: `static void       TestUC(bool &primaryerrors,bool &othererrors);`
- Line 68005: `static void       TestBC(bool &primaryerrors,bool &othererrors);`
- Line 68006: `static void       TestLC(bool &primaryerrors,bool &othererrors);`
- Line 68007: `static void       TestNLC(bool &primaryerrors,bool &othererrors);`
- Line 68008: `static void       TestOther(bool &othererrors);`
- Line 69970: `static const int  m_maxoptguardlevel;`
- Line 69972: `static bool       TestMinBC(bool silent);`
- Line 69975: `static void       CalcIIP2(CMinBCState &state,int n,int fk);`
- Line 69976: `static void       TestFeasibility(bool &feaserr,bool &converr,bool &interr);`
- Line 69977: `static void       TestOther(bool &err);`
- Line 69978: `static void       TestPreconditioning(bool &err);`
- Line 69979: `static void       TestOptGuard(bool &waserrors);`
- Line 69980: `static void       SetRandomPreconditioner(CMinBCState &state,int n,int preckind);`
- Line 69981: `static void       TestOptGuardC1Test0ReportForTask0(bool &err,COptGuardNonC1Test0Report &rep,CMatrixDouble &a,int n);`
- Line 69982: `static void       TestOptGuardC1Test1ReportForTask0(bool &err,COptGuardNonC1Test1Report &rep,CMatrixDouble &a,int n);`
- Line 71808: `static bool       TestNormalDistr(bool silent);`
- Line 71811: `static void       TestNormal(bool &errorflag);`
- Line 71812: `static void       TestBVN(bool &errorflag);`
- Line 72001: `static bool       TestWSR(bool silent);`
- Line 72078: `static bool       TestMannWhitneyU(bool silent);`
- Line 72235: `static bool       TestSTest(bool silent);`
- Line 72297: `static bool       TestStudentTests(bool silent);`
- Line 72554: `static bool       TestFitSphere(bool silent);`
- Line 72557: `static void       TestSphereFittingLS(bool &err);`
- Line 72558: `static void       TestSphereFittingNS(bool &err);`
- Line 72559: `static void       TestSphereFittingVosswinkel2(bool &err);`
- Line 72560: `static void       CalcRadII(CMatrixDouble &xy,int npoints,int nx,CRowDouble &cx,double &rlo,double &rhi);`
- Line 72561: `static void       CalcLSError(CMatrixDouble &xy,int npoints,int nx,CRowDouble &cx,double &err);`
- Line 72562: `static void       AddValue(CMatrixDouble &xy,int &cnt,double v);`
- Line 73037: `static bool       TestSpline3D(bool silence);`
- Line 73040: `static bool       BasicTest(void);`
- Line 73041: `static bool       TestUnpack(void);`
- Line 73042: `static bool       TestLinTrans(void);`
- Line 73043: `static bool       TestTrilinearreSample(void);`
- Line 73044: `static void       BuildRndGrid(bool isvect,bool reorder,int &n,int &m,int &l,int &d,CRowDouble &x,CRowDouble &y,CRowDouble &z,CRowDouble &f);`
- Line 73625: `static const int  m_algorithmscnt;`
- Line 73626: `static const int  m_xrbfalgocnt;`
- Line 73627: `static const int  m_xrbfc1algocnt;`
- Line 73628: `static const int  m_xrbfsmoothingalgocnt;`
- Line 73629: `static const double m_tol;`
- Line 73630: `static const int  m_mxits;`
- Line 73631: `static const double m_heps;`
- Line 73633: `static bool       TestRBF(bool silent);`
- Line 73634: `static bool       SqrDegMatrixRBFTest(bool silent);`
- Line 73635: `static bool       BasicMultilayErRBF1DTest(void);`
- Line 73638: `static bool       SpecialTest(void);`
- Line 73639: `static bool       BasicRBFTest(void);`
- Line 73640: `static bool       IrregularRBFTest(void);`
- Line 73641: `static bool       LinearityModelRBFTest(void);`
- Line 73642: `static bool       SerializationTest(void);`
- Line 73643: `static bool       SearcherR(const CMatrixDouble &y0,const CMatrixDouble &y1,int n,int ny,int errtype,const CRowDouble &b1,const CRowDouble &delta);`
- Line 73644: `static bool       BasicMultilayerRBFTest(void);`
- Line 73645: `static void       GridCalc23Test(bool &errorflag);`
- Line 73646: `static bool       BasicXRBFTest(void);`
- Line 73647: `static bool       ScaledXRBFTest(void);`
- Line 73648: `static bool       GridXRBFTest(void);`
- Line 73649: `static bool       BasicHRBFTest(void);`
- Line 73650: `static bool       ScaleHRBFTtest(void);`
- Line 73651: `static bool       SpecHRBFTest(void);`
- Line 73652: `static bool       GridHRBFTest(void);`
- Line 73653: `static void       GradTest(bool &err);`
- Line 73654: `static void       GenerateNearlyRegularGrid(int n,int nx,int ny,CHighQualityRandState &rs,CMatrixDouble &xy,double &meanseparation);`
- Line 73655: `static void       GenerateGoodRandomGrid(int n,int nx,int ny,CHighQualityRandState &rs,CMatrixDouble &xy,double &meanseparation);`
- Line 73656: `static void       GenerateSeparatedWithInbox(CMatrixDouble &xy,int n,int nx,double mindist,CHighQualityRandState &rs,CRowDouble &x);`
- Line 73657: `static void       SetAlgorithm(CRBFModel &s,int n,int nx,int ny,bool hasscale,int algoidx,double meanpointsseparation,bool &hasgradientatnodes,bool &hashessianatnodes);`
- Line 73658: `static void       SetXRBFAlgorithmExact(CRBFModel &s,int algoidx,double meanpointsseparation);`
- Line 73659: `static void       SetXRBFAlgorithmSmoothing(CRBFModel &s,int algoidx,double lambdav,double meanpointsseparation);`
- Line 79621: `static bool       TestMLPBase(bool silent);`
- Line 79624: `static double     VectorDiff(CRowDouble &g0,CRowDouble &g1,int n,double s);`
- Line 79625: `static void       CreateNetwork(CMultilayerPerceptron &network,int nkind,double a1,double a2,int nin,int nhid1,int nhid2,int nout);`
- Line 79626: `static void       UnsetNetwork(CMultilayerPerceptron &network);`
- Line 79627: `static void       TestInformational(int nkind,int nin,int nhid1,int nhid2,int nout,int passcount,bool &err);`
- Line 79628: `static void       TestProcessing(int nkind,int nin,int nhid1,int nhid2,int nout,int passcount,bool &err);`
- Line 79629: `static void       TestGradient(int nkind,int nin,int nhid1,int nhid2,int nout,int passcount,int sizemin,int sizemax,bool &err);`
- Line 79630: `static void       TestHessian(int nkind,int nin,int nhid1,int nhid2,int nout,int passcount,bool &err);`
- Line 79631: `static void       TestErr(int nkind,int nin,int nhid1,int nhid2,int nout,int passcount,int sizemin,int sizemax,bool &err);`
- Line 79632: `static void       SpecTests(bool &inferrors,bool &procerrors,bool &graderrors,bool &hesserrors,bool &errerrors);`
- Line 79633: `static bool       TestMLPGBSubset(void);`
- Line 81790: `static bool       CTestFiltersUnit::TestFilters(bool silent);`
- Line 81793: `static bool       TestSMA(bool issilent);`
- Line 81794: `static bool       TestEMA(bool issilent);`
- Line 81795: `static bool       TestLRMA(bool issilent);`
- Line 82015: `static bool       CTestSSAUnit::TestSSA(bool silent);`
- Line 82018: `static void       TestGeneral(bool &errorflag);`
- Line 82019: `static void       TestSpecial(bool&errorflag);`
- Line 83988: `static bool       TestKNN(bool silent);`
- Line 83991: `static void       TestKNNAlgo(bool&err);`
- Line 83992: `static void       UnsetKNN(CKNNModel &model);`
- Line 83993: `static void       CTestKNNUnit::TestSetErrors(CKNNModel &model,int nvars,int nout,bool iscls,CMatrixDouble &xy,int npoints,double &avgce,double &relcls0,double &relcls1,double &rms,double &avg,double &avgrel);`
- Line 84690: `static bool       TestClustering(bool silent);`
- Line 84693: `static bool       BasicAHCTests(void);`
- Line 84694: `static bool       AdvancedAHCTests(void);`
- Line 84695: `static void       KMeansSimpleTest1(int nvars,int nc,int passcount,bool &converrors,bool &othererrors,bool &simpleerrors);`
- Line 84696: `static void       KMeansSpecialTests(bool &othererrors);`
- Line 84697: `static void       KMeansInfiniteLoopTest(bool &othererrors);`
- Line 84698: `static void       KMeansRestartsTest(bool &converrors,bool &restartserrors);`
- Line 84699: `static double     RNormal(void);`
- Line 84700: `static void       RSphere(CMatrixDouble &xy,int n,int i);`
- Line 84701: `static double     DistFunc(CRowDouble &x0,CRowDouble &x1,int d,int disttype);`
- Line 84702: `static bool       ErrorsInMerges(CMatrixDouble &d,CMatrixDouble &xy,int npoints,int nf,CAHCReport &rep,int ahcalgo);`
- Line 84703: `static void       KMeansReferenceUpdateDistances(CMatrixDouble &xy,int npoints,int nvars,CMatrixDouble &ct,int k,CRowInt &xyc,CRowDouble &xydist2);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Tools/DateTime.mqh

### Time handling

- Line 2: `//|                                                     DateTime.mqh |`
- Line 24: `datetime          DateTime(void)                      { return(StructToTime(*this));       }`
- Line 25: `void              DateTime(const datetime value)      { TimeToStruct(value,*this);         }`
- Line 26: `void              DateTime(const MqlDateTime& value)  { (MqlDateTime&)*this=value;         }`
- Line 27: `void              Date(const datetime value);`
- Line 29: `void              Time(const datetime value);`
- Line 170: `void CDateTime::Date(const datetime value)`
- Line 192: `void CDateTime::Time(const datetime value)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Trade/SymbolInfo.mqh

### Time handling

- Line 60: `datetime          Time(void)           const { return(m_tick.time); }`
- Line 96: `datetime          StartTime(void)      const;`
- Line 97: `datetime          ExpirationTime(void) const;`
- Line 584: `datetime CSymbolInfo::StartTime(void) const`
- Line 586: `return((datetime)SymbolInfoInteger(m_name,SYMBOL_START_TIME));`
- Line 591: `datetime CSymbolInfo::ExpirationTime(void) const`
- Line 593: `return((datetime)SymbolInfoInteger(m_name,SYMBOL_EXPIRATION_TIME));`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Trade/DealInfo.mqh

### Time handling

- Line 25: `datetime          Time(void) const;`
- Line 76: `datetime CDealInfo::Time(void) const`
- Line 78: `return((datetime)HistoryDealGetInteger(m_ticket,DEAL_TIME));`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Trade/Trade.mqh

### Time handling

- Line 64: `datetime          RequestExpiration(void)        const { return(m_request.expiration);   }`
- Line 109: `ENUM_ORDER_TYPE_TIME type_time=ORDER_TIME_GTC,const datetime expiration=0,`
- Line 112: `const ENUM_ORDER_TYPE_TIME type_time,const datetime expiration,const double stoplimit=0.0);`
- Line 118: `const ENUM_ORDER_TYPE_TIME type_time=ORDER_TIME_GTC,const datetime expiration=0,const string comment="");`
- Line 120: `const ENUM_ORDER_TYPE_TIME type_time=ORDER_TIME_GTC,const datetime expiration=0,const string comment="");`
- Line 122: `const ENUM_ORDER_TYPE_TIME type_time=ORDER_TIME_GTC,const datetime expiration=0,const string comment="");`
- Line 124: `const ENUM_ORDER_TYPE_TIME type_time=ORDER_TIME_GTC,const datetime expiration=0,const string comment="");`
- Line 648: `ENUM_ORDER_TYPE_TIME type_time,const datetime expiration,const string comment)`
- Line 721: `const ENUM_ORDER_TYPE_TIME type_time,const datetime expiration,const double stoplimit)`
- Line 847: `const ENUM_ORDER_TYPE_TIME type_time=ORDER_TIME_GTC,const datetime expiration=0,const string comment="")`
- Line 865: `const ENUM_ORDER_TYPE_TIME type_time=ORDER_TIME_GTC,const datetime expiration=0,const string comment="")`
- Line 883: `const ENUM_ORDER_TYPE_TIME type_time=ORDER_TIME_GTC,const datetime expiration=0,const string comment="")`
- Line 901: `const ENUM_ORDER_TYPE_TIME type_time=ORDER_TIME_GTC,const datetime expiration=0,const string comment="")`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Trade/OrderInfo.mqh

### Time handling

- Line 18: `datetime          m_expiration;`
- Line 30: `datetime          TimeSetup(void) const;`
- Line 32: `datetime          TimeDone(void) const;`
- Line 38: `datetime          TimeExpiration(void) const;`
- Line 99: `datetime COrderInfo::TimeSetup(void) const`
- Line 101: `return((datetime)OrderGetInteger(ORDER_TIME_SETUP));`
- Line 113: `datetime COrderInfo::TimeDone(void) const`
- Line 115: `return((datetime)OrderGetInteger(ORDER_TIME_DONE));`
- Line 159: `datetime COrderInfo::TimeExpiration(void) const`
- Line 161: `return((datetime)OrderGetInteger(ORDER_TIME_EXPIRATION));`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Trade/HistoryOrderInfo.mqh

### Time handling

- Line 23: `datetime          TimeSetup(void) const;`
- Line 25: `datetime          TimeDone(void) const;`
- Line 31: `datetime          TimeExpiration(void) const;`
- Line 80: `datetime CHistoryOrderInfo::TimeSetup(void) const`
- Line 82: `return((datetime)HistoryOrderGetInteger(m_ticket,ORDER_TIME_SETUP));`
- Line 94: `datetime CHistoryOrderInfo::TimeDone(void) const`
- Line 96: `return((datetime)HistoryOrderGetInteger(m_ticket,ORDER_TIME_DONE));`
- Line 140: `datetime CHistoryOrderInfo::TimeExpiration(void) const`
- Line 142: `return((datetime)HistoryOrderGetInteger(m_ticket,ORDER_TIME_EXPIRATION));`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Trade/PositionInfo.mqh

### Time handling

- Line 26: `datetime          Time(void) const;`
- Line 28: `datetime          TimeUpdate(void) const;`
- Line 88: `datetime CPositionInfo::Time(void) const`
- Line 90: `return((datetime)PositionGetInteger(POSITION_TIME));`
- Line 102: `datetime CPositionInfo::TimeUpdate(void) const`
- Line 104: `return((datetime)PositionGetInteger(POSITION_TIME_UPDATE));`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Indicators/Indicators.mqh

### Time handling

- Line 291: `TimeCurrent(time);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Indicators/TimeSeries.mqh

### Time handling

- Line 217: `int               GetData(const datetime start_time,const int count,double &buffer[]) const;`
- Line 218: `int               GetData(const datetime start_time,const datetime stop_time,double &buffer[]) const;`
- Line 268: `int CiOpen::GetData(const datetime start_time,const int count,double &buffer[]) const`
- Line 276: `int CiOpen::GetData(const datetime start_time,const datetime stop_time,double &buffer[]) const`
- Line 345: `int               GetData(const datetime start_time,const int count,double &buffer[]) const;`
- Line 346: `int               GetData(const datetime start_time,const datetime stop_time,double &buffer[]) const;`
- Line 396: `int CiHigh::GetData(const datetime start_time,const int count,double &buffer[]) const`
- Line 404: `int CiHigh::GetData(const datetime start_time,const datetime stop_time,double &buffer[]) const`
- Line 473: `int               GetData(const datetime start_time,const int count,double &buffer[]) const;`
- Line 474: `int               GetData(const datetime start_time,const datetime stop_time,double &buffer[]) const;`
- Line 524: `int CiLow::GetData(const datetime start_time,const int count,double &buffer[]) const`
- Line 532: `int CiLow::GetData(const datetime start_time,const datetime stop_time,double &buffer[]) const`
- Line 601: `int               GetData(const datetime start_time,const int count,double &buffer[]) const;`
- Line 602: `int               GetData(const datetime start_time,const datetime stop_time,double &buffer[]) const;`
- Line 652: `int CiClose::GetData(const datetime start_time,const int count,double &buffer[]) const`
- Line 660: `int CiClose::GetData(const datetime start_time,const datetime stop_time,double &buffer[]) const`
- Line 771: `int               GetData(const datetime start_time,const int count,int &buffer[]) const;`
- Line 772: `int               GetData(const datetime start_time,const datetime stop_time,int &buffer[]) const;`
- Line 839: `int CiSpread::GetData(const datetime start_time,const int count,int &buffer[]) const`
- Line 847: `int CiSpread::GetData(const datetime start_time,const datetime stop_time,int &buffer[]) const`
- Line 905: `datetime          At(const int index) const;`
- Line 931: `datetime CTimeBuffer::At(const int index) const`
- Line 937: `return((datetime)CArrayDatetime::At(index));`
- Line 959: `datetime array[1];`
- Line 991: `datetime          GetData(const int index) const;`
- Line 992: `int               GetData(const int start_pos,const int count,datetime &buffer[]) const;`
- Line 993: `int               GetData(const datetime start_time,const int count,datetime &buffer[]) const;`
- Line 994: `int               GetData(const datetime start_time,const datetime stop_time,datetime &buffer[]) const;`
- Line 1037: `datetime CiTime::GetData(const int index) const`
- Line 1047: `return((datetime)buff.At(index));`
- Line 1053: `int CiTime::GetData(const int start_pos,const int count,datetime &buffer[]) const`
- Line 1061: `int CiTime::GetData(const datetime start_time,const int count,datetime &buffer[]) const`
- Line 1069: `int CiTime::GetData(const datetime start_time,const datetime stop_time,datetime &buffer[]) const`
- Line 1159: `return((datetime)CArrayLong::At(index));`
- Line 1215: `int               GetData(const datetime start_time,const int count,long &buffer[]) const;`
- Line 1216: `int               GetData(const datetime start_time,const datetime stop_time,long &buffer[]) const;`
- Line 1283: `int CiTickVolume::GetData(const datetime start_time,const int count,long &buffer[]) const`
- Line 1291: `int CiTickVolume::GetData(const datetime start_time,const datetime stop_time,long &buffer[]) const`
- Line 1381: `return((datetime)CArrayLong::At(index));`
- Line 1437: `int               GetData(const datetime start_time,const int count,long &buffer[]) const;`
- Line 1438: `int               GetData(const datetime start_time,const datetime stop_time,long &buffer[]) const;`
- Line 1505: `int CiRealVolume::GetData(const datetime start_time,const int count,long &buffer[]) const`
- Line 1513: `int CiRealVolume::GetData(const datetime start_time,const datetime stop_time,long &buffer[]) const`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Indicators/Indicator.mqh

### Time handling

- Line 123: `int               GetData(const datetime start_time,const int count,const int buffer_num,double &buffer[]) const;`
- Line 124: `int               GetData(const datetime start_time,const datetime stop_time,const int buffer_num,double &buffer[]) const;`
- Line 242: `int CIndicator::GetData(const datetime start_time,const int count,const int buffer_num,double &buffer[]) const`
- Line 262: `int CIndicator::GetData(const datetime start_time,const datetime stop_time,const int buffer_num,double &buffer[]) const`

### State tracking

- Line 136: `static string     MethodDescription(const int val);`
- Line 137: `static string     PriceDescription(const int val);`
- Line 138: `static string     VolumeDescription(const int val);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Indicators/Series.mqh

### Time handling

- Line 28: `datetime          m_first_date;`
- Line 180: `datetime times[1];`
- Line 213: `if(first_server_date>TimeCurrent()-size*PeriodSeconds(m_period))`
- Line 217: `datetime times[1];`

### State tracking

- Line 106: `static ENUM_TIMEFRAMES _p_int[]=`
- Line 129: `static string _p_str[]=`
- Line 134: `static ENUM_TIMEFRAMES _p_int[]=`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Charts/Chart.mqh

### Time handling

- Line 143: `datetime          TimeOnDropped(void) const;`
- Line 1301: `datetime CChart::TimeOnDropped(void) const`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Canvas/FlameCanvas.mqh

### Time handling

- Line 49: `datetime          m_tb1;`
- Line 51: `datetime          m_te1;`
- Line 53: `datetime          m_tb2;`
- Line 55: `datetime          m_te2;`
- Line 76: `bool              FlameCreate(const string name,const datetime time,const int future_bars,const int back_bars=0);`
- Line 82: `void              FlameSet(datetime xb1,double yb1,datetime xe1,double ye1,datetime xb2,double yb2,datetime xe2,double ye2);`
- Line 134: `bool CFlameCanvas::FlameCreate(const string name,const datetime time,const int future_bars,const int back_bars)`
- Line 370: `void CFlameCanvas::FlameSet(datetime tb1,double pb1,`
- Line 371: `datetime te1,double pe1,`
- Line 372: `datetime tb2,double pb2,`
- Line 373: `datetime te2,double pe2)`
- Line 375: `datetime obj_time =(datetime)ObjectGetInteger(0,m_objname,OBJPROP_TIME);`

### State tracking

- Line 275: `static GRADIENT_SIZE  sword[]={{100,0},{150,70},{0,100}};`
- Line 276: `static GRADIENT_COLOR flame[]={{0x00,0},{0x7F7F7F,12},{0xCCCCCC,30},{0xFFFFFF,45},{0xFFFFFF,55},{0xCCCCCC,70},{0x7F7F7F,88},{0x00,100}};`
- Line 415: `static GRADIENT_SIZE  sword[]={{100,0},{150,70},{0,100}};`
- Line 416: `static GRADIENT_COLOR flame[]={{0x00,0},{0x7F7F7F,12},{0xCCCCCC,30},{0xFFFFFF,45},{0xFFFFFF,55},{0xCCCCCC,70},{0x7F7F7F,88},{0x00,100}};`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Canvas/Canvas.mqh

### Time handling

- Line 67: `bool              CreateBitmap(const string name,const datetime time,const double price,`
- Line 70: `const datetime time,const double price,const int width,const int height,`
- Line 280: `bool CCanvas::CreateBitmap(const string name,const datetime time,const double price,`
- Line 289: `const datetime time,const double price,const int width,const int height,`

### State tracking

- Line 44: `static uint       m_default_colors[9];      // default colors`
- Line 163: `static uint       GetDefaultColor(const int i);`
- Line 171: `static bool       LoadBitmap(const string filename,uint &data[],int &width,int &height);`
- Line 208: `//| Initialize static array                                          |`
- Line 2033: `static CPoint p[];`
- Line 2077: `static double rr[4];`
- Line 2078: `static int    xx[4];`
- Line 2079: `static int    yy[4];`
- Line 2518: `static uint CCanvas::GetDefaultColor(const int i)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Controls/DateDropList.mqh

### Time handling

- Line 10: `#include <Tools\DateTime.mqh>`
- Line 52: `datetime          Value(void)                    { return(StructToTime(m_value)); }`
- Line 53: `void              Value(datetime value)          { m_value.Date(value);           }`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Controls/Dialog.mqh

### File writing

- Line 882: `int handle=FileOpen(filename,FILE_WRITE|FILE_BIN|FILE_ANSI);`
- Line 896: `int handle=FileOpen(filename,FILE_READ|FILE_BIN|FILE_ANSI);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Controls/Wnd.mqh

### State tracking

- Line 40: `uint              m_last_click;          // last click time`
- Line 614: `uint last_time=GetTickCount();`
- Line 615: `if(m_last_click==0 || last_time-m_last_click>CONTROLS_DBL_CLICK_TIME)`
- Line 617: `m_last_click=(last_time==0) ? 1 : last_time;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Controls/DatePicker.mqh

### Time handling

- Line 28: `datetime          m_value;               // current value`
- Line 38: `datetime          Value(void)              const { return(m_value);                                    }`
- Line 39: `void              Value(datetime value)          { m_edit.Text(TimeToString(m_value=value,TIME_DATE)); }`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/ChartObjects/ChartObject.mqh

### Time handling

- Line 33: `bool              SetPoint(const int point,const datetime time,const double price) const;`
- Line 38: `datetime          Time(const int point) const;`
- Line 39: `bool              Time(const int point,const datetime time) const;`
- Line 64: `datetime          CreateTime(void) const;`
- Line 92: `bool              ShiftObject(const datetime d_time,const double d_price) const;`
- Line 93: `bool              ShiftPoint(const int point,const datetime d_time,const double d_price) const;`
- Line 152: `bool CChartObject::SetPoint(const int point,const datetime time,const double price) const`
- Line 189: `datetime CChartObject::Time(const int point) const`
- Line 197: `return((datetime)ObjectGetInteger(m_chart_id,m_name,OBJPROP_TIME,point));`
- Line 202: `bool CChartObject::Time(const int point,const datetime time) const`
- Line 489: `datetime CChartObject::CreateTime(void) const`
- Line 495: `return((datetime)ObjectGetInteger(m_chart_id,m_name,OBJPROP_CREATETIME));`
- Line 793: `bool CChartObject::ShiftObject(const datetime d_time,const double d_price) const`
- Line 809: `bool CChartObject::ShiftPoint(const int point,const datetime d_time,const double d_price) const`
- Line 817: `datetime time=(datetime)ObjectGetInteger(m_chart_id,m_name,OBJPROP_TIME,point);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/ChartObjects/ChartObjectsShapes.mqh

### Time handling

- Line 21: `const datetime time1,const double price1,`
- Line 22: `const datetime time2,const double price2);`
- Line 42: `const datetime time1,const double price1,`
- Line 43: `const datetime time2,const double price2)`
- Line 64: `const datetime time1,const double price1,`
- Line 65: `const datetime time2,const double price2,`
- Line 66: `const datetime time3,const double price3);`
- Line 86: `const datetime time1,const double price1,`
- Line 87: `const datetime time2,const double price2,`
- Line 88: `const datetime time3,const double price3)`
- Line 109: `const datetime time1,const double price1,`
- Line 110: `const datetime time2,const double price2,`
- Line 111: `const datetime time3,const double price3);`
- Line 131: `const datetime time1,const double price1,`
- Line 132: `const datetime time2,const double price2,`
- Line 133: `const datetime time3,const double price3)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/ChartObjects/ChartObjectsTxtControls.mqh

### Time handling

- Line 20: `bool              Create(long chart_id,const string name,const int window,const datetime time,const double price);`
- Line 52: `const datetime time,const double price)`
- Line 236: `datetime          Time(const int point) const { return(CChartObjectText::Time(point)); }`
- Line 237: `bool              Time(const int point,const datetime time) const { return(false); }`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/ChartObjects/ChartObjectsChannels.mqh

### Time handling

- Line 21: `const datetime time1,const double price1,`
- Line 22: `const datetime time2,const double price2,`
- Line 23: `const datetime time3,const double price3);`
- Line 43: `const datetime time1,const double price1,`
- Line 44: `const datetime time2,const double price2,`
- Line 45: `const datetime time3,const double price3)`
- Line 70: `const datetime time1,const datetime time2,const double deviation);`
- Line 93: `const datetime time1,const datetime time2,const double deviation)`
- Line 172: `const datetime time1,const datetime time2);`
- Line 192: `const datetime time1,const datetime time2)`
- Line 213: `const datetime time1,const double price1,`
- Line 214: `const datetime time2,const double price2,`
- Line 215: `const datetime time3,const double price3);`
- Line 235: `const datetime time1,const double price1,`
- Line 236: `const datetime time2,const double price2,`
- Line 237: `const datetime time3,const double price3)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/ChartObjects/ChartObjectsLines.mqh

### Time handling

- Line 20: `bool              Create(long chart_id,const string name,const int window,const datetime time);`
- Line 39: `bool CChartObjectVLine::Create(long chart_id,const string name,const int window,const datetime time)`
- Line 106: `const datetime time1,const double price1,`
- Line 107: `const datetime time2,const double price2);`
- Line 130: `const datetime time1,const double price1,`
- Line 131: `const datetime time2,const double price2)`
- Line 239: `const datetime time1,const double price1,`
- Line 240: `const datetime time2,const double price2);`
- Line 260: `const datetime time1,const double price1,`
- Line 261: `const datetime time2,const double price2)`
- Line 304: `const datetime time1,const double price1,`
- Line 305: `const datetime time2,const double price2);`
- Line 325: `const datetime time1,const double price1,`
- Line 326: `const datetime time2,const double price2)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/ChartObjects/ChartObjectsElliott.mqh

### Time handling

- Line 26: `const datetime time1,const double price1,`
- Line 27: `const datetime time2,const double price2,`
- Line 28: `const datetime time3,const double price3);`
- Line 51: `const datetime time1,const double price1,`
- Line 52: `const datetime time2,const double price2,`
- Line 53: `const datetime time3,const double price3)`
- Line 164: `const datetime time1,const double price1,`
- Line 165: `const datetime time2,const double price2,`
- Line 166: `const datetime time3,const double price3,`
- Line 167: `const datetime time4,const double price4,`
- Line 168: `const datetime time5,const double price5);`
- Line 188: `const datetime time1,const double price1,`
- Line 189: `const datetime time2,const double price2,`
- Line 190: `const datetime time3,const double price3,`
- Line 191: `const datetime time4,const double price4,`
- Line 192: `const datetime time5,const double price5)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/ChartObjects/ChartObjectsArrows.mqh

### Time handling

- Line 20: `bool              Create(long chart_id,const string name,const int window,const datetime time,const double price,const char code);`
- Line 47: `bool CChartObjectArrow::Create(long chart_id,const string name,const int window,const datetime time,const double price,const char code)`
- Line 150: `bool              Create(long chart_id,const string name,const int window,const datetime time,const double price);`
- Line 172: `bool CChartObjectArrowThumbUp::Create(long chart_id,const string name,const int window,const datetime time,const double price)`
- Line 192: `bool              Create(long chart_id,const string name,const int window,const datetime time,const double price);`
- Line 214: `bool CChartObjectArrowThumbDown::Create(long chart_id,const string name,const int window,const datetime time,const double price)`
- Line 234: `bool              Create(long chart_id,const string name,const int window,const datetime time,const double price);`
- Line 256: `bool CChartObjectArrowUp::Create(long chart_id,const string name,const int window,const datetime time,const double price)`
- Line 276: `bool              Create(long chart_id,const string name,const int window,const datetime time,const double price);`
- Line 298: `bool CChartObjectArrowDown::Create(long chart_id,const string name,const int window,const datetime time,const double price)`
- Line 318: `bool              Create(long chart_id,const string name,const int window,const datetime time,const double price);`
- Line 340: `bool CChartObjectArrowStop::Create(long chart_id,const string name,const int window,const datetime time,const double price)`
- Line 360: `bool              Create(long chart_id,const string name,const int window,const datetime time,const double price);`
- Line 382: `bool CChartObjectArrowCheck::Create(long chart_id,const string name,const int window,const datetime time,const double price)`
- Line 402: `bool              Create(long chart_id,const string name,const int window,const datetime time,const double price);`
- Line 426: `bool CChartObjectArrowLeftPrice::Create(long chart_id,const string name,const int window,const datetime time,const double price)`
- Line 446: `bool              Create(long chart_id,const string name,const int window,const datetime time,const double price);`
- Line 470: `bool CChartObjectArrowRightPrice::Create(long chart_id,const string name,const int window,const datetime time,const double price)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/ChartObjects/ChartObjectsGann.mqh

### Time handling

- Line 24: `const datetime time1,const double price1,`
- Line 25: `const datetime time2,const double ppb);`
- Line 48: `const datetime time1,const double price1,`
- Line 49: `const datetime time2,const double ppb)`
- Line 133: `const datetime time1,const double price1,`
- Line 134: `const datetime time2,const double ppb);`
- Line 157: `const datetime time1,const double price1,`
- Line 158: `const datetime time2,const double ppb)`
- Line 270: `const datetime time1,const double price1,`
- Line 271: `const datetime time2,const double ppb);`
- Line 294: `const datetime time1,const double price1,`
- Line 295: `const datetime time2,const double ppb)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/ChartObjects/ChartObjectSubChart.mqh

### Time handling

- Line 43: `datetime          Time(const int point) const { return(CChartObject::Time(point)); }`
- Line 44: `bool              Time(const int point,const datetime time) const { return(false); }`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/ChartObjects/ChartObjectsBmpControls.mqh

### Time handling

- Line 27: `bool              Create(long chart_id,const string name,const int window,const datetime time,const double price);`
- Line 49: `bool CChartObjectBitmap::Create(long chart_id,const string name,const int window,const datetime time,const double price)`
- Line 198: `bool              Time(const datetime time) const { return(false); }`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/ChartObjects/ChartObjectsFibo.mqh

### Time handling

- Line 21: `const datetime time1,const double price1,`
- Line 22: `const datetime time2,const double price2);`
- Line 42: `const datetime time1,const double price1,`
- Line 43: `const datetime time2,const double price2)`
- Line 64: `const datetime time1,const double price1,`
- Line 65: `const datetime time2,const double price2);`
- Line 85: `const datetime time1,const double price1,`
- Line 86: `const datetime time2,const double price2)`
- Line 107: `const datetime time1,const double price1,`
- Line 108: `const datetime time2,const double price2);`
- Line 128: `const datetime time1,const double price1,`
- Line 129: `const datetime time2,const double price2)`
- Line 155: `const datetime time1,const double price1,`
- Line 156: `const datetime time2,const double price2,const double scale);`
- Line 179: `const datetime time1,const double price1,`
- Line 180: `const datetime time2,const double price2,const double scale)`
- Line 287: `const datetime time1,const double price1,`
- Line 288: `const datetime time2,const double price2,`
- Line 289: `const datetime time3,const double price3);`
- Line 309: `const datetime time1,const double price1,`
- Line 310: `const datetime time2,const double price2,`
- Line 311: `const datetime time3,const double price3)`
- Line 332: `const datetime time1,const double price1,`
- Line 333: `const datetime time2,const double price2,`
- Line 334: `const datetime time3,const double price3);`
- Line 354: `const datetime time1,const double price1,`
- Line 355: `const datetime time2,const double price2,`
- Line 356: `const datetime time3,const double price3)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Arrays/ArrayDatetime.mqh

### Time handling

- Line 9: `//| Purpose: Class of dynamic array of datetime type values.         |`
- Line 15: `datetime          m_data[];           // data array`
- Line 30: `bool              Add(const datetime element);`
- Line 31: `bool              AddArray(const datetime &src[]);`
- Line 33: `bool              Insert(const datetime element,const int pos);`
- Line 34: `bool              InsertArray(const datetime &src[],const int pos);`
- Line 36: `bool              AssignArray(const datetime &src[]);`
- Line 39: `datetime          At(const int index) const;`
- Line 40: `datetime operator[](const int index) const { return(At(index)); }`
- Line 45: `bool              Update(const int index,const datetime element);`
- Line 51: `bool              CompareArray(const datetime &array[]) const;`
- Line 54: `bool              InsertSort(const datetime element);`
- Line 55: `int               Search(const datetime element) const;`
- Line 56: `int               SearchGreat(const datetime element) const;`
- Line 57: `int               SearchLess(const datetime element) const;`
- Line 58: `int               SearchGreatOrEqual(const datetime element) const;`
- Line 59: `int               SearchLessOrEqual(const datetime element) const;`
- Line 60: `int               SearchFirst(const datetime element) const;`
- Line 61: `int               SearchLast(const datetime element) const;`
- Line 62: `int               SearchLinear(const datetime element) const;`
- Line 66: `int               QuickSearch(const datetime element) const;`
- Line 192: `bool CArrayDatetime::Add(const datetime element)`
- Line 206: `bool CArrayDatetime::AddArray(const datetime &src[])`
- Line 242: `bool CArrayDatetime::Insert(const datetime element,const int pos)`
- Line 264: `bool CArrayDatetime::InsertArray(const datetime &src[],const int pos)`
- Line 304: `bool CArrayDatetime::AssignArray(const datetime &src[])`
- Line 358: `datetime CArrayDatetime::At(const int index) const`
- Line 369: `bool CArrayDatetime::Update(const int index,const datetime element)`
- Line 392: `datetime tmp_long=m_data[index];`
- Line 447: `bool CArrayDatetime::CompareArray(const datetime &array[]) const`
- Line 490: `datetime p_long=m_data[(beg+end)>>1];`
- Line 510: `datetime tmp=m_data[i];`
- Line 528: `bool CArrayDatetime::InsertSort(const datetime element)`
- Line 557: `int CArrayDatetime::SearchLinear(const datetime element) const`
- Line 572: `int CArrayDatetime::QuickSearch(const datetime element) const`
- Line 599: `int CArrayDatetime::Search(const datetime element) const`
- Line 616: `int CArrayDatetime::SearchGreat(const datetime element) const`
- Line 634: `int CArrayDatetime::SearchLess(const datetime element) const`
- Line 652: `int CArrayDatetime::SearchGreatOrEqual(const datetime element) const`
- Line 668: `int CArrayDatetime::SearchLessOrEqual(const datetime element) const`
- Line 683: `int CArrayDatetime::SearchFirst(const datetime element) const`
- Line 704: `int CArrayDatetime::SearchLast(const datetime element) const`
- Line 760: `m_data[i]=(datetime)FileReadLong(file_handle);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Files/FileBin.mqh

### File writing

- Line 184: `return(FileWriteArray(m_handle,array,start_item,items_count));`
- Line 195: `return(FileWriteArray(m_handle,array,start_item,items_count));`
- Line 206: `return(FileWriteArray(m_handle,array,start_item,items_count));`
- Line 217: `return(FileWriteArray(m_handle,array,start_item,items_count));`
- Line 228: `return(FileWriteArray(m_handle,array,start_item,items_count));`
- Line 239: `return(FileWriteArray(m_handle,array,start_item,items_count));`
- Line 251: `return(FileWriteArray(m_handle,array,start_item,items_count));`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Files/FileBMP.mqh

### File writing

- Line 81: `m_handle=FileOpen(file_name,open_flags);`
- Line 96: `m_handle=FileOpen(file_name,open_flags);`
- Line 145: `uint written=FileWriteArray(m_handle,uint_array,0,size);`

### Duplicate prevention

- Line 142: `FileSeek(m_handle,0,SEEK_SET);`
- Line 166: `FileSeek(m_handle,sizeof(m_file_header)+sizeof(m_info_header),SEEK_SET);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Files/FilePipe.mqh

### File writing

- Line 169: `return(FileWriteArray(m_handle,array,start_item,items_count));`

### Duplicate prevention

- Line 80: `if(FileSize(m_handle)>=size)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Files/File.mqh

### File writing

- Line 109: `m_handle=FileOpen(file_name,open_flags|m_flags,delimiter);`
- Line 189: `FileFlush(m_handle);`

### Duplicate prevention

- Line 158: `return(FileSize(m_handle));`
- Line 169: `return(FileTell(m_handle));`
- Line 180: `FileSeek(m_handle,offset,origin);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/WinAPI/winbase.mqh

### State tracking

- Line 253: `long              LastAccessTime;`
- Line 254: `long              LastWriteTime;`
- Line 289: `long              LastAccessTime;`
- Line 290: `long              LastWriteTime;`
- Line 305: `long              LastAccessTime;`
- Line 306: `long              LastWriteTime;`
- Line 324: `long              LastAccessTime;`
- Line 325: `long              LastWriteTime;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/WinAPI/fileapi.mqh

### State tracking

- Line 105: `int    GetFileTime(HANDLE file,FILETIME &creation_time,FILETIME &last_access_time,FILETIME &last_write_time);`
- Line 137: `int    SetFileTime(HANDLE file,FILETIME &creation_time,FILETIME &last_access_time,FILETIME &last_write_time);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/WinAPI/winnt.mqh

### Duplicate prevention

- Line 2140: `long              FileSize;`

### State tracking

- Line 2136: `long              LastModificationTime;`
- Line 2137: `long              LastChangeTime;`
- Line 2138: `long              LastAccessTime;`
- Line 2243: `uint              LastInputTime;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/WinAPI/winreg.mqh

### State tracking

- Line 45: `int     RegEnumKeyExW(HANDLE key,uint index,ushort &name[],uint &name_size,PVOID reserved,ushort &class_name[],uint &class_size,FILETIME &last_write_time);`
- Line 61: `int     RegQueryInfoKeyW(HANDLE key,string class_name,uint &class_size,PVOID reserved,uint &sub_keys,uint &max_sub_key_len,uint &max_class_len,uint &values,uint &max_value_name_len,uint &max_value_len,uint &security_descriptor,FILETIME &last_write_time);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Generic/HashMap.mqh

### State tracking

- Line 118: `static int        m_collision_threshold;`
- Line 621: `static int CHashMap::m_collision_threshold=8;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Generic/RedBlackTree.mqh

### State tracking

- Line 53: `static            CRedBlackTreeNode<T>*CreateEmptyNode(void);`
- Line 160: `static void       WalkNextLevel(CRedBlackTreeNode<T>*node,T &array[],int &index);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Generic/SortedMap.mqh

### State tracking

- Line 53: `static void       ClearNodes(CRedBlackTreeNode<CKeyValuePair<TKey,TValue>*>*node);`
- Line 147: `static void CSortedMap::ClearNodes(CRedBlackTreeNode<CKeyValuePair<TKey,TValue>*>*node)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Expert/ExpertSignal.mqh

### Time handling

- Line 65: `virtual bool      CheckOpenLong(double &price,double &sl,double &tp,datetime &expiration);`
- Line 66: `virtual bool      CheckOpenShort(double &price,double &sl,double &tp,datetime &expiration);`
- Line 68: `virtual bool      OpenLongParams(double &price,double &sl,double &tp,datetime &expiration);`
- Line 69: `virtual bool      OpenShortParams(double &price,double &sl,double &tp,datetime &expiration);`
- Line 77: `virtual bool      CheckReverseLong(double &price,double &sl,double &tp,datetime &expiration);`
- Line 78: `virtual bool      CheckReverseShort(double &price,double &sl,double &tp,datetime &expiration);`
- Line 227: `bool CExpertSignal::CheckOpenLong(double &price,double &sl,double &tp,datetime &expiration)`
- Line 250: `bool CExpertSignal::CheckOpenShort(double &price,double &sl,double &tp,datetime &expiration)`
- Line 273: `bool CExpertSignal::OpenLongParams(double &price,double &sl,double &tp,datetime &expiration)`
- Line 293: `bool CExpertSignal::OpenShortParams(double &price,double &sl,double &tp,datetime &expiration)`
- Line 391: `bool CExpertSignal::CheckReverseLong(double &price,double &sl,double &tp,datetime &expiration)`
- Line 409: `bool CExpertSignal::CheckReverseShort(double &price,double &sl,double &tp,datetime &expiration)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Expert/Expert.mqh

### Time handling

- Line 52: `datetime          m_expiration;               // time expiration order`
- Line 58: `datetime          m_beg_date;                 // start date of history`
- Line 710: `datetime expiration=TimeCurrent();`
- Line 729: `datetime expiration=TimeCurrent();`
- Line 800: `datetime expiration=TimeCurrent();`
- Line 815: `datetime expiration=TimeCurrent();`
- Line 1158: `if(m_expiration!=0 && TimeCurrent()>m_expiration)`
- Line 1175: `if(m_expiration!=0 && TimeCurrent()>m_expiration)`
- Line 1303: `TimeCurrent(dts);`
- Line 1331: `if(HistorySelect(m_beg_date,TimeCurrent()))`

### Duplicate prevention

- Line 1331: `if(HistorySelect(m_beg_date,TimeCurrent()))`
- Line 1351: `HistorySelect(m_beg_date,INT_MAX);`

### Timer and repeated execution

- Line 73: `bool              m_on_tick_process;          // OnTick will be processed       (default true)`
- Line 75: `bool              m_on_timer_process;         // OnTimer will be processed      (default false)`
- Line 108: `virtual void      OnTick(void);`
- Line 110: `virtual void      OnTimer(void);`
- Line 640: `//| OnTick handler                                                   |`
- Line 642: `void CExpert::OnTick(void)`
- Line 664: `//| OnTimer handler                                                  |`
- Line 666: `void CExpert::OnTimer(void)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Expert/ExpertBase.mqh

### Time handling

- Line 104: `datetime          Time(int ind) const;`
- Line 469: `datetime CExpertBase::Time(int ind) const`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Expert/ExpertTrade.mqh

### Time handling

- Line 20: `datetime          m_order_expiration;`
- Line 30: `bool              SetOrderExpiration(datetime order_expiration);`
- Line 86: `bool CExpertTrade::SetOrderExpiration(datetime order_expiration)`
- Line 91: `if(order_expiration>=TimeCurrent()+60)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Graphics/ColorGenerator.mqh

### State tracking

- Line 16: `const static uint s_default_palette[20];`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Graphics/Graphic.mqh

### Time handling

- Line 2007: `m_xvalues[i]=TimeToString((datetime)x,xmode);`
- Line 2078: `m_yvalues[i]=TimeToString((datetime)y,ymode);`

### State tracking

- Line 242: `static double     AxisFactorPrecision(const double min,const double max,const double step);`
- Line 2097: `static const double big_value=4097.0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Expert/Money/MoneySizeOptimized.mqh

### Time handling

- Line 113: `HistorySelect(0,TimeCurrent());`

### Duplicate prevention

- Line 113: `HistorySelect(0,TimeCurrent());`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Expert/Signal/SignalITF.mqh

### Time handling

- Line 75: `TimeCurrent(s_time);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Generic/Internal/HashFunction.mqh

### Time handling

- Line 21: `datetime          datetime_value;`
- Line 84: `//| Returns a hashcode for datetime.                                 |`
- Line 86: `int GetHashCode(const datetime value)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Generic/Internal/PrimeGenerator.mqh

### State tracking

- Line 13: `const static int  s_primes[];       // table of prime numbers`
- Line 14: `const static int  s_hash_prime;`
- Line 17: `static bool       IsPrime(const int candidate);`
- Line 18: `static int        GetPrime(const int min);`
- Line 19: `static int        ExpandPrime(const int old_size);`
- Line 21: `const static int CPrimeGenerator::s_primes[]=`
- Line 33: `const static int CPrimeGenerator::s_hash_prime=101;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Generic/Internal/CompareFunction.mqh

### Time handling

- Line 115: `int Compare(const datetime x,const datetime y)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Canvas/DX/DXDispatcher.mqh

### File writing

- Line 166: `int file=FileOpen(path,FILE_READ);`

### Duplicate prevention

- Line 170: `uint size=(uint)FileSize(file);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Canvas/DX/DXData.mqh

### State tracking

- Line 16: `static const DXVertexLayout s_layout[4];`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Canvas/DX/DXUtils.mqh

### File writing

- Line 67: `int file_handle=FileOpen(filename,FILE_READ|FILE_TXT|FILE_ANSI);`
- Line 70: `printf("FileOpen %s failed, error code=%d",filename,GetLastError());`

### State tracking

- Line 56: `//| Load static 3D models from Maya 2011                             |`
- Line 243: `//| Load static 3D models from Maya 2011                             |`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Fuzzy/helper.mqh

### State tracking

- Line 114: `static string  KEYWORDS[]={ "if","then","is","and","or","not","(",")","slightly","somewhat","very","extremely" }; // Keywords in rules`
- Line 124: `static bool IsValidName(const string name)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Fuzzy/ruleparser.mqh

### State tracking

- Line 241: `static IParsableRule *Parse(const string rule,IParsableRule *emptyRule,CList *in,CList *out);`
- Line 243: `static CList     *BuildLexemsList(CList *in,CList *out);`
- Line 244: `static void       BuildLexemsList(INamedVariable *var,bool in,CList *lexems);`
- Line 245: `static CArrayObj *ParseLexems(const string rule,CList *lexems);`
- Line 246: `static CArrayObj *ExtractSingleCondidtions(CArrayObj *conditionExpression,CList *in,CList *lexems);`
- Line 247: `static CConditions *ParseConditions(CArrayObj *conditionExpression,CList *in,CList *lexems);`
- Line 248: `static int        FindPairBracket(CArrayObj *expressions,CList *lexems);`
- Line 249: `static ICondition *ParseConditionsRecurse(CArrayObj *expressions,CList *lexems);`
- Line 250: `static CSingleCondition *ParseConclusion(CArrayObj *conditionExpression,CList *out,CList *lexems);`
- Line 255: `static IParsableRule *CRuleParser::Parse(const string rule,IParsableRule *emptyRule,CList *in,CList *out)`
- Line 401: `static CList *CRuleParser::BuildLexemsList(CList *in,CList *out)`
- Line 428: `static void CRuleParser::BuildLexemsList(INamedVariable *var,bool in,CList *lexems)`
- Line 480: `static CArrayObj *CRuleParser::ParseLexems(const string rule,CList *lexems)`
- Line 507: `static CArrayObj *CRuleParser::ExtractSingleCondidtions(CArrayObj *conditionExpression,CList *in,CList *lexems)`
- Line 697: `static CConditions *CRuleParser::ParseConditions(CArrayObj *conditionExpression,CList *in,CList *lexems)`
- Line 726: `static int CRuleParser::FindPairBracket(CArrayObj *expressions,CList *lexems)`
- Line 767: `static ICondition *CRuleParser::ParseConditionsRecurse(CArrayObj *expressions,CList *lexems)`
- Line 922: `static CSingleCondition *CRuleParser::ParseConclusion(CArrayObj *conditionExpression,CList *out,CList *lexems)`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Stat/Normal.mqh

### State tracking

- Line 8: `const static double normal_cdf_a[5]=`
- Line 14: `const static double normal_cdf_b[4]=`
- Line 20: `const static double normal_cdf_c[9]=`
- Line 28: `const static double normal_cdf_d[8]=`
- Line 36: `const static double normal_cdf_p[6]=`
- Line 42: `const static double normal_cdf_q[5]=`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Stat/Math.mqh

### State tracking

- Line 3151: `static const double factor=1.0/M_LN2;`
- Line 3174: `static const double factor=1.0/M_LN2;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/diffequations.mqh

### State tracking

- Line 268: `static const double m_odesolvermaxgrow;`
- Line 269: `static const double m_odesolvermaxshrink;`
- Line 271: `static void       ODESolverRKCK(double &y[],const int n,double &x[],const int m,const double eps,const double h,CODESolverState &state);`
- Line 272: `static void       ODESolverResults(CODESolverState &state,int &m,double &xtbl[],CMatrixDouble &ytbl,CODESolverReport &rep);`
- Line 273: `static bool       ODESolverIteration(CODESolverState &state);`
- Line 277: `static void       ODESolverInit(int solvertype,double &y[],const int n,double &x[],const int m,const double eps,double h,CODESolverState &state);`
- Line 279: `static void       Func_lbl_rcomm(CODESolverState &state,int n,int m,int i,int j,int k,int klimit,bool gridpoint,double xc,double v,double h,double h2,double err,double maxgrowpow);`
- Line 280: `static bool       Func_lbl_6(CODESolverState &state,int &n,int &m,int &i,int &j,int &k,int &klimit,bool &gridpoint,double &xc,double &v,double &h,double &h2,double &err,double &maxgrowpow);`
- Line 281: `static bool       Func_lbl_8(CODESolverState &state,int &n,int &m,int &i,int &j,int &k,int &klimit,bool &gridpoint,double &xc,double &v,double &h,double &h2,double &err,double &maxgrowpow);`
- Line 282: `static bool       Func_lbl_10(CODESolverState &state,int &n,int &m,int &i,int &j,int &k,int &klimit,bool &gridpoint,double &xc,double &v,double &h,double &h2,double &err,double &maxgrowpow);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/integration.mqh

### State tracking

- Line 44: `static void       GQGenerateRec(double &alpha[],double &beta[],const double mu0,const int n,int &info,double &x[],double &w[]);`
- Line 45: `static void       GQGenerateGaussLobattoRec(double &calpha[],double &cbeta[],const double mu0,const double a,const double b,int n,int &info,double &x[],double &w[]);`
- Line 46: `static void       GQGenerateGaussRadauRec(double &calpha[],double &cbeta[],const double mu0,const double a,int n,int &info,double &x[],double &w[]);`
- Line 47: `static void       GQGenerateGaussLegendre(const int n,int &info,double &x[],double &w[]);`
- Line 48: `static void       GQGenerateGaussJacobi(const int n,const double alpha,const double beta,int &info,double &x[],double &w[]);`
- Line 49: `static void       GQGenerateGaussLaguerre(const int n,const double alpha,int &info,double &x[],double &w[]);`
- Line 50: `static void       GQGenerateGaussHermite(const int n,int &info,double &x[],double &w[]);`
- Line 694: `static void       GKQGenerateRec(double &calpha[],double &cbeta[],const double mu0,int n,int &info,double &x[],double &wkronrod[],double &wgauss[]);`
- Line 695: `static void       GKQGenerateGaussLegendre(const int n,int &info,double &x[],double &wkronrod[],double &wgauss[]);`
- Line 696: `static void       GKQGenerateGaussJacobi(const int n,const double alpha,const double beta,int &info,double &x[],double &wkronrod[],double &wgauss[]);`
- Line 697: `static void       GKQLegendreCalc(const int n,int &info,double &x[],double &wkronrod[],double &wgauss[]);`
- Line 698: `static void       GKQLegendreTbl(const int n,double &x[],double &wkronrod[],double &wgauss[],double &eps);`
- Line 1937: `static const int  m_maxsubintervals;`
- Line 1939: `static void       AutoGKSmooth(const double a,const double b,CAutoGKState &state);`
- Line 1940: `static void       AutoGKSmoothW(const double a,const double b,const double xwidth,CAutoGKState &state);`
- Line 1941: `static void       AutoGKSingular(const double a,const double b,const double alpha,const double beta,CAutoGKState &state);`
- Line 1942: `static void       AutoGKResults(CAutoGKState &state,double &v,CAutoGKReport &rep);`
- Line 1943: `static bool       AutoGKIteration(CAutoGKState &state);`
- Line 1947: `static void       AutoGKInternalPrepare(const double a,const double b,const double eps,const double xwidth,CAutoGKInternalState &state);`
- Line 1948: `static void       MHeapPop(CMatrixDouble &heap,const int heapsize,const int heapwidth);`
- Line 1949: `static void       MHeapPush(CMatrixDouble &heap,const int heapsize,const int heapwidth);`
- Line 1950: `static void       MHeapResize(CMatrixDouble &heap,int &heapsize,const int newheapsize,const int heapwidth);`
- Line 1951: `static bool       AutoGKInternalIteration(CAutoGKInternalState &state);`
- Line 1953: `static void       Func_Internal_lbl_rcomm(CAutoGKInternalState &state,int i,int j,int ns,int info,double c1,double c2,double intg,double intk,double inta,double v,double ta,double tb,double qeps);`
- Line 1954: `static bool       Func_Internal_lbl_5(CAutoGKInternalState &state,int &i,int &j,int &ns,int &info,double &c1,double &c2,double &intg,double &intk,double &inta,double &v,double &ta,double &tb,double &qeps);`
- Line 1955: `static bool       Func_Internal_lbl_7(CAutoGKInternalState &state,int &i,int &j,int &ns,int &info,double &c1,double &c2,double &intg,double &intk,double &inta,double &v,double &ta,double &tb,double &qeps);`
- Line 1956: `static bool       Func_Internal_lbl_8(CAutoGKInternalState &state,int &i,int &j,int &ns,int &info,double &c1,double &c2,double &intg,double &intk,double &inta,double &v,double &ta,double &tb,double &qeps);`
- Line 1957: `static bool       Func_Internal_lbl_11(CAutoGKInternalState &state,int &i,int &j,int &ns,int &info,double &c1,double &c2,double &intg,double &intk,double &inta,double &v,double &ta,double &tb,double &qeps);`
- Line 1958: `static bool       Func_Internal_lbl_14(CAutoGKInternalState &state,int &i,int &j,int &ns,int &info,double &c1,double &c2,double &intg,double &intk,double &inta,double &v,double &ta,double &tb,double &qeps);`
- Line 1959: `static bool       Func_Internal_lbl_16(CAutoGKInternalState &state,int &i,int &j,int &ns,int &info,double &c1,double &c2,double &intg,double &intk,double &inta,double &v,double &ta,double &tb,double &qeps);`
- Line 1960: `static bool       Func_Internal_lbl_19(CAutoGKInternalState &state,int &i,int &j,int &ns,int &info,double &c1,double &c2,double &intg,double &intk,double &inta,double &v,double &ta,double &tb,double &qeps);`
- Line 1962: `static void       Func_lbl_rcomm(CAutoGKState &state,double s,double tmp,double eps,double a,double b,double x,double t,double alpha,double beta,double v1,double v2);`
- Line 1963: `static bool       Func_lbl_5(CAutoGKState &state,double &s,double &tmp,double &eps,double &a,double &b,double &x,double &t,double &alpha,double &beta,double &v1,double &v2);`
- Line 1964: `static bool       Func_lbl_9(CAutoGKState &state,double &s,double &tmp,double &eps,double &a,double &b,double &x,double &t,double &alpha,double &beta,double &v1,double &v2);`
- Line 1965: `static bool       Func_lbl_11(CAutoGKState &state,double &s,double &tmp,double &eps,double &a,double &b,double &x,double &t,double &alpha,double &beta,double &v1,double &v2);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/bitconvert.mqh

### State tracking

- Line 41: `static void       GetBytes(const int d,uchar &bytes[]);`
- Line 42: `static void       GetBytes(const double d,uchar &bytes[]);`
- Line 43: `static int        ToInt32(uchar &bytes[]);`
- Line 44: `static double     ToDouble(uchar &bytes[]);`
- Line 45: `static bool       IsLittleEndian(void);`
- Line 346: `static bool       IsPositiveInfinity(const double x);`
- Line 347: `static bool       IsNegativeInfinity(const double x);`
- Line 348: `static bool       IsInfinity(const double x);`
- Line 349: `static bool       IsNaN(const double x);`
- Line 351: `static double     PositiveInfinity(void);`
- Line 352: `static double     NegativeInfinity(void);`
- Line 353: `static double     NaN(void);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/specialfunctions.mqh

### State tracking

- Line 42: `static double     GammaFunc(double x);`
- Line 43: `static double     LnGamma(double x,double &sgngam);`
- Line 46: `static double     GammaStirlFunc(double x);`
- Line 321: `static double     ErrorFunction(double x);`
- Line 322: `static double     ErrorFunctionC(double x);`
- Line 323: `static double     NormalDistribution(const double x);`
- Line 324: `static double     NormalPDF(const double x);`
- Line 325: `static double     NormalCDF(const double x);`
- Line 326: `static double     InvErF(const double e);`
- Line 327: `static double     InvNormalDistribution(double y0);`
- Line 328: `static double     InvNormalCDF(const double y0);`
- Line 329: `static double     BivariateNormalPDF(const double x,const double y,const double rho);`
- Line 330: `static double     BivariateNormalCDF(double x,double y,const double rho);`
- Line 333: `static double     BVNIntegrate3(double rangea,double rangeb,double x,double y,double gw,double gx);`
- Line 334: `static double     BVNIntegrate6(double rangea,double rangeb,double x,double y,double s,double gw,double gx);`
- Line 997: `static double     IncompleteGamma(const double a,const double x);`
- Line 998: `static double     IncompleteGammaC(const double a,const double x);`
- Line 999: `static double     InvIncompleteGammaC(const double a,const double y0);`
- Line 1348: `static void       Airy(const double x,double &ai,double &aip,double &bi,double &bip);`
- Line 1703: `static double     BesselJ0(double x);`
- Line 1704: `static double     BesselJ1(double x);`
- Line 1705: `static double     BesselJN(int n,double x);`
- Line 1706: `static double     BesselY0(double x);`
- Line 1707: `static double     BesselY1(double x);`
- Line 1708: `static double     BesselYN(int n,double x);`
- Line 1709: `static double     BesselI0(double x);`
- Line 1710: `static double     BesselI1(double x);`
- Line 1711: `static double     BesselK0(double x);`
- Line 1712: `static double     BesselK1(double x);`
- Line 1713: `static double     BesselKN(int nn,double x);`
- Line 1716: `static void       BesselMFirstCheb(const double c,double &b0,double &b1,double &b2);`
- Line 1717: `static void       BesselMNextCheb(const double x,const double c,double &b0,double &b1,double &b2);`
- Line 1718: `static void       BesselM1FirstCheb(const double c,double &b0,double &b1,double &b2);`
- Line 1719: `static void       BesselM1NextCheb(const double x,const double c,double &b0,double &b1,double &b2);`
- Line 1720: `static void       BesselAsympt0(const double x,double &pzero,double &qzero);`
- Line 1721: `static void       BesselAsympt1(const double x,double &pzero,double &qzero);`
- Line 2813: `static double     Beta(const double a,const double b);`
- Line 2888: `static double     IncompleteBeta(double a,double b,double x);`
- Line 2889: `static double     InvIncompleteBeta(const double a,double b,double y);`
- Line 2892: `static double     IncompleteBetaFracExpans(const double a,const double b,const double x,const double big,const double biginv);`
- Line 2893: `static double     IncompleteBetaFracExpans2(const double a,const double b,const double x,const double big,const double biginv);`
- Line 2894: `static double     IncompleteBetaPowSeries(const double a,const double b,const double x,const double maxgam);`
- Line 3677: `static double     BinomialDistribution(const int k,const int n,const double p);`
- Line 3678: `static double     BinomialComplDistribution(const int k,const int n,const double p);`
- Line 3679: `static double     InvBinomialDistribution(const int k,const int n,const double y);`
- Line 3847: `static double     ChebyshevCalculate(const int r,const int n,const double x);`
- Line 3848: `static double     ChebyshevSum(double &c[],const int r,const int n,const double x);`
- Line 3849: `static void       ChebyshevCoefficients(const int n,double &c[]);`
- Line 3850: `static void       FromChebyshev(double &a[],const int n,double &b[]);`
- Line 4034: `static double     ChiSquareDistribution(const double v,const double x);`
- Line 4035: `static double     ChiSquareComplDistribution(const double v,const double x);`
- Line 4036: `static double     InvChiSquareDistribution(const double v,const double y);`
- Line 4122: `static double     DawsonIntegral(double x);`
- Line 4245: `static double     EllipticIntegralK(const double m);`
- Line 4246: `static double     EllipticIntegralKhighPrecision(const double m1);`
- Line 4247: `static double     IncompleteEllipticIntegralK(double phi,const double m);`
- Line 4248: `static double     EllipticIntegralE(double m);`
- Line 4249: `static double     IncompleteEllipticIntegralE(const double phi,const double m);`
- Line 4634: `static double     ExponentialIntegralEi(const double x);`
- Line 4635: `static double     ExponentialIntegralEn(const double x,const int n);`
- Line 5001: `static double     FDistribution(const int a,const int b,const double x);`
- Line 5002: `static double     FComplDistribution(const int a,const int b,const double x);`
- Line 5003: `static double     InvFDistribution(const int a,const int b,const double y);`
- Line 5129: `static void       FresnelIntegral(double x,double &c,double &s);`
- Line 5298: `static double     HermiteCalculate(const int n,const double x);`
- Line 5299: `static double     HermiteSum(double &c[],const int n,const double x);`
- Line 5300: `static void       HermiteCoefficients(const int n,double &c[]);`
- Line 5383: `static void       JacobianEllipticFunctions(const double u,const double m,double &sn,double &cn,double &dn,double &ph);`
- Line 5522: `static double     LaguerreCalculate(const int n,const double x);`
- Line 5523: `static double     LaguerreSum(double &c[],const int n,const double x);`
- Line 5524: `static void       LaguerreCoefficients(const int n,double &c[]);`
- Line 5612: `static double     LegendreCalculate(const int n,const double x);`
- Line 5613: `static double     LegendreSum(double &c[],const int n,const double x);`
- Line 5614: `static void       LegendreCoefficients(const int n,double &c[]);`
- Line 5699: `static double     PoissonDistribution(const int k,const double m);`
- Line 5700: `static double     PoissonComplDistribution(const int k,const double m);`
- Line 5701: `static double     InvPoissonDistribution(const int k,const double y);`
- Line 5776: `static double     Psi(double x);`
- Line 5909: `static double     StudenttDistribution(const int k,const double t);`
- Line 5910: `static double     InvStudenttDistribution(const int k,double p);`
- Line 6082: `static void       SineCosineIntegrals(double x,double &si,double &ci);`
- Line 6083: `static void       HyperbolicSineCosineIntegrals(double x,double &shi,double &chi);`
- Line 6086: `static void       ChebIterationShiChi(const double x,const double c,double &b0,double &b1,double &b2);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/alglib.mqh

### State tracking

- Line 52: `static void       HQRndRandomize(CHighQualityRandStateShell &state);`
- Line 53: `static void       HQRndSeed(const int s1,const int s2,CHighQualityRandStateShell &state);`
- Line 54: `static double     HQRndUniformR(CHighQualityRandStateShell &state);`
- Line 55: `static int        HQRndUniformI(CHighQualityRandStateShell &state,const int n);`
- Line 56: `static double     HQRndNormal(CHighQualityRandStateShell &state);`
- Line 57: `static void       HQRndNormalV(CHighQualityRandStateShell &state,int n,CRowDouble &x);`
- Line 58: `static void       HQRndNormalV(CHighQualityRandStateShell &state,int n,vector<double> &x);`
- Line 59: `static void       HQRndNormalM(CHighQualityRandStateShell &state,int m,int n,CMatrixDouble &x);`
- Line 60: `static void       HQRndNormalM(CHighQualityRandStateShell &state,int m,int n,matrix<double> &x);`
- Line 61: `static void       HQRndUnit2(CHighQualityRandStateShell &state,double &x,double &y);`
- Line 62: `static void       HQRndNormal2(CHighQualityRandStateShell &state,double &x1,double &x2);`
- Line 63: `static double     HQRndExponential(CHighQualityRandStateShell &state,const double lambdav);`
- Line 64: `static double     HQRndDiscrete(CHighQualityRandStateShell &state,int n,CRowDouble &x);`
- Line 65: `static double     HQRndDiscrete(CHighQualityRandStateShell &state,int n,vector<double> &x);`
- Line 66: `static double     HQRndContinuous(CHighQualityRandStateShell &state,int n,CRowDouble &x);`
- Line 67: `static double     HQRndContinuous(CHighQualityRandStateShell &state,int n,vector<double> &x);`
- Line 69: `static void       KDTreeSerialize(CKDTreeShell &obj,string &s_out);`
- Line 70: `static void       KDTreeUnserialize(string s_in,CKDTreeShell &obj);`
- Line 71: `static void       KDTreeBuild(CMatrixDouble &xy,const int n,const int nx,const int ny,const int normtype,CKDTreeShell &kdt);`
- Line 72: `static void       KDTreeBuild(CMatrixDouble &xy,const int nx,const int ny,const int normtype,CKDTreeShell &kdt);`
- Line 73: `static void       KDTreeBuildTagged(CMatrixDouble &xy,int &tags[],const int n,const int nx,const int ny,const int normtype,CKDTreeShell &kdt);`
- Line 74: `static void       KDTreeBuildTagged(CMatrixDouble &xy,CRowInt &tags,const int n,const int nx,const int ny,const int normtype,CKDTreeShell &kdt);`
- Line 75: `static void       KDTreeBuildTagged(CMatrixDouble &xy,int &tags[],const int nx,const int ny,const int normtype,CKDTreeShell &kdt);`
- Line 76: `static void       KDTreeBuildTagged(CMatrixDouble &xy,CRowInt &tags,const int nx,const int ny,const int normtype,CKDTreeShell &kdt);`
- Line 77: `static void       KDTreeCreateRequestBuffer(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf);`
- Line 78: `static int        KDTreeQueryKNN(CKDTreeShell &kdt,double &x[],const int k,const bool selfmatch=true);`
- Line 79: `static int        KDTreeQueryKNN(CKDTreeShell &kdt,CRowDouble &x,const int k,const bool selfmatch=true);`
- Line 80: `static int        KDTreeQueryKNN(CKDTreeShell &kdt,vector<double> &x,const int k,const bool selfmatch=true);`
- Line 81: `static int        KDTreeTsQueryKNN(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,double &x[],const int k,const bool selfmatch=true);`
- Line 82: `static int        KDTreeTsQueryKNN(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,CRowDouble &x,const int k,const bool selfmatch=true);`
- Line 83: `static int        KDTreeTsQueryKNN(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,vector<double> &x,const int k,const bool selfmatch=true);`
- Line 84: `static int        KDTreeQueryRNN(CKDTreeShell &kdt,double &x[],const double r,const bool selfmatch=true);`
- Line 85: `static int        KDTreeQueryRNN(CKDTreeShell &kdt,CRowDouble &x,const double r,const bool selfmatch=true);`
- Line 86: `static int        KDTreeQueryRNN(CKDTreeShell &kdt,vector<double> &x,const double r,const bool selfmatch=true);`
- Line 87: `static int        KDTreeQueryRNNU(CKDTreeShell &kdt,double &x[],const double r,const bool selfmatch=true);`
- Line 88: `static int        KDTreeQueryRNNU(CKDTreeShell &kdt,CRowDouble &x,const double r,const bool selfmatch=true);`
- Line 89: `static int        KDTreeQueryRNNU(CKDTreeShell &kdt,vector<double> &x,const double r,const bool selfmatch=true);`
- Line 90: `static int        KDTreeTsQueryRNN(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,double &x[],const double r,const bool selfmatch=true);`
- Line 91: `static int        KDTreeTsQueryRNN(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,CRowDouble &x,const double r,const bool selfmatch=true);`
- Line 92: `static int        KDTreeTsQueryRNN(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,vector<double> &x,const double r,const bool selfmatch=true);`
- Line 93: `static int        KDTreeTsQueryRNNU(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,double &x[],const double r,const bool selfmatch=true);`
- Line 94: `static int        KDTreeTsQueryRNNU(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,CRowDouble &x,const double r,const bool selfmatch=true);`
- Line 95: `static int        KDTreeTsQueryRNNU(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,vector<double> &x,const double r,const bool selfmatch=true);`
- Line 96: `static int        KDTreeQueryAKNN(CKDTreeShell &kdt,double &x[],const int k,const bool selfmatch=true,const double eps=0);`
- Line 97: `static int        KDTreeQueryAKNN(CKDTreeShell &kdt,vector<double> &x,const int k,const bool selfmatch=true,const double eps=0);`
- Line 98: `static int        KDTreeQueryAKNN(CKDTreeShell &kdt,CRowDouble &x,const int k,const bool selfmatch=true,const double eps=0);`
- Line 99: `static int        KDTreeQueryBox(CKDTreeShell &kdt,double &boxmin[],double &boxmax[]);`
- Line 100: `static int        KDTreeQueryBox(CKDTreeShell &kdt,vector<double> &boxmin,vector<double> &boxmax);`
- Line 101: `static int        KDTreeQueryBox(CKDTreeShell &kdt,CRowDouble &boxmin,CRowDouble &boxmax);`
- Line 102: `static int        KDTreeTsQueryBox(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,double &boxmin[],double &boxmax[]);`
- Line 103: `static int        KDTreeTsQueryBox(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,vector<double> &boxmin,vector<double> &boxmax);`
- Line 104: `static int        KDTreeTsQueryBox(CKDTreeShell &kdt,CKDTreeRequestBufferShell &buf,CRowDouble &boxmin,CRowDouble &boxmax);`
- Line 105: `static void       KDTreeQueryResultsX(CKDTreeShell &kdt,CMatrixDouble &x);`
- Line 106: `static void       KDTreeQueryResultsXY(CKDTreeShell &kdt,CMatrixDouble &xy);`
- Line 107: `static void       KDTreeQueryResultsTags(CKDTreeShell &kdt,int &tags[]);`
- Line 108: `static void       KDTreeQueryResultsTags(CKDTreeShell &kdt,CRowInt &tags);`
- Line 109: `static void       KDTreeQueryResultsDistances(CKDTreeShell &kdt,double &r[]);`
- Line 110: `static void       KDTreeQueryResultsDistances(CKDTreeShell &kdt,vector<double> &r);`
- Line 111: `static void       KDTreeQueryResultsDistances(CKDTreeShell &kdt,CRowDouble &r);`
- Line 112: `static void       KDTreeQueryResultsXI(CKDTreeShell &kdt,CMatrixDouble &x);`
- Line 113: `static void       KDTreeQueryResultsXYI(CKDTreeShell &kdt,CMatrixDouble &xy);`
- Line 114: `static void       KDTreeQueryResultsTagsI(CKDTreeShell &kdt,int &tags[]);`
- Line 115: `static void       KDTreeQueryResultsTagsI(CKDTreeShell &kdt,CRowInt &tags);`
- Line 116: `static void       KDTreeQueryResultsDistancesI(CKDTreeShell &kdt,double &r[]);`
- Line 117: `static void       KDTreeQueryResultsDistancesI(CKDTreeShell &kdt,vector<double> &r);`
- Line 118: `static void       KDTreeQueryResultsDistancesI(CKDTreeShell &kdt,CRowDouble &r);`
- Line 121: `static void       DSOptimalSplit2(double &a[],int &c[],const int n,int &info,double &threshold,double &pal,double &pbl,double &par,double &pbr,double &cve);`
- Line 122: `static void       DSOptimalSplit2(CRowDouble &a,CRowInt &c,const int n,int &info,double &threshold,double &pal,double &pbl,double &par,double &pbr,double &cve);`
- Line 123: `static void       DSOptimalSplit2Fast(double &a[],int &c[],int &tiesbuf[],int &cntbuf[],double &bufr[],int &bufi[],const int n,const int nc,const double alpha,int &info,double &threshold,double &rms,double &cvrms);`
- Line 124: `static void       DSOptimalSplit2Fast(CRowDouble &a,CRowInt &c,CRowInt &tiesbuf,CRowInt &cntbuf,CRowDouble &bufr,CRowInt &bufi,const int n,const int nc,const double alpha,int &info,double &threshold,double &rms,double &cvrms);`
- Line 126: `static void       DFSerialize(CDecisionForestShell &obj,string &s_out);`
- Line 127: `static void       DFUnserialize(const string s_in,CDecisionForestShell &obj);`
- Line 128: `static void       DFCreateBuffer(CDecisionForestShell &model,CDecisionForestBuffer &buf);`
- Line 129: `static void       DFBuilderCreate(CDecisionForestBuilder &s);`
- Line 130: `static void       DFBuilderSetDataset(CDecisionForestBuilder &s,CMatrixDouble &xy,int npoints,int nvars,int nclasses);`
- Line 131: `static void       DFBuilderSetRndVars(CDecisionForestBuilder &s,int rndvars);`
- Line 132: `static void       DFBuilderSetRndVarsRatio(CDecisionForestBuilder &s,double f);`
- Line 133: `static void       DFBuilderSetRndVarsAuto(CDecisionForestBuilder &s);`
- Line 134: `static void       DFBuilderSetSubsampleRatio(CDecisionForestBuilder &s,double f);`
- Line 135: `static void       DFBuilderSetSeed(CDecisionForestBuilder &s,int seedval);`
- Line 136: `static void       DFBuilderSetRDFAlgo(CDecisionForestBuilder &s,int algotype);`
- Line 137: `static void       DFBuilderSetRDFSplitStrength(CDecisionForestBuilder &s,int splitstrength);`
- Line 138: `static void       DFBuilderSetImportanceTrnGini(CDecisionForestBuilder &s);`
- Line 139: `static void       DFBuilderSetImportanceOOBGini(CDecisionForestBuilder &s);`
- Line 140: `static void       DFBuilderSetImportancePermutation(CDecisionForestBuilder &s);`
- Line 141: `static void       DFBuilderSetImportanceNone(CDecisionForestBuilder &s);`
- Line 142: `static double     DFBuilderGetProgress(CDecisionForestBuilder &s);`
- Line 143: `static double     DFBuilderPeekProgress(CDecisionForestBuilder &s);`
- Line 144: `static void       DFBuilderBuildRandomForest(CDecisionForestBuilder &s,int ntrees,CDecisionForestShell &df,CDFReportShell &rep);`
- Line 145: `static double     DFBinaryCompression(CDecisionForestShell &df);`
- Line 146: `static void       DFProcess(CDecisionForestShell &df,double &x[],double &y[]);`
- Line 147: `static void       DFProcessI(CDecisionForestShell &df,double &x[],double &y[]);`
- Line 148: `static double     DFProcess0(CDecisionForestShell &model,double &x[]);`
- Line 149: `static double     DFProcess0(CDecisionForestShell &model,CRowDouble &x);`
- Line 150: `static int        DFClassify(CDecisionForestShell &model,double &x[]);`
- Line 151: `static int        DFClassify(CDecisionForestShell &model,CRowDouble &x);`
- Line 152: `static double     DFRelClsError(CDecisionForestShell &df,CMatrixDouble &xy,const int npoints);`
- Line 153: `static double     DFAvgCE(CDecisionForestShell &df,CMatrixDouble &xy,const int npoints);`
- Line 154: `static double     DFRMSError(CDecisionForestShell &df,CMatrixDouble &xy,const int npoints);`
- Line 155: `static double     DFAvgError(CDecisionForestShell &df,CMatrixDouble &xy,const int npoints);`
- Line 156: `static double     DFAvgRelError(CDecisionForestShell &df,CMatrixDouble &xy,const int npoints);`
- Line 157: `static void       DFBuildRandomDecisionForest(CMatrixDouble &xy,const int npoints,const int nvars,const int nclasses,const int ntrees,const double r,int &info,CDecisionForestShell &df,CDFReportShell &rep);`
- Line 158: `static void       DFBuildRandomDecisionForestX1(CMatrixDouble &xy,const int npoints,const int nvars,const int nclasses,const int ntrees,int nrndvars,const double r,int &info,CDecisionForestShell &df,CDFReportShell &rep);`
- Line 160: `static void       ClusterizerCreate(CClusterizerState &s);`
- Line 161: `static void       ClusterizerSetPoints(CClusterizerState &s,CMatrixDouble &xy,int npoints,int nfeatures,int disttype);`
- Line 162: `static void       ClusterizerSetPoints(CClusterizerState &s,CMatrixDouble &xy,int disttype);`
- Line 163: `static void       ClusterizerSetDistances(CClusterizerState &s,CMatrixDouble &d,int npoints,bool IsUpper);`
- Line 164: `static void       ClusterizerSetDistances(CClusterizerState &s,CMatrixDouble &d,bool IsUpper);`
- Line 165: `static void       ClusterizerSetAHCAlgo(CClusterizerState &s,int algo);`
- Line 166: `static void       ClusterizerSetKMeansLimits(CClusterizerState &s,int restarts,int maxits);`
- Line 167: `static void       ClusterizerSetKMeansInit(CClusterizerState &s,int initalgo);`
- Line 168: `static void       ClusterizerSetSeed(CClusterizerState &s,int seed);`
- Line 169: `static void       ClusterizerRunAHC(CClusterizerState &s,CAHCReport &rep);`
- Line 170: `static void       ClusterizerRunKMeans(CClusterizerState &s,int k,CKmeansReport &rep);`
- Line 171: `static void       ClusterizerGetDistances(CMatrixDouble &xy,int npoints,int nfeatures,int disttype,CMatrixDouble &d);`
- Line 172: `static void       ClusterizerGetKClusters(CAHCReport &rep,int k,CRowInt &cidx,CRowInt &cz);`
- Line 173: `static void       ClusterizerSeparatedByDist(CAHCReport &rep,double r,int &k,CRowInt &cidx,CRowInt &cz);`
- Line 174: `static void       ClusterizerSeparatedByCorr(CAHCReport &rep,double r,int &k,CRowInt &cidx,CRowInt &cz);`
- Line 175: `static void       KMeansGenerate(CMatrixDouble &xy,const int npoints,const int nvars,const int k,const int restarts,int &info,CMatrixDouble &c,int &xyc[]);`
- Line 177: `static void       FisherLDA(CMatrixDouble &xy,const int npoints,const int nvars,const int nclasses,int &info,double &w[]);`
- Line 178: `static void       FisherLDA(CMatrixDouble &xy,const int npoints,const int nvars,const int nclasses,int &info,CRowDouble &w);`
- Line 179: `static void       FisherLDAN(CMatrixDouble &xy,const int npoints,const int nvars,const int nclasses,int &info,CMatrixDouble &w);`
- Line 181: `static void       LRBuild(CMatrixDouble &xy,const int npoints,const int nvars,int &info,CLinearModelShell &lm,CLRReportShell &ar);`
- Line 182: `static void       LRBuildS(CMatrixDouble &xy,double &s[],const int npoints,const int nvars,int &info,CLinearModelShell &lm,CLRReportShell &ar);`
- Line 183: `static void       LRBuildS(CMatrixDouble &xy,CRowDouble &s,const int npoints,const int nvars,int &info,CLinearModelShell &lm,CLRReportShell &ar);`
- Line 184: `static void       LRBuildZS(CMatrixDouble &xy,double &s[],const int npoints,const int nvars,int &info,CLinearModelShell &lm,CLRReportShell &ar);`
- Line 185: `static void       LRBuildZS(CMatrixDouble &xy,CRowDouble &s,const int npoints,const int nvars,int &info,CLinearModelShell &lm,CLRReportShell &ar);`
- Line 186: `static void       LRBuildZ(CMatrixDouble &xy,const int npoints,const int nvars,int &info,CLinearModelShell &lm,CLRReportShell &ar);`
- Line 187: `static void       LRUnpack(CLinearModelShell &lm,double &v[],int &nvars);`
- Line 188: `static void       LRUnpack(CLinearModelShell &lm,CRowDouble &v,int &nvars);`
- Line 189: `static void       LRPack(double &v[],const int nvars,CLinearModelShell &lm);`
- Line 190: `static void       LRPack(CRowDouble &v,const int nvars,CLinearModelShell &lm);`
- Line 191: `static double     LRProcess(CLinearModelShell &lm,double &x[]);`
- Line 192: `static double     LRProcess(CLinearModelShell &lm,CRowDouble &x);`
- Line 193: `static double     LRRMSError(CLinearModelShell &lm,CMatrixDouble &xy,const int npoints);`
- Line 194: `static double     LRAvgError(CLinearModelShell &lm,CMatrixDouble &xy,const int npoints);`
- Line 195: `static double     LRAvgRelError(CLinearModelShell &lm,CMatrixDouble &xy,const int npoints);`
- Line 197: `static void       MLPSerialize(CMultilayerPerceptronShell &obj,string &s_out);`
- Line 198: `static void       MLPUnserialize(const string s_in,CMultilayerPerceptronShell &obj);`
- Line 199: `static void       MLPCreate0(const int nin,const int nout,CMultilayerPerceptronShell &network);`
- Line 200: `static void       MLPCreate1(const int nin,int nhid,const int nout,CMultilayerPerceptronShell &network);`
- Line 201: `static void       MLPCreate2(const int nin,const int nhid1,const int nhid2,const int nout,CMultilayerPerceptronShell &network);`
- Line 202: `static void       MLPCreateB0(const int nin,const int nout,const double b,const double d,CMultilayerPerceptronShell &network);`
- Line 203: `static void       MLPCreateB1(const int nin,int nhid,const int nout,const double b,const double d,CMultilayerPerceptronShell &network);`
- Line 204: `static void       MLPCreateB2(const int nin,const int nhid1,const int nhid2,const int nout,const double b,const double d,CMultilayerPerceptronShell &network);`
- Line 205: `static void       MLPCreateR0(const int nin,const int nout,double a,const double b,CMultilayerPerceptronShell &network);`
- Line 206: `static void       MLPCreateR1(const int nin,int nhid,const int nout,const double a,const double b,CMultilayerPerceptronShell &network);`
- Line 207: `static void       MLPCreateR2(const int nin,const int nhid1,const int nhid2,const int nout,const double a,const double b,CMultilayerPerceptronShell &network);`
- Line 208: `static void       MLPCreateC0(const int nin,const int nout,CMultilayerPerceptronShell &network);`
- Line 209: `static void       MLPCreateC1(const int nin,int nhid,const int nout,CMultilayerPerceptronShell &network);`
- Line 210: `static void       MLPCreateC2(const int nin,const int nhid1,const int nhid2,const int nout,CMultilayerPerceptronShell &network);`
- Line 211: `static void       MLPRandomize(CMultilayerPerceptronShell &network);`
- Line 212: `static void       MLPRandomizeFull(CMultilayerPerceptronShell &network);`
- Line 213: `static void       MLPInitPreprocessor(CMultilayerPerceptronShell &network,CMatrixDouble &xy,int ssize);`
- Line 214: `static void       MLPProperties(CMultilayerPerceptronShell &network,int &nin,int &nout,int &wcount);`
- Line 215: `static int        MLPGetInputsCount(CMultilayerPerceptronShell &network);`
- Line 216: `static int        MLPGetOutputsCount(CMultilayerPerceptronShell &network);`
- Line 217: `static int        MLPGetWeightsCount(CMultilayerPerceptronShell &network);`
- Line 218: `static bool       MLPIsSoftMax(CMultilayerPerceptronShell &network);`
- Line 219: `static int        MLPGetLayersCount(CMultilayerPerceptronShell &network);`
- Line 220: `static int        MLPGetLayerSize(CMultilayerPerceptronShell &network,const int k);`
- Line 221: `static void       MLPGetInputScaling(CMultilayerPerceptronShell &network,const int i,double &mean,double &sigma);`
- Line 222: `static void       MLPGetOutputScaling(CMultilayerPerceptronShell &network,const int i,double &mean,double &sigma);`
- Line 223: `static void       MLPGetNeuronInfo(CMultilayerPerceptronShell &network,const int k,const int i,int &fkind,double &threshold);`
- Line 224: `static double     MLPGetWeight(CMultilayerPerceptronShell &network,const int k0,const int i0,const int k1,const int i1);`
- Line 225: `static void       MLPSetInputScaling(CMultilayerPerceptronShell &network,const int i,const double mean,const double sigma);`
- Line 226: `static void       MLPSetOutputScaling(CMultilayerPerceptronShell &network,const int i,const double mean,const double sigma);`
- Line 227: `static void       MLPSetNeuronInfo(CMultilayerPerceptronShell &network,const int k,const int i,int fkind,double threshold);`
- Line 228: `static void       MLPSetWeight(CMultilayerPerceptronShell &network,const int k0,const int i0,const int k1,const int i1,const double w);`
- Line 229: `static void       MLPActivationFunction(const double net,const int k,double &f,double &df,double &d2f);`
- Line 230: `static void       MLPProcess(CMultilayerPerceptronShell &network,double &x[],double &y[]);`
- Line 231: `static void       MLPProcessI(CMultilayerPerceptronShell &network,double &x[],double &y[]);`
- Line 232: `static double     MLPError(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int ssize);`
- Line 233: `static double     MLPErrorSparse(CMultilayerPerceptronShell &network,CSparseMatrix &xy,int npoints);`
- Line 234: `static double     MLPErrorN(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int ssize);`
- Line 235: `static int        MLPClsError(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int ssize);`
- Line 236: `static double     MLPRelClsError(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int npoints);`
- Line 237: `static double     MLPRelClsErrorSparse(CMultilayerPerceptronShell &network,CSparseMatrix &xy,int npoints);`
- Line 238: `static double     MLPAvgCE(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int npoints);`
- Line 239: `static double     MLPAvgCESparse(CMultilayerPerceptronShell &network,CSparseMatrix &xy,int npoints);`
- Line 240: `static double     MLPRMSError(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int npoints);`
- Line 241: `static double     MLPRMSErrorSparse(CMultilayerPerceptronShell &network,CSparseMatrix &xy,int npoints);`
- Line 242: `static double     MLPAvgError(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int npoints);`
- Line 243: `static double     MLPAvgErrorSparse(CMultilayerPerceptronShell &network,CSparseMatrix &xy,int npoints);`
- Line 244: `static double     MLPAvgRelError(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int npoints);`
- Line 245: `static double     MLPAvgRelErrorSparse(CMultilayerPerceptronShell &network,CSparseMatrix &xy,int npoints);`
- Line 246: `static void       MLPGrad(CMultilayerPerceptronShell &network,double &x[],double &desiredy[],double &e,double &grad[]);`
- Line 247: `static void       MLPGradN(CMultilayerPerceptronShell &network,double &x[],double &desiredy[],double &e,double &grad[]);`
- Line 248: `static void       MLPGradBatch(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int ssize,double &e,double &grad[]);`
- Line 249: `static void       MLPGradBatch(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int ssize,double &e,CRowDouble &grad);`
- Line 250: `static void       MLPGradBatchSparse(CMultilayerPerceptronShell &network,CSparseMatrix &xy,int ssize,double &e,CRowDouble &grad);`
- Line 251: `static void       MLPGradBatchSubset(CMultilayerPerceptronShell &network,CMatrixDouble &xy,int setsize,CRowInt &idx,int subsetsize,double &e,CRowDouble &grad);`
- Line 252: `static void       MLPGradBatchSparseSubset(CMultilayerPerceptronShell &network,CSparseMatrix &xy,int setsize,CRowInt &idx,int subsetsize,double &e,CRowDouble &grad);`
- Line 253: `static void       MLPGradNBatch(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int ssize,double &e,double &grad[]);`
- Line 254: `static void       MLPGradNBatch(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int ssize,double &e,CRowDouble &grad);`
- Line 255: `static void       MLPHessianNBatch(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int ssize,double &e,double &grad[],CMatrixDouble &h);`
- Line 256: `static void       MLPHessianNBatch(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int ssize,double &e,CRowDouble &grad,CMatrixDouble &h);`
- Line 257: `static void       MLPHessianBatch(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int ssize,double &e,double &grad[],CMatrixDouble &h);`
- Line 258: `static void       MLPHessianBatch(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int ssize,double &e,CRowDouble &grad,CMatrixDouble &h);`
- Line 259: `static void       MLPAllErrorsSubset(CMultilayerPerceptronShell &network,CMatrixDouble &xy,int setsize,CRowInt &subset,int subsetsize,CModelErrors &rep);`
- Line 260: `static void       MLPAllErrorsSparseSubset(CMultilayerPerceptronShell &network,CSparseMatrix &xy,int setsize,CRowInt &subset,int subsetsize,CModelErrors &rep);`
- Line 261: `static double     MLPErrorSubset(CMultilayerPerceptronShell &network,CMatrixDouble &xy,int setsize,CRowInt &subset,int subsetsize);`
- Line 262: `static double     MLPErrorSparseSubset(CMultilayerPerceptronShell &network,CSparseMatrix &xy,int setsize,CRowInt &subset,int subsetsize);`
- Line 264: `static void       MNLTrainH(CMatrixDouble &xy,const int npoints,const int nvars,const int nclasses,int &info,CLogitModelShell &lm,CMNLReportShell &rep);`
- Line 265: `static void       MNLProcess(CLogitModelShell &lm,double &x[],double &y[]);`
- Line 266: `static void       MNLProcess(CLogitModelShell &lm,CRowDouble &x,CRowDouble &y);`
- Line 267: `static void       MNLProcessI(CLogitModelShell &lm,double &x[],double &y[]);`
- Line 268: `static void       MNLProcessI(CLogitModelShell &lm,CRowDouble &x,CRowDouble &y);`
- Line 269: `static void       MNLUnpack(CLogitModelShell &lm,CMatrixDouble &a,int &nvars,int &nclasses);`
- Line 270: `static void       MNLPack(CMatrixDouble &a,const int nvars,const int nclasses,CLogitModelShell &lm);`
- Line 271: `static double     MNLAvgCE(CLogitModelShell &lm,CMatrixDouble &xy,const int npoints);`
- Line 272: `static double     MNLRelClsError(CLogitModelShell &lm,CMatrixDouble &xy,const int npoints);`
- Line 273: `static double     MNLRMSError(CLogitModelShell &lm,CMatrixDouble &xy,const int npoints);`
- Line 274: `static double     MNLAvgError(CLogitModelShell &lm,CMatrixDouble &xy,const int npoints);`
- Line 275: `static double     MNLAvgRelError(CLogitModelShell &lm,CMatrixDouble &xy,const int ssize);`
- Line 276: `static int        MNLClsError(CLogitModelShell &lm,CMatrixDouble &xy,const int npoints);`
- Line 278: `static void       MCPDCreate(const int n,CMCPDStateShell &s);`
- Line 279: `static void       MCPDCreateEntry(const int n,const int entrystate,CMCPDStateShell &s);`
- Line 280: `static void       MCPDCreateExit(const int n,const int exitstate,CMCPDStateShell &s);`
- Line 281: `static void       MCPDCreateEntryExit(const int n,const int entrystate,const int exitstate,CMCPDStateShell &s);`
- Line 282: `static void       MCPDAddTrack(CMCPDStateShell &s,CMatrixDouble &xy,const int k);`
- Line 283: `static void       MCPDAddTrack(CMCPDStateShell &s,CMatrixDouble &xy);`
- Line 284: `static void       MCPDSetEC(CMCPDStateShell &s,CMatrixDouble &ec);`
- Line 285: `static void       MCPDAddEC(CMCPDStateShell &s,const int i,const int j,const double c);`
- Line 286: `static void       MCPDSetBC(CMCPDStateShell &s,CMatrixDouble &bndl,CMatrixDouble &bndu);`
- Line 287: `static void       MCPDAddBC(CMCPDStateShell &s,const int i,const int j,const double bndl,const double bndu);`
- Line 288: `static void       MCPDSetLC(CMCPDStateShell &s,CMatrixDouble &c,int &ct[],const int k);`
- Line 289: `static void       MCPDSetLC(CMCPDStateShell &s,CMatrixDouble &c,CRowInt &ct,const int k);`
- Line 290: `static void       MCPDSetLC(CMCPDStateShell &s,CMatrixDouble &c,int &ct[]);`
- Line 291: `static void       MCPDSetLC(CMCPDStateShell &s,CMatrixDouble &c,CRowInt &ct);`
- Line 292: `static void       MCPDSetTikhonovRegularizer(CMCPDStateShell &s,const double v);`
- Line 293: `static void       MCPDSetPrior(CMCPDStateShell &s,CMatrixDouble &pp);`
- Line 294: `static void       MCPDSetPredictionWeights(CMCPDStateShell &s,double &pw[]);`
- Line 295: `static void       MCPDSetPredictionWeights(CMCPDStateShell &s,CRowDouble &pw);`
- Line 296: `static void       MCPDSolve(CMCPDStateShell &s);`
- Line 297: `static void       MCPDResults(CMCPDStateShell &s,CMatrixDouble &p,CMCPDReportShell &rep);`
- Line 299: `static void       MLPTrainLM(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,int &info,CMLPReportShell &rep);`
- Line 300: `static void       MLPTrainLBFGS(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,const double wstep,int maxits,int &info,CMLPReportShell &rep);`
- Line 301: `static void       MLPTrainES(CMultilayerPerceptronShell &network,CMatrixDouble &trnxy,const int trnsize,CMatrixDouble &valxy,const int valsize,const double decay,const int restarts,int &info,CMLPReportShell &rep);`
- Line 302: `static void       MLPKFoldCVLBFGS(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,const double wstep,const int maxits,const int foldscount,int &info,CMLPReportShell &rep,CMLPCVReportShell &cvrep);`
- Line 303: `static void       MLPKFoldCVLM(CMultilayerPerceptronShell &network,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,const int foldscount,int &info,CMLPReportShell &rep,CMLPCVReportShell &cvrep);`
- Line 304: `static void       MLPCreateTrainer(int nin,int nout,CMLPTrainer &s);`
- Line 305: `static void       MLPCreateTrainerCls(int nin,int nclasses,CMLPTrainer &s);`
- Line 306: `static void       MLPSetDataset(CMLPTrainer &s,CMatrixDouble &xy,int npoints);`
- Line 307: `static void       MLPSetSparseDataset(CMLPTrainer &s,CSparseMatrix &xy,int npoints);`
- Line 308: `static void       MLPSetDecay(CMLPTrainer &s,double decay);`
- Line 309: `static void       MLPSetCond(CMLPTrainer &s,double wstep,int maxits);`
- Line 310: `static void       MLPSetAlgoBatch(CMLPTrainer &s);`
- Line 311: `static void       MLPTrainNetwork(CMLPTrainer &s,CMultilayerPerceptronShell &network,int nrestarts,CMLPReportShell &rep);`
- Line 312: `static void       MLPStartTraining(CMLPTrainer &s,CMultilayerPerceptronShell &network,bool randomstart);`
- Line 313: `static bool       MLPContinueTraining(CMLPTrainer &s,CMultilayerPerceptronShell &network);`
- Line 315: `static void       MLPECreate0(const int nin,const int nout,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 316: `static void       MLPECreate1(const int nin,int nhid,const int nout,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 317: `static void       MLPECreate2(const int nin,const int nhid1,const int nhid2,const int nout,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 318: `static void       MLPECreateB0(const int nin,const int nout,const double b,const double d,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 319: `static void       MLPECreateB1(const int nin,int nhid,const int nout,const double b,const double d,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 320: `static void       MLPECreateB2(const int nin,const int nhid1,const int nhid2,const int nout,const double b,const double d,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 321: `static void       MLPECreateR0(const int nin,const int nout,const double a,const double b,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 322: `static void       MLPECreateR1(const int nin,int nhid,const int nout,const double a,const double b,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 323: `static void       MLPECreateR2(const int nin,const int nhid1,const int nhid2,const int nout,const double a,const double b,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 324: `static void       MLPECreateC0(const int nin,const int nout,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 325: `static void       MLPECreateC1(const int nin,int nhid,const int nout,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 326: `static void       MLPECreateC2(const int nin,const int nhid1,const int nhid2,const int nout,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 327: `static void       MLPECreateFromNetwork(CMultilayerPerceptronShell &network,const int ensemblesize,CMLPEnsembleShell &ensemble);`
- Line 328: `static void       MLPERandomize(CMLPEnsembleShell &ensemble);`
- Line 329: `static void       MLPEProperties(CMLPEnsembleShell &ensemble,int &nin,int &nout);`
- Line 330: `static bool       MLPEIsSoftMax(CMLPEnsembleShell &ensemble);`
- Line 331: `static void       MLPEProcess(CMLPEnsembleShell &ensemble,double &x[],double &y[]);`
- Line 332: `static void       MLPEProcessI(CMLPEnsembleShell &ensemble,double &x[],double &y[]);`
- Line 333: `static double     MLPERelClsError(CMLPEnsembleShell &ensemble,CMatrixDouble &xy,const int npoints);`
- Line 334: `static double     MLPEAvgCE(CMLPEnsembleShell &ensemble,CMatrixDouble &xy,const int npoints);`
- Line 335: `static double     MLPERMSError(CMLPEnsembleShell &ensemble,CMatrixDouble &xy,const int npoints);`
- Line 336: `static double     MLPEAvgError(CMLPEnsembleShell &ensemble,CMatrixDouble &xy,const int npoints);`
- Line 337: `static double     MLPEAvgRelError(CMLPEnsembleShell &ensemble,CMatrixDouble &xy,const int npoints);`
- Line 338: `static void       MLPEBaggingLM(CMLPEnsembleShell &ensemble,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,int &info,CMLPReportShell &rep,CMLPCVReportShell &ooberrors);`
- Line 339: `static void       MLPEBaggingLBFGS(CMLPEnsembleShell &ensemble,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,const double wstep,const int maxits,int &info,CMLPReportShell &rep,CMLPCVReportShell &ooberrors);`
- Line 340: `static void       MLPETrainES(CMLPEnsembleShell &ensemble,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,int &info,CMLPReportShell &rep);`
- Line 341: `static void       MLPTrainEnsembleES(CMLPTrainer &s,CMLPEnsembleShell &ensemble,int nrestarts,CMLPReportShell &rep);`
- Line 343: `static void       PCABuildBasis(CMatrixDouble &x,const int npoints,const int nvars,int &info,double &s2[],CMatrixDouble &v);`
- Line 344: `static void       PCABuildBasis(CMatrixDouble &x,const int npoints,const int nvars,int &info,CRowDouble &s2,CMatrixDouble &v);`
- Line 345: `static void       PCATruncatedSubspace(CMatrixDouble &x,int npoints,int nvars,int nneeded,double eps,int maxits,CRowDouble &s2,CMatrixDouble &v);`
- Line 346: `static void       PCATruncatedSubspaceSparse(CSparseMatrix &x,int npoints,int nvars,int nneeded,double eps,int maxits,CRowDouble &s2,CMatrixDouble &v);`
- Line 348: `static void       ODESolverRKCK(double &y[],const int n,double &x[],const int m,const double eps,const double h,CODESolverStateShell &state);`
- Line 349: `static void       ODESolverRKCK(double &y[],double &x[],const double eps,const double h,CODESolverStateShell &state);`
- Line 350: `static bool       ODESolverIteration(CODESolverStateShell &state);`
- Line 351: `static void       ODESolverSolve(CODESolverStateShell &state,CNDimensional_ODE_RP &diff,CObject &obj);`
- Line 352: `static void       ODESolverResults(CODESolverStateShell &state,int &m,double &xtbl[],CMatrixDouble &ytbl,CODESolverReportShell &rep);`
- Line 354: `static void       FilterSMA(CRowDouble &x,int n,int k);`
- Line 355: `static void       FilterSMA(CRowDouble &x,int k);`
- Line 356: `static void       FilterEMA(CRowDouble &x,int n,double alpha);`
- Line 357: `static void       FilterEMA(CRowDouble &x,double alpha);`
- Line 358: `static void       FilterLRMA(CRowDouble &x,int n,int k);`
- Line 359: `static void       FilterLRMA(CRowDouble &x,int k);`
- Line 361: `static void       SSACreate(CSSAModel &s);`
- Line 362: `static void       SSASetWindow(CSSAModel &s,int windowwidth);`
- Line 363: `static void       SSASetSeed(CSSAModel &s,int seed);`
- Line 364: `static void       SSASetPowerUpLength(CSSAModel &s,int pwlen);`
- Line 365: `static void       SSASetMemoryLimit(CSSAModel &s,int memlimit);`
- Line 366: `static void       SSAAddSequence(CSSAModel &s,CRowDouble &x,int n);`
- Line 367: `static void       SSAAddSequence(CSSAModel &s,CRowDouble &x);`
- Line 368: `static void       SSAAppendPointAndUpdate(CSSAModel &s,double x,double updateits);`
- Line 369: `static void       SSAAppendSequenceAndUpdate(CSSAModel &s,CRowDouble &x,int nticks,double updateits);`
- Line 370: `static void       SSAAppendSequenceAndUpdate(CSSAModel &s,CRowDouble &x,double updateits);`
- Line 371: `static void       SSASetAlgoPrecomputed(CSSAModel &s,CMatrixDouble &a,int windowwidth,int nbasis);`
- Line 372: `static void       SSASetAlgoPrecomputed(CSSAModel &s,CMatrixDouble &a);`
- Line 373: `static void       SSASetAlgoTopKDirect(CSSAModel &s,int topk);`
- Line 374: `static void       SSASetAlgoTopKRealtime(CSSAModel &s,int topk);`
- Line 375: `static void       SSAClearData(CSSAModel &s);`
- Line 376: `static void       SSAGetBasis(CSSAModel &s,CMatrixDouble &a,CRowDouble &sv,int &windowwidth,int &nbasis);`
- Line 377: `static void       SSAGetLRR(CSSAModel &s,CRowDouble &a,int &windowwidth);`
- Line 378: `static void       SSAAnalyzeLastWindow(CSSAModel &s,CRowDouble &trend,CRowDouble &noise,int &nticks);`
- Line 379: `static void       SSAAnalyzeLast(CSSAModel &s,int nticks,CRowDouble &trend,CRowDouble &noise);`
- Line 380: `static void       SSAAnalyzeSequence(CSSAModel &s,CRowDouble &data,int nticks,CRowDouble &trend,CRowDouble &noise);`
- Line 381: `static void       SSAAnalyzeSequence(CSSAModel &s,CRowDouble &data,CRowDouble &trend,CRowDouble &noise);`
- Line 382: `static void       SSAForecastLast(CSSAModel &s,int nticks,CRowDouble &trend);`
- Line 383: `static void       SSAForecastSequence(CSSAModel &s,CRowDouble &data,int datalen,int forecastlen,bool applysmoothing,CRowDouble &trend);`
- Line 384: `static void       SSAForecastSequence(CSSAModel &s,CRowDouble &data,int forecastlen,CRowDouble &trend);`
- Line 385: `static void       SSAForecastAvgLast(CSSAModel &s,int m,int nticks,CRowDouble &trend);`
- Line 386: `static void       SSAForecastAvgSequence(CSSAModel &s,CRowDouble &data,int datalen,int m,int forecastlen,bool applysmoothing,CRowDouble &trend);`
- Line 387: `static void       SSAForecastAvgSequence(CSSAModel &s,CRowDouble &data,int m,int forecastlen,CRowDouble &trend);`
- Line 389: `static void       KNNSerialize(CKNNModel &obj,string &s_out);`
- Line 390: `static void       KNNUnserialize(const string s_in,CKNNModel &obj);`
- Line 391: `static void       KNNCreateBuffer(CKNNModel &model,CKNNBuffer &buf);`
- Line 392: `static void       KNNBuilderCreate(CKNNBuilder &s);`
- Line 393: `static void       KNNBuilderSetDatasetReg(CKNNBuilder &s,CMatrixDouble &xy,int npoints,int nvars,int nout);`
- Line 394: `static void       KNNBuilderSetDatasetCLS(CKNNBuilder &s,CMatrixDouble &xy,int npoints,int nvars,int nclasses);`
- Line 395: `static void       KNNBuilderSetNorm(CKNNBuilder &s,int nrmtype);`
- Line 396: `static void       KNNBuilderBuildKNNModel(CKNNBuilder &s,int k,double eps,CKNNModel &model,CKNNReport &rep);`
- Line 397: `static void       KNNRewriteKEps(CKNNModel &model,int k,double eps);`
- Line 398: `static void       KNNProcess(CKNNModel &model,CRowDouble &x,CRowDouble &y);`
- Line 399: `static double     KNNProcess0(CKNNModel &model,CRowDouble &x);`
- Line 400: `static int        KNNClassify(CKNNModel &model,CRowDouble &x);`
- Line 401: `static void       KNNProcessI(CKNNModel &model,CRowDouble &x,CRowDouble &y);`
- Line 402: `static void       KNNTsProcess(CKNNModel &model,CKNNBuffer &buf,CRowDouble &x,CRowDouble &y);`
- Line 403: `static double     KNNRelClsError(CKNNModel &model,CMatrixDouble &xy,int npoints);`
- Line 404: `static double     KNNAvgCE(CKNNModel &model,CMatrixDouble &xy,int npoints);`
- Line 405: `static double     KNNRMSError(CKNNModel &model,CMatrixDouble &xy,int npoints);`
- Line 406: `static double     KNNAvgError(CKNNModel &model,CMatrixDouble &xy,int npoints);`
- Line 407: `static double     KNNAvgRelError(CKNNModel &model,CMatrixDouble &xy,int npoints);`
- Line 408: `static void       KNNAllErrors(CKNNModel &model,CMatrixDouble &xy,int npoints,CKNNReport &rep);`
- Line 411: `static void       FFTC1D(complex &a[],const int n);`
- Line 412: `static void       FFTC1D(complex &a[]);`
- Line 413: `static void       FFTC1DInv(complex &a[],const int n);`
- Line 414: `static void       FFTC1DInv(complex &a[]);`
- Line 415: `static void       FFTR1D(double &a[],const int n,complex &f[]);`
- Line 416: `static void       FFTR1D(double &a[],complex &f[]);`
- Line 417: `static void       FFTR1DInv(complex &f[],const int n,double &a[]);`
- Line 418: `static void       FFTR1DInv(complex &f[],double &a[]);`
- Line 419: `static void       FFTC1D(CRowComplex &a,const int n);`
- Line 420: `static void       FFTC1D(CRowComplex &a);`
- Line 421: `static void       FFTC1DInv(CRowComplex &a,const int n);`
- Line 422: `static void       FFTC1DInv(CRowComplex &a);`
- Line 423: `static void       FFTR1D(CRowDouble &a,const int n,CRowComplex &f);`
- Line 424: `static void       FFTR1D(CRowDouble &a,CRowComplex &f);`
- Line 425: `static void       FFTR1DInv(CRowComplex &f,const int n,CRowDouble &a);`
- Line 426: `static void       FFTR1DInv(CRowComplex &f,CRowDouble &a);`
- Line 428: `static void       ConvC1D(complex &a[],const int m,complex &b[],const int n,complex &r[]);`
- Line 429: `static void       ConvC1DInv(complex &a[],const int m,complex &b[],const int n,complex &r[]);`
- Line 430: `static void       ConvC1DCircular(complex &s[],const int m,complex &r[],const int n,complex &c[]);`
- Line 431: `static void       ConvC1DCircularInv(complex &a[],const int m,complex &b[],const int n,complex &r[]);`
- Line 432: `static void       ConvR1D(double &a[],const int m,double &b[],const int n,double &r[]);`
- Line 433: `static void       ConvR1DInv(double &a[],const int m,double &b[],const int n,double &r[]);`
- Line 434: `static void       ConvR1DCircular(double &s[],const int m,double &r[],const int n,double &c[]);`
- Line 435: `static void       ConvR1DCircularInv(double &a[],const int m,double &b[],const int n,double &r[]);`
- Line 436: `static void       CorrC1D(complex &signal[],const int n,complex &pattern[],const int m,complex &r[]);`
- Line 437: `static void       CorrC1DCircular(complex &signal[],const int m,complex &pattern[],const int n,complex &c[]);`
- Line 438: `static void       CorrR1D(double &signal[],const int n,double &pattern[],const int m,double &r[]);`
- Line 439: `static void       CorrR1DCircular(double &signal[],const int m,double &pattern[],const int n,double &c[]);`
- Line 441: `static void       FHTR1D(double &a[],const int n);`
- Line 442: `static void       FHTR1DInv(double &a[],const int n);`
- Line 445: `static void       GQGenerateRec(double &alpha[],double &beta[],const double mu0,const int n,int &info,double &x[],double &w[]);`
- Line 446: `static void       GQGenerateGaussLobattoRec(double &alpha[],double &beta[],const double mu0,const double a,const double b,const int n,int &info,double &x[],double &w[]);`
- Line 447: `static void       GQGenerateGaussRadauRec(double &alpha[],double &beta[],const double mu0,const double a,const int n,int &info,double &x[],double &w[]);`
- Line 448: `static void       GQGenerateGaussLegendre(const int n,int &info,double &x[],double &w[]);`
- Line 449: `static void       GQGenerateGaussJacobi(const int n,const double alpha,const double beta,int &info,double &x[],double &w[]);`
- Line 450: `static void       GQGenerateGaussLaguerre(const int n,const double alpha,int &info,double &x[],double &w[]);`
- Line 451: `static void       GQGenerateGaussHermite(const int n,int &info,double &x[],double &w[]);`
- Line 453: `static void       GKQGenerateRec(double &alpha[],double &beta[],const double mu0,const int n,int &info,double &x[],double &wkronrod[],double &wgauss[]);`
- Line 454: `static void       GKQGenerateGaussLegendre(const int n,int &info,double &x[],double &wkronrod[],double &wgauss[]);`
- Line 455: `static void       GKQGenerateGaussJacobi(const int n,const double alpha,const double beta,int &info,double &x[],double &wkronrod[],double &wgauss[]);`
- Line 456: `static void       GKQLegendreCalc(const int n,int &info,double &x[],double &wkronrod[],double &wgauss[]);`
- Line 457: `static void       GKQLegendreTbl(const int n,double &x[],double &wkronrod[],double &wgauss[],double &eps);`
- Line 459: `static void       AutoGKSmooth(const double a,const double b,CAutoGKStateShell &state);`
- Line 460: `static void       AutoGKSmoothW(const double a,const double b,double xwidth,CAutoGKStateShell &state);`
- Line 461: `static void       AutoGKSingular(const double a,const double b,const double alpha,const double beta,CAutoGKStateShell &state);`
- Line 462: `static bool       AutoGKIteration(CAutoGKStateShell &state);`
- Line 463: `static void       AutoGKIntegrate(CAutoGKStateShell &state,CIntegrator1_Func &func,CObject &obj);`
- Line 464: `static void       AutoGKResults(CAutoGKStateShell &state,double &v,CAutoGKReportShell &rep);`
- Line 467: `static void       IDWSerialize(CIDWModelShell &obj,string &s_out);`
- Line 468: `static void       IDWUnserialize(string s_in,CIDWModelShell &obj);`
- Line 469: `static void       IDWCreateCalcBuffer(CIDWModelShell &s,CIDWCalcBuffer &buf);`
- Line 470: `static void       IDWBuilderCreate(int nx,int ny,CIDWBuilder &state);`
- Line 471: `static void       IDWBuilderSetNLayers(CIDWBuilder &state,int nlayers);`
- Line 472: `static void       IDWBuilderSetPoints(CIDWBuilder &state,CMatrixDouble &xy,int n);`
- Line 473: `static void       IDWBuilderSetPoints(CIDWBuilder &state,CMatrixDouble &xy);`
- Line 474: `static void       IDWBuilderSetAlgoMSTAB(CIDWBuilder &state,double srad);`
- Line 475: `static void       IDWBuilderSetAlgoTextBookShepard(CIDWBuilder &state,double p);`
- Line 476: `static void       IDWBuilderSetAlgoTextBookModShepard(CIDWBuilder &state,double r);`
- Line 477: `static void       IDWBuilderSetUserTerm(CIDWBuilder &state,double v);`
- Line 478: `static void       IDWBuilderSetConstTerm(CIDWBuilder &state);`
- Line 479: `static void       IDWBuilderSetZeroTerm(CIDWBuilder &state);`
- Line 480: `static double     IDWCalc1(CIDWModelShell &s,double x0);`
- Line 481: `static double     IDWCalc2(CIDWModelShell &s,double x0,double x1);`
- Line 482: `static double     IDWCalc3(CIDWModelShell &s,double x0,double x1,double x2);`
- Line 483: `static void       IDWCalc(CIDWModelShell &s,CRowDouble &x,CRowDouble &y);`
- Line 484: `static void       IDWCalcBuf(CIDWModelShell &s,CRowDouble &x,CRowDouble &y);`
- Line 485: `static void       IDWTsCalcBuf(CIDWModelShell &s,CIDWCalcBuffer &buf,CRowDouble &x,CRowDouble &y);`
- Line 486: `static void       IDWFit(CIDWBuilder &state,CIDWModelShell &model,CIDWReport &rep);`
- Line 488: `static double     BarycentricCalc(CBarycentricInterpolantShell &b,const double t);`
- Line 489: `static void       BarycentricDiff1(CBarycentricInterpolantShell &b,const double t,double &f,double &df);`
- Line 490: `static void       BarycentricDiff2(CBarycentricInterpolantShell &b,const double t,double &f,double &df,double &d2f);`
- Line 491: `static void       BarycentricLinTransX(CBarycentricInterpolantShell &b,const double ca,const double cb);`
- Line 492: `static void       BarycentricLinTransY(CBarycentricInterpolantShell &b,const double ca,const double cb);`
- Line 493: `static void       BarycentricUnpack(CBarycentricInterpolantShell &b,int &n,double &x[],double &y[],double &w[]);`
- Line 494: `static void       BarycentricBuildXYW(double &x[],double &y[],double &w[],const int n,CBarycentricInterpolantShell &b);`
- Line 495: `static void       BarycentricBuildFloaterHormann(double &x[],double &y[],const int n,const int d,CBarycentricInterpolantShell &b);`
- Line 497: `static void       PolynomialBar2Cheb(CBarycentricInterpolantShell &p,const double a,const double b,double &t[]);`
- Line 498: `static void       PolynomialCheb2Bar(double &t[],const int n,const double a,const double b,CBarycentricInterpolantShell &p);`
- Line 499: `static void       PolynomialCheb2Bar(double &t[],const double a,const double b,CBarycentricInterpolantShell &p);`
- Line 500: `static void       PolynomialBar2Pow(CBarycentricInterpolantShell &p,const double c,const double s,double &a[]);`
- Line 501: `static void       PolynomialBar2Pow(CBarycentricInterpolantShell &p,double &a[]);`
- Line 502: `static void       PolynomialPow2Bar(double &a[],const int n,const double c,const double s,CBarycentricInterpolantShell &p);`
- Line 503: `static void       PolynomialPow2Bar(double &a[],CBarycentricInterpolantShell &p);`
- Line 504: `static void       PolynomialBuild(double &x[],double &y[],const int n,CBarycentricInterpolantShell &p);`
- Line 505: `static void       PolynomialBuild(double &x[],double &y[],CBarycentricInterpolantShell &p);`
- Line 506: `static void       PolynomialBuildEqDist(const double a,const double b,double &y[],const int n,CBarycentricInterpolantShell &p);`
- Line 507: `static void       PolynomialBuildEqDist(const double a,const double b,double &y[],CBarycentricInterpolantShell &p);`
- Line 508: `static void       PolynomialBuildCheb1(const double a,const double b,double &y[],const int n,CBarycentricInterpolantShell &p);`
- Line 509: `static void       PolynomialBuildCheb1(const double a,const double b,double &y[],CBarycentricInterpolantShell &p);`
- Line 510: `static void       PolynomialBuildCheb2(const double a,const double b,double &y[],const int n,CBarycentricInterpolantShell &p);`
- Line 511: `static void       PolynomialBuildCheb2(const double a,const double b,double &y[],CBarycentricInterpolantShell &p);`
- Line 512: `static double     PolynomialCalcEqDist(const double a,const double b,double &f[],const int n,const double t);`
- Line 513: `static double     PolynomialCalcEqDist(const double a,const double b,double &f[],const double t);`
- Line 514: `static double     PolynomialCalcCheb1(const double a,const double b,double &f[],const int n,const double t);`
- Line 515: `static double     PolynomialCalcCheb1(const double a,const double b,double &f[],const double t);`
- Line 516: `static double     PolynomialCalcCheb2(const double a,const double b,double &f[],const int n,const double t);`
- Line 517: `static double     PolynomialCalcCheb2(const double a,const double b,double &f[],const double t);`
- Line 519: `static void       Spline1DBuildLinear(double &x[],double &y[],const int n,CSpline1DInterpolantShell &c);`
- Line 520: `static void       Spline1DBuildLinear(double &x[],double &y[],CSpline1DInterpolantShell &c);`
- Line 521: `static void       Spline1DBuildCubic(double &x[],double &y[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,CSpline1DInterpolantShell &c);`
- Line 522: `static void       Spline1DBuildCubic(double &x[],double &y[],CSpline1DInterpolantShell &c);`
- Line 523: `static void       Spline1DGridDiffCubic(double &x[],double &y[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,double &d[]);`
- Line 524: `static void       Spline1DGridDiffCubic(double &x[],double &y[],double &d[]);`
- Line 525: `static void       Spline1DGridDiff2Cubic(double &x[],double &y[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,double &d1[],double &d2[]);`
- Line 526: `static void       Spline1DGridDiff2Cubic(double &x[],double &y[],double &d1[],double &d2[]);`
- Line 527: `static void       Spline1DConvCubic(double &x[],double &y[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,double &x2[],int n2,double &y2[]);`
- Line 528: `static void       Spline1DConvCubic(double &x[],double &y[],double &x2[],double &y2[]);`
- Line 529: `static void       Spline1DConvDiffCubic(double &x[],double &y[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,double &x2[],int n2,double &y2[],double &d2[]);`
- Line 530: `static void       Spline1DConvDiffCubic(double &x[],double &y[],double &x2[],double &y2[],double &d2[]);`
- Line 531: `static void       Spline1DConvDiff2Cubic(double &x[],double &y[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,double &x2[],const int n2,double &y2[],double &d2[],double &dd2[]);`
- Line 532: `static void       Spline1DConvDiff2Cubic(double &x[],double &y[],double &x2[],double &y2[],double &d2[],double &dd2[]);`
- Line 533: `static void       Spline1DBuildCatmullRom(double &x[],double &y[],const int n,const int boundtype,const double tension,CSpline1DInterpolantShell &c);`
- Line 534: `static void       Spline1DBuildCatmullRom(double &x[],double &y[],CSpline1DInterpolantShell &c);`
- Line 535: `static void       Spline1DBuildHermite(double &x[],double &y[],double &d[],const int n,CSpline1DInterpolantShell &c);`
- Line 536: `static void       Spline1DBuildHermite(double &x[],double &y[],double &d[],CSpline1DInterpolantShell &c);`
- Line 537: `static void       Spline1DBuildAkima(double &x[],double &y[],const int n,CSpline1DInterpolantShell &c);`
- Line 538: `static void       Spline1DBuildAkima(double &x[],double &y[],CSpline1DInterpolantShell &c);`
- Line 539: `static double     Spline1DCalc(CSpline1DInterpolantShell &c,const double x);`
- Line 540: `static void       Spline1DDiff(CSpline1DInterpolantShell &c,const double x,double &s,double &ds,double &d2s);`
- Line 541: `static void       Spline1DUnpack(CSpline1DInterpolantShell &c,int &n,CMatrixDouble &tbl);`
- Line 542: `static void       Spline1DLinTransX(CSpline1DInterpolantShell &c,const double a,const double b);`
- Line 543: `static void       Spline1DLinTransY(CSpline1DInterpolantShell &c,const double a,const double b);`
- Line 544: `static double     Spline1DIntegrate(CSpline1DInterpolantShell &c,const double x);`
- Line 545: `static void       Spline1DFit(double &x[],double &y[],int n,int m,double lambdans,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 546: `static void       Spline1DFit(double &x[],double &y[],int m,double lambdans,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 547: `static void       Spline1DBuildMonotone(double &x[],double &y[],int n,CSpline1DInterpolantShell &c);`
- Line 548: `static void       Spline1DBuildMonotone(double &x[],double &y[],CSpline1DInterpolantShell &c);`
- Line 549: `static void       Spline1DBuildMonotone(CRowDouble &x,CRowDouble &y,CSpline1DInterpolantShell &c);`
- Line 551: `static void       PolynomialFit(double &x[],double &y[],const int n,const int m,int &info,CBarycentricInterpolantShell &p,CPolynomialFitReportShell &rep);`
- Line 552: `static void       PolynomialFit(double &x[],double &y[],const int m,int &info,CBarycentricInterpolantShell &p,CPolynomialFitReportShell &rep);`
- Line 553: `static void       PolynomialFitWC(double &x[],double &y[],double &w[],const int n,double &xc[],double &yc[],int &dc[],const int k,const int m,int &info,CBarycentricInterpolantShell &p,CPolynomialFitReportShell &rep);`
- Line 554: `static void       PolynomialFitWC(double &x[],double &y[],double &w[],double &xc[],double &yc[],int &dc[],const int m,int &info,CBarycentricInterpolantShell &p,CPolynomialFitReportShell &rep);`
- Line 555: `static void       BarycentricFitFloaterHormannWC(double &x[],double &y[],double &w[],const int n,double &xc[],double &yc[],int &dc[],const int k,const int m,int &info,CBarycentricInterpolantShell &b,CBarycentricFitReportShell &rep);`
- Line 556: `static void       BarycentricFitFloaterHormann(double &x[],double &y[],const int n,const int m,int &info,CBarycentricInterpolantShell &b,CBarycentricFitReportShell &rep);`
- Line 557: `static void       Spline1DFitPenalized(double &x[],double &y[],const int n,const int m,const double rho,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 558: `static void       Spline1DFitPenalized(double &x[],double &y[],const int m,const double rho,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 559: `static void       Spline1DFitPenalizedW(double &x[],double &y[],double &w[],const int n,const int m,const double rho,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 560: `static void       Spline1DFitPenalizedW(double &x[],double &y[],double &w[],const int m,const double rho,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 561: `static void       Spline1DFitCubicWC(double &x[],double &y[],double &w[],const int n,double &xc[],double &yc[],int &dc[],const int k,const int m,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 562: `static void       Spline1DFitCubicWC(double &x[],double &y[],double &w[],double &xc[],double &yc[],int &dc[],const int m,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 563: `static void       Spline1DFitHermiteWC(double &x[],double &y[],double &w[],const int n,double &xc[],double &yc[],int &dc[],const int k,const int m,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 564: `static void       Spline1DFitHermiteWC(double &x[],double &y[],double &w[],double &xc[],double &yc[],int &dc[],const int m,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 565: `static void       Spline1DFitCubic(double &x[],double &y[],const int n,const int m,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 566: `static void       Spline1DFitCubic(double &x[],double &y[],const int m,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 567: `static void       Spline1DFitHermite(double &x[],double &y[],const int n,const int m,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 568: `static void       Spline1DFitHermite(double &x[],double &y[],const int m,int &info,CSpline1DInterpolantShell &s,CSpline1DFitReportShell &rep);`
- Line 569: `static void       LSFitLinearW(double &y[],double &w[],CMatrixDouble &fmatrix,const int n,const int m,int &info,double &c[],CLSFitReportShell &rep);`
- Line 570: `static void       LSFitLinearW(double &y[],double &w[],CMatrixDouble &fmatrix,int &info,double &c[],CLSFitReportShell &rep);`
- Line 571: `static void       LSFitLinearWC(double &y[],double &w[],CMatrixDouble &fmatrix,CMatrixDouble &cmatrix,const int n,const int m,const int k,int &info,double &c[],CLSFitReportShell &rep);`
- Line 572: `static void       LSFitLinearWC(double &y[],double &w[],CMatrixDouble &fmatrix,CMatrixDouble &cmatrix,int &info,double &c[],CLSFitReportShell &rep);`
- Line 573: `static void       LSFitLinear(double &y[],CMatrixDouble &fmatrix,const int n,const int m,int &info,double &c[],CLSFitReportShell &rep);`
- Line 574: `static void       LSFitLinear(double &y[],CMatrixDouble &fmatrix,int &info,double &c[],CLSFitReportShell &rep);`
- Line 575: `static void       LSFitLinearC(double &y[],CMatrixDouble &fmatrix,CMatrixDouble &cmatrix,const int n,const int m,const int k,int &info,double &c[],CLSFitReportShell &rep);`
- Line 576: `static void       LSFitLinearC(double &y[],CMatrixDouble &fmatrix,CMatrixDouble &cmatrix,int &info,double &c[],CLSFitReportShell &rep);`
- Line 577: `static void       LSFitCreateWF(CMatrixDouble &x,double &y[],double &w[],double &c[],const int n,const int m,const int k,const double diffstep,CLSFitStateShell &state);`
- Line 578: `static void       LSFitCreateWF(CMatrixDouble &x,double &y[],double &w[],double &c[],const double diffstep,CLSFitStateShell &state);`
- Line 579: `static void       LSFitCreateF(CMatrixDouble &x,double &y[],double &c[],const int n,const int m,const int k,const double diffstep,CLSFitStateShell &state);`
- Line 580: `static void       LSFitCreateF(CMatrixDouble &x,double &y[],double &c[],const double diffstep,CLSFitStateShell &state);`
- Line 581: `static void       LSFitCreateWFG(CMatrixDouble &x,double &y[],double &w[],double &c[],const int n,const int m,const int k,const bool cheapfg,CLSFitStateShell &state);`
- Line 582: `static void       LSFitCreateWFG(CMatrixDouble &x,double &y[],double &w[],double &c[],const bool cheapfg,CLSFitStateShell &state);`
- Line 583: `static void       LSFitCreateFG(CMatrixDouble &x,double &y[],double &c[],const int n,const int m,const int k,const bool cheapfg,CLSFitStateShell &state);`
- Line 584: `static void       LSFitCreateFG(CMatrixDouble &x,double &y[],double &c[],const bool cheapfg,CLSFitStateShell &state);`
- Line 585: `static void       LSFitCreateWFGH(CMatrixDouble &x,double &y[],double &w[],double &c[],const int n,const int m,const int k,CLSFitStateShell &state);`
- Line 586: `static void       LSFitCreateWFGH(CMatrixDouble &x,double &y[],double &w[],double &c[],CLSFitStateShell &state);`
- Line 587: `static void       LSFitCreateFGH(CMatrixDouble &x,double &y[],double &c[],const int n,const int m,const int k,CLSFitStateShell &state);`
- Line 588: `static void       LSFitCreateFGH(CMatrixDouble &x,double &y[],double &c[],CLSFitStateShell &state);`
- Line 589: `static void       LSFitSetCond(CLSFitStateShell &state,const double epsx,const int maxits);`
- Line 590: `static void       LSFitSetStpMax(CLSFitStateShell &state,const double stpmax);`
- Line 591: `static void       LSFitSetXRep(CLSFitStateShell &state,const bool needxrep);`
- Line 592: `static void       LSFitSetScale(CLSFitStateShell &state,double &s[]);`
- Line 593: `static void       LSFitSetBC(CLSFitStateShell &state,double &bndl[],double &bndu[]);`
- Line 594: `static bool       LSFitIteration(CLSFitStateShell &state);`
- Line 595: `static void       LSFitFit(CLSFitStateShell &state,CNDimensional_PFunc &func,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 596: `static void       LSFitFit(CLSFitStateShell &state,CNDimensional_PFunc &func,CNDimensional_PGrad &grad,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 597: `static void       LSFitFit(CLSFitStateShell &state,CNDimensional_PFunc &func,CNDimensional_PGrad &grad,CNDimensional_PHess &hess,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 598: `static void       LSFitResults(CLSFitStateShell &state,int &info,double &c[],CLSFitReportShell &rep);`
- Line 599: `static double     LogisticCalc4(double x,double a,double b,double c,double d);`
- Line 600: `static double     LogisticCalc5(double x,double a,double b,double c,double d,double g);`
- Line 601: `static void       LogisticFit4(CRowDouble &x,CRowDouble &y,int n,double &a,double &b,double &c,double &d,CLSFitReportShell &rep);`
- Line 602: `static void       LogisticFit4ec(CRowDouble &x,CRowDouble &y,int n,double cnstrleft,double cnstrright,double &a,double &b,double &c,double &d,CLSFitReportShell &rep);`
- Line 603: `static void       LogisticFit5(CRowDouble &x,CRowDouble &y,int n,double &a,double &b,double &c,double &d,double &g,CLSFitReportShell &rep);`
- Line 604: `static void       LogisticFit5ec(CRowDouble &x,CRowDouble &y,int n,double cnstrleft,double cnstrright,double &a,double &b,double &c,double &d,double &g,CLSFitReportShell &rep);`
- Line 605: `static void       LogisticFit45x(CRowDouble &x,CRowDouble &y,int n,double cnstrleft,double cnstrright,bool is4pl,double lambdav,double epsx,int rscnt,double &a,double &b,double &c,double &d,double &g,CLSFitReportShell &rep);`
- Line 607: `static void       FitSphereLS(CMatrixDouble &xy,int npoints,int nx,CRowDouble &cx,double &r);`
- Line 608: `static void       FitSphereMC(CMatrixDouble &xy,int npoints,int nx,CRowDouble &cx,double &rhi);`
- Line 609: `static void       FitSphereMI(CMatrixDouble &xy,int npoints,int nx,CRowDouble &cx,double &rlo);`
- Line 610: `static void       FitSphereMZ(CMatrixDouble &xy,int npoints,int nx,CRowDouble &cx,double &rlo,double &rhi);`
- Line 611: `static void       FitSphereX(CMatrixDouble &xy,int npoints,int nx,int problemtype,double epsx,int aulits,double penalty,CRowDouble &cx,double &rlo,double &rhi);`
- Line 613: `static void       PSpline2Build(CMatrixDouble &xy,const int n,const int st,const int pt,CPSpline2InterpolantShell &p);`
- Line 614: `static void       PSpline3Build(CMatrixDouble &xy,const int n,const int st,const int pt,CPSpline3InterpolantShell &p);`
- Line 615: `static void       PSpline2BuildPeriodic(CMatrixDouble &xy,const int n,const int st,const int pt,CPSpline2InterpolantShell &p);`
- Line 616: `static void       PSpline3BuildPeriodic(CMatrixDouble &xy,const int n,const int st,const int pt,CPSpline3InterpolantShell &p);`
- Line 617: `static void       PSpline2ParameterValues(CPSpline2InterpolantShell &p,int &n,double &t[]);`
- Line 618: `static void       PSpline3ParameterValues(CPSpline3InterpolantShell &p,int &n,double &t[]);`
- Line 619: `static void       PSpline2Calc(CPSpline2InterpolantShell &p,const double t,double &x,double &y);`
- Line 620: `static void       PSpline3Calc(CPSpline3InterpolantShell &p,const double t,double &x,double &y,double &z);`
- Line 621: `static void       PSpline2Tangent(CPSpline2InterpolantShell &p,const double t,double &x,double &y);`
- Line 622: `static void       PSpline3Tangent(CPSpline3InterpolantShell &p,const double t,double &x,double &y,double &z);`
- Line 623: `static void       PSpline2Diff(CPSpline2InterpolantShell &p,const double t,double &x,double &dx,double &y,double &dy);`
- Line 624: `static void       PSpline3Diff(CPSpline3InterpolantShell &p,const double t,double &x,double &dx,double &y,double &dy,double &z,double &dz);`
- Line 625: `static void       PSpline2Diff2(CPSpline2InterpolantShell &p,const double t,double &x,double &dx,double &d2x,double &y,double &dy,double &d2y);`
- Line 626: `static void       PSpline3Diff2(CPSpline3InterpolantShell &p,const double t,double &x,double &dx,double &d2x,double &y,double &dy,double &d2y,double &z,double &dz,double &d2z);`
- Line 627: `static double     PSpline2ArcLength(CPSpline2InterpolantShell &p,const double a,const double b);`
- Line 628: `static double     PSpline3ArcLength(CPSpline3InterpolantShell &p,const double a,const double b);`
- Line 629: `static void       ParametricRDPFixed(CMatrixDouble &x,int n,int d,int stopm,double stopeps,CMatrixDouble &x2,int &idx2[],int &nsections);`
- Line 631: `static void       Spline2DSerialize(CSpline2DInterpolantShell &obj,string &s_out);`
- Line 632: `static void       Spline2DUnserialize(string s_in,CSpline2DInterpolantShell &obj);`
- Line 633: `static double     Spline2DCalc(CSpline2DInterpolantShell &c,const double x,const double y);`
- Line 634: `static void       Spline2DDiff(CSpline2DInterpolantShell &c,const double x,const double y,double &f,double &fx,double &fy,double &fxy);`
- Line 635: `static void       Spline2DCalcVBuf(CSpline2DInterpolantShell &c,double x,double y,CRowDouble &f);`
- Line 636: `static double     Spline2DCalcVi(CSpline2DInterpolantShell &c,double x,double y,int i);`
- Line 637: `static void       Spline2DCalcV(CSpline2DInterpolantShell &c,double x,double y,CRowDouble &f);`
- Line 638: `static void       Spline2DDiffVi(CSpline2DInterpolantShell &c,double x,double y,int i,double &f,double &fx,double &fy,double &fxy);`
- Line 639: `static void       Spline2DLinTransXY(CSpline2DInterpolantShell &c,const double ax,const double bx,const double ay,const double by);`
- Line 640: `static void       Spline2DLinTransF(CSpline2DInterpolantShell &c,const double a,const double b);`
- Line 641: `static void       Spline2DCopy(CSpline2DInterpolantShell &c,CSpline2DInterpolantShell &cc);`
- Line 642: `static void       Spline2DResampleBicubic(CMatrixDouble &a,const int oldheight,const int oldwidth,CMatrixDouble &b,const int newheight,const int newwidth);`
- Line 643: `static void       Spline2DResampleBilinear(CMatrixDouble &a,const int oldheight,const int oldwidth,CMatrixDouble &b,const int newheight,const int newwidth);`
- Line 644: `static void       Spline2DBuildBilinearV(CRowDouble &x,int n,CRowDouble &y,int m,CRowDouble &f,int d,CSpline2DInterpolantShell &c);`
- Line 645: `static void       Spline2DBuildBicubicV(CRowDouble &x,int n,CRowDouble &y,int m,CRowDouble &f,int d,CSpline2DInterpolantShell &c);`
- Line 646: `static void       Spline2DUnpackV(CSpline2DInterpolantShell &c,int &m,int &n,int &d,CMatrixDouble &tbl);`
- Line 647: `static void       Spline2DBuildBilinear(double &x[],double &y[],CMatrixDouble &f,const int m,const int n,CSpline2DInterpolantShell &c);`
- Line 648: `static void       Spline2DBuildBicubic(double &x[],double &y[],CMatrixDouble &f,const int m,const int n,CSpline2DInterpolantShell &c);`
- Line 649: `static void       Spline2DUnpack(CSpline2DInterpolantShell &c,int &m,int &n,CMatrixDouble &tbl);`
- Line 650: `static void       Spline2DBuilderCreate(int d,CSpline2DBuilder &state);`
- Line 651: `static void       Spline2DBuilderSetUserTerm(CSpline2DBuilder &state,double v);`
- Line 652: `static void       Spline2DBuilderSetLinTerm(CSpline2DBuilder &state);`
- Line 653: `static void       Spline2DBuilderSetConstTerm(CSpline2DBuilder &state);`
- Line 654: `static void       Spline2DBuilderSetZeroTerm(CSpline2DBuilder &state);`
- Line 655: `static void       Spline2DBuilderSetPoints(CSpline2DBuilder &state,CMatrixDouble &xy,int n);`
- Line 656: `static void       Spline2DBuilderSetAreaAuto(CSpline2DBuilder &state);`
- Line 657: `static void       Spline2DBuilderSetArea(CSpline2DBuilder &state,double xa,double xb,double ya,double yb);`
- Line 658: `static void       Spline2DBuilderSetGrid(CSpline2DBuilder &state,int kx,int ky);`
- Line 659: `static void       Spline2DBuilderSetAlgoFastDDM(CSpline2DBuilder &state,int nlayers,double lambdav);`
- Line 660: `static void       Spline2DBuilderSetAlgoBlockLLS(CSpline2DBuilder &state,double lambdans);`
- Line 661: `static void       Spline2DBuilderSetAlgoNaiveLLS(CSpline2DBuilder &state,double lambdans);`
- Line 662: `static void       Spline2DFit(CSpline2DBuilder &state,CSpline2DInterpolantShell &s,CSpline2DFitReport &rep);`
- Line 664: `static double     Spline3DCalc(CSpline3DInterpolant &c,double x,double y,double z);`
- Line 665: `static void       Spline3DLinTransXYZ(CSpline3DInterpolant &c,double ax,double bx,double ay,double by,double az,double bz);`
- Line 666: `static void       Spline3DLinTransF(CSpline3DInterpolant &c,double a,double b);`
- Line 667: `static void       Spline3DResampleTrilinear(CRowDouble &a,int oldzcount,int oldycount,int oldxcount,int newzcount,int newycount,int newxcount,CRowDouble &b);`
- Line 668: `static void       Spline3DBuildTrilinearV(CRowDouble &x,int n,CRowDouble &y,int m,CRowDouble &z,int l,CRowDouble &f,int d,CSpline3DInterpolant &c);`
- Line 669: `static void       Spline3DCalcVBuf(CSpline3DInterpolant &c,double x,double y,double z,CRowDouble &f);`
- Line 670: `static void       Spline3DCalcV(CSpline3DInterpolant &c,double x,double y,double z,CRowDouble &f);`
- Line 671: `static void       Spline3DUnpackV(CSpline3DInterpolant &c,int &n,int &m,int &l,int &d,int &stype,CMatrixDouble &tbl);`
- Line 673: `static void       RBFSerialize(CRBFModel &obj,string &s_out);`
- Line 674: `static void       RBFUnserialize(string s_in,CRBFModel &obj);`
- Line 675: `static void       RBFCreate(int nx,int ny,CRBFModel &s);`
- Line 676: `static void       RBFCreateCalcBuffer(CRBFModel &s,CRBFCalcBuffer &buf);`
- Line 677: `static void       RBFSetPoints(CRBFModel &s,CMatrixDouble &xy,int n);`
- Line 678: `static void       RBFSetPoints(CRBFModel &s,CMatrixDouble &xy);`
- Line 679: `static void       RBFSetPointsAndScales(CRBFModel &r,CMatrixDouble &xy,int n,CRowDouble &s);`
- Line 680: `static void       RBFSetPointsAndScales(CRBFModel &r,CMatrixDouble &xy,CRowDouble &s);`
- Line 681: `static void       RBFSetAlgoQNN(CRBFModel &s,double q=1.0,double z=5.0);`
- Line 682: `static void       RBFSetAlgoMultilayer(CRBFModel &s,double rbase,int nlayers,double lambdav=0.01);`
- Line 683: `static void       RBFSetAlgoHierarchical(CRBFModel &s,double rbase,int nlayers,double lambdans);`
- Line 684: `static void       RBFSetAlgoThinPlateSpline(CRBFModel &s,double lambdav=0.0);`
- Line 685: `static void       RBFSetAlgoMultiQuadricManual(CRBFModel &s,double alpha,double lambdav=0.0);`
- Line 686: `static void       RBFSetAlgoMultiQuadricAuto(CRBFModel &s,double lambdav=0.0);`
- Line 687: `static void       RBFSetAlgoBiharmonic(CRBFModel &s,double lambdav=0.0);`
- Line 688: `static void       RBFSetLinTerm(CRBFModel &s);`
- Line 689: `static void       RBFSetConstTerm(CRBFModel &s);`
- Line 690: `static void       RBFSetZeroTerm(CRBFModel &s);`
- Line 691: `static void       RBFSetV2BF(CRBFModel &s,int bf);`
- Line 692: `static void       RBFSetV2Its(CRBFModel &s,int maxits);`
- Line 693: `static void       RBFSetV2SupportR(CRBFModel &s,double r);`
- Line 694: `static void       RBFBuildModel(CRBFModel &s,CRBFReport &rep);`
- Line 695: `static double     RBFCalc1(CRBFModel &s,double x0);`
- Line 696: `static double     RBFCalc2(CRBFModel &s,double x0,double x1);`
- Line 697: `static double     RBFCalc3(CRBFModel &s,double x0,double x1,double x2);`
- Line 698: `static void       RBFDiff1(CRBFModel &s,double x0,double &y,double &dy0);`
- Line 699: `static void       RBFDiff2(CRBFModel &s,double x0,double x1,double &y,double &dy0,double &dy1);`
- Line 700: `static void       RBFDiff3(CRBFModel &s,double x0,double x1,double x2,double &y,double &dy0,double &dy1,double &dy2);`
- Line 701: `static void       RBFCalc(CRBFModel &s,CRowDouble &x,CRowDouble &y);`
- Line 702: `static void       RBFDiff(CRBFModel &s,CRowDouble &x,CRowDouble &y,CRowDouble &dy);`
- Line 703: `static void       RBFHess(CRBFModel &s,CRowDouble &x,CRowDouble &y,CRowDouble &dy,CRowDouble &d2y);`
- Line 704: `static void       RBFCalcBuf(CRBFModel &s,CRowDouble &x,CRowDouble &y);`
- Line 705: `static void       RBFDiffBuf(CRBFModel &s,CRowDouble &x,CRowDouble &y,CRowDouble &dy);`
- Line 706: `static void       RBFHessBuf(CRBFModel &s,CRowDouble &x,CRowDouble &y,CRowDouble &dy,CRowDouble &d2y);`
- Line 707: `static void       RBFTSCalcBuf(CRBFModel &s,CRBFCalcBuffer &buf,CRowDouble &x,CRowDouble &y);`
- Line 708: `static void       RBFTSDiffBuf(CRBFModel &s,CRBFCalcBuffer &buf,CRowDouble &x,CRowDouble &y,CRowDouble &dy);`
- Line 709: `static void       RBFTSHessBuf(CRBFModel &s,CRBFCalcBuffer &buf,CRowDouble &x,CRowDouble &y,CRowDouble &dy,CRowDouble &d2y);`
- Line 710: `static void       RBFGridCalc2(CRBFModel &s,CRowDouble &x0,int n0,CRowDouble &x1,int n1,CMatrixDouble &y);`
- Line 711: `static void       RBFGridCalc2V(CRBFModel &s,CRowDouble &x0,int n0,CRowDouble &x1,int n1,CRowDouble &y);`
- Line 712: `static void       RBFGridCalc2VSubset(CRBFModel &s,CRowDouble &x0,int n0,CRowDouble &x1,int n1,bool &flagy[],CRowDouble &y);`
- Line 713: `static void       RBFGridCalc3V(CRBFModel &s,CRowDouble &x0,int n0,CRowDouble &x1,int n1,CRowDouble &x2,int n2,CRowDouble &y);`
- Line 714: `static void       RBFGridCalc3VSubset(CRBFModel &s,CRowDouble &x0,int n0,CRowDouble &x1,int n1,CRowDouble &x2,int n2,bool &flagy[],CRowDouble &y);`
- Line 715: `static void       RBFUnpack(CRBFModel &s,int &nx,int &ny,CMatrixDouble &xwr,int &nc,CMatrixDouble &v,int &modelversion);`
- Line 716: `static int        RBFGetModelVersion(CRBFModel &s);`
- Line 717: `static double     RBFPeekProgress(CRBFModel &s);`
- Line 718: `static void       RBFRequestTermination(CRBFModel &s);`
- Line 721: `static void       CMatrixTranspose(const int m,const int n,CMatrixComplex &a,const int ia,const int ja,CMatrixComplex &b,const int ib,const int jb);`
- Line 722: `static void       RMatrixTranspose(const int m,const int n,CMatrixDouble &a,const int ia,const int ja,CMatrixDouble &b,const int ib,const int jb);`
- Line 723: `static void       RMatrixEnforceSymmetricity(CMatrixDouble &a,int n,bool IsUpper);`
- Line 724: `static void       CMatrixCopy(const int m,const int n,CMatrixComplex &a,const int ia,const int ja,CMatrixComplex &b,const int ib,const int jb);`
- Line 725: `static void       RVectorCopy(int n,CRowDouble &a,int ia,CRowDouble &b,int ib);`
- Line 726: `static void       RMatrixCopy(const int m,const int n,CMatrixDouble &a,const int ia,const int ja,CMatrixDouble &b,const int ib,const int jb);`
- Line 727: `static void       RMatrixGenCopy(int m,int n,double alpha,CMatrixDouble &a,int ia,int ja,double beta,CMatrixDouble &b,int ib,int jb);`
- Line 728: `static void       RMatrixGer(int m,int n,CMatrixDouble &a,int ia,int ja,double alpha,CRowDouble &u,int iu,CRowDouble &v,int iv);`
- Line 729: `static void       CMatrixRank1(const int m,const int n,CMatrixComplex &a,const int ia,const int ja,complex &u[],const int iu,complex &v[],const int iv);`
- Line 730: `static void       RMatrixRank1(const int m,const int n,CMatrixDouble &a,const int ia,const int ja,double &u[],const int iu,double &v[],const int iv);`
- Line 731: `static void       RMatrixGemVect(int m,int n,double alpha,CMatrixDouble &a,int ia,int ja,int opa,CRowDouble &x,int ix,double beta,CRowDouble &y,int iy);`
- Line 732: `static void       CMatrixMVect(const int m,const int n,CMatrixComplex &a,const int ia,const int ja,const int opa,complex &x[],const int ix,complex &y[],const int iy);`
- Line 733: `static void       RMatrixMVect(const int m,const int n,CMatrixDouble &a,const int ia,const int ja,const int opa,double &x[],const int ix,double &y[],const int iy);`
- Line 734: `static void       RMatrixSymVect(int n,double alpha,CMatrixDouble &a,int ia,int ja,bool IsUpper,CRowDouble &x,int ix,double beta,CRowDouble &y,int iy);`
- Line 735: `static double     RMatrixSyvMVect(int n,CMatrixDouble &a,int ia,int ja,bool IsUpper,CRowDouble &x,int ix,CRowDouble &tmp);`
- Line 736: `static void       RMatrixTrsVect(int n,CMatrixDouble &a,int ia,int ja,bool IsUpper,bool IsUnit,int OpType,CRowDouble &x,int ix);`
- Line 737: `static void       CMatrixRightTrsM(const int m,const int n,CMatrixComplex &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixComplex &x,const int i2,const int j2);`
- Line 738: `static void       CMatrixLeftTrsM(const int m,const int n,CMatrixComplex &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixComplex &x,const int i2,const int j2);`
- Line 739: `static void       RMatrixRightTrsM(const int m,const int n,CMatrixDouble &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixDouble &x,const int i2,const int j2);`
- Line 740: `static void       RMatrixLeftTrsM(const int m,const int n,CMatrixDouble &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixDouble &x,const int i2,const int j2);`
- Line 741: `static void       CMatrixSyrk(const int n,const int k,const double alpha,CMatrixComplex &a,const int ia,const int ja,const int optypea,const double beta,CMatrixComplex &c,const int ic,const int jc,const bool IsUpper);`
- Line 742: `static void       RMatrixSyrk(const int n,const int k,const double alpha,CMatrixDouble &a,const int ia,const int ja,const int optypea,const double beta,CMatrixDouble &c,const int ic,const int jc,const bool IsUpper);`
- Line 743: `static void       CMatrixGemm(const int m,const int n,const int k,complex alpha,CMatrixComplex &a,const int ia,const int ja,const int optypea,CMatrixComplex &b,const int ib,const int jb,const int optypeb,complex beta,CMatrixComplex &c,const int ic,const int jc);`
- Line 744: `static void       RMatrixGemm(const int m,const int n,const int k,const double alpha,CMatrixDouble &a,const int ia,const int ja,const int optypea,CMatrixDouble &b,const int ib,const int jb,const int optypeb,const double beta,CMatrixDouble &c,const int ic,const int jc);`
- Line 746: `static void       RMatrixQR(CMatrixDouble &a,const int m,const int n,double &tau[]);`
- Line 747: `static void       RMatrixLQ(CMatrixDouble &a,const int m,const int n,double &tau[]);`
- Line 748: `static void       CMatrixQR(CMatrixComplex &a,const int m,const int n,complex &tau[]);`
- Line 749: `static void       CMatrixLQ(CMatrixComplex &a,const int m,const int n,complex &tau[]);`
- Line 750: `static void       RMatrixQRUnpackQ(CMatrixDouble &a,const int m,const int n,double &tau[],const int qcolumns,CMatrixDouble &q);`
- Line 751: `static void       RMatrixQRUnpackR(CMatrixDouble &a,const int m,const int n,CMatrixDouble &r);`
- Line 752: `static void       RMatrixLQUnpackQ(CMatrixDouble &a,const int m,const int n,double &tau[],const int qrows,CMatrixDouble &q);`
- Line 753: `static void       RMatrixLQUnpackL(CMatrixDouble &a,const int m,const int n,CMatrixDouble &l);`
- Line 754: `static void       CMatrixQRUnpackQ(CMatrixComplex &a,const int m,const int n,complex &tau[],const int qcolumns,CMatrixComplex &q);`
- Line 755: `static void       CMatrixQRUnpackR(CMatrixComplex &a,const int m,const int n,CMatrixComplex &r);`
- Line 756: `static void       CMatrixLQUnpackQ(CMatrixComplex &a,const int m,const int n,complex &tau[],const int qrows,CMatrixComplex &q);`
- Line 757: `static void       CMatrixLQUnpackL(CMatrixComplex &a,const int m,const int n,CMatrixComplex &l);`
- Line 758: `static void       RMatrixBD(CMatrixDouble &a,const int m,const int n,double &tauq[],double &taup[]);`
- Line 759: `static void       RMatrixBDUnpackQ(CMatrixDouble &qp,const int m,const int n,double &tauq[],const int qcolumns,CMatrixDouble &q);`
- Line 760: `static void       RMatrixBDMultiplyByQ(CMatrixDouble &qp,const int m,const int n,double &tauq[],CMatrixDouble &z,const int zrows,const int zcolumns,const bool fromtheright,const bool dotranspose);`
- Line 761: `static void       RMatrixBDUnpackPT(CMatrixDouble &qp,const int m,const int n,double &taup[],const int ptrows,CMatrixDouble &pt);`
- Line 762: `static void       RMatrixBDMultiplyByP(CMatrixDouble &qp,const int m,const int n,double &taup[],CMatrixDouble &z,const int zrows,const int zcolumns,const bool fromtheright,const bool dotranspose);`
- Line 763: `static void       RMatrixBDUnpackDiagonals(CMatrixDouble &b,const int m,const int n,bool &IsUpper,double &d[],double &e[]);`
- Line 764: `static void       RMatrixHessenberg(CMatrixDouble &a,const int n,double &tau[]);`
- Line 765: `static void       RMatrixHessenbergUnpackQ(CMatrixDouble &a,const int n,double &tau[],CMatrixDouble &q);`
- Line 766: `static void       RMatrixHessenbergUnpackH(CMatrixDouble &a,const int n,CMatrixDouble &h);`
- Line 767: `static void       SMatrixTD(CMatrixDouble &a,const int n,const bool IsUpper,double &tau[],double &d[],double &e[]);`
- Line 768: `static void       SMatrixTDUnpackQ(CMatrixDouble &a,const int n,const bool IsUpper,double &tau[],CMatrixDouble &q);`
- Line 769: `static void       HMatrixTD(CMatrixComplex &a,const int n,const bool IsUpper,complex &tau[],double &d[],double &e[]);`
- Line 770: `static void       HMatrixTDUnpackQ(CMatrixComplex &a,const int n,const bool IsUpper,complex &tau[],CMatrixComplex &q);`
- Line 772: `static void       EigSubSpaceCreate(int n,int k,CEigSubSpaceState &state);`
- Line 773: `static void       EigSubSpaceCreateBuf(int n,int k,CEigSubSpaceState &state);`
- Line 774: `static void       EigSubSpaceSetCond(CEigSubSpaceState &state,double eps,int maxits);`
- Line 775: `static void       EigSubSpaceSetWarmStart(CEigSubSpaceState &state,bool usewarmstart);`
- Line 776: `static void       EigSubSpaceOOCStart(CEigSubSpaceState &state,int mtype);`
- Line 777: `static bool       EigSubSpaceOOCContinue(CEigSubSpaceState &state);`
- Line 778: `static void       EigSubSpaceOOCGetRequestInfo(CEigSubSpaceState &state,int &requesttype,int &requestsize);`
- Line 779: `static void       EigSubSpaceOOCGetRequestData(CEigSubSpaceState &state,CMatrixDouble &x);`
- Line 780: `static void       EigSubSpaceOOCSendResult(CEigSubSpaceState &state,CMatrixDouble &ax);`
- Line 781: `static void       EigSubSpaceOOCStop(CEigSubSpaceState &state,CRowDouble &w,CMatrixDouble &z,CEigSubSpaceReport &rep);`
- Line 782: `static void       EigSubSpaceSolveDenses(CEigSubSpaceState &state,CMatrixDouble &a,bool IsUpper,CRowDouble &w,CMatrixDouble &z,CEigSubSpaceReport &rep);`
- Line 783: `static void       EigSubSpaceSolveSparses(CEigSubSpaceState &state,CSparseMatrix &a,bool IsUpper,CRowDouble &w,CMatrixDouble &z,CEigSubSpaceReport &rep);`
- Line 784: `static bool       SMatrixEVD(CMatrixDouble &a,const int n,int zneeded,const bool IsUpper,double &d[],CMatrixDouble &z);`
- Line 785: `static bool       SMatrixEVDR(CMatrixDouble &a,const int n,int zneeded,const bool IsUpper,double b1,double b2,int &m,double &w[],CMatrixDouble &z);`
- Line 786: `static bool       SMatrixEVDI(CMatrixDouble &a,const int n,int zneeded,const bool IsUpper,const int i1,const int i2,double &w[],CMatrixDouble &z);`
- Line 787: `static bool       HMatrixEVD(CMatrixComplex &a,const int n,const int zneeded,const bool IsUpper,double &d[],CMatrixComplex &z);`
- Line 788: `static bool       HMatrixEVDR(CMatrixComplex &a,const int n,const int zneeded,const bool IsUpper,double b1,double b2,int &m,double &w[],CMatrixComplex &z);`
- Line 789: `static bool       HMatrixEVDI(CMatrixComplex &a,const int n,const int zneeded,const bool IsUpper,const int i1,const int i2,double &w[],CMatrixComplex &z);`
- Line 790: `static bool       SMatrixTdEVD(double &d[],double &e[],const int n,const int zneeded,CMatrixDouble &z);`
- Line 791: `static bool       SMatrixTdEVDR(double &d[],double &e[],const int n,const int zneeded,const double a,const double b,int &m,CMatrixDouble &z);`
- Line 792: `static bool       SMatrixTdEVDI(double &d[],double &e[],const int n,const int zneeded,const int i1,const int i2,CMatrixDouble &z);`
- Line 793: `static bool       RMatrixEVD(CMatrixDouble &a,const int n,const int vneeded,double &wr[],double &wi[],CMatrixDouble &vl,CMatrixDouble &vr);`
- Line 795: `static void       RMatrixRndOrthogonal(const int n,CMatrixDouble &a);`
- Line 796: `static void       RMatrixRndCond(const int n,const double c,CMatrixDouble &a);`
- Line 797: `static void       CMatrixRndOrthogonal(const int n,CMatrixComplex &a);`
- Line 798: `static void       CMatrixRndCond(const int n,const double c,CMatrixComplex &a);`
- Line 799: `static void       SMatrixRndCond(const int n,const double c,CMatrixDouble &a);`
- Line 800: `static void       SPDMatrixRndCond(const int n,const double c,CMatrixDouble &a);`
- Line 801: `static void       HMatrixRndCond(const int n,const double c,CMatrixComplex &a);`
- Line 802: `static void       HPDMatrixRndCond(const int n,const double c,CMatrixComplex &a);`
- Line 803: `static void       RMatrixRndOrthogonalFromTheRight(CMatrixDouble &a,const int m,const int n);`
- Line 804: `static void       RMatrixRndOrthogonalFromTheLeft(CMatrixDouble &a,const int m,const int n);`
- Line 805: `static void       CMatrixRndOrthogonalFromTheRight(CMatrixComplex &a,const int m,const int n);`
- Line 806: `static void       CMatrixRndOrthogonalFromTheLeft(CMatrixComplex &a,const int m,const int n);`
- Line 807: `static void       SMatrixRndMultiply(CMatrixDouble &a,const int n);`
- Line 808: `static void       HMatrixRndMultiply(CMatrixComplex &a,const int n);`
- Line 810: `static void       SparseSerialize(CSparseMatrix &obj,string &s_out);`
- Line 811: `static void       SparseUunserialize(string s_in,CSparseMatrix &obj);`
- Line 812: `static void       SparseCreate(int m,int n,int k,CSparseMatrix &s);`
- Line 813: `static void       SparseCreate(int m,int n,CSparseMatrix &s);`
- Line 814: `static void       SparseCreateBuf(int m,int n,int k,CSparseMatrix &s);`
- Line 815: `static void       SparseCreateBuf(int m,int n,CSparseMatrix &s);`
- Line 816: `static void       SparseCreateCRS(int m,int n,CRowInt &ner,CSparseMatrix &s);`
- Line 817: `static void       SparseCreateCRS(int m,int n,int &ner[],CSparseMatrix &s);`
- Line 818: `static void       SparseCreateCRSBuf(int m,int n,CRowInt &ner,CSparseMatrix &s);`
- Line 819: `static void       SparseCreateCRSBuf(int m,int n,int &ner[],CSparseMatrix &s);`
- Line 820: `static void       SparseCreateSKS(int m,int n,CRowInt &d,CRowInt &u,CSparseMatrix &s);`
- Line 821: `static void       SparseCreateSKS(int m,int n,int &d[],int &u[],CSparseMatrix &s);`
- Line 822: `static void       SparseCreateSKSBuf(int m,int n,CRowInt &d,CRowInt &u,CSparseMatrix &s);`
- Line 823: `static void       SparseCreateSKSBuf(int m,int n,int &d[],int &u[],CSparseMatrix &s);`
- Line 824: `static void       SparseCreateSKSBand(int m,int n,int bw,CSparseMatrix &s);`
- Line 825: `static void       SparseCreateSKSBandBuf(int m,int n,int bw,CSparseMatrix &s);`
- Line 826: `static void       SparseCopy(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 827: `static void       SparseCopyBuf(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 828: `static void       SparseSwap(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 829: `static void       SparseAdd(CSparseMatrix &s,int i,int j,double v);`
- Line 830: `static void       SparseSet(CSparseMatrix &s,int i,int j,double v);`
- Line 831: `static double     SparseGet(CSparseMatrix &s,int i,int j);`
- Line 832: `static bool       SparseExists(CSparseMatrix &s,int i,int j);`
- Line 833: `static double     SparseGetDiagonal(CSparseMatrix &s,int i);`
- Line 834: `static void       SparseMV(CSparseMatrix &s,CRowDouble &x,CRowDouble &y);`
- Line 835: `static void       SparseMTV(CSparseMatrix &s,CRowDouble &x,CRowDouble &y);`
- Line 836: `static void       SparseGemV(CSparseMatrix &s,double alpha,int ops,CRowDouble &x,int ix,double beta,CRowDouble &y,int iy);`
- Line 837: `static void       SparseMV2(CSparseMatrix &s,CRowDouble &x,CRowDouble &y0,CRowDouble &y1);`
- Line 838: `static void       SparseSMV(CSparseMatrix &s,bool IsUpper,CRowDouble &x,CRowDouble &y);`
- Line 839: `static double     SparseVSMV(CSparseMatrix &s,bool IsUpper,CRowDouble &x);`
- Line 840: `static void       SparseMM(CSparseMatrix &s,CMatrixDouble &a,int k,CMatrixDouble &b);`
- Line 841: `static void       SparseMTM(CSparseMatrix &s,CMatrixDouble &a,int k,CMatrixDouble &b);`
- Line 842: `static void       SparseMM2(CSparseMatrix &s,CMatrixDouble &a,int k,CMatrixDouble &b0,CMatrixDouble &b1);`
- Line 843: `static void       SparseSMM(CSparseMatrix &s,bool IsUpper,CMatrixDouble &a,int k,CMatrixDouble &b);`
- Line 844: `static void       SparseTRMV(CSparseMatrix &s,bool IsUpper,bool IsUnit,int OpType,CRowDouble &x,CRowDouble &y);`
- Line 845: `static void       SparseTRSV(CSparseMatrix &s,bool IsUpper,bool IsUnit,int OpType,CRowDouble &x);`
- Line 846: `static void       SparseSymmPermTbl(CSparseMatrix &a,bool IsUpper,CRowInt &p,CSparseMatrix &b);`
- Line 847: `static void       SparseSymmPermTblBuf(CSparseMatrix &a,bool IsUpper,CRowInt &p,CSparseMatrix &b);`
- Line 848: `static void       SparseResizeMatrix(CSparseMatrix &s);`
- Line 849: `static bool       SparseEnumerate(CSparseMatrix &s,int &t0,int &t1,int &i,int &j,double &v);`
- Line 850: `static bool       SparseRewriteExisting(CSparseMatrix &s,int i,int j,double v);`
- Line 851: `static void       SparseGetRow(CSparseMatrix &s,int i,CRowDouble &irow);`
- Line 852: `static void       SparseGetCompressedRow(CSparseMatrix &s,int i,CRowInt &colidx,CRowDouble &vals,int &nzcnt);`
- Line 853: `static void       SparseTransposeSKS(CSparseMatrix &s);`
- Line 854: `static void       SparseTransposeCRS(CSparseMatrix &s);`
- Line 855: `static void       SparseCopyTransposeCRS(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 856: `static void       SparseCopyTransposeCRSBuf(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 857: `static void       SparseConvertTo(CSparseMatrix &s0,int fmt);`
- Line 858: `static void       SparseCopyToBuf(CSparseMatrix &s0,int fmt,CSparseMatrix &s1);`
- Line 859: `static void       SparseConvertToHash(CSparseMatrix &s);`
- Line 860: `static void       SparseCopyToHash(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 861: `static void       SparseCopyToHashBuf(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 862: `static void       SparseConvertToCRS(CSparseMatrix &s);`
- Line 863: `static void       SparseCopyToCRS(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 864: `static void       SparseCopyToCRSBuf(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 865: `static void       SparseConvertToSKS(CSparseMatrix &s);`
- Line 866: `static void       SparseCopyToSKS(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 867: `static void       SparseCopyToSKSBuf(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 868: `static int        SparseGetMatrixType(CSparseMatrix &s);`
- Line 869: `static bool       SparseIsHash(CSparseMatrix &s);`
- Line 870: `static bool       SparseIsCRS(CSparseMatrix &s);`
- Line 871: `static bool       SparseIsSKS(CSparseMatrix &s);`
- Line 872: `static void       SparseFree(CSparseMatrix &s);`
- Line 873: `static int        SparseGetNRows(CSparseMatrix &s);`
- Line 874: `static int        SparseGetNCols(CSparseMatrix &s);`
- Line 875: `static int        SparseGetUpperCount(CSparseMatrix &s);`
- Line 876: `static int        SparseGetLowerCount(CSparseMatrix &s);`
- Line 878: `static void       RMatrixLU(CMatrixDouble &a,const int m,const int n,int &pivots[]);`
- Line 879: `static void       CMatrixLU(CMatrixComplex &a,const int m,const int n,int &pivots[]);`
- Line 880: `static bool       HPDMatrixCholesky(CMatrixComplex &a,const int n,const bool IsUpper);`
- Line 881: `static bool       SPDMatrixCholesky(CMatrixDouble &a,const int n,const bool IsUpper);`
- Line 882: `static void       SPDMatrixCholeskyUpdateAdd1(CMatrixDouble &a,int n,bool IsUpper,CRowDouble &u);`
- Line 883: `static void       SPDMatrixCholeskyUpdateFix(CMatrixDouble &a,int n,bool IsUpper,bool &fix[]);`
- Line 884: `static void       SPDMatrixCholeskyUpdateAdd1Buf(CMatrixDouble &a,int n,bool IsUpper,CRowDouble &u,CRowDouble &bufr);`
- Line 885: `static void       SPDMatrixCholeskyUpdateFixBuf(CMatrixDouble &a,int n,bool IsUpper,bool &fix[],CRowDouble &bufr);`
- Line 886: `static bool       SparseLU(CSparseMatrix &a,int pivottype,CRowInt &p,CRowInt &q);`
- Line 887: `static bool       SparseCholeskySkyLine(CSparseMatrix &a,int n,bool IsUpper);`
- Line 888: `static bool       SparseCholesky(CSparseMatrix &a,bool IsUpper);`
- Line 889: `static bool       SparseCholeskyP(CSparseMatrix &a,bool IsUpper,CRowInt &p);`
- Line 890: `static bool       sparsecholeskyanalyze(CSparseMatrix &a,bool IsUpper,int facttype,int permtype,CSparseDecompositionAnalysis &analysis);`
- Line 891: `static bool       SparseCholeskyFactorize(CSparseDecompositionAnalysis &analysis,bool needupper,CSparseMatrix &a,CRowDouble &d,CRowInt &p);`
- Line 892: `static void       SparseCholeskyReload(CSparseDecompositionAnalysis &analysis,CSparseMatrix &a,bool IsUpper);`
- Line 894: `static double     RMatrixRCond1(CMatrixDouble &a,const int n);`
- Line 895: `static double     RMatrixRCondInf(CMatrixDouble &a,const int n);`
- Line 896: `static double     SPDMatrixRCond(CMatrixDouble &a,const int n,const bool IsUpper);`
- Line 897: `static double     RMatrixTrRCond1(CMatrixDouble &a,const int n,const bool IsUpper,const bool IsUnit);`
- Line 898: `static double     RMatrixTrRCondInf(CMatrixDouble &a,const int n,const bool IsUpper,const bool IsUnit);`
- Line 899: `static double     HPDMatrixRCond(CMatrixComplex &a,const int n,const bool IsUpper);`
- Line 900: `static double     CMatrixRCond1(CMatrixComplex &a,const int n);`
- Line 901: `static double     CMatrixRCondInf(CMatrixComplex &a,const int n);`
- Line 902: `static double     RMatrixLURCond1(CMatrixDouble &lua,const int n);`
- Line 903: `static double     RMatrixLURCondInf(CMatrixDouble &lua,const int n);`
- Line 904: `static double     SPDMatrixCholeskyRCond(CMatrixDouble &a,const int n,const bool IsUpper);`
- Line 905: `static double     HPDMatrixCholeskyRCond(CMatrixComplex &a,const int n,const bool IsUpper);`
- Line 906: `static double     CMatrixLURCond1(CMatrixComplex &lua,const int n);`
- Line 907: `static double     CMatrixLURCondInf(CMatrixComplex &lua,const int n);`
- Line 908: `static double     CMatrixTrRCond1(CMatrixComplex &a,const int n,const bool IsUpper,const bool IsUnit);`
- Line 909: `static double     CMatrixTrRCondInf(CMatrixComplex &a,const int n,const bool IsUpper,const bool IsUnit);`
- Line 911: `static void       NormEstimatorCreate(int m,int n,int nstart,int nits,CNormEstimatorState &state);`
- Line 912: `static void       NormEstimatorSetSeed(CNormEstimatorState &state,int seedval);`
- Line 913: `static void       NormEstimatorEstimateSparse(CNormEstimatorState &state,CSparseMatrix &a);`
- Line 914: `static void       NormEstimatorResults(CNormEstimatorState &state,double &nrm);`
- Line 916: `static void       RMatrixLUInverse(CMatrixDouble &a,int &pivots[],const int n,int &info,CMatInvReportShell &rep);`
- Line 917: `static void       RMatrixLUInverse(CMatrixDouble &a,int &pivots[],int &info,CMatInvReportShell &rep);`
- Line 918: `static void       RMatrixInverse(CMatrixDouble &a,const int n,int &info,CMatInvReportShell &rep);`
- Line 919: `static void       RMatrixInverse(CMatrixDouble &a,int &info,CMatInvReportShell &rep);`
- Line 920: `static void       CMatrixLUInverse(CMatrixComplex &a,int &pivots[],const int n,int &info,CMatInvReportShell &rep);`
- Line 921: `static void       CMatrixLUInverse(CMatrixComplex &a,int &pivots[],int &info,CMatInvReportShell &rep);`
- Line 922: `static void       CMatrixInverse(CMatrixComplex &a,const int n,int &info,CMatInvReportShell &rep);`
- Line 923: `static void       CMatrixInverse(CMatrixComplex &a,int &info,CMatInvReportShell &rep);`
- Line 924: `static void       SPDMatrixCholeskyInverse(CMatrixDouble &a,const int n,const bool IsUpper,int &info,CMatInvReportShell &rep);`
- Line 925: `static void       SPDMatrixCholeskyInverse(CMatrixDouble &a,int &info,CMatInvReportShell &rep);`
- Line 926: `static void       SPDMatrixInverse(CMatrixDouble &a,const int n,const bool IsUpper,int &info,CMatInvReportShell &rep);`
- Line 927: `static void       SPDMatrixInverse(CMatrixDouble &a,int &info,CMatInvReportShell &rep);`
- Line 928: `static void       HPDMatrixCholeskyInverse(CMatrixComplex &a,const int n,const bool IsUpper,int &info,CMatInvReportShell &rep);`
- Line 929: `static void       HPDMatrixCholeskyInverse(CMatrixComplex &a,int &info,CMatInvReportShell &rep);`
- Line 930: `static void       HPDMatrixInverse(CMatrixComplex &a,const int n,const bool IsUpper,int &info,CMatInvReportShell &rep);`
- Line 931: `static void       HPDMatrixInverse(CMatrixComplex &a,int &info,CMatInvReportShell &rep);`
- Line 932: `static void       RMatrixTrInverse(CMatrixDouble &a,const int n,const bool IsUpper,const bool IsUnit,int &info,CMatInvReportShell &rep);`
- Line 933: `static void       RMatrixTrInverse(CMatrixDouble &a,const bool IsUpper,int &info,CMatInvReportShell &rep);`
- Line 934: `static void       CMatrixTrInverse(CMatrixComplex &a,const int n,const bool IsUpper,const bool IsUnit,int &info,CMatInvReportShell &rep);`
- Line 935: `static void       CMatrixTrInverse(CMatrixComplex &a,const bool IsUpper,int &info,CMatInvReportShell &rep);`
- Line 937: `static bool       RMatrixBdSVD(double &d[],double &e[],const int n,const bool IsUpper,bool isfractionalaccuracyrequired,CMatrixDouble &u,const int nru,CMatrixDouble &c,const int ncc,CMatrixDouble &vt,const int ncvt);`
- Line 939: `static bool       RMatrixSVD(CMatrixDouble &a,const int m,const int n,const int uneeded,const int vtneeded,const int additionalmemory,double &w[],CMatrixDouble &u,CMatrixDouble &vt);`
- Line 941: `static double     RMatrixLUDet(CMatrixDouble &a,int &pivots[],const int n);`
- Line 942: `static double     RMatrixLUDet(CMatrixDouble &a,int &pivots[]);`
- Line 943: `static double     RMatrixDet(CMatrixDouble &a,const int n);`
- Line 944: `static double     RMatrixDet(CMatrixDouble &a);`
- Line 945: `static complex    CMatrixLUDet(CMatrixComplex &a,int &pivots[],const int n);`
- Line 946: `static complex    CMatrixLUDet(CMatrixComplex &a,int &pivots[]);`
- Line 947: `static complex    CMatrixDet(CMatrixComplex &a,const int n);`
- Line 948: `static complex    CMatrixDet(CMatrixComplex &a);`
- Line 949: `static double     SPDMatrixCholeskyDet(CMatrixDouble &a,const int n);`
- Line 950: `static double     SPDMatrixCholeskyDet(CMatrixDouble &a);`
- Line 951: `static double     SPDMatrixDet(CMatrixDouble &a,const int n,const bool IsUpper);`
- Line 952: `static double     SPDMatrixDet(CMatrixDouble &a);`
- Line 954: `static bool       SMatrixGEVD(CMatrixDouble &a,const int n,const bool isuppera,CMatrixDouble &b,const bool isupperb,const int zneeded,const int problemtype,double &d[],CMatrixDouble &z);`
- Line 955: `static bool       SMatrixGEVDReduce(CMatrixDouble &a,const int n,const bool isuppera,CMatrixDouble &b,const bool isupperb,const int problemtype,CMatrixDouble &r,bool &isupperr);`
- Line 957: `static void       RMatrixInvUpdateSimple(CMatrixDouble &inva,const int n,const int updrow,const int updcolumn,const double updval);`
- Line 958: `static void       RMatrixInvUpdateRow(CMatrixDouble &inva,const int n,const int updrow,double &v[]);`
- Line 959: `static void       RMatrixInvUpdateColumn(CMatrixDouble &inva,const int n,const int updcolumn,double &u[]);`
- Line 960: `static void       RMatrixInvUpdateUV(CMatrixDouble &inva,const int n,double &u[],double &v[]);`
- Line 962: `static bool       RMatrixSchur(CMatrixDouble &a,const int n,CMatrixDouble &s);`
- Line 965: `static void       MinCGCreate(const int n,double &x[],CMinCGStateShell &state);`
- Line 966: `static void       MinCGCreate(double &x[],CMinCGStateShell &state);`
- Line 967: `static void       MinCGCreateF(const int n,double &x[],double diffstep,CMinCGStateShell &state);`
- Line 968: `static void       MinCGCreateF(double &x[],double diffstep,CMinCGStateShell &state);`
- Line 969: `static void       MinCGSetCond(CMinCGStateShell &state,double epsg,double epsf,double epsx,int maxits);`
- Line 970: `static void       MinCGSetScale(CMinCGStateShell &state,double &s[]);`
- Line 971: `static void       MinCGSetXRep(CMinCGStateShell &state,bool needxrep);`
- Line 972: `static void       MinCGSetCGType(CMinCGStateShell &state,int cgtype);`
- Line 973: `static void       MinCGSetStpMax(CMinCGStateShell &state,double stpmax);`
- Line 974: `static void       MinCGSuggestStep(CMinCGStateShell &state,double stp);`
- Line 975: `static void       MinCGSetPrecDefault(CMinCGStateShell &state);`
- Line 976: `static void       MinCGSetPrecDiag(CMinCGStateShell &state,double &d[]);`
- Line 977: `static void       MinCGSetPrecScale(CMinCGStateShell &state);`
- Line 978: `static bool       MinCGIteration(CMinCGStateShell &state);`
- Line 979: `static void       MinCGOptimize(CMinCGStateShell &state,CNDimensional_Func &func,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 980: `static void       MinCGOptimize(CMinCGStateShell &state,CNDimensional_Grad &grad,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 981: `static void       MinCGResults(CMinCGStateShell &state,double &x[],CMinCGReportShell &rep);`
- Line 982: `static void       MinCGResultsBuf(CMinCGStateShell &state,double &x[],CMinCGReportShell &rep);`
- Line 983: `static void       MinCGRestartFrom(CMinCGStateShell &state,double &x[]);`
- Line 984: `static void       MinLBFGSRequestTermination(CMinLBFGSStateShell &state);`
- Line 986: `static void       MinBLEICCreate(const int n,double &x[],CMinBLEICStateShell &state);`
- Line 987: `static void       MinBLEICCreate(double &x[],CMinBLEICStateShell &state);`
- Line 988: `static void       MinBLEICCreateF(const int n,double &x[],double diffstep,CMinBLEICStateShell &state);`
- Line 989: `static void       MinBLEICCreateF(double &x[],double diffstep,CMinBLEICStateShell &state);`
- Line 990: `static void       MinBLEICSetBC(CMinBLEICStateShell &state,double &bndl[],double &bndu[]);`
- Line 991: `static void       MinBLEICSetLC(CMinBLEICStateShell &state,CMatrixDouble &c,int &ct[],const int k);`
- Line 992: `static void       MinBLEICSetLC(CMinBLEICStateShell &state,CMatrixDouble &c,int &ct[]);`
- Line 993: `static void       MinBLEICSetInnerCond(CMinBLEICStateShell &state,const double epsg,const double epsf,const double epsx);`
- Line 994: `static void       MinBLEICSetOuterCond(CMinBLEICStateShell &state,const double epsx,const double epsi);`
- Line 995: `static void       MinBLEICSetScale(CMinBLEICStateShell &state,double &s[]);`
- Line 996: `static void       MinBLEICSetPrecDefault(CMinBLEICStateShell &state);`
- Line 997: `static void       MinBLEICSetPrecDiag(CMinBLEICStateShell &state,double &d[]);`
- Line 998: `static void       MinBLEICSetPrecScale(CMinBLEICStateShell &state);`
- Line 999: `static void       MinBLEICSetMaxIts(CMinBLEICStateShell &state,const int maxits);`
- Line 1000: `static void       MinBLEICSetXRep(CMinBLEICStateShell &state,bool needxrep);`
- Line 1001: `static void       MinBLEICSetStpMax(CMinBLEICStateShell &state,double stpmax);`
- Line 1002: `static bool       MinBLEICIteration(CMinBLEICStateShell &state);`
- Line 1003: `static void       MinBLEICOptimize(CMinBLEICStateShell &state,CNDimensional_Func &func,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 1004: `static void       MinBLEICOptimize(CMinBLEICStateShell &state,CNDimensional_Grad &grad,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 1005: `static void       MinBLEICOptGuardGradient(CMinBLEICStateShell &state,double teststep);`
- Line 1006: `static void       MinBLEICOptGuardSmoothness(CMinBLEICStateShell &state,int level=1);`
- Line 1007: `static void       MinBLEICOptGuardResults(CMinBLEICStateShell &state,COptGuardReport &rep);`
- Line 1008: `static void       MinBLEICOptGuardNonC1Test0Results(CMinBLEICStateShell &state,COptGuardNonC1Test0Report &strrep,COptGuardNonC1Test0Report &lngrep);`
- Line 1009: `static void       MinBLEICOptGuardNonC1Test1Results(CMinBLEICStateShell &state,COptGuardNonC1Test1Report &strrep,COptGuardNonC1Test1Report &lngrep);`
- Line 1010: `static void       MinBLEICResults(CMinBLEICStateShell &state,double &x[],CMinBLEICReportShell &rep);`
- Line 1011: `static void       MinBLEICResultsBuf(CMinBLEICStateShell &state,double &x[],CMinBLEICReportShell &rep);`
- Line 1012: `static void       MinBLEICRestartFrom(CMinBLEICStateShell &state,double &x[]);`
- Line 1013: `static void       MinBLEICRequestTermination(CMinBLEICStateShell &state);`
- Line 1015: `static void       MinLBFGSCreate(const int n,const int m,double &x[],CMinLBFGSStateShell &state);`
- Line 1016: `static void       MinLBFGSCreate(const int m,double &x[],CMinLBFGSStateShell &state);`
- Line 1017: `static void       MinLBFGSCreateF(const int n,const int m,double &x[],const double diffstep,CMinLBFGSStateShell &state);`
- Line 1018: `static void       MinLBFGSCreateF(const int m,double &x[],const double diffstep,CMinLBFGSStateShell &state);`
- Line 1019: `static void       MinLBFGSSetCond(CMinLBFGSStateShell &state,const double epsg,const double epsf,const double epsx,const int maxits);`
- Line 1020: `static void       MinLBFGSSetXRep(CMinLBFGSStateShell &state,const bool needxrep);`
- Line 1021: `static void       MinLBFGSSetStpMax(CMinLBFGSStateShell &state,const double stpmax);`
- Line 1022: `static void       MinLBFGSSetScale(CMinLBFGSStateShell &state,double &s[]);`
- Line 1023: `static void       MinLBFGSSetPrecDefault(CMinLBFGSStateShell &state);`
- Line 1024: `static void       MinLBFGSSetPrecCholesky(CMinLBFGSStateShell &state,CMatrixDouble &p,const bool IsUpper);`
- Line 1025: `static void       MinLBFGSSetPrecDiag(CMinLBFGSStateShell &state,double &d[]);`
- Line 1026: `static void       MinLBFGSSetPrecScale(CMinLBFGSStateShell &state);`
- Line 1027: `static bool       MinLBFGSIteration(CMinLBFGSStateShell &state);`
- Line 1028: `static void       MinLBFGSOptimize(CMinLBFGSStateShell &state,CNDimensional_Func &func,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 1029: `static void       MinLBFGSOptimize(CMinLBFGSStateShell &state,CNDimensional_Grad &grad,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 1030: `static void       MinLBFGSResults(CMinLBFGSStateShell &state,double &x[],CMinLBFGSReportShell &rep);`
- Line 1031: `static void       MinLBFGSresultsbuf(CMinLBFGSStateShell &state,double &x[],CMinLBFGSReportShell &rep);`
- Line 1032: `static void       MinLBFGSRestartFrom(CMinLBFGSStateShell &state,double &x[]);`
- Line 1034: `static void       MinQPCreate(const int n,CMinQPStateShell &state);`
- Line 1035: `static void       MinQPSetLinearTerm(CMinQPStateShell &state,double &b[]);`
- Line 1036: `static void       MinQPSetQuadraticTerm(CMinQPStateShell &state,CMatrixDouble &a,const bool IsUpper);`
- Line 1037: `static void       MinQPSetQuadraticTerm(CMinQPStateShell &state,CMatrixDouble &a);`
- Line 1038: `static void       MinQPSetQuadraticTermSparse(CMinQPStateShell &state,CSparseMatrix &a,bool IsUpper);`
- Line 1039: `static void       MinQPSetStartingPoint(CMinQPStateShell &state,double &x[]);`
- Line 1040: `static void       MinQPSetOrigin(CMinQPStateShell &state,double &xorigin[]);`
- Line 1041: `static void       MinQPSetScale(CMinQPStateShell &state,CRowDouble &s);`
- Line 1042: `static void       MinQPSetScaleAutoDiag(CMinQPStateShell &state);`
- Line 1043: `static void       MinQPSetAlgoBLEIC(CMinQPStateShell &state,double epsg,double epsf,double epsx,int maxits);`
- Line 1044: `static void       MinQPSetAlgoDenseAUL(CMinQPStateShell &state,double epsx,double rho,int itscnt);`
- Line 1045: `static void       MinQPSetAlgoDenseIPM(CMinQPStateShell &state,double eps);`
- Line 1046: `static void       MinQPSetAlgoSparseIPM(CMinQPStateShell &state,double eps);`
- Line 1047: `static void       MinQPSetAlgoQuickQP(CMinQPStateShell &state,double epsg,double epsf,double epsx,int maxouterits,bool usenewton);`
- Line 1048: `static void       MinQPSetBCAll(CMinQPStateShell &state,double bndl,double bndu);`
- Line 1049: `static void       MinQPSetAlgoCholesky(CMinQPStateShell &state);`
- Line 1050: `static void       MinQPSetBC(CMinQPStateShell &state,double &bndl[],double &bndu[]);`
- Line 1051: `static void       MinQPSetBCI(CMinQPStateShell &state,int i,double bndl,double bndu);`
- Line 1052: `static void       MinQPSetLC(CMinQPStateShell &state,CMatrixDouble &c,CRowInt &ct,int k);`
- Line 1053: `static void       MinQPSetLC(CMinQPStateShell &state,CMatrixDouble &c,CRowInt &ct);`
- Line 1054: `static void       MinQPSetLCSparse(CMinQPStateShell &state,CSparseMatrix &c,CRowInt &ct,int k);`
- Line 1055: `static void       MinQPSetLCMixed(CMinQPStateShell &state,CSparseMatrix &sparsec,CRowInt &sparsect,int sparsek,CMatrixDouble &densec,CRowInt &densect,int densek);`
- Line 1056: `static void       MinQPSetLCMixedLegacy(CMinQPStateShell &state,CMatrixDouble &densec,CRowInt &densect,int densek,CSparseMatrix &sparsec,CRowInt &sparsect,int sparsek);`
- Line 1057: `static void       MinQPSetLC2Dense(CMinQPStateShell &state,CMatrixDouble &a,CRowDouble &al,CRowDouble &au,int k);`
- Line 1058: `static void       MinQPSetLC2Dense(CMinQPStateShell &state,CMatrixDouble &a,CRowDouble &al,CRowDouble &au);`
- Line 1059: `static void       MinQPSetLC2(CMinQPStateShell &state,CSparseMatrix &a,CRowDouble &al,CRowDouble &au,int k);`
- Line 1060: `static void       MinQPSetLC2Mixed(CMinQPStateShell &state,CSparseMatrix &sparsea,int ksparse,CMatrixDouble &densea,int kdense,CRowDouble &al,CRowDouble &au);`
- Line 1061: `static void       MinQPAddLC2Dense(CMinQPStateShell &state,CRowDouble &a,double al,double au);`
- Line 1062: `static void       MinQPAddLC2(CMinQPStateShell &state,CRowInt &idxa,CRowDouble &vala,int nnz,double al,double au);`
- Line 1063: `static void       MinQPAddLC2SparseFromDense(CMinQPStateShell &state,CRowDouble &da,double al,double au);`
- Line 1064: `static void       MinQPOptimize(CMinQPStateShell &state);`
- Line 1065: `static void       MinQPResults(CMinQPStateShell &state,double &x[],CMinQPReportShell &rep);`
- Line 1066: `static void       MinQPResultsBuf(CMinQPStateShell &state,double &x[],CMinQPReportShell &rep);`
- Line 1068: `static void       MinLMCreateVJ(const int n,const int m,double &x[],CMinLMStateShell &state);`
- Line 1069: `static void       MinLMCreateVJ(const int m,double &x[],CMinLMStateShell &state);`
- Line 1070: `static void       MinLMCreateV(const int n,const int m,double &x[],double diffstep,CMinLMStateShell &state);`
- Line 1071: `static void       MinLMCreateV(const int m,double &x[],const double diffstep,CMinLMStateShell &state);`
- Line 1072: `static void       MinLMCreateFGH(const int n,double &x[],CMinLMStateShell &state);`
- Line 1073: `static void       MinLMCreateFGH(double &x[],CMinLMStateShell &state);`
- Line 1074: `static void       MinLMSetCond(CMinLMStateShell &state,const double epsx,const int maxits);`
- Line 1075: `static void       MinLMSetXRep(CMinLMStateShell &state,const bool needxrep);`
- Line 1076: `static void       MinLMSetStpMax(CMinLMStateShell &state,const double stpmax);`
- Line 1077: `static void       MinLMSetScale(CMinLMStateShell &state,double &s[]);`
- Line 1078: `static void       MinLMSetBC(CMinLMStateShell &state,double &bndl[],double &bndu[]);`
- Line 1079: `static void       MinLMSetAccType(CMinLMStateShell &state,const int acctype);`
- Line 1080: `static bool       MinLMIteration(CMinLMStateShell &state);`
- Line 1081: `static void       MinLMOptimize(CMinLMStateShell &state,CNDimensional_FVec &fvec,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 1082: `static void       MinLMOptimize(CMinLMStateShell &state,CNDimensional_FVec &fvec,CNDimensional_Jac &jac,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 1083: `static void       MinLMOptimize(CMinLMStateShell &state,CNDimensional_Func &func,CNDimensional_Grad &grad,CNDimensional_Hess &hess,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 1084: `static void       MinLMOptimize(CMinLMStateShell &state,CNDimensional_Func &func,CNDimensional_Jac &jac,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 1085: `static void       MinLMOptimize(CMinLMStateShell &state,CNDimensional_Func &func,CNDimensional_Grad &grad,CNDimensional_Jac &jac,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 1086: `static void       MinLMResults(CMinLMStateShell &state,double &x[],CMinLMReportShell &rep);`
- Line 1087: `static void       MinLMResultsBuf(CMinLMStateShell &state,double &x[],CMinLMReportShell &rep);`
- Line 1088: `static void       MinLMRestartFrom(CMinLMStateShell &state,double &x[]);`
- Line 1089: `static void       MinLMCreateVGJ(const int n,const int m,double &x[],CMinLMStateShell &state);`
- Line 1090: `static void       MinLMCreateVGJ(const int m,double &x[],CMinLMStateShell &state);`
- Line 1091: `static void       MinLMCreateFGJ(const int n,const int m,double &x[],CMinLMStateShell &state);`
- Line 1092: `static void       MinLMCreateFGJ(const int m,double &x[],CMinLMStateShell &state);`
- Line 1093: `static void       MinLMCreateFJ(const int n,const int m,double &x[],CMinLMStateShell &state);`
- Line 1094: `static void       MinLMCreateFJ(const int m,double &x[],CMinLMStateShell &state);`
- Line 1096: `static void       MinLPCreate(int n,CMinLPState &state);`
- Line 1097: `static void       MinLPSetAlgoDSS(CMinLPState &state,double eps);`
- Line 1098: `static void       MinLPSetAlgoIPM(CMinLPState &state,double eps=0);`
- Line 1099: `static void       MinLPSetCost(CMinLPState &state,CRowDouble &c);`
- Line 1100: `static void       MinLPSetScale(CMinLPState &state,CRowDouble &s);`
- Line 1101: `static void       MinLPSetBC(CMinLPState &state,CRowDouble &bndl,CRowDouble &bndu);`
- Line 1102: `static void       MinLPSetBCAll(CMinLPState &state,double bndl,double bndu);`
- Line 1103: `static void       MinLPSetBCi(CMinLPState &state,int i,double bndl,double bndu);`
- Line 1104: `static void       MinLPSetLC(CMinLPState &state,CMatrixDouble &a,CRowInt &ct,int k);`
- Line 1105: `static void       MinLPSetLC(CMinLPState &state,CMatrixDouble &a,CRowInt &ct);`
- Line 1106: `static void       MinLPSetLC2Dense(CMinLPState &state,CMatrixDouble &a,CRowDouble &al,CRowDouble &au,int k);`
- Line 1107: `static void       MinLPSetLC2Dense(CMinLPState &state,CMatrixDouble &a,CRowDouble &al,CRowDouble &au);`
- Line 1108: `static void       MinLPSetLC2(CMinLPState &state,CSparseMatrix &a,CRowDouble &al,CRowDouble &au,int k);`
- Line 1109: `static void       MinLPAddLC2Dense(CMinLPState &state,CRowDouble &a,double al,double au);`
- Line 1110: `static void       MinLPAddLC2(CMinLPState &state,CRowInt &idxa,CRowDouble &vala,int nnz,double al,double au);`
- Line 1111: `static void       MinLPOptimize(CMinLPState &state);`
- Line 1112: `static void       MinLPResults(CMinLPState &state,CRowDouble &x,CMinLPReport &rep);`
- Line 1113: `static void       MinLPResultsBuf(CMinLPState &state,CRowDouble &x,CMinLPReport &rep);`
- Line 1115: `static void       MinNLCCreate(int n,CRowDouble &x,CMinNLCState &state);`
- Line 1116: `static void       MinNLCCreate(CRowDouble &x,CMinNLCState &state);`
- Line 1117: `static void       MinNLCCreateF(int n,CRowDouble &x,double diffstep,CMinNLCState &state);`
- Line 1118: `static void       MinNLCCreateF(CRowDouble &x,double diffstep,CMinNLCState &state);`
- Line 1119: `static void       MinNLCSetBC(CMinNLCState &state,CRowDouble &bndl,CRowDouble &bndu);`
- Line 1120: `static void       MinNLCSetLC(CMinNLCState &state,CMatrixDouble &c,CRowInt &ct,int k);`
- Line 1121: `static void       MinNLCSetLC(CMinNLCState &state,CMatrixDouble &c,CRowInt &ct);`
- Line 1122: `static void       MinNLCSetNLC(CMinNLCState &state,int nlec,int nlic);`
- Line 1123: `static void       MinNLCSetCond(CMinNLCState &state,double epsx,int maxits);`
- Line 1124: `static void       MinNLCSetScale(CMinNLCState &state,CRowDouble &s);`
- Line 1125: `static void       MinNLCSetPrecInexact(CMinNLCState &state);`
- Line 1126: `static void       MinNLCSetPrecExactLowRank(CMinNLCState &state,int updatefreq);`
- Line 1127: `static void       MinNLCSetPrecExactRobust(CMinNLCState &state,int updatefreq);`
- Line 1128: `static void       MinNLCSetPrecNone(CMinNLCState &state);`
- Line 1129: `static void       MinNLCSetSTPMax(CMinNLCState &state,double stpmax);`
- Line 1130: `static void       MinNLCSetAlgoAUL(CMinNLCState &state,double rho,int itscnt);`
- Line 1131: `static void       MinNLCSetAlgoSLP(CMinNLCState &state);`
- Line 1132: `static void       MinNLCSetAlgoSQP(CMinNLCState &state);`
- Line 1133: `static void       MinNLCSetXRep(CMinNLCState &state,bool needxrep);`
- Line 1134: `static bool       MinNLCIteration(CMinNLCState &state);`
- Line 1135: `static void       MinNLCOptimize(CMinNLCState &state,CNDimensional_FVec &fvec,CNDimensional_Rep &rep,CObject &obj);`
- Line 1136: `static void       MinNLCOptimize(CMinNLCState &state,CNDimensional_Jac &jac,CNDimensional_Rep &rep,CObject &obj);`
- Line 1137: `static void       MinNLCOptGuardGradient(CMinNLCState &state,double teststep);`
- Line 1138: `static void       MinNLCOptGuardSmoothness(CMinNLCState &state,int level=1);`
- Line 1139: `static void       MinNLCOptGuardResults(CMinNLCState &state,COptGuardReport &rep);`
- Line 1140: `static void       MinNLCOptGuardNonC1Test0Results(CMinNLCState &state,COptGuardNonC1Test0Report &strrep,COptGuardNonC1Test0Report &lngrep);`
- Line 1141: `static void       MinNLCOptGuardNonC1Test1Results(CMinNLCState &state,COptGuardNonC1Test1Report &strrep,COptGuardNonC1Test1Report &lngrep);`
- Line 1142: `static void       MinNLCResults(CMinNLCState &state,CRowDouble &x,CMinNLCReport &rep);`
- Line 1143: `static void       MinNLCResultsBuf(CMinNLCState &state,CRowDouble &x,CMinNLCReport &rep);`
- Line 1144: `static void       MinNLCRequestTermination(CMinNLCState &state);`
- Line 1145: `static void       MinNLCRestartFrom(CMinNLCState &state,CRowDouble &x);`
- Line 1147: `static void       MinNSCreate(int n,CRowDouble &x,CMinNSState &state);`
- Line 1148: `static void       MinNSCreate(CRowDouble &x,CMinNSState &state);`
- Line 1149: `static void       MinNSCreateF(int n,CRowDouble &x,double diffstep,CMinNSState &state);`
- Line 1150: `static void       MinNSCreateF(CRowDouble &x,double diffstep,CMinNSState &state);`
- Line 1151: `static void       MinNSSetBC(CMinNSState &state,CRowDouble &bndl,CRowDouble &bndu);`
- Line 1152: `static void       MinNSSetLC(CMinNSState &state,CMatrixDouble &c,CRowInt &ct,int k);`
- Line 1153: `static void       MinNSSetLC(CMinNSState &state,CMatrixDouble &c,CRowInt &ct);`
- Line 1154: `static void       MinNSSetNLC(CMinNSState &state,int nlec,int nlic);`
- Line 1155: `static void       MinNSSetCond(CMinNSState &state,double epsx,int maxits);`
- Line 1156: `static void       MinNSSetScale(CMinNSState &state,CRowDouble &s);`
- Line 1157: `static void       MinNSSetAlgoAGS(CMinNSState &state,double radius,double penalty);`
- Line 1158: `static void       MinNSSetXRep(CMinNSState &state,bool needxrep);`
- Line 1159: `static void       MinNSRequestTermination(CMinNSState &state);`
- Line 1160: `static bool       MinNSIteration(CMinNSState &state);`
- Line 1161: `static void       MinNSOptimize(CMinNSState &state,CNDimensional_FVec &fvec,CNDimensional_Rep &rep,CObject &obj);`
- Line 1162: `static void       MinNSOptimize(CMinNSState &state,CNDimensional_Jac &jac,CNDimensional_Rep &rep,CObject &obj);`
- Line 1163: `static void       MinNSResults(CMinNSState &state,CRowDouble &x,CMinNSReport &rep);`
- Line 1164: `static void       MinNSResultsBuf(CMinNSState &state,CRowDouble &x,CMinNSReport &rep);`
- Line 1165: `static void       MinNSRestartFrom(CMinNSState &state,CRowDouble &x);`
- Line 1167: `static void       MinBCCreate(int n,CRowDouble &x,CMinBCState &state);`
- Line 1168: `static void       MinBCCreate(CRowDouble &x,CMinBCState &state);`
- Line 1169: `static void       MinBCCreateF(int n,CRowDouble &x,double diffstep,CMinBCState &state);`
- Line 1170: `static void       MinBCCreateF(CRowDouble &x,double diffstep,CMinBCState &state);`
- Line 1171: `static void       MinBCSetBC(CMinBCState &state,CRowDouble &bndl,CRowDouble &bndu);`
- Line 1172: `static void       MinBCSetCond(CMinBCState &state,double epsg,double epsf,double epsx,int maxits);`
- Line 1173: `static void       MinBCSetScale(CMinBCState &state,CRowDouble &s);`
- Line 1174: `static void       MinBCSetPrecDefault(CMinBCState &state);`
- Line 1175: `static void       MinBCSetPrecDiag(CMinBCState &state,CRowDouble &d);`
- Line 1176: `static void       MinBCSetPrecScale(CMinBCState &state);`
- Line 1177: `static void       MinBCSetXRep(CMinBCState &state,bool needxrep);`
- Line 1178: `static void       MinBCSetStpMax(CMinBCState &state,double stpmax);`
- Line 1179: `static bool       MinBCIteration(CMinBCState &state);`
- Line 1180: `static void       MinBCOptimize(CMinBCState &state,CNDimensional_Func &func,CNDimensional_Rep &rep,CObject &obj);`
- Line 1181: `static void       MinBCOptimize(CMinBCState &state,CNDimensional_Grad &grad,CNDimensional_Rep &rep,CObject &obj);`
- Line 1182: `static void       MinBCOptGuardGradient(CMinBCState &state,double teststep);`
- Line 1183: `static void       MinBCOptGuardSmoothness(CMinBCState &state,int level=1);`
- Line 1184: `static void       MinBCOptGuardResults(CMinBCState &state,COptGuardReport &rep);`
- Line 1185: `static void       MinBCOptGuardNonC1Test0Results(CMinBCState &state,COptGuardNonC1Test0Report &strrep,COptGuardNonC1Test0Report &lngrep);`
- Line 1186: `static void       MinBCOptGuardNonC1Test1Results(CMinBCState &state,COptGuardNonC1Test1Report &strrep,COptGuardNonC1Test1Report &lngrep);`
- Line 1187: `static void       MinBCResults(CMinBCState &state,CRowDouble &x,CMinBCReport &rep);`
- Line 1188: `static void       MinBCResultsBuf(CMinBCState &state,CRowDouble &x,CMinBCReport &rep);`
- Line 1189: `static void       MinBCRestartFrom(CMinBCState &state,CRowDouble &x);`
- Line 1190: `static void       MinBCRequestTermination(CMinBCState &state);`
- Line 1192: `static void       MinLBFGSSetDefaultPreconditioner(CMinLBFGSStateShell &state);`
- Line 1193: `static void       MinLBFGSSetCholeskyPreconditioner(CMinLBFGSStateShell &state,CMatrixDouble &p,bool IsUpper);`
- Line 1194: `static void       MinBLEICSetBarrierWidth(CMinBLEICStateShell &state,const double mu);`
- Line 1195: `static void       MinBLEICSetBarrierDecay(CMinBLEICStateShell &state,const double mudecay);`
- Line 1196: `static void       MinASACreate(const int n,double &x[],double &bndl[],double &bndu[],CMinASAStateShell &state);`
- Line 1197: `static void       MinASACreate(double &x[],double &bndl[],double &bndu[],CMinASAStateShell &state);`
- Line 1198: `static void       MinASASetCond(CMinASAStateShell &state,const double epsg,const double epsf,const double epsx,const int maxits);`
- Line 1199: `static void       MinASASetXRep(CMinASAStateShell &state,const bool needxrep);`
- Line 1200: `static void       MinASASetAlgorithm(CMinASAStateShell &state,const int algotype);`
- Line 1201: `static void       MinASASetStpMax(CMinASAStateShell &state,const double stpmax);`
- Line 1202: `static bool       MinASAIteration(CMinASAStateShell &state);`
- Line 1203: `static void       MinASAOptimize(CMinASAStateShell &state,CNDimensional_Grad &grad,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 1204: `static void       MinASAResults(CMinASAStateShell &state,double &x[],CMinASAReportShell &rep);`
- Line 1205: `static void       MinASAResultsBuf(CMinASAStateShell &state,double &x[],CMinASAReportShell &rep);`
- Line 1206: `static void       MinASARestartFrom(CMinASAStateShell &state,double &x[],double &bndl[],double &bndu[]);`
- Line 1209: `static void       PolynomialSolve(CRowDouble &a,int n,CRowComplex &x,CPolynomialSolverReport &rep);`
- Line 1211: `static void       RMatrixSolve(CMatrixDouble &a,const int n,double &b[],int &info,CDenseSolverReportShell &rep,double &x[]);`
- Line 1212: `static void       RMatrixSolveM(CMatrixDouble &a,const int n,CMatrixDouble &b,const int m,const bool rfs,int &info,CDenseSolverReportShell &rep,CMatrixDouble &x);`
- Line 1213: `static void       RMatrixLUSolve(CMatrixDouble &lua,int &p[],const int n,double &b[],int &info,CDenseSolverReportShell &rep,double &x[]);`
- Line 1214: `static void       RMatrixLUSolveM(CMatrixDouble &lua,int &p[],const int n,CMatrixDouble &b,const int m,int &info,CDenseSolverReportShell &rep,CMatrixDouble &x);`
- Line 1215: `static void       RMatrixMixedSolve(CMatrixDouble &a,CMatrixDouble &lua,int &p[],const int n,double &b[],int &info,CDenseSolverReportShell &rep,double &x[]);`
- Line 1216: `static void       RMatrixMixedSolveM(CMatrixDouble &a,CMatrixDouble &lua,int &p[],const int n,CMatrixDouble &b,const int m,int &info,CDenseSolverReportShell &rep,CMatrixDouble &x);`
- Line 1217: `static void       CMatrixSolveM(CMatrixComplex &a,const int n,CMatrixComplex &b,const int m,const bool rfs,int &info,CDenseSolverReportShell &rep,CMatrixComplex &x);`
- Line 1218: `static void       CMatrixSolve(CMatrixComplex &a,const int n,complex &b[],int &info,CDenseSolverReportShell &rep,complex &x[]);`
- Line 1219: `static void       CMatrixLUSolveM(CMatrixComplex &lua,int &p[],const int n,CMatrixComplex &b,const int m,int &info,CDenseSolverReportShell &rep,CMatrixComplex &x);`
- Line 1220: `static void       CMatrixLUSolve(CMatrixComplex &lua,int &p[],const int n,complex &b[],int &info,CDenseSolverReportShell &rep,complex &x[]);`
- Line 1221: `static void       CMatrixMixedSolveM(CMatrixComplex &a,CMatrixComplex &lua,int &p[],const int n,CMatrixComplex &b,const int m,int &info,CDenseSolverReportShell &rep,CMatrixComplex &x);`
- Line 1222: `static void       CMatrixMixedSolve(CMatrixComplex &a,CMatrixComplex &lua,int &p[],const int n,complex &b[],int &info,CDenseSolverReportShell &rep,complex &x[]);`
- Line 1223: `static void       SPDMatrixSolveM(CMatrixDouble &a,const int n,const bool IsUpper,CMatrixDouble &b,const int m,int &info,CDenseSolverReportShell &rep,CMatrixDouble &x);`
- Line 1224: `static void       SPDMatrixSolve(CMatrixDouble &a,const int n,const bool IsUpper,double &b[],int &info,CDenseSolverReportShell &rep,double &x[]);`
- Line 1225: `static void       SPDMatrixCholeskySolveM(CMatrixDouble &cha,const int n,const bool IsUpper,CMatrixDouble &b,const int m,int &info,CDenseSolverReportShell &rep,CMatrixDouble &x);`
- Line 1226: `static void       SPDMatrixCholeskySolve(CMatrixDouble &cha,const int n,const bool IsUpper,double &b[],int &info,CDenseSolverReportShell &rep,double &x[]);`
- Line 1227: `static void       HPDMatrixSolveM(CMatrixComplex &a,const int n,const bool IsUpper,CMatrixComplex &b,const int m,int &info,CDenseSolverReportShell &rep,CMatrixComplex &x);`
- Line 1228: `static void       HPDMatrixSolve(CMatrixComplex &a,const int n,const bool IsUpper,complex &b[],int &info,CDenseSolverReportShell &rep,complex &x[]);`
- Line 1229: `static void       HPDMatrixCholeskySolveM(CMatrixComplex &cha,const int n,const bool IsUpper,CMatrixComplex &b,const int m,int &info,CDenseSolverReportShell &rep,CMatrixComplex &x);`
- Line 1230: `static void       HPDMatrixCholeskySolve(CMatrixComplex &cha,const int n,const bool IsUpper,complex &b[],int &info,CDenseSolverReportShell &rep,complex &x[]);`
- Line 1231: `static void       RMatrixSolveLS(CMatrixDouble &a,const int nrows,const int ncols,double &b[],const double threshold,int &info,CDenseSolverLSReportShell &rep,double &x[]);`
- Line 1233: `static void       SparseSPDSolveSKS(CSparseMatrix &a,bool IsUpper,CRowDouble &b,CRowDouble &x,CSparseSolverReport &rep);`
- Line 1234: `static void       SparseSPDSolve(CSparseMatrix &a,bool IsUpper,CRowDouble &b,CRowDouble &x,CSparseSolverReport &rep);`
- Line 1235: `static void       SparseSPDCholeskySolve(CSparseMatrix &a,bool IsUpper,CRowDouble &b,CRowDouble &x,CSparseSolverReport &rep);`
- Line 1236: `static void       SparseSolve(CSparseMatrix &a,CRowDouble &b,CRowDouble &x,CSparseSolverReport &rep);`
- Line 1237: `static void       SparseLUSolve(CSparseMatrix &a,CRowInt &p,CRowInt &q,CRowDouble &b,CRowDouble &x,CSparseSolverReport &rep);`
- Line 1239: `static void       SparseSolveSymmetricGMRES(CSparseMatrix &a,bool IsUpper,CRowDouble &b,int k,double epsf,int maxits,CRowDouble &x,CSparseSolverReport &rep);`
- Line 1240: `static void       SparseSolveGMRES(CSparseMatrix &a,CRowDouble &b,int k,double epsf,int maxits,CRowDouble &x,CSparseSolverReport &rep);`
- Line 1241: `static void       SparseSolverCreate(int n,CSparseSolverState &state);`
- Line 1242: `static void       SparseSolverSetAlgoGMRES(CSparseSolverState &state,int k);`
- Line 1243: `static void       SparseSolverSetStartingPoint(CSparseSolverState &state,CRowDouble &x);`
- Line 1244: `static void       SparseSolverSetCond(CSparseSolverState &state,double epsf,int maxits);`
- Line 1245: `static void       SparseSolverSolveSymmetric(CSparseSolverState &state,CSparseMatrix &a,bool IsUpper,CRowDouble &b);`
- Line 1246: `static void       SparseSolverSolve(CSparseSolverState &state,CSparseMatrix &a,CRowDouble &b);`
- Line 1247: `static void       SparseSolverResults(CSparseSolverState &state,CRowDouble &x,CSparseSolverReport &rep);`
- Line 1248: `static void       SparseSolverSetXRep(CSparseSolverState &state,bool needxrep);`
- Line 1249: `static void       SparseSolverOOCStart(CSparseSolverState &state,CRowDouble &b);`
- Line 1250: `static bool       SparseSolverOOCContinue(CSparseSolverState &state);`
- Line 1251: `static void       SparseSolverOOCGetRequestInfo(CSparseSolverState &state,int &requesttype);`
- Line 1252: `static void       SparseSolverOOCGetRequestData(CSparseSolverState &state,CRowDouble &x);`
- Line 1253: `static void       SparseSolverOOCGetRequestData1(CSparseSolverState &state,double &v);`
- Line 1254: `static void       SparseSolverOOCSendResult(CSparseSolverState &state,CRowDouble &ax);`
- Line 1255: `static void       SparseSolverOOCStop(CSparseSolverState &state,CRowDouble &x,CSparseSolverReport &rep);`
- Line 1256: `static void       SparseSolverRequestTermination(CSparseSolverState &state);`
- Line 1258: `static void       LinCGCreate(int n,CLinCGState &state);`
- Line 1259: `static void       LinCGSetStartingPoint(CLinCGState &state,CRowDouble &x);`
- Line 1260: `static void       LinCGSetPrecUnit(CLinCGState &state);`
- Line 1261: `static void       LinCGSetPrecDiag(CLinCGState &state);`
- Line 1262: `static void       LinCGSetCond(CLinCGState &state,double epsf,int maxits);`
- Line 1263: `static void       LinCGSolveSparse(CLinCGState &state,CSparseMatrix &a,bool IsUpper,CRowDouble &b);`
- Line 1264: `static void       LinCGResult(CLinCGState &state,CRowDouble &x,CLinCGReport &rep);`
- Line 1265: `static void       LinCGSetRestartFreq(CLinCGState &state,int srf);`
- Line 1266: `static void       LinCGSetRUpdateFreq(CLinCGState &state,int freq);`
- Line 1267: `static void       LinCGSetXRep(CLinCGState &state,bool needxrep);`
- Line 1269: `static void       LinLSQRCreate(int m,int n,CLinLSQRState &state);`
- Line 1270: `static void       LinLSQRCreateBuf(int m,int n,CLinLSQRState &state);`
- Line 1271: `static void       LinLSQRSetPrecUnit(CLinLSQRState &state);`
- Line 1272: `static void       LinLSQRSetPrecDiag(CLinLSQRState &state);`
- Line 1273: `static void       LinLSQRSetLambdaI(CLinLSQRState &state,double lambdai);`
- Line 1274: `static void       LinLSQRSolveSparse(CLinLSQRState &state,CSparseMatrix &a,CRowDouble &b);`
- Line 1275: `static void       LinLSQRSetCond(CLinLSQRState &state,double epsa,double epsb,int maxits);`
- Line 1276: `static void       LinLSQRResults(CLinLSQRState &state,CRowDouble &x,CLinLSQRReport &rep);`
- Line 1277: `static void       LinLSQRSetXRep(CLinLSQRState &state,bool needxrep);`
- Line 1278: `static int        LinLSQRPeekIterationsCount(CLinLSQRState &s);`
- Line 1279: `static void       LinLSQRRequestTermination(CLinLSQRState &state);`
- Line 1281: `static void       NlEqCreateLM(const int n,const int m,double &x[],CNlEqStateShell &state);`
- Line 1282: `static void       NlEqCreateLM(const int m,double &x[],CNlEqStateShell &state);`
- Line 1283: `static void       NlEqSetCond(CNlEqStateShell &state,const double epsf,const int maxits);`
- Line 1284: `static void       NlEqSetXRep(CNlEqStateShell &state,const bool needxrep);`
- Line 1285: `static void       NlEqSetStpMax(CNlEqStateShell &state,const double stpmax);`
- Line 1286: `static bool       NlEqIteration(CNlEqStateShell &state);`
- Line 1287: `static void       NlEqSolve(CNlEqStateShell &state,CNDimensional_Func &func,CNDimensional_Jac &jac,CNDimensional_Rep &rep,bool rep_status,CObject &obj);`
- Line 1288: `static void       NlEqResults(CNlEqStateShell &state,double &x[],CNlEqReportShell &rep);`
- Line 1289: `static void       NlEqResultsBuf(CNlEqStateShell &state,double &x[],CNlEqReportShell &rep);`
- Line 1290: `static void       NlEqRestartFrom(CNlEqStateShell &state,double &x[]);`
- Line 1293: `static double     GammaFunction(const double x);`
- Line 1294: `static double     LnGamma(const double x,double &sgngam);`
- Line 1296: `static double     ErrorFunction(const double x);`
- Line 1297: `static double     ErrorFunctionC(const double x);`
- Line 1298: `static double     NormalDistribution(const double x);`
- Line 1299: `static double     NormalPDF(const double x);`
- Line 1300: `static double     NormalCDF(const double x);`
- Line 1301: `static double     InvErF(const double e);`
- Line 1302: `static double     InvNormalDistribution(double y0);`
- Line 1303: `static double     InvNormalCDF(const double y0);`
- Line 1304: `static double     BivariateNormalPDF(const double x,const double y,const double rho);`
- Line 1305: `static double     BivariateNormalCDF(double x,double y,const double rho);`
- Line 1308: `static double     IncompleteGamma(const double a,const double x);`
- Line 1309: `static double     IncompleteGammaC(const double a,const double x);`
- Line 1310: `static double     InvIncompleteGammaC(const double a,const double y0);`
- Line 1312: `static void       Airy(const double x,double &ai,double &aip,double &bi,double &bip);`
- Line 1314: `static double     BesselJ0(const double x);`
- Line 1315: `static double     BesselJ1(const double x);`
- Line 1316: `static double     BesselJN(const int n,const double x);`
- Line 1317: `static double     BesselY0(const double x);`
- Line 1318: `static double     BesselY1(const double x);`
- Line 1319: `static double     BesselYN(const int n,const double x);`
- Line 1320: `static double     BesselI0(const double x);`
- Line 1321: `static double     BesselI1(const double x);`
- Line 1322: `static double     BesselK0(const double x);`
- Line 1323: `static double     BesselK1(const double x);`
- Line 1324: `static double     BesselKN(const int nn,const double x);`
- Line 1326: `static double     Beta(const double a,const double b);`
- Line 1327: `static double     IncompleteBeta(const double a,const double b,const double x);`
- Line 1328: `static double     InvIncompleteBeta(const double a,const double b,double y);`
- Line 1330: `static double     BinomialDistribution(const int k,const int n,const double p);`
- Line 1331: `static double     BinomialComplDistribution(const int k,const int n,const double p);`
- Line 1332: `static double     InvBinomialDistribution(const int k,const int n,const double y);`
- Line 1334: `static double     ChebyshevCalculate(int r,const int n,const double x);`
- Line 1335: `static double     ChebyshevSum(double &c[],const int r,const int n,const double x);`
- Line 1336: `static void       ChebyshevCoefficients(const int n,double &c[]);`
- Line 1337: `static void       FromChebyshev(double &a[],const int n,double &b[]);`
- Line 1339: `static double     ChiSquareDistribution(const double v,const double x);`
- Line 1340: `static double     ChiSquareComplDistribution(const double v,const double x);`
- Line 1341: `static double     InvChiSquareDistribution(const double v,const double y);`
- Line 1343: `static double     DawsonIntegral(const double x);`
- Line 1345: `static double     EllipticIntegralK(const double m);`
- Line 1346: `static double     EllipticIntegralKhighPrecision(const double m1);`
- Line 1347: `static double     IncompleteEllipticIntegralK(const double phi,const double m);`
- Line 1348: `static double     EllipticIntegralE(const double m);`
- Line 1349: `static double     IncompleteEllipticIntegralE(const double phi,const double m);`
- Line 1351: `static double     ExponentialIntegralEi(const double x);`
- Line 1352: `static double     ExponentialIntegralEn(const double x,const int n);`
- Line 1354: `static double     FDistribution(const int a,const int b,const double x);`
- Line 1355: `static double     FComplDistribution(const int a,const int b,const double x);`
- Line 1356: `static double     InvFDistribution(const int a,const int b,const double y);`
- Line 1358: `static void       FresnelIntegral(const double x,double &c,double &s);`
- Line 1360: `static double     HermiteCalculate(const int n,const double x);`
- Line 1361: `static double     HermiteSum(double &c[],const int n,const double x);`
- Line 1362: `static void       HermiteCoefficients(const int n,double &c[]);`
- Line 1364: `static void       JacobianEllipticFunctions(const double u,const double m,double &sn,double &cn,double &dn,double &ph);`
- Line 1366: `static double     LaguerreCalculate(const int n,const double x);`
- Line 1367: `static double     LaguerreSum(double &c[],const int n,const double x);`
- Line 1368: `static void       LaguerreCoefficients(const int n,double &c[]);`
- Line 1370: `static double     LegendreCalculate(const int n,const double x);`
- Line 1371: `static double     LegendreSum(double &c[],const int n,const double x);`
- Line 1372: `static void       LegendreCoefficients(const int n,double &c[]);`
- Line 1374: `static double     PoissonDistribution(const int k,const double m);`
- Line 1375: `static double     PoissonComplDistribution(const int k,const double m);`
- Line 1376: `static double     InvPoissonDistribution(const int k,const double y);`
- Line 1378: `static double     Psi(const double x);`
- Line 1380: `static double     StudenttDistribution(const int k,const double t);`
- Line 1381: `static double     InvStudenttDistribution(const int k,const double p);`
- Line 1383: `static void       SineCosineIntegrals(const double x,double &si,double &ci);`
- Line 1384: `static void       HyperbolicSineCosineIntegrals(const double x,double &shi,double &chi);`
- Line 1387: `static void       SampleMoments(const double &x[],const int n,double &mean,double &variance,double &skewness,double &kurtosis);`
- Line 1388: `static void       SampleMoments(const double &x[],double &mean,double &variance,double &skewness,double &kurtosis);`
- Line 1389: `static double     SampleMean(CRowDouble &x,int n);`
- Line 1390: `static double     SampleMean(CRowDouble &x);`
- Line 1391: `static double     SampleVariance(CRowDouble &x,int n);`
- Line 1392: `static double     SampleVariance(CRowDouble &x);`
- Line 1393: `static double     SampleSkewness(CRowDouble &x,int n);`
- Line 1394: `static double     SampleSkewness(CRowDouble &x);`
- Line 1395: `static double     SampleKurtosis(CRowDouble &x,int n);`
- Line 1396: `static double     SampleKurtosis(CRowDouble &x);`
- Line 1397: `static void       SampleAdev(const double &x[],const int n,double &adev);`
- Line 1398: `static void       SampleAdev(const double &x[],double &adev);`
- Line 1399: `static void       SampleMedian(const double &x[],const int n,double &median);`
- Line 1400: `static void       SampleMedian(const double &x[],double &median);`
- Line 1401: `static void       SamplePercentile(const double &x[],const int n,const double p,double &v);`
- Line 1402: `static void       SamplePercentile(const double &x[],const double p,double &v);`
- Line 1403: `static double     Cov2(const double &x[],const double &y[],const int n);`
- Line 1404: `static double     Cov2(const double &x[],const double &y[]);`
- Line 1405: `static double     PearsonCorr2(const double &x[],const double &y[],const int n);`
- Line 1406: `static double     PearsonCorr2(const double &x[],const double &y[]);`
- Line 1407: `static double     SpearmanCorr2(const double &x[],const double &y[],const int n);`
- Line 1408: `static double     SpearmanCorr2(const double &x[],const double &y[]);`
- Line 1409: `static void       CovM(const CMatrixDouble &x,const int n,const int m,CMatrixDouble &c);`
- Line 1410: `static void       CovM(const CMatrixDouble &x,CMatrixDouble &c);`
- Line 1411: `static void       PearsonCorrM(const CMatrixDouble &x,const int n,const int m,CMatrixDouble &c);`
- Line 1412: `static void       PearsonCorrM(CMatrixDouble &x,CMatrixDouble &c);`
- Line 1413: `static void       SpearmanCorrM(const CMatrixDouble &x,const int n,const int m,CMatrixDouble &c);`
- Line 1414: `static void       SpearmanCorrM(const CMatrixDouble &x,CMatrixDouble &c);`
- Line 1415: `static void       CovM2(const CMatrixDouble &x,const CMatrixDouble &y,const int n,const int m1,const int m2,CMatrixDouble &c);`
- Line 1416: `static void       CovM2(const CMatrixDouble &x,const CMatrixDouble &y,CMatrixDouble &c);`
- Line 1417: `static void       PearsonCorrM2(const CMatrixDouble &x,const CMatrixDouble &y,const int n,const int m1,const int m2,CMatrixDouble &c);`
- Line 1418: `static void       PearsonCorrM2(const CMatrixDouble &x,const CMatrixDouble &y,CMatrixDouble &c);`
- Line 1419: `static void       SpearmanCorrM2(const CMatrixDouble &x,const CMatrixDouble &y,const int n,const int m1,const int m2,CMatrixDouble &c);`
- Line 1420: `static void       SpearmanCorrM2(const CMatrixDouble &x,const CMatrixDouble &y,CMatrixDouble &c);`
- Line 1421: `static void       RankData(CMatrixDouble &xy,int npoints,int nfeatures);`
- Line 1422: `static void       RankData(CMatrixDouble &xy);`
- Line 1423: `static void       RankDataCentered(CMatrixDouble &xy,int npoints,int nfeatures);`
- Line 1424: `static void       RankDataCentered(CMatrixDouble &xy);`
- Line 1426: `static void       PearsonCorrelationSignificance(const double r,const int n,double &bothTails,double &leftTail,double &rightTail);`
- Line 1427: `static void       SpearmanRankCorrelationSignificance(const double r,const int n,double &bothTails,double &leftTail,double &rightTail);`
- Line 1429: `static void       JarqueBeraTest(const double &x[],const int n,double &p);`
- Line 1431: `static void       MannWhitneyUTest(const double &x[],const int n,const double &y[],const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 1433: `static void       OneSampleSignTest(const double &x[],const int n,const double median,double &bothTails,double &leftTail,double &rightTail);`
- Line 1435: `static void       StudentTest1(const double &x[],const int n,const double mean,double &bothTails,double &leftTail,double &rightTail);`
- Line 1436: `static void       StudentTest2(const double &x[],const int n,const double &y[],const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 1437: `static void       UnequalVarianceTest(const double &x[],const int n,const double &y[],const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 1439: `static void       FTest(const double &x[],const int n,const double &y[],const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 1440: `static void       OneSampleVarianceTest(double &x[],int n,double variance,double &bothTails,double &leftTail,double &rightTail);`
- Line 1442: `static void       WilcoxonSignedRankTest(const double &x[],const int n,const double e,double &bothTails,double &leftTail,double &rightTail);`
- Line 8110: `//| few ticks to the end of the last sequence in O(1) time.          |`
- Line 8152: `//| few ticks to the end of the last sequence in O(WINDOW ^ 3) time, |`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/statistics.mqh

### State tracking

- Line 45: `static bool       SampleMoments(const double &cx[],const int n,double &mean,double &variance,double &skewness,double &kurtosis);`
- Line 46: `static bool       SampleMoments(const CRowDouble &cx,const int n,double &mean,double &variance,double &skewness,double &kurtosis);`
- Line 47: `static double     SampleMean(CRowDouble &x,int n);`
- Line 48: `static double     SampleVariance(CRowDouble &x,int n);`
- Line 49: `static double     SampleSkewness(CRowDouble &x,int n);`
- Line 50: `static double     SampleKurtosis(CRowDouble &x,int n);`
- Line 51: `static bool       SampleAdev(const double &cx[],const int n,double &adev);`
- Line 52: `static bool       SampleAdev(const CRowDouble &cx,const int n,double &adev);`
- Line 53: `static bool       SampleMedian(const double &cx[],const int n,double &median);`
- Line 54: `static bool       SampleMedian(const CRowDouble &cx,const int n,double &median);`
- Line 55: `static bool       SamplePercentile(const double &cx[],const int n,const double p,double &v);`
- Line 56: `static bool       SamplePercentile(const CRowDouble &cx,const int n,const double p,double &v);`
- Line 58: `static double     Cov2(const double &cx[],const double &cy[],const int n);`
- Line 59: `static double     Cov2(const CRowDouble &cx,const CRowDouble &cy,const int n);`
- Line 60: `static double     PearsonCorr2(const double &cx[],const double &cy[],const int n);`
- Line 61: `static double     PearsonCorr2(const CRowDouble &cx,const CRowDouble &cy,const int n);`
- Line 62: `static double     SpearmanCorr2(const double &cx[],const double &cy[],const int n);`
- Line 63: `static double     SpearmanCorr2(const CRowDouble &cx,const CRowDouble &cy,const int n);`
- Line 64: `static bool       CovM(const CMatrixDouble &cx,const int n,const int m,CMatrixDouble &c);`
- Line 65: `static bool       PearsonCorrM(const CMatrixDouble &cx,const int n,const int m,CMatrixDouble &c);`
- Line 66: `static bool       SpearmanCorrM(const CMatrixDouble &cx,const int n,const int m,CMatrixDouble &c);`
- Line 67: `static bool       CovM2(const CMatrixDouble &cx,const CMatrixDouble &cy,const int n,const int m1,const int m2,CMatrixDouble &c);`
- Line 68: `static bool       PearsonCorrM2(const CMatrixDouble &cx,const CMatrixDouble &cy,const int n,const int m1,const int m2,CMatrixDouble &c);`
- Line 69: `static bool       SpearmanCorrM2(const CMatrixDouble &cx,const CMatrixDouble &cy,const int n,const int m1,const int m2,CMatrixDouble &c);`
- Line 70: `static void       RankData(CMatrixDouble &xy,int npoints,int nfeatures);`
- Line 71: `static void       RankDataCentered(CMatrixDouble &xy,int npoints,int nfeatures);`
- Line 73: `static double     PearsonCorrelation(const double &x[],const double &y[],const int n);`
- Line 74: `static double     PearsonCorrelation(const CRowDouble &x,const CRowDouble &y,const int n);`
- Line 75: `static double     SpearmanRankCorrelation(const double &x[],const double &y[],const int n);`
- Line 76: `static double     SpearmanRankCorrelation(const CRowDouble &x,const CRowDouble &y,const int n);`
- Line 79: `static void       RankDataRec(CMatrixDouble &xy,int i0,int i1,int nfeatures,bool iscentered,int basecasecost);`
- Line 80: `static void       RankDataBaseCase(CMatrixDouble &xy,int i0,int i1,int nfeatures,bool iscentered,CApBuff &buf0,CApBuff &buf1);`
- Line 1515: `static void       PearsonCorrSignific(const double r,const int n,double &bothTails,double &leftTail,double &rightTail);`
- Line 1516: `static void       SpearmanRankCorrSignific(const double r,const int n,double &bothTails,double &leftTail,double &rightTail);`
- Line 1519: `static double     SpearmanTail5(const double s);`
- Line 1520: `static double     SpearmanTail6(const double s);`
- Line 1521: `static double     SpearmanTail7(const double s);`
- Line 1522: `static double     SpearmanTail8(const double s);`
- Line 1523: `static double     SpearmanTail9(const double s);`
- Line 1524: `static double     SpearmanTail(const double t,const int n);`
- Line 1985: `static bool       JarqueBeraTest(const double &x[],const int n,double &p);`
- Line 1986: `static bool       JarqueBeraTest(const CRowDouble &x,const int n,double &p);`
- Line 1989: `static bool       JarqueBeraStat(const CRowDouble &x,const int n,double &s);`
- Line 1990: `static double     JarqueBeraApprox(const int n,const double s);`
- Line 1991: `static void       JBCheb(double x,double c,double &tj,double &tj1,double &r);`
- Line 1992: `static double     JBTbl5(const double s);`
- Line 1993: `static double     JBTbl6(const double s);`
- Line 1994: `static double     JBTbl7(const double s);`
- Line 1995: `static double     JBTbl8(const double s);`
- Line 1996: `static double     JBTbl9(const double s);`
- Line 1997: `static double     JBTbl10(const double s);`
- Line 1998: `static double     JBTbl11(const double s);`
- Line 1999: `static double     JBTbl12(const double s);`
- Line 2000: `static double     JBTbl13(const double s);`
- Line 2001: `static double     JBTbl14(const double s);`
- Line 2002: `static double     JBTbl15(const double s);`
- Line 2003: `static double     JBTbl16(const double s);`
- Line 2004: `static double     JBTbl17(const double s);`
- Line 2005: `static double     JBTbl18(const double s);`
- Line 2006: `static double     JBTbl19(const double s);`
- Line 2007: `static double     JBTbl20(const double s);`
- Line 2008: `static double     JBTbl30(const double s);`
- Line 2009: `static double     JBTbl50(const double s);`
- Line 2010: `static double     JBTbl65(const double s);`
- Line 2011: `static double     JBTbl100(const double s);`
- Line 2012: `static double     JBTbl130(const double s);`
- Line 2013: `static double     JBTbl200(const double s);`
- Line 2014: `static double     JBTbl301(const double s);`
- Line 2015: `static double     JBTbl501(const double s);`
- Line 2016: `static double     JBTbl701(const double s);`
- Line 2017: `static double     JBTbl1401(const double s);`
- Line 4246: `static void       CMannWhitneyUTest(const double &x[],const int n,const double &y[],const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 4247: `static void       CMannWhitneyUTest(const CRowDouble &x,const int n,const CRowDouble &y,const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 4250: `static void       UCheb(const double x,const double c,double &tj,double &tj1,double &r);`
- Line 4251: `static double     UThreePointInterpolate(const double p1,const double p2,const double p3,const int n);`
- Line 4252: `static double     USigma(double s,const int n1,const int n2);`
- Line 4253: `static double     USigma000(const int n1,const int n2);`
- Line 4254: `static double     USigma075(const int n1,const int n2);`
- Line 4255: `static double     USigma150(const int n1,const int n2);`
- Line 4256: `static double     USigma225(const int n1,const int n2);`
- Line 4257: `static double     USigma300(const int n1,const int n2);`
- Line 4258: `static double     USigma333(const int n1,const int n2);`
- Line 4259: `static double     USigma367(const int n1,const int n2);`
- Line 4260: `static double     USigma400(const int n1,const int n2);`
- Line 4261: `static double     UTbln5n5(const double s);`
- Line 4262: `static double     UTbln5n6(const double s);`
- Line 4263: `static double     UTbln5n7(const double s);`
- Line 4264: `static double     UTbln5n8(const double s);`
- Line 4265: `static double     UTbln5n9(const double s);`
- Line 4266: `static double     UTbln5n10(const double s);`
- Line 4267: `static double     UTbln5n11(const double s);`
- Line 4268: `static double     UTbln5n12(const double s);`
- Line 4269: `static double     UTbln5n13(const double s);`
- Line 4270: `static double     UTbln5n14(const double s);`
- Line 4271: `static double     UTbln5n15(const double s);`
- Line 4272: `static double     UTbln5n16(const double s);`
- Line 4273: `static double     UTbln5n17(const double s);`
- Line 4274: `static double     UTbln5n18(const double s);`
- Line 4275: `static double     UTbln5n19(const double s);`
- Line 4276: `static double     UTbln5n20(const double s);`
- Line 4277: `static double     UTbln5n21(const double s);`
- Line 4278: `static double     UTbln5n22(const double s);`
- Line 4279: `static double     UTbln5n23(const double s);`
- Line 4280: `static double     UTbln5n24(const double s);`
- Line 4281: `static double     UTbln5n25(const double s);`
- Line 4282: `static double     UTbln5n26(const double s);`
- Line 4283: `static double     UTbln5n27(const double s);`
- Line 4284: `static double     UTbln5n28(const double s);`
- Line 4285: `static double     UTbln5n29(const double s);`
- Line 4286: `static double     UTbln5n30(const double s);`
- Line 4287: `static double     UTbln5n100(const double s);`
- Line 4288: `static double     UTbln6n6(const double s);`
- Line 4289: `static double     UTbln6n7(const double s);`
- Line 4290: `static double     UTbln6n8(const double s);`
- Line 4291: `static double     UTbln6n9(const double s);`
- Line 4292: `static double     UTbln6n10(const double s);`
- Line 4293: `static double     UTbln6n11(const double s);`
- Line 4294: `static double     UTbln6n12(const double s);`
- Line 4295: `static double     UTbln6n13(const double s);`
- Line 4296: `static double     UTbln6n14(const double s);`
- Line 4297: `static double     UTbln6n15(const double s);`
- Line 4298: `static double     UTbln6n30(const double s);`
- Line 4299: `static double     UTbln6n100(const double s);`
- Line 4300: `static double     UTbln7n7(const double s);`
- Line 4301: `static double     UTbln7n8(const double s);`
- Line 4302: `static double     UTbln7n9(const double s);`
- Line 4303: `static double     UTbln7n10(const double s);`
- Line 4304: `static double     UTbln7n11(const double s);`
- Line 4305: `static double     UTbln7n12(const double s);`
- Line 4306: `static double     UTbln7n13(const double s);`
- Line 4307: `static double     UTbln7n14(const double s);`
- Line 4308: `static double     UTbln7n15(const double s);`
- Line 4309: `static double     UTbln7n30(const double s);`
- Line 4310: `static double     UTbln7n100(const double s);`
- Line 4311: `static double     UTbln8n8(const double s);`
- Line 4312: `static double     UTbln8n9(const double s);`
- Line 4313: `static double     UTbln8n10(const double s);`
- Line 4314: `static double     UTbln8n11(const double s);`
- Line 4315: `static double     UTbln8n12(const double s);`
- Line 4316: `static double     UTbln8n13(const double s);`
- Line 4317: `static double     UTbln8n14(const double s);`
- Line 4318: `static double     UTbln8n15(const double s);`
- Line 4319: `static double     UTbln8n30(const double s);`
- Line 4320: `static double     UTbln8n100(const double s);`
- Line 4321: `static double     UTbln9n9(const double s);`
- Line 4322: `static double     UTbln9n10(const double s);`
- Line 4323: `static double     UTbln9n11(const double s);`
- Line 4324: `static double     UTbln9n12(const double s);`
- Line 4325: `static double     UTbln9n13(const double s);`
- Line 4326: `static double     UTbln9n14(const double s);`
- Line 4327: `static double     UTbln9n15(const double s);`
- Line 4328: `static double     UTbln9n30(const double s);`
- Line 4329: `static double     UTbln9n100(const double s);`
- Line 4330: `static double     UTbln10n10(const double s);`
- Line 4331: `static double     UTbln10n11(const double s);`
- Line 4332: `static double     UTbln10n12(const double s);`
- Line 4333: `static double     UTbln10n13(const double s);`
- Line 4334: `static double     UTbln10n14(const double s);`
- Line 4335: `static double     UTbln10n15(const double s);`
- Line 4336: `static double     UTbln10n30(const double s);`
- Line 4337: `static double     UTbln10n100(const double s);`
- Line 4338: `static double     UTbln11n11(const double s);`
- Line 4339: `static double     UTbln11n12(const double s);`
- Line 4340: `static double     UTbln11n13(const double s);`
- Line 4341: `static double     UTbln11n14(const double s);`
- Line 4342: `static double     UTbln11n15(const double s);`
- Line 4343: `static double     UTbln11n30(const double s);`
- Line 4344: `static double     UTbln11n100(const double s);`
- Line 4345: `static double     UTbln12n12(const double s);`
- Line 4346: `static double     UTbln12n13(const double s);`
- Line 4347: `static double     UTbln12n14(const double s);`
- Line 4348: `static double     UTbln12n15(const double s);`
- Line 4349: `static double     UTbln12n30(const double s);`
- Line 4350: `static double     UTbln12n100(const double s);`
- Line 4351: `static double     UTbln13n13(const double s);`
- Line 4352: `static double     UTbln13n14(const double s);`
- Line 4353: `static double     UTbln13n15(const double s);`
- Line 4354: `static double     UTbln13n30(const double s);`
- Line 4355: `static double     UTbln13n100(const double s);`
- Line 4356: `static double     UTbln14n14(const double s);`
- Line 4357: `static double     UTbln14n15(const double s);`
- Line 4358: `static double     UTbln14n30(const double s);`
- Line 4359: `static double     UTbln14n100(const double s);`
- Line 8139: `static void       OneSampleSignTest(const double &x[],const int n,const double median,double &bothTails,double &leftTail,double &rightTail);`
- Line 8140: `static void       OneSampleSignTest(const CRowDouble &x,const int n,const double median,double &bothTails,double &leftTail,double &rightTail);`
- Line 8238: `static void       StudentTest1(const double &x[],const int n,const double mean,double &bothTails,double &leftTail,double &rightTail);`
- Line 8239: `static void       StudentTest1(const CRowDouble &x,const int n,const double mean,double &bothTails,double &leftTail,double &rightTail);`
- Line 8240: `static void       StudentTest2(const double &x[],const int n,const double &y[],const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 8241: `static void       StudentTest2(const CRowDouble &x,const int n,const CRowDouble &y,const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 8242: `static void       UnequalVarianceTest(const double &x[],const int n,const double &y[],const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 8243: `static void       UnequalVarianceTest(const CRowDouble &x,const int n,const CRowDouble &y,const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 8646: `static void       FTest(const double &x[],const int n,const double &y[],const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 8647: `static void       FTest(const CRowDouble &x,const int n,const CRowDouble &y,const int m,double &bothTails,double &leftTail,double &rightTail);`
- Line 8648: `static void       OneSampleVarianceTest(const double &x[],const int n,const double variance,double &bothTails,double &leftTail,double &rightTail);`
- Line 8649: `static void       OneSampleVarianceTest(const CRowDouble&x,const int n,const double variance,double&bothTails,double&leftTail,double&rightTail);`
- Line 8847: `static void       WilcoxonSignedRankTest(const double &cx[],const int n,const double e,double &bothTails,double &leftTail,double &rightTail);`
- Line 8848: `static void       WilcoxonSignedRankTest(const CRowDouble &cx,const int n,const double e,double &bothTails,double &leftTail,double &rightTail);`
- Line 8851: `static void       WCheb(const double x,const double c,double &tj,double &tj1,double &r);`
- Line 8853: `static double     WSigma(const double s,const int n);`
- Line 8854: `static double     W5(const double s);`
- Line 8855: `static double     W6(const double s);`
- Line 8856: `static double     W7(const double s);`
- Line 8857: `static double     W8(const double s);`
- Line 8858: `static double     W9(const double s);`
- Line 8859: `static double     W10(const double s);`
- Line 8860: `static double     W11(const double s);`
- Line 8861: `static double     W12(const double s);`
- Line 8862: `static double     W13(const double s);`
- Line 8863: `static double     W14(const double s);`
- Line 8864: `static double     W15(const double s);`
- Line 8865: `static double     W16(const double s);`
- Line 8866: `static double     W17(const double s);`
- Line 8867: `static double     W18(const double s);`
- Line 8868: `static double     W19(const double s);`
- Line 8869: `static double     W20(const double s);`
- Line 8870: `static double     W21(const double s);`
- Line 8871: `static double     W22(const double s);`
- Line 8872: `static double     W23(const double s);`
- Line 8873: `static double     W24(const double s);`
- Line 8874: `static double     W25(const double s);`
- Line 8875: `static double     W26(const double s);`
- Line 8876: `static double     W27(const double s);`
- Line 8877: `static double     W28(const double s);`
- Line 8878: `static double     W29(const double s);`
- Line 8879: `static double     W30(const double s);`
- Line 8880: `static double     W40(const double s);`
- Line 8881: `static double     W60(const double s);`
- Line 8882: `static double     W120(const double s);`
- Line 8883: `static double     W200(const double s);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/linalg.mqh

### State tracking

- Line 43: `static int        AblasBlockSize(void)        { return(32);}`
- Line 44: `static int        AblasMicroBlockSize(void)   { return(8); }`
- Line 45: `static int        AblasComplexBlockSize(void) { return(24);}`
- Line 46: `static const int  m_blas2minvendorkernelsize;`
- Line 48: `static void       AblasSplitLength(const CMatrixDouble &a,const int n,int &n1,int &n2);`
- Line 49: `static void       AblasComplexSplitLength(const CMatrixComplex &a,const int n,int &n1,int &n2);`
- Line 51: `static void       RMatrixSyrk(const int n,const int k,const double alpha,const CMatrixDouble &a,const int ia,const int ja,const int OpTypea,const double beta,CMatrixDouble &c,const int ic,const int jc,const bool IsUpper);`
- Line 52: `static void       RMatrixGemm(const int m,const int n,const int k,const double alpha,const CMatrixDouble &a,const int ia,const int ja,const int OpTypea,const CMatrixDouble &b,const int ib,const int jb,const int OpTypeb,const double beta,CMatrixDouble &c,const int ic,const int jc);`
- Line 53: `static void       RMatrixTranspose(const int m,const int n,const CMatrixDouble &a,const int ia,const int ja,CMatrixDouble &b,const int ib,const int jb);`
- Line 54: `static void       RMatrixEnforceSymmetricity(CMatrixDouble &a,int n,bool IsUpper=true);`
- Line 55: `static void       RMatrixCopy(const int m,const int n,const CMatrixDouble &a,const int ia,const int ja,CMatrixDouble &b,const int ib,const int jb);`
- Line 56: `static void       RVectorCopy(int n,CRowDouble &a,int ia,CRowDouble &b,int ib);`
- Line 57: `static void       RMatrixGenCopy(int m,int n,double alpha,CMatrixDouble &a,int ia,int ja,double beta,CMatrixDouble &b,int ib,int jb);`
- Line 58: `static void       RMatrixGer(int m,int n,CMatrixDouble &a,int ia,int ja,double alpha,CRowDouble &u,int iu,CRowDouble &v,int iv);`
- Line 59: `static void       RMatrixRank1(const int m,const int n,CMatrixDouble &a,const int ia,const int ja,const double &u[],const int iu,const double &v[],const int iv);`
- Line 60: `static void       RMatrixRank1(const int m,const int n,CMatrixDouble &a,const int ia,const int ja,const CRowDouble &u,const int iu,const CRowDouble &v,const int iv);`
- Line 61: `static void       RMatrixGemVect(int m,int n,double alpha,CMatrixDouble &a,int ia,int ja,int opa,CRowDouble &x,int ix,double beta,CRowDouble &y,int iy);`
- Line 62: `static void       RMatrixMVect(const int m,const int n,const CMatrixDouble &a,const int ia,const int ja,const int opa,const double &x[],const int ix,double &y[],const int iy);`
- Line 63: `static void       RMatrixMVect(const int m,const int n,const CMatrixDouble &a,const int ia,const int ja,const int opa,const CRowDouble &x,const int ix,CRowDouble &y,const int iy);`
- Line 64: `static void       RMatrixSymVect(int n,double alpha,CMatrixDouble &a,int ia,int ja,bool IsUpper,CRowDouble &x,int ix,double beta,CRowDouble &y,int iy);`
- Line 65: `static double     RMatrixSyvMVect(int n,CMatrixDouble &a,int ia,int ja,bool IsUpper,CRowDouble &x,int ix,CRowDouble &tmp);`
- Line 66: `static void       RMatrixTrsVect(int n,CMatrixDouble &a,int ia,int ja,bool IsUpper,bool IsUnit,int OpType,CRowDouble &x,int ix);`
- Line 67: `static void       RMatrixRightTrsM(const int m,const int n,CMatrixDouble &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixDouble &x,const int i2,const int j2);`
- Line 68: `static void       RMatrixLeftTrsM(const int m,const int n,CMatrixDouble &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixDouble &x,const int i2,const int j2);`
- Line 70: `static void       CMatrixHerk(int n,int k,complex alpha,CMatrixComplex &a,int ia,int ja,int OpTypea,complex beta,CMatrixComplex &c,int ic,int jc,bool IsUpper);`
- Line 71: `static void       CMatrixSyrk(const int n,const int k,const double alpha,CMatrixComplex &a,const int ia,const int ja,const int OpTypea,const double beta,CMatrixComplex &c,const int ic,const int jc,const bool IsUpper);`
- Line 72: `static void       CMatrixGemm(const int m,const int n,const int k,complex &alpha,CMatrixComplex &a,const int ia,const int ja,const int OpTypea,CMatrixComplex &b,const int ib,const int jb,const int OpTypeb,complex &beta,CMatrixComplex &c,const int ic,const int jc);`
- Line 73: `static void       CMatrixTranspose(const int m,const int n,const CMatrixComplex &a,const int ia,const int ja,CMatrixComplex &b,const int ib,const int jb);`
- Line 74: `static void       CMatrixCopy(const int m,const int n,const CMatrixComplex &a,const int ia,const int ja,CMatrixComplex &b,const int ib,const int jb);`
- Line 75: `static void       CMatrixRank1(const int m,const int n,CMatrixComplex &a,const int ia,const int ja,const complex &u[],const int iu,const complex &v[],const int iv);`
- Line 76: `static void       CMatrixRank1(const int m,const int n,CMatrixComplex &a,const int ia,const int ja,const CRowComplex &u,const int iu,const CRowComplex &v,const int iv);`
- Line 77: `static void       CMatrixMVect(const int m,const int n,const CMatrixComplex &a,const int ia,const int ja,const int opa,const complex &x[],const int ix,complex &y[],const int iy);`
- Line 78: `static void       CMatrixMVect(const int m,const int n,const CMatrixComplex &a,const int ia,const int ja,const int opa,const CRowComplex &x,const int ix,CRowComplex &y,const int iy);`
- Line 79: `static void       CMatrixRightTrsM(const int m,const int n,CMatrixComplex &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixComplex &x,const int i2,const int j2);`
- Line 80: `static void       CMatrixLeftTrsM(const int m,const int n,CMatrixComplex &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixComplex &x,const int i2,const int j2);`
- Line 82: `static void       GenerateReflection(CRowDouble &x,int n,double &tau);`
- Line 83: `static void       ApplyReflectionFromTheLeft(CMatrixDouble &c,double tau,CRowDouble &v,int m1,int m2,int n1,int n2,CRowDouble &work);`
- Line 84: `static void       ApplyReflectionFromTheRight(CMatrixDouble &c,double tau,CRowDouble &v,int m1,int m2,int n1,int n2,CRowDouble &work);`
- Line 86: `static void       RowWiseGramSchmidt(CMatrixDouble &q,int m,int n,CRowDouble &x,CRowDouble &qx,bool needqx);`
- Line 90: `static void       AblasInternalSplitLength(const int n,const int nb,int &n1,int &n2);`
- Line 92: `static void       RMatrixSyrk2(const int n,const int k,const double alpha,const CMatrixDouble &a,const int ia,const int ja,const int OpTypea,const double beta,CMatrixDouble &c,const int ic,const int jc,const bool IsUpper);`
- Line 93: `static void       RMatrixGemmK(const int m,const int n,const int k,const double alpha,const CMatrixDouble &a,const int ia,const int ja,const int OpTypea,const CMatrixDouble &b,const int ib,const int jb,const int OpTypeb,const double beta,CMatrixDouble &c,const int ic,const int jc);`
- Line 94: `static void       RMatrixGemmRec(int m,int n,int k,double alpha,const CMatrixDouble &a,int ia,int ja,int OpTypea,const CMatrixDouble &b,int ib,int jb,int OpTypeb,double beta,CMatrixDouble &c,int ic,int jc);`
- Line 95: `static void       RMatrixRightTrsM2(const int m,const int n,CMatrixDouble &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixDouble &x,const int i2,const int j2);`
- Line 96: `static void       RMatrixLeftTrsM2(const int m,const int n,CMatrixDouble &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixDouble &x,const int i2,const int j2);`
- Line 98: `static void       CMatrixHerk2(int n,int k,complex alpha,CMatrixComplex &a,int ia,int ja,int OpTypea,complex beta,CMatrixComplex &c,int ic,int jc,bool IsUpper);`
- Line 99: `static void       CMatrixSyrk2(const int n,const int k,const complex alpha,const CMatrixComplex &a,const int ia,const int ja,const int OpTypea,const complex beta,CMatrixComplex &c,const int ic,const int jc,const bool IsUpper);`
- Line 100: `static void       CMatrixGemmk(const int m,const int n,const int k,complex &alpha,const CMatrixComplex &a,const int ia,const int ja,const int OpTypea,const CMatrixComplex &b,const int ib,const int jb,const int OpTypeb,complex &beta,CMatrixComplex &c,const int ic,const int jc);`
- Line 101: `static void       CMatrixGemmRec(int m,int n,int k,complex alpha,CMatrixComplex &a,int ia,int ja,int OpTypea,CMatrixComplex &b,int ib,int jb,int OpTypeb,complex beta,CMatrixComplex &c,int ic,int jc);`
- Line 102: `static void       CMatrixRightTrsM2(const int m,const int n,CMatrixComplex &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixComplex &x,const int i2,const int j2);`
- Line 103: `static void       CMatrixLeftTrsM2(const int m,const int n,CMatrixComplex &a,const int i1,const int j1,const bool IsUpper,const bool IsUnit,const int OpType,CMatrixComplex &x,const int i2,const int j2);`
- Line 3509: `static void       RMatrixQR(CMatrixDouble &a,const int m,const int n,double &tau[]);`
- Line 3510: `static void       RMatrixQR(CMatrixDouble &a,const int m,const int n,CRowDouble &tau);`
- Line 3511: `static void       RMatrixLQ(CMatrixDouble &a,const int m,const int n,double &tau[]);`
- Line 3512: `static void       RMatrixLQ(CMatrixDouble &a,const int m,const int n,CRowDouble &tau);`
- Line 3513: `static void       RMatrixQRUnpackQ(CMatrixDouble &a,const int m,const int n,double &tau[],const int qcolumns,CMatrixDouble &q);`
- Line 3514: `static void       RMatrixQRUnpackQ(CMatrixDouble &a,const int m,const int n,CRowDouble &tau,const int qcolumns,CMatrixDouble &q);`
- Line 3515: `static void       RMatrixQRUnpackR(CMatrixDouble &a,const int m,const int n,CMatrixDouble &r);`
- Line 3516: `static void       RMatrixLQUnpackQ(CMatrixDouble &a,const int m,const int n,double &tau[],const int qrows,CMatrixDouble &q);`
- Line 3517: `static void       RMatrixLQUnpackQ(CMatrixDouble &a,const int m,const int n,CRowDouble &tau,const int qrows,CMatrixDouble &q);`
- Line 3518: `static void       RMatrixLQUnpackL(CMatrixDouble &a,const int m,const int n,CMatrixDouble &l);`
- Line 3519: `static void       RMatrixQRBaseCase(CMatrixDouble &a,const int m,const int n,CRowDouble &work,CRowDouble &t,CRowDouble &tau);`
- Line 3520: `static void       RMatrixLQBaseCase(CMatrixDouble &a,const int m,const int n,CRowDouble &work,CRowDouble&t,CRowDouble &tau);`
- Line 3521: `static void       RMatrixBD(CMatrixDouble &a,const int m,const int n,double &tauq[],double &taup[]);`
- Line 3522: `static void       RMatrixBD(CMatrixDouble &a,const int m,const int n,CRowDouble &tauq,CRowDouble &taup);`
- Line 3523: `static void       RMatrixBDUnpackQ(CMatrixDouble &qp,const int m,const int n,double &tauq[],const int qcolumns,CMatrixDouble &q);`
- Line 3524: `static void       RMatrixBDUnpackQ(CMatrixDouble &qp,const int m,const int n,CRowDouble &tauq,const int qcolumns,CMatrixDouble &q);`
- Line 3525: `static void       RMatrixBDMultiplyByQ(CMatrixDouble &qp,const int m,const int n,double &tauq[],CMatrixDouble &z,const int zrows,const int zcolumns,const bool fromtheright,const bool dotranspose);`
- Line 3526: `static void       RMatrixBDMultiplyByQ(CMatrixDouble &qp,const int m,const int n,CRowDouble &tauq,CMatrixDouble &z,const int zrows,const int zcolumns,const bool fromtheright,const bool dotranspose);`
- Line 3527: `static void       RMatrixBDUnpackPT(CMatrixDouble &qp,const int m,const int n,double &taup[],const int ptrows,CMatrixDouble &pt);`
- Line 3528: `static void       RMatrixBDUnpackPT(CMatrixDouble &qp,const int m,const int n,CRowDouble &taup,const int ptrows,CMatrixDouble &pt);`
- Line 3529: `static void       RMatrixBDMultiplyByP(CMatrixDouble &qp,const int m,const int n,double &taup[],CMatrixDouble &z,const int zrows,const int zcolumns,const bool fromtheright,const bool dotranspose);`
- Line 3530: `static void       RMatrixBDMultiplyByP(CMatrixDouble &qp,const int m,const int n,CRowDouble &taup,CMatrixDouble &z,const int zrows,const int zcolumns,const bool fromtheright,const bool dotranspose);`
- Line 3531: `static void       RMatrixBDUnpackDiagonals(CMatrixDouble &b,const int m,const int n,bool &IsUpper,double &d[],double &e[]);`
- Line 3532: `static void       RMatrixBDUnpackDiagonals(CMatrixDouble &b,const int m,const int n,bool &IsUpper,CRowDouble &d,CRowDouble &e);`
- Line 3533: `static void       RMatrixHessenberg(CMatrixDouble &a,const int n,double &tau[]);`
- Line 3534: `static void       RMatrixHessenberg(CMatrixDouble &a,const int n,CRowDouble &tau);`
- Line 3535: `static void       RMatrixHessenbergUnpackQ(CMatrixDouble &a,const int n,double &tau[],CMatrixDouble &q);`
- Line 3536: `static void       RMatrixHessenbergUnpackQ(CMatrixDouble &a,const int n,CRowDouble &tau,CMatrixDouble &q);`
- Line 3537: `static void       RMatrixHessenbergUnpackH(CMatrixDouble &a,const int n,CMatrixDouble &h);`
- Line 3538: `static void       SMatrixTD(CMatrixDouble &a,const int n,const bool IsUpper,double &tau[],double &d[],double &e[]);`
- Line 3539: `static void       SMatrixTD(CMatrixDouble &a,const int n,const bool IsUpper,CRowDouble &tau,CRowDouble &d,CRowDouble &e);`
- Line 3540: `static void       SMatrixTDUnpackQ(CMatrixDouble &a,const int n,const bool IsUpper,double &tau[],CMatrixDouble &q);`
- Line 3541: `static void       SMatrixTDUnpackQ(CMatrixDouble &a,const int n,const bool IsUpper,CRowDouble &tau,CMatrixDouble &q);`
- Line 3543: `static void       CMatrixQR(CMatrixComplex &a,const int m,const int n,complex &tau[]);`
- Line 3544: `static void       CMatrixQR(CMatrixComplex &a,const int m,const int n,CRowComplex &tau);`
- Line 3545: `static void       CMatrixLQ(CMatrixComplex &a,const int m,const int n,complex &tau[]);`
- Line 3546: `static void       CMatrixLQ(CMatrixComplex &a,const int m,const int n,CRowComplex &tau);`
- Line 3547: `static void       CMatrixQRUnpackQ(CMatrixComplex &a,const int m,const int n,complex &tau[],const int qcolumns,CMatrixComplex &q);`
- Line 3548: `static void       CMatrixQRUnpackQ(CMatrixComplex &a,const int m,const int n,CRowComplex &tau,const int qcolumns,CMatrixComplex &q);`
- Line 3549: `static void       CMatrixQRUnpackR(CMatrixComplex &a,const int m,const int n,CMatrixComplex &r);`
- Line 3550: `static void       CMatrixLQUnpackQ(CMatrixComplex &a,const int m,const int n,complex &tau[],const int qrows,CMatrixComplex &q);`
- Line 3551: `static void       CMatrixLQUnpackQ(CMatrixComplex &a,const int m,const int n,CRowComplex &tau,const int qrows,CMatrixComplex &q);`
- Line 3552: `static void       CMatrixLQUnpackL(CMatrixComplex &a,const int m,const int n,CMatrixComplex &l);`
- Line 3553: `static void       HMatrixTD(CMatrixComplex &a,const int n,const bool IsUpper,complex &tau[],double &d[],double &e[]);`
- Line 3554: `static void       HMatrixTD(CMatrixComplex &a,const int n,const bool IsUpper,CRowComplex &tau,CRowDouble &d,CRowDouble &e);`
- Line 3555: `static void       HMatrixTDUnpackQ(CMatrixComplex &a,const int n,const bool IsUpper,complex &tau[],CMatrixComplex &q);`
- Line 3556: `static void       HMatrixTDUnpackQ(CMatrixComplex &a,const int n,const bool IsUpper,CRowComplex &tau,CMatrixComplex &q);`
- Line 3559: `static void       CMatrixQRBaseCase(CMatrixComplex &a,const int m,const int n,CRowComplex &work,CRowComplex &t,CRowComplex &tau);`
- Line 3560: `static void       CMatrixLQBaseCase(CMatrixComplex &a,const int m,const int n,CRowComplex &work,CRowComplex &t,CRowComplex &tau);`
- Line 3561: `static void       RMatrixBlockReflector(CMatrixDouble &a,CRowDouble&tau,const bool columnwisea,const int lengtha,const int blocksize,CMatrixDouble &t,CRowDouble &work);`
- Line 3562: `static void       CMatrixBlockReflector(CMatrixComplex &a,CRowComplex &tau,const bool columnwisea,const int lengtha,const int blocksize,CMatrixComplex &t,CRowComplex &work);`
- Line 6367: `static const double m_DesiredLoadFactor;`
- Line 6368: `static const double m_MaxLoadFactor;`
- Line 6369: `static const double m_GrowFactor;`
- Line 6370: `static const int    m_Additional;`
- Line 6371: `static const int    m_LinAlgSwitch;`
- Line 6374: `static void       SparseInitDUIdx(CSparseMatrix &s);`
- Line 6375: `static void       SparseFree(CSparseMatrix &s);`
- Line 6378: `static void       SparseCreate(int m,int n,int k,CSparseMatrix &s);`
- Line 6379: `static void       SparseCreateBuf(int m,int n,int k,CSparseMatrix &s);`
- Line 6380: `static void       SparseCreateCRS(int m,int n,int &ner[],CSparseMatrix &s);`
- Line 6381: `static void       SparseCreateCRS(int m,int n,CRowInt &ner,CSparseMatrix &s);`
- Line 6382: `static void       SparseCreateCRSBuf(int m,int n,int &ner[],CSparseMatrix &s);`
- Line 6383: `static void       SparseCreateCRSBuf(int m,int n,CRowInt &ner,CSparseMatrix &s);`
- Line 6384: `static void       SparseCreateSKS(int m,int n,int &d[],int &u[],CSparseMatrix &s);`
- Line 6385: `static void       SparseCreateSKS(int m,int n,CRowInt &d,CRowInt &u,CSparseMatrix &s);`
- Line 6386: `static void       SparseCreateSKSBuf(int m,int n,int &d[],int &u[],CSparseMatrix &s);`
- Line 6387: `static void       SparseCreateSKSBuf(int m,int n,CRowInt &d,CRowInt &u,CSparseMatrix &s);`
- Line 6388: `static void       SparseCreateSKSBand(int m,int n,int bw,CSparseMatrix &s);`
- Line 6389: `static void       SparseCreateSKSBandBuf(int m,int n,int bw,CSparseMatrix &s);`
- Line 6390: `static void       SparseCreateCRSInplace(CSparseMatrix &s);`
- Line 6393: `static void       SparseCopy(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 6394: `static void       SparseCopyBuf(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 6395: `static void       SparseSwap(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 6396: `static void       SparseCopyTransposeCRS(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 6397: `static void       SparseCopyTransposeCRSBuf(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 6398: `static void       SparseCopyToBuf(CSparseMatrix &s0,int fmt,CSparseMatrix &s1);`
- Line 6399: `static void       SparseCopyToHash(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 6400: `static void       SparseCopyToHashBuf(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 6401: `static void       SparseCopyToCRS(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 6402: `static void       SparseCopyToCRSBuf(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 6405: `static void       SparseAdd(CSparseMatrix &s,int i,int j,double v);`
- Line 6406: `static void       SparseSet(CSparseMatrix &s,int i,int j,double v);`
- Line 6407: `static void       SparseResizeMatrix(CSparseMatrix &s);`
- Line 6408: `static bool       SparseEnumerate(CSparseMatrix &s,int &t0,int &t1,int &i,int &j,double &v);`
- Line 6409: `static bool       SparseRewriteExisting(CSparseMatrix &s,int i,int j,double v);`
- Line 6410: `static void       SparseConvertTo(CSparseMatrix &s0,int fmt);`
- Line 6411: `static void       SparseConvertToHash(CSparseMatrix &s);`
- Line 6412: `static void       SparseConvertToCRS(CSparseMatrix &s);`
- Line 6413: `static void       SparseConvertToSKS(CSparseMatrix &s);`
- Line 6414: `static void       SparseCopyToSKS(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 6415: `static void       SparseCopyToSKSBuf(CSparseMatrix &s0,CSparseMatrix &s1);`
- Line 6418: `static double     SparseGet(CSparseMatrix &s,int i,int j);`
- Line 6419: `static double     SparseGetDiagonal(CSparseMatrix &s,int i);`
- Line 6420: `static double     SparseGetAverageLengthofChain(CSparseMatrix &s);`
- Line 6421: `static void       SparseGetRow(CSparseMatrix &s,int i,CRowDouble &irow);`
- Line 6422: `static void       SparseGetCompressedRow(CSparseMatrix &s,int i,CRowInt &ColIdx,CRowDouble &Vals,int &NZCnt);`
- Line 6423: `static int        SparseGetNRows(CSparseMatrix &s);`
- Line 6424: `static int        SparseGetNCols(CSparseMatrix &s);`
- Line 6425: `static int        SparseGetUpperCount(CSparseMatrix &s);`
- Line 6426: `static int        SparseGetLowerCount(CSparseMatrix &s);`
- Line 6429: `static bool       SparseExists(CSparseMatrix &s,int i,int j);`
- Line 6430: `static int        SparseGetMatrixType(CSparseMatrix &s);`
- Line 6431: `static bool       SparseIsHash(CSparseMatrix &s);`
- Line 6432: `static bool       SparseIsCRS(CSparseMatrix &s);`
- Line 6433: `static bool       SparseIsSKS(CSparseMatrix &s);`
- Line 6436: `static void       SparseMV(CSparseMatrix &s,CRowDouble &x,CRowDouble &y);`
- Line 6437: `static void       SparseMV2(CSparseMatrix &s,CRowDouble &x,CRowDouble &y0,CRowDouble &y1);`
- Line 6438: `static void       SparseMTV(CSparseMatrix &s,CRowDouble &x,CRowDouble &y);`
- Line 6439: `static void       SparseGemV(CSparseMatrix &s,double alpha,int ops,CRowDouble &x,int ix,double beta,CRowDouble &y,int iy);`
- Line 6440: `static void       SparseSMV(CSparseMatrix &s,bool IsUpper,CRowDouble &x,CRowDouble &y);`
- Line 6441: `static double     SparseVSMV(CSparseMatrix &s,bool IsUpper,CRowDouble &x);`
- Line 6442: `static void       SparseMM(CSparseMatrix &s,CMatrixDouble &a,int k,CMatrixDouble &b);`
- Line 6443: `static void       SparseMM2(CSparseMatrix &s,CMatrixDouble &a,int k,CMatrixDouble &b0,CMatrixDouble &b1);`
- Line 6444: `static void       SparseMTM(CSparseMatrix &s,CMatrixDouble &a,int k,CMatrixDouble &b);`
- Line 6445: `static void       SparseSMM(CSparseMatrix &s,bool IsUpper,CMatrixDouble &a,int k,CMatrixDouble &b);`
- Line 6446: `static void       SparseTRMV(CSparseMatrix &s,bool IsUpper,bool IsUnit,int OpType,CRowDouble &x,CRowDouble &y);`
- Line 6447: `static void       SparseTRSV(CSparseMatrix &s,bool IsUpper,bool IsUnit,int OpType,CRowDouble &x);`
- Line 6448: `static void       SparseSymmPermTbl(CSparseMatrix &a,bool IsUpper,CRowInt &p,CSparseMatrix &b);`
- Line 6449: `static void       SparseSymmPermTblBuf(CSparseMatrix &a,bool IsUpper,CRowInt &p,CSparseMatrix &b);`
- Line 6450: `static void       SparseTransposeSKS(CSparseMatrix &s);`
- Line 6451: `static void       SparseTransposeCRS(CSparseMatrix &s);`
- Line 6453: `static void       SparseAlloc(CSerializer &s,CSparseMatrix &a);`
- Line 6454: `static void       SparseSerialize(CSerializer &s,CSparseMatrix &a);`
- Line 6455: `static void       SparseUnserialize(CSerializer &s,CSparseMatrix &a);`
- Line 6456: `static void       SparseTrace(CSparseMatrix &m);`
- Line 6459: `static int        Hash(int i,int j,int tabsize);`
- Line 12097: `static const int  m_StepsWithinTol;`
- Line 12100: `static void       EigSubSpaceCreate(int n,int k,CEigSubSpaceState &state);`
- Line 12101: `static void       EigSubSpaceCreateBuf(int n,int k,CEigSubSpaceState &state);`
- Line 12102: `static void       EigSubSpaceSetCond(CEigSubSpaceState &state,double eps,int maxits);`
- Line 12103: `static void       EigSubSpaceSetWarmStart(CEigSubSpaceState &state,bool usewarmstart);`
- Line 12104: `static void       EigSubSpaceOOCStart(CEigSubSpaceState &state,int mtype);`
- Line 12105: `static bool       EigSubSpaceOOCContinue(CEigSubSpaceState &state);`
- Line 12106: `static void       EigSubSpaceOOCGetRequestInfo(CEigSubSpaceState &state,int &requesttype,int &requestsize);`
- Line 12107: `static void       EigSubSpaceOOCGetRequestData(CEigSubSpaceState &state,CMatrixDouble &x);`
- Line 12108: `static void       EigSubSpaceOOCSendResult(CEigSubSpaceState &state,CMatrixDouble &ax);`
- Line 12109: `static void       EigSubSpaceOOCStop(CEigSubSpaceState &state,CRowDouble &w,CMatrixDouble &z,CEigSubSpaceReport &rep);`
- Line 12110: `static void       EigSubSpaceSolveDenses(CEigSubSpaceState &state,CMatrixDouble &a,bool IsUpper,CRowDouble &w,CMatrixDouble &z,CEigSubSpaceReport &rep);`
- Line 12111: `static void       EigSubSpaceSolveSparses(CEigSubSpaceState &state,CSparseMatrix &a,bool IsUpper,CRowDouble &w,CMatrixDouble &z,CEigSubSpaceReport &rep);`
- Line 12112: `static bool       EigSubspaceIteration(CEigSubSpaceState &state);`
- Line 12115: `static bool       SMatrixEVD(CMatrixDouble &ca,const int n,const int zneeded,const bool IsUpper,double &d[],CMatrixDouble &z);`
- Line 12116: `static bool       SMatrixEVD(CMatrixDouble &ca,const int n,const int zneeded,const bool IsUpper,CRowDouble &d,CMatrixDouble &z);`
- Line 12117: `static bool       SMatrixEVDR(CMatrixDouble &ca,const int n,const int zneeded,const bool IsUpper,const double b1,const double b2,int &m,double &w[],CMatrixDouble &z);`
- Line 12118: `static bool       SMatrixEVDR(CMatrixDouble &ca,const int n,const int zneeded,const bool IsUpper,const double b1,const double b2,int &m,CRowDouble &w,CMatrixDouble &z);`
- Line 12119: `static bool       SMatrixEVDI(CMatrixDouble &ca,const int n,const int zneeded,const bool IsUpper,const int i1,const int i2,double &w[],CMatrixDouble &z);`
- Line 12120: `static bool       SMatrixEVDI(CMatrixDouble &ca,const int n,const int zneeded,const bool IsUpper,const int i1,const int i2,CRowDouble &w,CMatrixDouble &z);`
- Line 12121: `static bool       HMatrixEVD(CMatrixComplex &ca,const int n,int zneeded,const bool IsUpper,double &d[],CMatrixComplex &z);`
- Line 12122: `static bool       HMatrixEVD(CMatrixComplex &ca,const int n,int zneeded,const bool IsUpper,CRowDouble &d,CMatrixComplex &z);`
- Line 12123: `static bool       HMatrixEVDR(CMatrixComplex &ca,const int n,int zneeded,bool IsUpper,const double b1,const double b2,int &m,double &w[],CMatrixComplex &z);`
- Line 12124: `static bool       HMatrixEVDR(CMatrixComplex &ca,const int n,int zneeded,bool IsUpper,const double b1,const double b2,int &m,CRowDouble &w,CMatrixComplex &z);`
- Line 12125: `static bool       HMatrixEVDI(CMatrixComplex &ca,const int n,int zneeded,const bool IsUpper,const int i1,const int i2,double &w[],CMatrixComplex &z);`
- Line 12126: `static bool       HMatrixEVDI(CMatrixComplex &ca,const int n,int zneeded,const bool IsUpper,const int i1,const int i2,CRowDouble &w,CMatrixComplex &z);`
- Line 12127: `static bool       SMatrixTdEVD(double &d[],double &ce[],const int n,const int zneeded,CMatrixDouble &z);`
- Line 12128: `static bool       SMatrixTdEVD(CRowDouble &d,CRowDouble &ce,const int n,const int zneeded,CMatrixDouble &z);`
- Line 12129: `static bool       SMatrixTdEVDR(double &d[],double &e[],const int n,const int zneeded,const double a,const double b,int &m,CMatrixDouble &z);`
- Line 12130: `static bool       SMatrixTdEVDR(CRowDouble &d,CRowDouble &e,const int n,const int zneeded,const double a,const double b,int &m,CMatrixDouble &z);`
- Line 12131: `static bool       SMatrixTdEVDI(double &d[],double &e[],const int n,const int zneeded,const int i1,const int i2,CMatrixDouble &z);`
- Line 12132: `static bool       SMatrixTdEVDI(CRowDouble &d,CRowDouble &e,const int n,const int zneeded,const int i1,const int i2,CMatrixDouble &z);`
- Line 12133: `static bool       RMatrixEVD(CMatrixDouble &ca,const int n,const int vneeded,double &wr[],double &wi[],CMatrixDouble &vl,CMatrixDouble &vr);`
- Line 12134: `static bool       RMatrixEVD(CMatrixDouble &ca,const int n,const int vneeded,CRowDouble &wr,CRowDouble &wi,CMatrixDouble &vl,CMatrixDouble &vr);`
- Line 12137: `static void       ClearRFields(CEigSubSpaceState &state);`
- Line 12138: `static bool       TriDiagonalEVD(CRowDouble &d,CRowDouble &ce,const int n,const int zneeded,CMatrixDouble &z);`
- Line 12139: `static void       TdEVDE2(const double a,const double b,const double c,double &rt1,double &rt2);`
- Line 12140: `static void       TdEVDEv2(const double a,const double b,const double c,double &rt1,double &rt2,double &cs1,double &sn1);`
- Line 12141: `static double     TdEVDPythag(const double a,const double b);`
- Line 12142: `static double     TdEVDExtSign(const double a,const double b);`
- Line 12143: `static bool       InternalBisectionEigenValues(CRowDouble &cd,CRowDouble &ce,const int n,int irange,const int iorder,const double vl,const double vu,const int il,const int iu,const double abstol,CRowDouble &w,int &m,int &nsplit,CRowInt &iblock,CRowInt &isplit,int &errorcode);`
- Line 12144: `static void       InternalDStein(const int n,CRowDouble &d,CRowDouble &ce,const int m,CRowDouble &cw,CRowInt &iblock,CRowInt &isplit,CMatrixDouble &z,CRowInt &ifail,int &info);`
- Line 12145: `static void       TdIninternalDLAGTF(const int n,CRowDouble &a,const double lambdav,CRowDouble &b,CRowDouble &c,double tol,CRowDouble &d,CRowInt &iin,int &info);`
- Line 12146: `static void       TdIninternalDLAGTS(const int n,CRowDouble &a,CRowDouble &b,CRowDouble &c,CRowDouble &d,CRowInt &iin,CRowDouble &y,double &tol,int &info);`
- Line 12147: `static void       InternalDLAEBZ(const int ijob,const int nitmax,const int n,const int mmax,const int minp,const double abstol,const double reltol,const double pivmin,CRowDouble &d,CRowDouble &e,CRowDouble &e2,CRowInt &nval,CMatrixDouble &ab,CRowDouble &c,int &mout,CMatrixInt &nab,CRowDouble &work,CRowInt &iwork,int &info);`
- Line 12148: `static void       RMatrixInternalTREVC(CMatrixDouble &t,int n,int side,int howmny,bool &vselect[],CMatrixDouble &vl,CMatrixDouble &vr,int &m,int &info);`
- Line 12149: `static void       InternalTREVC(CMatrixDouble &t,const int n,const int side,const int howmny,bool &cvselect[],CMatrixDouble &vl,CMatrixDouble &vr,int &m,int &info);`
- Line 12150: `static void       InternalHsEVDLALN2(const bool ltrans,const int na,const int nw,const double smin,const double ca,CMatrixDouble &a,const double d1,const double d2,CMatrixDouble &b,const double wr,const double wi,bool &rswap4[],bool &zswap4[],CMatrixInt &ipivot44,CRowDouble &civ4,CRowDouble &crv4,CMatrixDouble &x,double &scl,double &xnorm,int &info);`
- Line 12151: `static void       InternalHsEVDLADIV(const double a,const double b,const double c,const double d,double &p,double &q);`
- Line 12152: `static bool       NonSymmetricEVD(CMatrixDouble &ca,const int n,const int vneeded,CRowDouble &wr,CRowDouble &wi,CMatrixDouble &vl,CMatrixDouble &vr);`
- Line 12153: `static void       ToUpperHessenberg(CMatrixDouble &a,const int n,CRowDouble &tau);`
- Line 12154: `static void       UnpackQFromUpperHessenberg(CMatrixDouble &a,const int n,CRowDouble &tau,CMatrixDouble &q);`
- Line 18098: `static void       RMatrixRndOrthogonal(const int n,CMatrixDouble &a);`
- Line 18099: `static void       RMatrixRndCond(const int n,const double c,CMatrixDouble &a);`
- Line 18100: `static void       CMatrixRndOrthogonal(const int n,CMatrixComplex &a);`
- Line 18101: `static void       CMatrixRndCond(const int n,const double c,CMatrixComplex &a);`
- Line 18102: `static void       SMatrixRndCond(const int n,const double c,CMatrixDouble &a);`
- Line 18103: `static void       SPDMatrixRndCond(const int n,const double c,CMatrixDouble &a);`
- Line 18104: `static void       HMatrixRndCond(const int n,const double c,CMatrixComplex &a);`
- Line 18105: `static void       HPDMatrixRndCond(const int n,const double c,CMatrixComplex &a);`
- Line 18106: `static void       RMatrixRndOrthogonalFromTheRight(CMatrixDouble &a,const int m,const int n);`
- Line 18107: `static void       RMatrixRndOrthogonalFromTheLeft(CMatrixDouble &a,const int m,const int n);`
- Line 18108: `static void       CMatrixRndOrthogonalFromTheRight(CMatrixComplex &a,const int m,const int n);`
- Line 18109: `static void       CMatrixRndOrthogonalFromTheLeft(CMatrixComplex &a,const int m,const int n);`
- Line 18110: `static void       SMatrixRndMultiply(CMatrixDouble &a,const int n);`
- Line 18111: `static void       HMatrixRndMultiply(CMatrixComplex &a,const int n);`
- Line 19503: `static bool       HPDMatrixCholeskyRec(CMatrixComplex &A,const int Offs,const int n,const bool IsUpper,CRowComplex &tmp);`
- Line 19504: `static bool       HPDMatrixCholesky2(CMatrixComplex &AAA,const int Offs,const int n,const bool IsUpper,CRowComplex &tmp);`
- Line 19505: `static bool       SPDMatrixCholesky2(CMatrixDouble &AAA,const int Offs,const int n,const bool IsUpper,CRowDouble &tmp);`
- Line 19508: `static void       RMatrixLU(CMatrixDouble &A,const int m,const int n,int &pivots[]);`
- Line 19509: `static void       RMatrixLU(CMatrixDouble &A,const int m,const int n,CRowInt &pivots);`
- Line 19510: `static void       CMatrixLU(CMatrixComplex &A,const int m,const int n,int &pivots[]);`
- Line 19511: `static void       CMatrixLU(CMatrixComplex &A,const int m,const int n,CRowInt &pivots);`
- Line 19512: `static bool       HPDMatrixCholesky(CMatrixComplex &A,const int n,const bool IsUpper);`
- Line 19513: `static bool       SPDMatrixCholesky(CMatrixDouble &A,const int n,const bool IsUpper);`
- Line 19514: `static void       SPDMatrixCholeskyUpdateAdd1(CMatrixDouble &A,int N,bool IsUpper,CRowDouble &U);`
- Line 19515: `static void       SPDMatrixCholeskyUpdateFix(CMatrixDouble &A,int n,bool IsUpper,bool &Fix[]);`
- Line 19516: `static void       SPDMatrixCholeskyUpdateAdd1Buf(CMatrixDouble &A,int n,bool IsUpper,CRowDouble &U,CRowDouble &BufR);`
- Line 19517: `static void       SPDMatrixCholeskyUpdateFixBuf(CMatrixDouble &A,int n,bool IsUpper,bool &fix[],CRowDouble &BufR);`
- Line 19518: `static bool       SparseLU(CSparseMatrix &A,int pivottype,CRowInt &P,CRowInt &Q);`
- Line 19519: `static bool       SparseCholeskySkyLine(CSparseMatrix &A,int n,bool IsUpper);`
- Line 19520: `static bool       SparseCholesky(CSparseMatrix &A,bool IsUpper);`
- Line 19521: `static bool       SparseCholeskyP(CSparseMatrix &A,bool IsUpper,CRowInt &p);`
- Line 19522: `static bool       SparseCholeskyAnalyze(CSparseMatrix &A,bool IsUpper,int facttype,int PermType,CSparseDecompositionAnalysis &Analysis);`
- Line 19523: `static void       SparseCholeskySetModType(CSparseDecompositionAnalysis &Analysis,int modstrategy,double p0,double p1,double p2,double p3);`
- Line 19524: `static bool       SparseCholeskyFactorize(CSparseDecompositionAnalysis &Analysis,bool NeedUpper,CSparseMatrix &A,CRowDouble &d,CRowInt &p);`
- Line 19525: `static void       SparseCholeskyReload(CSparseDecompositionAnalysis &Analysis,CSparseMatrix &A,bool IsUpper);`
- Line 19527: `static void       RMatrixLUP(CMatrixDouble &A,const int m,const int n,int &pivots[]);`
- Line 19528: `static void       RMatrixLUP(CMatrixDouble &A,const int m,const int n,CRowInt &pivots);`
- Line 19529: `static void       CMatrixLUP(CMatrixComplex &A,const int m,const int n,int &pivots[]);`
- Line 19530: `static void       CMatrixLUP(CMatrixComplex &A,const int m,const int n,CRowInt &pivots);`
- Line 19531: `static void       RMatrixPLU(CMatrixDouble &A,const int m,const int n,int &pivots[]);`
- Line 19532: `static void       RMatrixPLU(CMatrixDouble &A,const int m,const int n,CRowInt &pivots);`
- Line 19533: `static void       CMatrixPLU(CMatrixComplex &A,const int m,const int n,int &pivots[]);`
- Line 19534: `static void       CMatrixPLU(CMatrixComplex &A,const int m,const int n,CRowInt &pivots);`
- Line 19535: `static bool       SPDMatrixCholeskyRec(CMatrixDouble &A,const int Offs,const int n,const bool IsUpper,double &tmp[]);`
- Line 19536: `static bool       SPDMatrixCholeskyRec(CMatrixDouble &A,const int Offs,const int n,const bool IsUpper,CRowDouble &tmp);`
- Line 21153: `static void       CMatrixLUPRec(CMatrixComplex &a,const int Offs,const int m,const int n,CRowInt &pivots,CRowComplex &tmp);`
- Line 21154: `static void       RMatrixLUPRec(CMatrixDouble &a,const int Offs,const int m,const int n,CRowInt &pivots,CRowDouble &tmp);`
- Line 21155: `static void       CMatrixPLURec(CMatrixComplex &a,const int Offs,const int m,const int n,CRowInt &pivots,CRowComplex &tmp);`
- Line 21156: `static void       RMatrixPLURec(CMatrixDouble &a,const int Offs,const int m,const int n,CRowInt &pivots,CRowDouble &tmp);`
- Line 21159: `static void       CMatrixLUP2(CMatrixComplex &a,const int Offs,const int m,const int n,CRowInt &pivots,CRowComplex &tmp);`
- Line 21160: `static void       RMatrixLUP2(CMatrixDouble &a,const int Offs,const int m,const int n,CRowInt &pivots,CRowDouble &tmp);`
- Line 21161: `static void       CMatrixPLU2(CMatrixComplex &a,const int Offs,const int m,const int n,CRowInt &pivots,CRowComplex &tmp);`
- Line 21162: `static void       RMatrixPLU2(CMatrixDouble &a,const int Offs,const int m,const int n,CRowInt &pivots,CRowDouble &tmp);`
- Line 22113: `static double     RMatrixRCond1(CMatrixDouble &ca,const int n);`
- Line 22114: `static double     RMatrixRCondInf(CMatrixDouble &ca,const int n);`
- Line 22115: `static double     SPDMatrixRCond(CMatrixDouble &ca,const int n,const bool IsUpper);`
- Line 22116: `static double     RMatrixTrRCond1(CMatrixDouble &a,const int n,const bool IsUpper,const bool IsUnit);`
- Line 22117: `static double     RMatrixTrRCondInf(CMatrixDouble &a,const int n,const bool IsUpper,const bool IsUnit);`
- Line 22118: `static double     RMatrixLURCond1(CMatrixDouble &lua,const int n);`
- Line 22119: `static double     RMatrixLURCondInf(CMatrixDouble &lua,const int n);`
- Line 22120: `static double     SPDMatrixCholeskyRCond(CMatrixDouble &a,const int n,const bool IsUpper);`
- Line 22121: `static double     HPDMatrixRCond(CMatrixComplex &ca,const int n,const bool IsUpper);`
- Line 22122: `static double     CMatrixRCond1(CMatrixComplex &ca,const int n);`
- Line 22123: `static double     CMatrixRCondInf(CMatrixComplex &ca,const int n);`
- Line 22124: `static double     HPDMatrixCholeskyRCond(CMatrixComplex &a,const int n,const bool IsUpper);`
- Line 22125: `static double     CMatrixLURCond1(CMatrixComplex &lua,const int n);`
- Line 22126: `static double     CMatrixLURCondInf(CMatrixComplex &lua,const int n);`
- Line 22127: `static double     CMatrixTrRCond1(CMatrixComplex &a,const int n,const bool IsUpper,const bool IsUnit);`
- Line 22128: `static double     CMatrixTrRCondInf(CMatrixComplex &a,const int n,const bool IsUpper,const bool IsUnit);`
- Line 22129: `static double     RCondThreshold(void);`
- Line 22132: `static void       RMatrixRCondTrInternal(CMatrixDouble &a,const int n,const bool IsUpper,const bool IsUnit,const bool onenorm,double anorm,double &rc);`
- Line 22133: `static void       CMatrixRCondTrInternal(CMatrixComplex &a,const int n,const bool IsUpper,const bool IsUnit,const bool onenorm,double anorm,double &rc);`
- Line 22134: `static void       SPDMatrixRCondCholeskyInternal(CMatrixDouble &cha,const int n,const bool IsUpper,const bool isnormprovided,double anorm,double &rc);`
- Line 22135: `static void       HPDMatrixRCondCholeskyInternal(CMatrixComplex &cha,const int n,const bool IsUpper,const bool isnormprovided,double anorm,double &rc);`
- Line 22136: `static void       RMatrixRCondLUInternal(CMatrixDouble &lua,const int n,const bool onenorm,const bool isanormprovided,double anorm,double &rc);`
- Line 22137: `static void       CMatrixRCondLUInternal(CMatrixComplex &lua,const int n,const bool onenorm,const bool isanormprovided,double anorm,double &rc);`
- Line 22138: `static void       RMatrixEstimateNorm(const int n,CRowDouble &v,CRowDouble &x,CRowInt &isgn,double &est,int &kase);`
- Line 22139: `static void       CMatrixEstimateNorm(const int n,CRowComplex &v,CRowComplex &x,double &est,int &kase,CRowInt &isave,CRowDouble &rsave);`
- Line 22140: `static double     InternalComplexRCondScSum1(CRowComplex &x,const int n);`
- Line 22141: `static int        InternalComplexRCondIcMax1(CRowComplex &x,const int n);`
- Line 22142: `static void       InternalComplexRCondSaveAll(CRowInt &isave,CRowDouble &rsave,int &i,int &iter,int &j,int &jlast,int &jump,double &absxi,double &altsgn,double &estold,double &temp);`
- Line 22143: `static void       InternalComplexRCondLoadAll(CRowInt &isave,CRowDouble &rsave,int &i,int &iter,int &j,int &jlast,int &jump,double &absxi,double &altsgn,double &estold,double &temp);`
- Line 24413: `static void       RMatrixLUInverse(CMatrixDouble &a,int &pivots[],const int n,int &info,CMatInvReport &rep);`
- Line 24414: `static void       RMatrixLUInverse(CMatrixDouble &a,CRowInt &pivots,const int n,int &info,CMatInvReport &rep);`
- Line 24415: `static void       RMatrixInverse(CMatrixDouble &a,const int n,int &info,CMatInvReport &rep);`
- Line 24416: `static void       SPDMatrixCholeskyInverse(CMatrixDouble &a,const int n,const bool IsUpper,int &info,CMatInvReport &rep);`
- Line 24417: `static void       SPDMatrixInverse(CMatrixDouble &a,const int n,const bool IsUpper,int &info,CMatInvReport &rep);`
- Line 24418: `static void       RMatrixTrInverse(CMatrixDouble &a,const int n,const bool IsUpper,const bool IsUnit,int &info,CMatInvReport &rep);`
- Line 24419: `static void       CMatrixLUInverse(CMatrixComplex &a,int &pivots[],const int n,int &info,CMatInvReport &rep);`
- Line 24420: `static void       CMatrixLUInverse(CMatrixComplex &a,CRowInt &pivots,const int n,int &info,CMatInvReport &rep);`
- Line 24421: `static void       CMatrixInverse(CMatrixComplex &a,const int n,int &info,CMatInvReport &rep);`
- Line 24422: `static void       HPDMatrixCholeskyInverse(CMatrixComplex &a,const int n,const bool IsUpper,int &info,CMatInvReport &rep);`
- Line 24423: `static void       HPDMatrixInverse(CMatrixComplex &a,const int n,const bool IsUpper,int &info,CMatInvReport &rep);`
- Line 24424: `static void       CMatrixTrInverse(CMatrixComplex &a,const int n,const bool IsUpper,const bool IsUnit,int &info,CMatInvReport &rep);`
- Line 24425: `static void       SPDMatrixCholeskyInverseRec(CMatrixDouble &a,const int Offs,const int n,const bool IsUpper,CRowDouble &tmp);`
- Line 24428: `static void       RMatrixTrInverseRec(CMatrixDouble &a,const int Offs,const int n,const bool IsUpper,const bool IsUnit,CRowDouble &tmp,int &info);`
- Line 24429: `static void       CMatrixTrInverseRec(CMatrixComplex &a,const int Offs,const int n,const bool IsUpper,const bool IsUnit,CRowComplex &tmp,int &info);`
- Line 24430: `static void       RMatrixLUInverseRec(CMatrixDouble &a,const int Offs,const int n,CRowDouble &work,int &info,CMatInvReport &rep);`
- Line 24431: `static void       CMatrixLUInverseRec(CMatrixComplex &a,const int Offs,const int n,CRowComplex &work,int &info,CMatInvReport &rep);`
- Line 24432: `static void       HPDMatrixCholeskyInverseRec(CMatrixComplex &a,const int Offs,const int n,const bool IsUpper,CRowComplex &tmp);`
- Line 25993: `static bool       RMatrixBdSVD(double &d[],double &ce[],const int n,const bool IsUpper,const bool isfractionalaccuracyrequired,CMatrixDouble &u,const int nru,CMatrixDouble &c,const int ncc,CMatrixDouble &vt,const int ncvt);`
- Line 25994: `static bool       RMatrixBdSVD(CRowDouble &d,CRowDouble &ce,const int n,const bool IsUpper,const bool isfractionalaccuracyrequired,CMatrixDouble &u,const int nru,CMatrixDouble &c,const int ncc,CMatrixDouble &vt,const int ncvt);`
- Line 25995: `static bool       BidiagonalSVDDecomposition(double &d[],double &ce[],const int n,const bool IsUpper,const bool isfractionalaccuracyrequired,CMatrixDouble &u,const int nru,CMatrixDouble &c,const int ncc,CMatrixDouble &vt,const int ncvt);`
- Line 25996: `static bool       BidiagonalSVDDecomposition(CRowDouble &d,CRowDouble &ce,const int n,const bool IsUpper,const bool isfractionalaccuracyrequired,CMatrixDouble &u,const int nru,CMatrixDouble &c,const int ncc,CMatrixDouble &vt,const int ncvt);`
- Line 25999: `static bool       BidiagonalSVDDecompositionInternal(CRowDouble &d,CRowDouble &ce,const int n,const bool IsUpper,const bool isfractionalaccuracyrequired,CMatrixDouble &u,const int ustart,const int nru,CMatrixDouble &c,const int cstart,const int ncc,CMatrixDouble &vt,const int vstart,const int ncvt);`
- Line 26000: `static double     ExtSignBdSQR(const double a,const double b);`
- Line 26001: `static void       SVD2x2(const double f,const double g,const double h,double &ssmin,double &ssmax);`
- Line 26002: `static void       SVDV2x2(const double f,const double g,const double h,double &ssmin,double &ssmax,double &snr,double &csr,double &snl,double &csl);`
- Line 27167: `static bool       RMatrixSVD(CMatrixDouble &ca,const int m,const int n,const int uneeded,const int vtneeded,const int additionalmemory,double &w[],CMatrixDouble &u,CMatrixDouble &vt);`
- Line 27168: `static bool       RMatrixSVD(CMatrixDouble &ca,const int m,const int n,const int uneeded,const int vtneeded,const int additionalmemory,CRowDouble &w,CMatrixDouble &u,CMatrixDouble &vt);`
- Line 27685: `static void       FblsCholeskySolve(CMatrixDouble &cha,const double sqrtscalea,const int n,const bool IsUpper,double &xb[],double &tmp[]);`
- Line 27686: `static void       FblsCholeskySolve(CMatrixDouble &cha,const double sqrtscalea,const int n,const bool IsUpper,CRowDouble &xb,CRowDouble &tmp);`
- Line 27687: `static void       FblsSolveCGx(CMatrixDouble &a,const int m,const int n,const double alpha,const double &b[],double &x[],double &buf[]);`
- Line 27688: `static void       FblsSolveCGx(CMatrixDouble &a,const int m,const int n,const double alpha,const CRowDouble &b,CRowDouble &x,CRowDouble &buf);`
- Line 27689: `static void       FblsCGCreate(double &x[],double &b[],const int n,CFblsLinCgState &state);`
- Line 27690: `static void       FblsCGCreate(CRowDouble &x,CRowDouble &b,const int n,CFblsLinCgState &state);`
- Line 27691: `static bool       FblsCGIteration(CFblsLinCgState &state);`
- Line 27692: `static void       FblsGMRESCreate(CRowDouble &b,int n,int k,CFblsGMRESState &state);`
- Line 27693: `static bool       FblsGMRESIteration(CFblsGMRESState &state);`
- Line 27694: `static void       FblsSolveLS(CMatrixDouble &a,CRowDouble &b,int m,int n,CRowDouble &tmp0,CRowDouble &tmp1,CRowDouble &tmp2);`
- Line 27698: `static void       Func_lbl_rcomm(CFblsLinCgState &state,int n,int k,double rk2,double rk12,double pap,double s,double betak,double v1,double v2);`
- Line 27699: `static bool       Func_lbl_3(CFblsLinCgState &state,int &n,int &k,double &rk2,double &rk12,double &pap,double &s,double &betak,double &v1,double &v2);`
- Line 27700: `static bool       Func_lbl_5(CFblsLinCgState &state,int &n,int &k,double &rk2,double &rk12,double &pap,double &s,double &betak,double &v1,double &v2);`
- Line 27701: `static void       FblsGMRESIteration_lbl_3(CFblsGMRESState &state,int kdim,int n);`
- Line 28583: `static double     RMatrixLUDet(CMatrixDouble &a,int &pivots[],const int n);`
- Line 28584: `static double     RMatrixLUDet(CMatrixDouble &a,CRowInt &pivots,const int n);`
- Line 28585: `static double     RMatrixDet(CMatrixDouble &ca,const int n);`
- Line 28586: `static double     SPDMatrixCholeskyDet(CMatrixDouble &a,const int n);`
- Line 28587: `static double     SPDMatrixDet(CMatrixDouble &ca,const int n,const bool IsUpper);`
- Line 28588: `static complex    CMatrixLUDet(CMatrixComplex &a,int &pivots[],const int n);`
- Line 28589: `static complex    CMatrixLUDet(CMatrixComplex &a,CRowInt &pivots,const int n);`
- Line 28590: `static complex    CMatrixDet(CMatrixComplex &ca,const int n);`
- Line 28866: `static bool       SMatrixGEVD(CMatrixDouble &ca,const int n,const bool isUppera,CMatrixDouble &b,const bool isUpperb,const int zneeded,const int problemtype,double &d[],CMatrixDouble &z);`
- Line 28867: `static bool       SMatrixGEVD(CMatrixDouble &ca,const int n,const bool isUppera,CMatrixDouble &b,const bool isUpperb,const int zneeded,const int problemtype,CRowDouble &d,CMatrixDouble &z);`
- Line 28868: `static bool       SMatrixGEVDReduce(CMatrixDouble &a,const int n,const bool isUppera,CMatrixDouble &b,const bool isUpperb,const int problemtype,CMatrixDouble &r,bool &isUpperr);`
- Line 29223: `static void       RMatrixInvUpdateSimple(CMatrixDouble &inva,const int n,const int updrow,const int updcolumn,const double updval);`
- Line 29224: `static void       RMatrixInvUpdateRow(CMatrixDouble &inva,const int n,const int updrow,double &v[]);`
- Line 29225: `static void       RMatrixInvUpdateRow(CMatrixDouble &inva,const int n,const int updrow,CRowDouble &v);`
- Line 29226: `static void       RMatrixInvUpdateColumn(CMatrixDouble &inva,const int n,const int updcolumn,double &u[]);`
- Line 29227: `static void       RMatrixInvUpdateColumn(CMatrixDouble &inva,const int n,const int updcolumn,CRowDouble &u);`
- Line 29228: `static void       RMatrixInvUpdateUV(CMatrixDouble &inva,const int n,double &u[],double &v[]);`
- Line 29229: `static void       RMatrixInvUpdateUV(CMatrixDouble &inva,const int n,CRowDouble &u,CRowDouble &v);`
- Line 29426: `static bool       RMatrixSchur(CMatrixDouble &a,const int n,CMatrixDouble &s);`
- Line 29700: `static const double      m_DenseBnd;`
- Line 29701: `static const int         m_SlsWidth;`
- Line 29703: `static bool       SpTrfLU(CSparseMatrix &a,int pivottype,CRowInt &pr,CRowInt &pc,CSLUV2Buffer &buf);`
- Line 29706: `static void       SLUV2List1Init(int n,CSLUV2List1Matrix &a);`
- Line 29707: `static void       SLUV2List1Swap(CSLUV2List1Matrix &a,int i,int j);`
- Line 29708: `static void       SLUV2List1DropSequence(CSLUV2List1Matrix &a,int i);`
- Line 29709: `static void       SLUV2List1AppendSequenceToMatrix(CSLUV2List1Matrix &a,int src,bool HasDiagonal,double d,int nzmax,CSparseMatrix &s,int dst);`
- Line 29710: `static void       SLUV2List1PushSparseVector(CSLUV2List1Matrix &a,CRowInt &si,CRowDouble &sv,int nz);`
- Line 29711: `static void       DenseTrailInit(CSLUV2DenseTrail &d,int n);`
- Line 29712: `static void       DenseTrailAppendColumn(CSLUV2DenseTrail &d,CRowDouble &x,int id);`
- Line 29713: `static void       SparseTrailInit(CSparseMatrix &s,CSLUV2SparseTrail &a);`
- Line 29714: `static bool       SparseTrailFindPivot(CSLUV2SparseTrail &a,int pivottype,int &ipiv,int &jpiv);`
- Line 29715: `static void       SparseTrailPivotOut(CSLUV2SparseTrail &a,int ipiv,int jpiv,double &uu,CRowInt &v0i,CRowDouble &v0r,int &nz0,CRowInt &v1i,CRowDouble &v1r,int &nz1);`
- Line 29716: `static void       SparseTrailDensify(CSLUV2SparseTrail &a,int i1,CSLUV2List1Matrix &BUpper,CSLUV2DenseTrail &DTrail);`
- Line 29717: `static void       SparseTrailUpdate(CSLUV2SparseTrail &a,CRowInt &v0i,CRowDouble &v0r,int nz0,CRowInt &v1i,CRowDouble &v1r,int nz1,CSLUV2List1Matrix &BUpper,CSLUV2DenseTrail &DTrail,bool DensificationSupported);`
- Line 30875: `static const int  m_KNsHeaderSize;`
- Line 30876: `static const int  m_LLMentrySize;`
- Line 30878: `static void       GenerateAmdPermutation(CSparseMatrix &A,int n,CRowInt &Perm,CRowInt &InvPerm,CAmdBuffer &Buf);`
- Line 30879: `static int        GenerateAmdPermutationX(CSparseMatrix &A,bool &Eligible[],int n,CRowInt &Perm,CRowInt &InvPerm,int AmdType,CAmdBuffer &Buf);`
- Line 30882: `static void       NsInitEmptySlow(int n,CAmdNSet &SA);`
- Line 30883: `static void       NsCopy(CAmdNSet &SSrc,CAmdNSet &SDst);`
- Line 30884: `static void       NsAddElement(CAmdNSet &SA,int k);`
- Line 30885: `static void       NsAddKth(CAmdNSet &SA,CAmdKNSet &Src,int k);`
- Line 30886: `static void       NsSubtract1(CAmdNSet &SA,CAmdNSet &Src);`
- Line 30887: `static void       NsSubtractKth(CAmdNSet &SA,CAmdKNSet &Src,int k);`
- Line 30888: `static void       NsClear(CAmdNSet &SA);`
- Line 30889: `static int        NsCount(CAmdNSet &SA);`
- Line 30890: `static int        NsCountNotKth(CAmdNSet &SA,CAmdKNSet &Src,int k);`
- Line 30891: `static int        NsCountAndKth(CAmdNSet &SA,CAmdKNSet &Src,int k);`
- Line 30892: `static bool       NsEqual(CAmdNSet &S0,CAmdNSet &S1);`
- Line 30893: `static void       NsStartEnumeration(CAmdNSet &SA);`
- Line 30894: `static bool       NsEnumerate(CAmdNSet &SA,int &J);`
- Line 30895: `static void       KNsCompressStorage(CAmdKNSet &SA);`
- Line 30896: `static void       KNsRealLocate(CAmdKNSet &SA,int setidx,int NewAllocated);`
- Line 30897: `static void       KNsInit(int k,int n,int kPrealloc,CAmdKNSet &SA);`
- Line 30898: `static void       KNsInitFromA(CSparseMatrix &A,int n,CAmdKNSet &SA);`
- Line 30899: `static void       KNsStartEnumeration(CAmdKNSet &SA,int i);`
- Line 30900: `static bool       KNsEnumerate(CAmdKNSet &SA,int &J);`
- Line 30901: `static void       KNsDirectAccess(CAmdKNSet &SA,int k,int &idxbegin,int &idxend);`
- Line 30902: `static void       KNsAddNewElement(CAmdKNSet &SA,int i,int k);`
- Line 30903: `static void       KNsSubtract1(CAmdKNSet &SA,int i,CAmdNSet &Src);`
- Line 30904: `static void       KNsAddKthDistinct(CAmdKNSet &SA,int i,CAmdKNSet &Src,int k);`
- Line 30905: `static int        KNsCountKth(CAmdKNSet &S0,int k);`
- Line 30906: `static int        KNsCountNot(CAmdKNSet &S0,int i,CAmdNSet &S1);`
- Line 30907: `static int        KNsCountNotKth(CAmdKNSet &S0,int i,CAmdKNSet &S1,int k);`
- Line 30908: `static int        KNsCountAndKth(CAmdKNSet &S0,int i,CAmdKNSet &S1,int k);`
- Line 30909: `static int        KNsSumKth(CAmdKNSet &s0,int i);`
- Line 30910: `static void       KNsClearKthNoReclaim(CAmdKNSet &SA,int k);`
- Line 30911: `static void       KNsClearKthReclaim(CAmdKNSet &SA,int k);`
- Line 30912: `static void       MtxInit(int n,CAmdLLMatrix &A);`
- Line 30913: `static void       MtxAddColumnTo(CAmdLLMatrix &A,int j,CAmdNSet &S);`
- Line 30914: `static void       MtxInsertNewElement(CAmdLLMatrix &A,int i,int j);`
- Line 30915: `static int        MtxCountColumnNot(CAmdLLMatrix &A,int j,CAmdNSet &S);`
- Line 30916: `static int        MtxCountColumn(CAmdLLMatrix &A,int j);`
- Line 30917: `static void       MtxClearX(CAmdLLMatrix &A,int k,bool IsCol);`
- Line 30918: `static void       MtxClearColumn(CAmdLLMatrix &A,int j);`
- Line 30919: `static void       MtxClearRow(CAmdLLMatrix &A,int j);`
- Line 30920: `static void       VtxInit(CSparseMatrix &A,int n,bool CheckExactDegrees,CAmdVertexSet &S);`
- Line 30921: `static void       VtxRemoveVertex(CAmdVertexSet &S,int p);`
- Line 30922: `static int        VtxGetApprox(CAmdVertexSet &S,int p);`
- Line 30923: `static int        VtxGetExact(CAmdVertexSet &S,int p);`
- Line 30924: `static int        VtxGetApproxMinDegree(CAmdVertexSet &S);`
- Line 30925: `static void       VtxUpdateApproximateDegree(CAmdVertexSet &S,int p,int DNew);`
- Line 30926: `static void       VtxUpdateExactDegree(CAmdVertexSet &S,int p,int d);`
- Line 30927: `static void       AmdSelectPivotElement(CAmdBuffer &Buf,int k,int &p,int &nodesize);`
- Line 30928: `static void       AmdComputeLp(CAmdBuffer &Buf,int p);`
- Line 30929: `static void       AmdMasselimination(CAmdBuffer &Buf,int p,int k,int tau);`
- Line 30930: `static void       AmdDetectSuperNodes(CAmdBuffer &Buf);`
- Line 30931: `static void       AmdMoveToQuasiDense(CAmdBuffer &Buf,CAmdNSet &Cand,int p);`
- Line 32737: `static const int         m_MaxSupernode;`
- Line 32738: `static const double      m_MaxMergeinEfficiency;`
- Line 32739: `static const int         m_SmallFakesTolerance;`
- Line 32740: `static const int         m_MaxFastKernel;`
- Line 32741: `static const bool        m_RelaxedSupernodes;`
- Line 32743: `static bool       SpSymmAnalyze(CSparseMatrix &A,CRowInt &Priorities,int FactType,int PermType,CSpCholAnalysis &Analysis);`
- Line 32744: `static void       SpSymmSetModificationStrategy(CSpCholAnalysis &Analysis,int ModStrategy,double P0,double P1,double P2,double P3);`
- Line 32745: `static void       SpSymmReload(CSpCholAnalysis &Analysis,CSparseMatrix &A);`
- Line 32746: `static void       SpSymmReloadDiagonal(CSpCholAnalysis &Analysis,CRowDouble &d);`
- Line 32747: `static bool       SpSymmFactorize(CSpCholAnalysis &Analysis);`
- Line 32748: `static void       SpSymmExtract(CSpCholAnalysis &Analysis,CSparseMatrix &A,CRowDouble &d,CRowInt &p);`
- Line 32749: `static void       SpSymmSolve(CSpCholAnalysis &Analysis,CRowDouble &b);`
- Line 32750: `static void       SpSymmDiagErr(CSpCholAnalysis &Analysis,double &SumSq,double &ErrSq);`
- Line 32753: `static bool       UpdateKernel4444(CRowDouble &rowstorage,int offss,int sheight,int offsu,int uheight,CRowDouble &diagd,int offsd,CRowInt &raw2smap,CRowInt &superrowidx,int urbase);`
- Line 32754: `static bool       UpdateKernelABC4(CRowDouble &rowstorage,int offss,int twidth,int offsu,int uheight,int urank,int urowstride,int uwidth,CRowDouble &diagd,int offsd,CRowInt &raw2smap,CRowInt &superrowidx,int urbase);`
- Line 32755: `static void       GenerateDbgPermutation(CSparseMatrix &A,int n,CRowInt &Perm,CRowInt &InvPerm);`
- Line 32756: `static void       BuildUnorderedeTree(CSparseMatrix &A,int n,CRowInt &Parent,CRowInt &tAbove);`
- Line 32757: `static void       FromParentToChildren(CRowInt &Parent,int n,CRowInt &ChildrenR,CRowInt &ChildrenI,CRowInt &tTmp0);`
- Line 32758: `static void       BuildOrderedeTree(CSparseMatrix &A,int n,CRowInt &Parent,CRowInt &SupernodalPermutation,CRowInt &InvSupernodalPermutation,CRowInt &tRawParentOfRawNode,CRowInt &tRawParentOfReorderedNode,CRowInt &tTmp,bool &tFlagArray[]);`
- Line 32759: `static void       CreateSupernodalStructure(CSparseMatrix &at,CRowInt &Parent,int n,CSpCholAnalysis &Analysis,CRowInt &Node2Supernode,CRowInt &tChildrenR,CRowInt &tChildrenI,CRowInt &tParentNodeOfSupernode,CRowInt &tFakeNonZeros,CRowInt &tTmp0,bool &tFlagArray[]);`
- Line 32760: `static void       AnalyzeSupernodalDependencies(CSpCholAnalysis &Analysis,CSparseMatrix &RawA,CRowInt &Node2Supernode,int n,CRowInt &tTmp0,CRowInt &tTmp1,bool &tFlagArray[]);`
- Line 32761: `static void       LoadMatrix(CSpCholAnalysis &Analysis,CSparseMatrix &at);`
- Line 32762: `static void       ExtractMatrix(CSpCholAnalysis &Analysis,CRowInt &Offsets,CRowInt &Strides,CRowDouble &RowStorage,CRowDouble &DiagD,int N,CSparseMatrix &A,CRowDouble &D,CRowInt &P,CRowInt &TmpP);`
- Line 32763: `static void       PartialCholeskyPattern(CSparseMatrix &A,int Head,int Tail,CSparseMatrix &ATail,CRowInt &tmpParent,CRowInt &tmpChildrenR,CRowInt &tmpChildrenI,CRowInt &Tmp1,bool &FlagArray[],CSparseMatrix &tmpBottomT,CSparseMatrix &tmpUpdateT,CSparseMatrix &tmpUpdate,CSparseMatrix &tmpNewTailT);`
- Line 32764: `static void       TopologicalPermutation(CSparseMatrix&A,CRowInt &P,CSparseMatrix &B);`
- Line 32765: `static int        ComputeNonzeroPattern(CSparseMatrix &wrkAT,int ColumnIdx,int N,CRowInt &SuperRowRIdx,CRowInt &SuperRowIdx,int NSuper,CRowInt &ChildrenNodesR,CRowInt &ChildrenNodesI,CRowInt &Node2Supernode,bool &TrueArray[],CRowInt &Tmp0);`
- Line 32766: `static int        UpdateSupernode(CSpCholAnalysis &Analysis,int SIdx,int Cols0,int Cols1,int OffsS,CRowInt &Raw2Smap,int UIdx,int WrkRow,CRowDouble &DiagD,int OffsD);`
- Line 32767: `static bool       FactorizeSupernode(CSpCholAnalysis &Analysis,int SIdx);`
- Line 32768: `static int        RecommendedStrideFor(int RowSize);`
- Line 32769: `static int        AlignPositionInArray(int Offs);`
- Line 32770: `static bool       UpdateKernelRank1(CRowDouble &RowStorage,int OffsS,int tWidth,int tRowStride,int OffsU,int UHeight,int UWidth,CRowDouble &DiagD,int OffsD,CRowInt &Raw2Smap,CRowInt &SuperRowIdx,int URBase);`
- Line 32771: `static bool       UpdateKernelRank2(CRowDouble &RowStorage,int OffsS,int tWidth,int tRowStride,int OffsU,int UHeight,int UWidth,CRowDouble &DiagD,int OffsD,CRowInt &Raw2Smap,CRowInt &SuperRowIdx,int URBase);`
- Line 32772: `static void       SlowDebugChecks(CSparseMatrix &A,CRowInt &FillinPerm,int N,int Tail,CSparseMatrix &ReferenceTailA);`
- Line 32773: `static bool       DbgMatrixCholesky2(CMatrixDouble &AAA,int Offs,int N,bool IsUpper);`
- Line 35913: `static void       NormEstimatorCreate(int m,int n,int nstart,int nits,CNormEstimatorState &state);`
- Line 35914: `static void       NormEstimatorSetSeed(CNormEstimatorState &state,int SeedVal);`
- Line 35915: `static bool       NormEstimatorIteration(CNormEstimatorState &state);`
- Line 35916: `static void       NormEstimatorEstimateSparse(CNormEstimatorState &state,CSparseMatrix &a);`
- Line 35917: `static void       NormEstimatorResults(CNormEstimatorState &state,double &nrm);`
- Line 35918: `static void       NormEstimatorRestart(CNormEstimatorState &state);`
- Line 36229: `static void       RMatrixInternalSchurDecomposition(CMatrixDouble &h,int n,int tneeded,int zneeded,CRowDouble &wr,CRowDouble &wi,CMatrixDouble &z,int &info);`
- Line 36230: `static bool       UpperHessenbergSchurDecomposition(CMatrixDouble &h,const int n,CMatrixDouble &s);`
- Line 36231: `static void       InternalSchurDecomposition(CMatrixDouble &h,const int n,const int tneeded,const int zneeded,double &wr[],double &wi[],CMatrixDouble &z,int &info);`
- Line 36232: `static void       InternalSchurDecomposition(CMatrixDouble &h,const int n,const int tneeded,const int zneeded,CRowDouble &wr,CRowDouble &wi,CMatrixDouble &z,int &info);`
- Line 36235: `static void       InternalAuxSchur(const bool wantt,const bool wantz,const int n,const int ilo,const int ihi,CMatrixDouble &h,CRowDouble &wr,CRowDouble &wi,const int iloz,const int ihiz,CMatrixDouble &z,CRowDouble &work,CRowDouble &workv3,CRowDouble &workc1,CRowDouble &works1,int &info);`
- Line 36236: `static void       Aux2x2Schur(double &a,double &b,double &c,double &d,double &rt1r,double &rt1i,double &rt2r,double &rt2i,double &cs,double &sn);`
- Line 36237: `static double     ExtSchurSign(const double a,const double b);`
- Line 36238: `static int        ExtSchurSignToone(const double b);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/alglibinternal.mqh

### State tracking

- Line 41: `static int        GetRDFSerializationCode(void)          { return(1);   }`
- Line 42: `static int        GetKDTreeSerializationCode(void)       { return(2);   }`
- Line 43: `static int        GetMLPSerializationCode(void)          { return(3);   }`
- Line 44: `static int        GetMLPESerializationCode(void)         { return(4);   }`
- Line 45: `static int        GetRBFSerializationCode(void)          { return(5);   }`
- Line 46: `static int        GetSpline2DSerializationCode(void)     { return(6);   }`
- Line 47: `static int        GetIDWSerializationCode(void)          { return(7);   }`
- Line 48: `static int        GetSparseMatrixSerializationCode(void) { return(8);   }`
- Line 49: `static int        GetKNNSerializationCode(void)          { return(108); }`
- Line 50: `static int        GetLpTestSerializationCode(void)       { return(200); }`
- Line 110: `static double     SparseLevel2Density(void);`
- Line 111: `static int        MatrixTileSizeA(void);`
- Line 112: `static int        MatrixTileSizeB(void);`
- Line 113: `static double     SMPActivationLevel(void);`
- Line 114: `static double     SpawnLevel(void);`
- Line 117: `static void       TaskGenInt1D(const double a,const double b,const int n,double &x[],double &y[]);`
- Line 118: `static void       TaskGenInt1D(const double a,const double b,const int n,CRowDouble &x,CRowDouble &y);`
- Line 119: `static void       TaskGenInt1DEquidist(const double a,const double b,const int n,double &x[],double &y[]);`
- Line 120: `static void       TaskGenInt1DEquidist(const double a,const double b,const int n,CRowDouble &x,CRowDouble &y);`
- Line 121: `static void       TaskGenInt1DCheb1(const double a,const double b,const int n,double &x[],double &y[]);`
- Line 122: `static void       TaskGenInt1DCheb1(const double a,const double b,const int n,CRowDouble &x,CRowDouble &y);`
- Line 123: `static void       TaskGenInt1DCheb2(const double a,const double b,const int n,double &x[],double &y[]);`
- Line 124: `static void       TaskGenInt1DCheb2(const double a,const double b,const int n,CRowDouble &x,CRowDouble &y);`
- Line 126: `static bool       AreDistinct(double &x[],const int n);`
- Line 127: `static bool       AreDistinct(CRowDouble &x,const int n);`
- Line 129: `static void       BVectorSetLengthAtLeast(bool &x[],const int n);`
- Line 130: `static void       IVectorSetLengthAtLeast(int &x[],const int n);`
- Line 131: `static void       IVectorSetLengthAtLeast(CRowInt &x,const int n);`
- Line 132: `static bool       RVectorSetLengthAtLeast(double &x[],const int n);`
- Line 134: `static bool       RVectorSetLengthAtLeast(vector<T> &x,const int n);`
- Line 135: `static bool       RVectorSetLengthAtLeast(CRowDouble &x,const int n);`
- Line 137: `static void       VectorGrowTo(T &x[],int n);`
- Line 138: `static void       VectorGrowTo(CRowInt &x,int n);`
- Line 139: `static void       VectorGrowTo(CRowDouble &x,int n);`
- Line 141: `static void       VectorAppend(T &x[],T v);`
- Line 142: `static void       VectorAppend(CRowInt &x,int v);`
- Line 143: `static void       VectorAppend(CRowDouble &x,double v);`
- Line 144: `static void       VectorAppend(CRowComplex &x,complex v);`
- Line 146: `static void       UnsetArray(T &a[])   {  ArrayFree(a);  }`
- Line 148: `static bool       RMatrixSetLengthAtLeast(CMatrixDouble &x,const int m,const int n);`
- Line 149: `static void       RMatrixResize(CMatrixDouble &x,const int m,const int n);`
- Line 150: `static void       RMatrixGrowRowsTo(CMatrixDouble &a,int n,int mincols);`
- Line 151: `static void       RMatrixGrowColsTo(CMatrixDouble &a,int n,int minrows);`
- Line 154: `static bool       IsFiniteVector(const double &x[],const int n);`
- Line 155: `static bool       IsFiniteVector(const CRowDouble &x,const int n);`
- Line 156: `static bool       IsFiniteComplexVector(CRowComplex &x,const int n);`
- Line 157: `static bool       IsFiniteComplexVector(complex &z[],const int n);`
- Line 158: `static bool       IsFiniteMatrix(const CMatrixDouble &x,const int m,const int n);`
- Line 159: `static bool       IsFiniteComplexMatrix(CMatrixComplex &x,const int m,const int n);`
- Line 160: `static bool       IsFiniteRTrMatrix(CMatrixDouble &x,const int n,const bool IsUpper);`
- Line 161: `static bool       IsFiniteCTrMatrix(CMatrixComplex &x,const int n,const bool IsUpper);`
- Line 162: `static bool       IsFiniteOrNaNMatrix(CMatrixDouble &x,const int m,const int n);`
- Line 164: `static double     SafePythag2(const double x,const double y);`
- Line 165: `static double     SafePythag3(double x,double y,double z);`
- Line 166: `static int        SafeRDiv(double x,double y,double &r);`
- Line 167: `static double     SafeMinPosRV(const double x,const double y,const double v);`
- Line 168: `static void       ApPeriodicMap(double &x,const double a,const double b,double &k);`
- Line 169: `static double     RandomNormal(void);`
- Line 170: `static void       RandomUnit(int n,CRowDouble &x);`
- Line 172: `static T          BoundVal(const T x,const T b1,const T b2);`
- Line 173: `static void       CountDown(int &v);`
- Line 174: `static double     PosSign(double x);`
- Line 176: `static T          RMaxAbs3(T r0,T r1,T r2);`
- Line 180: `static void       Swap(T &v0,T &v1);`
- Line 181: `static void       SwapRows(CMatrixDouble &a,int i0,int i1,int ncols);`
- Line 182: `static void       SwapCols(CMatrixDouble &a,int j0,int j1,int nrows);`
- Line 183: `static void       SwapEntries(CRowDouble &a,int i0,int i1,int entrywidth);`
- Line 184: `static void       SwapElements(CRowDouble &a,int i0,int i1);`
- Line 185: `static void       SwapElementsI(CRowInt &a,int i0,int i1);`
- Line 186: `static int        IDivUp(int a,int b);`
- Line 189: `static void       AllocComplex(CSerializer &s,complex &v);`
- Line 190: `static void       SerializeComplex(CSerializer &s,complex &v);`
- Line 191: `static complex    UnserializeComplex(CSerializer &s);`
- Line 192: `static void       AllocRealArray(CSerializer &s,double &v[],int n=-1);`
- Line 193: `static void       AllocRealArray(CSerializer &s,CRowDouble &v,int n=-1);`
- Line 194: `static void       SerializeRealArray(CSerializer &s,double &v[],int n=-1);`
- Line 195: `static void       SerializeRealArray(CSerializer &s,CRowDouble &v,int n=-1);`
- Line 196: `static void       UnserializeRealArray(CSerializer &s,double &v[]);`
- Line 197: `static void       UnserializeRealArray(CSerializer &s,CRowDouble &v);`
- Line 198: `static void       AllocIntegerArray(CSerializer &s,int &v[],int n=-1);`
- Line 199: `static void       AllocIntegerArray(CSerializer &s,CRowInt &v,int n=-1);`
- Line 200: `static void       SerializeIntegerArray(CSerializer &s,int &v[],int n=-1);`
- Line 201: `static void       SerializeIntegerArray(CSerializer &s,CRowInt &v,int n=-1);`
- Line 202: `static void       UnserializeIntegerArray(CSerializer &s,int &v[]);`
- Line 203: `static void       UnserializeIntegerArray(CSerializer &s,CRowInt &v);`
- Line 204: `static void       AllocBoolArray(CSerializer &s,bool &v[],int n=-1);`
- Line 205: `static void       SerializeBoolArray(CSerializer &s,bool &v[],int n=-1);`
- Line 206: `static void       AllocRealMatrix(CSerializer &s,CMatrixDouble &v,int n0,int n1);`
- Line 207: `static void       SerializeRealMatrix(CSerializer &s,CMatrixDouble &v,int n0,int n1);`
- Line 208: `static void       UnserializeRealMatrix(CSerializer &s,CMatrixDouble &v);`
- Line 210: `static void       CopyIntegerArray(int &src[],int &dst[]);`
- Line 211: `static void       CopyIntegerArray(CRowInt &src,CRowInt &dst);`
- Line 212: `static void       CopyRealArray(double &src[],double &dst[]);`
- Line 213: `static void       CopyRealArray(double &src[],CRowDouble &dst);`
- Line 214: `static void       CopyRealArray(CRowDouble &src,CRowDouble &dst);`
- Line 215: `static void       CopyRealMatrix(CMatrixDouble &src,CMatrixDouble &dst);`
- Line 217: `static void       TiledSplit(int tasksize,int tilesize,int &task0,int &task1);`
- Line 218: `static void       SplitLengthEven(int tasksize,int &task0,int &task1);`
- Line 219: `static void       SplitLength(int tasksize,int m_ChunkSize,int &task0,int &task1);`
- Line 222: `static int        RecSearch(int &a[],const int nrec,const int nheader,int i0,int i1,int &b[]);`
- Line 223: `static int        RecSearch(CRowInt &a,const int nrec,const int nheader,int i0,int i1,CRowInt &b);`
- Line 225: `static int        CountNZ1(CRowDouble &v,int n);`
- Line 226: `static int        CountNZ2(CMatrixDouble &v,int m,int n);`
- Line 228: `static int        ChunksCount(int tasksize,int m_ChunkSize);`
- Line 229: `static double     Coalesce(double a,double b);`
- Line 230: `static int        CoalesceI(int a,int b);`
- Line 231: `static double     LogBase2(double x);`
- Line 232: `static bool       ApproxEqual(double a,double b,double tol);`
- Line 233: `static bool       ApproxEqualRel(double a,double b,double tol);`
- Line 235: `static void       TraceVectorAutopRec(CRowDouble &a,int i0,int i1);`
- Line 236: `static void       TraceRowAutopRec(CMatrixDouble &a,int i,int j0,int j1);`
- Line 237: `static void       TraceVectoRunScaledUnshiftedAutopRec(CRowDouble &x,int n,CRowDouble &scl,bool applyscl,CRowDouble &sft,bool applysft);`
- Line 238: `static void       TraceVectorUnscaledUnshiftedAutopRec(CRowDouble &x,int n,CRowDouble &scl,bool applyscl,CRowDouble &sft,bool applysft);`
- Line 239: `static void       TraceRowNrm1AutopRec(CMatrixDouble &a,int i0,int i1,int j0,int j1);`
- Line 240: `static void       TraceVectorE3(CRowDouble &a,int i0,int i1);`
- Line 241: `static void       TraceVectorE6(CRowDouble &a,int i0,int i1);`
- Line 242: `static void       TraceVectorE615(CRowDouble &a,int i0,int i1,bool usee15);`
- Line 243: `static void       TraceRowNrm1E6(CMatrixDouble &a,int i0,int i1,int j0,int j1);`
- Line 2470: `static void       TagSort(double &a[],const int n,int &p1[],int &p2[]);`
- Line 2471: `static void       TagSort(CRowDouble &a,const int n,CRowInt &p1,CRowInt &p2);`
- Line 2472: `static void       TagSortBuf(double &a[],const int n,int &p1[],int &p2[],CApBuff &buf);`
- Line 2473: `static void       TagSortBuf(CRowDouble &a,const int n,CRowInt &p1,CRowInt &p2,CApBuff &buf);`
- Line 2474: `static void       TagSortFastI(double &a[],int &b[],double &bufa[],int &bufb[],const int n);`
- Line 2475: `static void       TagSortFastI(double &a[],int &b[],CRowDouble &bufa,CRowInt &bufb,const int n);`
- Line 2476: `static void       TagSortFastI(CRowDouble &a,CRowInt &b,CRowDouble &bufa,CRowInt &bufb,const int n);`
- Line 2477: `static void       TagSortFastR(double &a[],double &b[],double &bufa[],double &bufb[],const int n);`
- Line 2478: `static void       TagSortFastR(CRowDouble &a,CRowDouble &b,CRowDouble &bufa,CRowDouble &bufb,const int n);`
- Line 2479: `static void       TagSortFast(double &a[],double &bufa[],const int n);`
- Line 2480: `static void       TagSortFast(CRowDouble &a,CRowDouble &bufa,const int n);`
- Line 2481: `static void       TagSortMiddleIR(CRowInt &a,CRowDouble &b,int offset,int n);`
- Line 2482: `static void       TagSortMiddleII(CRowInt &a,CRowInt &b,int offset,int n);`
- Line 2483: `static void       TagSortMiddleI(CRowInt &a,int offset,int n);`
- Line 2484: `static void       SortMiddleI(CRowInt &a,int offset,int n);`
- Line 2485: `static void       TagHeapPushI(double &a[],int &b[],int &n,const double va,const int vb);`
- Line 2486: `static void       TagHeapPushI(CRowDouble &a,CRowInt &b,int &n,const double va,const int vb);`
- Line 2487: `static void       TagHeapReplaceTopI(double &a[],int &b[],const int n,const double va,const int vb);`
- Line 2488: `static void       TagHeapReplaceTopI(CRowDouble &a,CRowInt &b,const int n,const double va,const int vb);`
- Line 2489: `static void       TagHeapPopI(double &a[],int &b[],int &n);`
- Line 2490: `static void       TagHeapPopI(CRowDouble &a,CRowInt &b,int &n);`
- Line 2491: `static int        LowerBound(CRowDouble &a,int n,double t);`
- Line 2492: `static int        UpperBound(CRowDouble &a,int n,double t);`
- Line 2495: `static void       TagSortFastIRec(double &a[],int &b[],double &bufa[],int &bufb[],const int i1,const int i2);`
- Line 2496: `static void       TagSortFastIRec(double &a[],int &b[],CRowDouble &bufa,CRowInt &bufb,const int i1,const int i2);`
- Line 2497: `static void       TagSortFastIRec(CRowDouble &a,CRowInt &b,CRowDouble &bufa,CRowInt &bufb,const int i1,const int i2);`
- Line 2498: `static void       TagSortFastRRec(CRowDouble &a,CRowDouble &b,CRowDouble &bufa,CRowDouble &bufb,const int i1,const int i2);`
- Line 2499: `static void       TagSortFastRec(CRowDouble &a,CRowDouble &bufa,const int i1,const int i2);`
- Line 4523: `static void       RankX(CRowDouble &x,const int n,bool IsCentered,CApBuff &buf);`
- Line 4524: `static void       RankXUntied(CRowDouble &x,int n,CApBuff &buf);`
- Line 4640: `static void       RAddVC(int n,double alpha,CRowDouble &y,CMatrixDouble &x,int colidx);`
- Line 4641: `static void       RSetAllocV(int n,double v,CRowDouble &x);`
- Line 4642: `static void       RSetAllocM(int m,int n,double v,CMatrixDouble &a);`
- Line 4643: `static void       RAllocV(int n,CRowDouble &x);`
- Line 4644: `static void       IAllocV(int n,CRowInt &x);`
- Line 4645: `static void       BAllocV(int n,bool &x[]);`
- Line 4646: `static void       RAllocM(int m,int n,CMatrixDouble &a);`
- Line 4647: `static void       ISetAllocV(int n,int v,CRowInt &x);`
- Line 4648: `static void       BSetAllocV(int n,bool v,bool &x[]);`
- Line 4649: `static void       RSetC(int n,double v,CMatrixDouble &a,int j);`
- Line 4650: `static void       RCopyAllocV(int n,CRowDouble &x,CRowDouble &y);`
- Line 4651: `static void       RCopyM(int m,int n,CMatrixDouble &x,CMatrixDouble &y);`
- Line 4652: `static void       RCopyAllocM(int m,int n,CMatrixDouble &x,CMatrixDouble &y);`
- Line 4653: `static void       ICopyAllocV(int n,CRowInt &x,CRowInt &y);`
- Line 4654: `static void       BCopyAllocV(int n,bool &x[],bool &y[]);`
- Line 4655: `static void       IGrowV(int newn,CRowInt &x);`
- Line 4656: `static void       RGrowV(int newn,CRowDouble &x);`
- Line 4657: `static void       RCopyMulVC(int n,double v,CRowDouble &x,CMatrixDouble &y,int cidx);`
- Line 4658: `static void       RCopyVC(int n,CRowDouble &x,CMatrixDouble &a,int j);`
- Line 4659: `static void       RCopyCV(int n,CMatrixDouble &a,int j,CRowDouble &x);`
- Line 4660: `static void       CMatrixGemmK(int m,int n,int k,complex alpha,const CMatrixComplex &a,int ia,int ja,int optypea,const CMatrixComplex &b,int ib,int jb,int optypeb,complex beta,CMatrixComplex &c,int ic,int jc);`
- Line 4661: `static void       RMatrixGemmK(int m,int n,int k,double alpha,const CMatrixDouble &a,int ia,int ja,int optypea,const CMatrixDouble &b,int ib,int jb,int optypeb,double beta,CMatrixDouble &c,int ic,int jc);`
- Line 4662: `static void       RMatrixGemmK44v00(int m,int n,int k,double alpha,const CMatrixDouble &a,int ia,int ja,const CMatrixDouble &b,int ib,int jb,double beta,CMatrixDouble &c,int ic,int jc);`
- Line 4663: `static void       RMatrixGemmK44v01(int m,int n,int k,double alpha,const CMatrixDouble &a,int ia,int ja,const CMatrixDouble &b,int ib,int jb,double beta,CMatrixDouble &c,int ic,int jc);`
- Line 4664: `static void       RMatrixGemmK44v10(int m,int n,int k,double alpha,const CMatrixDouble &a,int ia,int ja,const CMatrixDouble &b,int ib,int jb,double beta,CMatrixDouble &c,int ic,int jc);`
- Line 4665: `static void       RMatrixGemmK44v11(int m,int n,int k,double alpha,const CMatrixDouble &a,int ia,int ja,const CMatrixDouble &b,int ib,int jb,double beta,CMatrixDouble &c,int ic,int jc);`
- Line 4667: `static double     RDotV(int n,CRowDouble &x,CRowDouble &y);`
- Line 4668: `static double     RDotVR(int n,CRowDouble &x,CMatrixDouble &a,int i);`
- Line 4669: `static double     RDotVC(int n,CRowDouble &x,CMatrixDouble &a,int i);`
- Line 4670: `static double     RDotRR(int n,CMatrixDouble &a,int ia,CMatrixDouble &b,int ib);`
- Line 4671: `static double     RDotV2(int n,CRowDouble &x);`
- Line 4672: `static void       RAddV(int n,double alpha,CRowDouble &y,CRowDouble &x);`
- Line 4673: `static void       RAddVX(int n,double alpha,CRowDouble &y,int offsy,CRowDouble &x,int offsx);`
- Line 4674: `static void       RAddVR(int n,double alpha,CRowDouble &y,CMatrixDouble &x,int rowidx);`
- Line 4675: `static void       RAddRV(int n,double alpha,CMatrixDouble &y,int ridx,CRowDouble &x);`
- Line 4676: `static void       RAddRR(int n,double alpha,CMatrixDouble &y,int ridxsrc,CMatrixDouble &x,int ridxdst);`
- Line 4677: `static void       RMulAddV(int n,CRowDouble &y,CRowDouble &z,CRowDouble &x);`
- Line 4678: `static void       RMulV(int n,double v,CRowDouble &x);`
- Line 4679: `static void       RMulR(int n,double v,CMatrixDouble &x,int rowidx);`
- Line 4680: `static void       RMulVX(int n,double v,CRowDouble &x,int offsx);`
- Line 4681: `static void       RNegMulAddV(int n,CRowDouble &y,CRowDouble &z,CRowDouble &x);`
- Line 4682: `static void       RMergeMulV(int n,CRowDouble &y,CRowDouble &x);`
- Line 4683: `static void       RMergeMulVR(int n,CRowDouble &y,CMatrixDouble &x,int rowidx);`
- Line 4684: `static void       RMergeMulRV(int n,CMatrixDouble &y,int rowidy,CRowDouble &x);`
- Line 4685: `static void       RMergeDivV(int n,CRowDouble &y,CRowDouble &x);`
- Line 4686: `static void       RMergeDivVR(int n,CRowDouble &y,CMatrixDouble &x,int rowidx);`
- Line 4687: `static void       RMergeDivRV(int n,CMatrixDouble &y,int rowidy,CRowDouble &x);`
- Line 4688: `static void       RMergeMaxV(int n,CRowDouble &y,CRowDouble &x);`
- Line 4689: `static void       RMergeMaxVR(int n,CRowDouble &y,CMatrixDouble &x,int rowidx);`
- Line 4690: `static void       RMergeMaxRV(int n,CMatrixDouble &x,int rowidx,CRowDouble &y);`
- Line 4691: `static void       RMergeMinV(int n,CRowDouble &y,CRowDouble &x);`
- Line 4692: `static void       RMergeMinVR(int n,CRowDouble &y,CMatrixDouble &x,int rowidx);`
- Line 4693: `static void       RMergeMinRV(int n,CMatrixDouble &x,int rowidx,CRowDouble &y);`
- Line 4694: `static void       RSqrtV(int n,CRowDouble &x);`
- Line 4695: `static void       RSqrtR(int n,CMatrixDouble &x,int rowidx);`
- Line 4696: `static double     RMaxV(int n,CRowDouble &x);`
- Line 4697: `static double     RMaxAbsV(int n,CRowDouble &x);`
- Line 4698: `static double     RMaxR(int n,CMatrixDouble &x,int rowidx);`
- Line 4699: `static double     RMaxAbsR(int n,CMatrixDouble &x,int rowidx);`
- Line 4700: `static void       RSetV(int n,double v,CRowDouble &x);`
- Line 4701: `static void       RSetVX(int n,double v,CRowDouble &x,int offsx);`
- Line 4702: `static void       ISetV(int n,int v,CRowInt &x);`
- Line 4703: `static void       BSetV(int n,bool v,bool &x[]);`
- Line 4704: `static void       RSetM(int m,int n,double v,CMatrixDouble &a);`
- Line 4705: `static void       RSetR(int n,double v,CMatrixDouble &a,int i);`
- Line 4707: `static void       BCopyV(int n,bool &x[],bool &y[]);`
- Line 4708: `static void       RCopyV(int n,CRowDouble &x,CRowDouble &y);`
- Line 4709: `static void       RCopyVX(int n,CRowDouble &x,int offsx,CRowDouble &y,int offsy);`
- Line 4710: `static void       RCopyVR(int n,CRowDouble &x,CMatrixDouble &a,int i);`
- Line 4711: `static void       RCopyRV(int n,CMatrixDouble &a,int i,CRowDouble &x);`
- Line 4712: `static void       RCopyRR(int n,CMatrixDouble &a,int i,CMatrixDouble &b,int k);`
- Line 4713: `static void       RCopyMulV(int n,double v,CRowDouble &x,CRowDouble &y);`
- Line 4714: `static void       RCopyMulVR(int n,double v,CRowDouble &x,CMatrixDouble &y,int ridx);`
- Line 4715: `static void       RCopyMulAddV(int n,CRowDouble &y,CRowDouble &z,CRowDouble &x,CRowDouble &r);`
- Line 4716: `static void       RCopyNegMulAddV(int n,CRowDouble &y,CRowDouble &z,CRowDouble &x,CRowDouble &r);`
- Line 4717: `static void       ICopyV(int n,CRowInt &x,CRowInt &y);`
- Line 4718: `static void       ICopyVX(int n,CRowInt &x,int offsx,CRowInt &y,int offsy);`
- Line 4720: `static void       RGemV(int m,int n,double alpha,CMatrixDouble &a,int opa,CRowDouble &x,double beta,CRowDouble &y);`
- Line 4721: `static void       RGemVX(int m,int n,double alpha,CMatrixDouble &a,int ia,int ja,int opa,CRowDouble &x,int ix,double beta,CRowDouble &y,int iy);`
- Line 4722: `static void       RGer(int m,int n,double alpha,CRowDouble &u,CRowDouble &v,CMatrixDouble &a);`
- Line 4723: `static void       RTrsVX(int n,CMatrixDouble &a,int ia,int ja,bool IsUpper,bool IsUnit,int OpType,CRowDouble &x,int ix);`
- Line 7888: `static double     VectorNorm2(double &x[],const int i1,const int i2);`
- Line 7889: `static double     VectorNorm2(CRowDouble &x,const int i1,const int i2);`
- Line 7890: `static int        VectorIdxAbsMax(double &x[],const int i1,const int i2);`
- Line 7891: `static int        VectorIdxAbsMax(CRowDouble &x,const int i1,const int i2);`
- Line 7892: `static int        ColumnIdxAbsMax(CMatrixDouble &x,const int i1,const int i2,const int j);`
- Line 7893: `static int        RowIdxAbsMax(CMatrixDouble &x,const int j1,const int j2,const int i);`
- Line 7894: `static double     UpperHessenberg1Norm(CMatrixDouble &a,const int i1,const int i2,const int j1,const int j2,double &work[]);`
- Line 7895: `static double     UpperHessenberg1Norm(CMatrixDouble &a,const int i1,const int i2,const int j1,const int j2,CRowDouble &work);`
- Line 7896: `static void       CopyMatrix(CMatrixDouble &a,const int is1,const int is2,const int js1,const int js2,CMatrixDouble &b,const int id1,const int id2,const int jd1,const int jd2);`
- Line 7897: `static void       InplaceTranspose(CMatrixDouble &a,const int i1,const int i2,const int j1,const int j2,double &work[]);`
- Line 7898: `static void       InplaceTranspose(CMatrixDouble &a,const int i1,const int i2,const int j1,const int j2,CRowDouble &work);`
- Line 7899: `static void       CopyAndTranspose(CMatrixDouble &a,const int is1,const int is2,const int js1,const int js2,CMatrixDouble &b,const int id1,const int id2,const int jd1,const int jd2);`
- Line 7900: `static void       MatrixVectorMultiply(CMatrixDouble &a,const int i1,const int i2,const int j1,const int j2,const bool trans,double &x[],const int ix1,const int ix2,const double alpha,double &y[],const int iy1,const int iy2,const double beta);`
- Line 7901: `static void       MatrixVectorMultiply(CMatrixDouble &a,const int i1,const int i2,const int j1,const int j2,const bool trans,CRowDouble &x,const int ix1,const int ix2,const double alpha,CRowDouble &y,const int iy1,const int iy2,const double beta);`
- Line 7902: `static double     PyThag2(double x,double y);`
- Line 7903: `static void       MatrixMatrixMultiply(CMatrixDouble &a,const int ai1,const int ai2,const int aj1,const int aj2,const bool transa,CMatrixDouble &b,const int bi1,const int bi2,const int bj1,const int bj2,const bool transb,const double alpha,CMatrixDouble &c,const int ci1,const int ci2,const int cj1,const int cj2,const double beta,double &work[]);`
- Line 7904: `static void       MatrixMatrixMultiply(CMatrixDouble &a,const int ai1,const int ai2,const int aj1,const int aj2,const bool transa,CMatrixDouble &b,const int bi1,const int bi2,const int bj1,const int bj2,const bool transb,const double alpha,CMatrixDouble &c,const int ci1,const int ci2,const int cj1,const int cj2,const double beta,CRowDouble &work);`
- Line 8501: `static void       HermitianMatrixVectorMultiply(CMatrixComplex &a,const bool IsUpper,const int i1,const int i2,complex &x[],complex &alpha,complex &y[]);`
- Line 8502: `static void       HermitianMatrixVectorMultiply(CMatrixComplex &a,const bool IsUpper,const int i1,const int i2,CRowComplex &x,complex &alpha,CRowComplex &y);`
- Line 8503: `static void       HermitianRank2Update(CMatrixComplex &a,const bool IsUpper,const int i1,const int i2,complex &x[],complex &y[],complex &t[],complex &alpha);`
- Line 8504: `static void       HermitianRank2Update(CMatrixComplex &a,const bool IsUpper,const int i1,const int i2,CRowComplex &x,CRowComplex &y,CRowComplex &t,complex &alpha);`
- Line 8817: `static void       GenerateReflection(double &x[],const int n,double &tau);`
- Line 8818: `static void       GenerateReflection(CRowDouble &x,const int n,double &tau);`
- Line 8819: `static void       ApplyReflectionFromTheLeft(CMatrixDouble &c,const double tau,const double &v[],const int m1,const int m2,const int n1,const int n2,double &work[]);`
- Line 8820: `static void       ApplyReflectionFromTheLeft(CMatrixDouble &c,const double tau,const CRowDouble &v,const int m1,const int m2,const int n1,const int n2,CRowDouble &work);`
- Line 8821: `static void       ApplyReflectionFromTheRight(CMatrixDouble &c,const double tau,const double &v[],const int m1,const int m2,const int n1,const int n2,double &work[]);`
- Line 8822: `static void       ApplyReflectionFromTheRight(CMatrixDouble &c,const double tau,const CRowDouble &v,const int m1,const int m2,const int n1,const int n2,CRowDouble &work);`
- Line 9078: `static void       ComplexGenerateReflection(complex &x[],const int n,complex &tau);`
- Line 9079: `static void       ComplexGenerateReflection(CRowComplex &x,const int n,complex &tau);`
- Line 9080: `static void       ComplexApplyReflectionFromTheLeft(CMatrixComplex &c,complex tau,complex &v[],const int m1,const int m2,const int n1,const int n2,complex &work[]);`
- Line 9081: `static void       ComplexApplyReflectionFromTheLeft(CMatrixComplex &c,complex tau,CRowComplex &v,const int m1,const int m2,const int n1,const int n2,CRowComplex &work);`
- Line 9082: `static void       ComplexApplyReflectionFromTheRight(CMatrixComplex &c,complex tau,complex &v[],const int m1,const int m2,const int n1,const int n2,complex &work[]);`
- Line 9083: `static void       ComplexApplyReflectionFromTheRight(CMatrixComplex &c,complex tau,CRowComplex &v,const int m1,const int m2,const int n1,const int n2,CRowComplex &work);`
- Line 9529: `static void       SymmetricMatrixVectorMultiply(const CMatrixDouble &a,const bool IsUpper,const int i1,const int i2,const double &x[],const double alpha,double &y[]);`
- Line 9530: `static void       SymmetricMatrixVectorMultiply(const CMatrixDouble &a,const bool IsUpper,const int i1,const int i2,const CRowDouble &x,const double alpha,CRowDouble &y);`
- Line 9531: `static void       SymmetricRank2Update(CMatrixDouble &a,const bool IsUpper,const int i1,const int i2,const double &x[],const double &y[],double &t[],const double alpha);`
- Line 9532: `static void       SymmetricRank2Update(CMatrixDouble &a,const bool IsUpper,const int i1,const int i2,const CRowDouble &x,const CRowDouble  &y,CRowDouble &t,const double alpha);`
- Line 9820: `static void       ApplyRotationsFromTheLeft(const bool isforward,const int m1,const int m2,const int n1,const int n2,double &c[],double &s[],CMatrixDouble &a,double &work[]);`
- Line 9821: `static void       ApplyRotationsFromTheLeft(const bool isforward,const int m1,const int m2,const int n1,const int n2,CRowDouble &c,CRowDouble &s,CMatrixDouble &a,CRowDouble &work);`
- Line 9822: `static void       ApplyRotationsFromTheRight(const bool isforward,const int m1,const int m2,const int n1,const int n2,double &c[],double &s[],CMatrixDouble &a,double &work[]);`
- Line 9823: `static void       ApplyRotationsFromTheRight(const bool isforward,const int m1,const int m2,const int n1,const int n2,CRowDouble &c,CRowDouble &s,CMatrixDouble &a,CRowDouble &work);`
- Line 9824: `static void       GenerateRotation(const double f,const double g,double &cs,double &sn,double &r);`
- Line 10164: `static void       RMatrixTrSafeSolve(CMatrixDouble &a,const int n,double &x[],double &s,const bool IsUpper,const bool IsTrans,const bool IsUnit);`
- Line 10165: `static void       RMatrixTrSafeSolve(CMatrixDouble &a,const int n,CRowDouble &x,double &s,const bool IsUpper,const bool IsTrans,const bool IsUnit);`
- Line 10166: `static void       SafeSolveTriangular(CMatrixDouble &a,const int n,double &x[],double &s,const bool IsUpper,const bool IsTrans,const bool IsUnit,const bool normin,double &cnorm[]);`
- Line 10167: `static void       SafeSolveTriangular(CMatrixDouble &a,const int n,CRowDouble &x,double &s,const bool IsUpper,const bool IsTrans,const bool IsUnit,const bool normin,CRowDouble &cnorm);`
- Line 10963: `static bool       RMatrixScaledTrSafeSolve(CMatrixDouble &a,const double sa,const int n,double &x[],const bool IsUpper,const int trans,const bool IsUnit,const double maxgrowth);`
- Line 10964: `static bool       RMatrixScaledTrSafeSolve(CMatrixDouble &a,const double sa,const int n,CRowDouble &x,const bool IsUpper,const int trans,const bool IsUnit,const double maxgrowth);`
- Line 10965: `static bool       CMatrixScaledTrSafeSolve(CMatrixComplex &a,const double sa,const int n,complex &x[],const bool IsUpper,const int trans,const bool IsUnit,const double maxgrowth);`
- Line 10966: `static bool       CMatrixScaledTrSafeSolve(CMatrixComplex &a,const double sa,const int n,CRowComplex &x,const bool IsUpper,const int trans,const bool IsUnit,const double maxgrowth);`
- Line 10969: `static bool       CBasicSolveAndUpdate(complex &alpha,complex &beta,const double lnmax,const double bnorm,const double maxgrowth,double &xnorm,complex &x);`
- Line 11448: `static void       XDot(double &a[],double &b[],const int n,double &temp[],double &r,double &rerr);`
- Line 11449: `static void       XDot(CRowDouble &a,CRowDouble &b,const int n,CRowDouble &temp,double &r,double &rerr);`
- Line 11450: `static void       XCDot(complex &a[],complex &b[],const int n,double &temp[],complex &r,double &rerr);`
- Line 11451: `static void       XCDot(CRowComplex &a,CRowComplex &b,const int n,CRowDouble &temp,complex &r,double &rerr);`
- Line 11454: `static void       XSum(CRowDouble &w,const double mx,const int n,double &r,double &rerr);`
- Line 11455: `static double     XFastPow(const double r,const int n);`
- Line 11882: `static const double m_ftol;`
- Line 11883: `static const double m_xtol;`
- Line 11884: `static const int  m_maxfev;`
- Line 11885: `static const double m_stpmin;`
- Line 11886: `static const double m_defstpmax;`
- Line 11887: `static const double m_armijofactor;`
- Line 11889: `static void       LinMinNormalized(double &d[],double &stp,const int n);`
- Line 11890: `static void       LinMinNormalized(CRowDouble &d,double &stp,const int n);`
- Line 11891: `static void       MCSrch(const int n,double &x[],double &f,double &g[],double &s[],double &stp,double stpmax,double gtol,int &info,int &nfev,double &wa[],CLinMinState &state,int &stage);`
- Line 11892: `static void       MCSrch(const int n,CRowDouble &x,double &f,CRowDouble &g,CRowDouble &s,double &stp,double stpmax,double gtol,int &info,int &nfev,CRowDouble &wa,CLinMinState &state,int &stage);`
- Line 11893: `static void       ArmijoCreate(const int n,double &x[],const double f,double &s[],const double stp,const double stpmax,const int ffmax,CArmijoState &state);`
- Line 11894: `static void       ArmijoCreate(const int n,CRowDouble &x,const double f,CRowDouble &s,const double stp,const double stpmax,const int ffmax,CArmijoState &state);`
- Line 11895: `static void       ArmijoResults(CArmijoState &state,int &info,double &stp,double &f);`
- Line 11896: `static bool       ArmijoIteration(CArmijoState &state);`
- Line 11900: `static void       MCStep(double &stx,double &fx,double &dx,double &sty,double &fy,double &dy,double &stp,double fp,double dp,bool &m_brackt,double stmin,double stmax,int &info);`
- Line 11902: `static void       Func_lbl_rcomm(CArmijoState &state,int n,double v);`
- Line 11903: `static bool       Func_lbl_6(CArmijoState &state,int &n,double &v);`
- Line 11904: `static bool       Func_lbl_10(CArmijoState &state,int &n,double &v);`
- Line 12939: `static const int  m_coltype;`
- Line 12940: `static const int  m_coloperandscnt;`
- Line 12941: `static const int  m_coloperandsize;`
- Line 12942: `static const int  m_colmicrovectorsize;`
- Line 12943: `static const int  m_colparam0;`
- Line 12944: `static const int  m_colparam1;`
- Line 12945: `static const int  m_colparam2;`
- Line 12946: `static const int  m_colparam3;`
- Line 12947: `static const int  m_colscnt;`
- Line 12948: `static const int  m_opend;`
- Line 12949: `static const int  m_opcomplexreffft;`
- Line 12950: `static const int  m_opbluesteinsfft;`
- Line 12951: `static const int  m_opcomplexcodeletfft;`
- Line 12952: `static const int  m_opcomplexcodelettwfft;`
- Line 12953: `static const int  m_opradersfft;`
- Line 12954: `static const int  m_opcomplextranspose;`
- Line 12955: `static const int  m_opcomplexfftfactors;`
- Line 12956: `static const int  m_opstart;`
- Line 12957: `static const int  m_opjmp;`
- Line 12958: `static const int  m_opparallelcall;`
- Line 12959: `static const int  m_MaxRadix;`
- Line 12960: `static const int  m_updatetw;`
- Line 12961: `static const int  m_recursivethreshold;`
- Line 12962: `static const int  m_raderthreshold;`
- Line 12963: `static const int  m_ftbasecodeletrecommended;`
- Line 12964: `static const double m_ftbaseinefficiencyfactor;`
- Line 12965: `static const int  m_ftbasemaxsmoothfactor;`
- Line 12967: `static void       FtComplexFFTPlan(int n,int k,CFtPlan &plan);`
- Line 12968: `static void       FtApplyPlan(CFtPlan &plan,double &a[],int offsa,int repcnt);`
- Line 12969: `static void       FtApplyPlan(CFtPlan &plan,CRowDouble &a,int offsa,int repcnt);`
- Line 12971: `static void       FtBaseFactorize(const int n,const int tasktype,int &n1,int &n2);`
- Line 12972: `static bool       FtBaseIsSmooth(int n);`
- Line 12973: `static int        FtBaseFindSmooth(const int n);`
- Line 12974: `static int        FtBaseFindSmoothEven(const int n);`
- Line 12975: `static double     FtBaseGetFlopEstimate(const int n);`
- Line 12978: `static void       FtDetermineSpaceRequirements(int n,int &precrsize,int &precisize);`
- Line 12979: `static void       FtComplexFFTPlanRec(int n,int k,bool childplan,bool topmostplan,int &rowptr,int &bluesteinsize,int &precrptr,int &preciptr,CFtPlan &plan);`
- Line 12980: `static void       FtPushEntry(CFtPlan &plan,int &rowptr,int etype,int eopcnt,int eopsize,int emcvsize,int eparam0);`
- Line 12981: `static void       FtPushEntry2(CFtPlan &plan,int &rowptr,int etype,int eopcnt,int eopsize,int emcvsize,int eparam0,int eparam1);`
- Line 12982: `static void       FtPushEntry4(CFtPlan &plan,int &rowptr,int etype,int eopcnt,int eopsize,int emcvsize,int eparam0,int eparam1,int eparam2,int eparam3);`
- Line 12983: `static void       FtApplySubPlan(CFtPlan &plan,int subplan,CRowDouble &a,int abase,int aoffset,CRowDouble &buf,int repcnt);`
- Line 12984: `static void       FtApplyComplexRefFFT(CRowDouble &a,int offs,int operandscnt,int operandsize,int microvectorsize,CRowDouble &buf);`
- Line 12985: `static void       FtApplyComplexCodeLetFFT(CRowDouble &a,int offs,int operandscnt,int operandsize,int microvectorsize);`
- Line 12986: `static void       FtApplyComplexCodeLetTwFFT(CRowDouble &a,int offs,int operandscnt,int operandsize,int microvectorsize);`
- Line 12987: `static void       FtPrecomputeBluesteinsFFT(int n,int m,CRowDouble &precr,int offs);`
- Line 12988: `static void       FtBluesteinsFFT(CFtPlan &plan,CRowDouble &a,int abase,int aoffset,int operandscnt,int n,int m,int precoffs,int subplan,CRowDouble &bufa,CRowDouble &bufb,CRowDouble &bufc,CRowDouble &bufd);`
- Line 12989: `static void       FtPrecomputeRadersFFT(int n,int rq,int riq,CRowDouble &precr,int offs);`
- Line 12990: `static void       FtRadersFFT(CFtPlan &plan,CRowDouble &a,int abase,int aoffset,int operandscnt,int n,int subplan,int rq,int riq,int precoffs,CRowDouble &buf);`
- Line 12991: `static void       FtFactorize(int n,bool IsRoot,int &n1,int &n2);`
- Line 12992: `static int        FtOptimisticEstimate(int n);`
- Line 12993: `static void       FFtTwCalc(CRowDouble &a,const int aoffset,const int n1,const int n2);`
- Line 12994: `static void       InternalComplexLinTranspose(CRowDouble &a,const int m,const int n,const int astart,CRowDouble &buf);`
- Line 12995: `static void       InternalRealLinTranspose(CRowDouble &a,const int m,const int n,const int astart,CRowDouble &buf);`
- Line 12996: `static void       FFtICLTRec(CRowDouble &a,const int astart,const int astride,CRowDouble &b,const int bstart,const int bstride,const int m,const int n);`
- Line 12997: `static void       FFtIRLTRec(CRowDouble &a,const int astart,const int astride,CRowDouble &b,const int bstart,const int bstride,const int m,const int n);`
- Line 12998: `static void       FtBaseFindSmoothRec(const int n,const int seed,const int leastfactor,int &best);`
- Line 15489: `static double     NULog1p(const double x);`
- Line 15490: `static double     NUExp1m(const double x);`
- Line 15491: `static double     NUCos1m(const double x);`
- Line 15581: `static void       FindPrimitiveRootAndInverse(int n,int &proot,int &invproot);`
- Line 15584: `static bool       IsPrime(int n);`
- Line 15585: `static int        ModMul(int a,int b,int n);`
- Line 15586: `static int        ModExp(int a,int b,int n);`
- Line 15867: `static void       HPCPrepareChunkedGradient(CRowDouble &weights,int wcount,int NTotal,int NIn,int NOut,CMLPBuffers &buf);`
- Line 15868: `static void       HPCFinalizeChunkedGradient(CMLPBuffers &buf,CRowDouble &grad);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/optimization.mqh

### State tracking

- Line 474: `static void       OptGuardInitInternal(COptGuardReport &rep,int n,int k);`
- Line 475: `static void       OptGuardExportReport(COptGuardReport &srcrep,int n,int k,bool badgradhasxj,COptGuardReport &dstrep);`
- Line 476: `static void       SmoothnessMonitorExportC1Test0Report(COptGuardNonC1Test0Report &srcrep,CRowDouble &s,COptGuardNonC1Test0Report &dstrep);`
- Line 477: `static void       SmoothnessMonitorExportC1Test1Report(COptGuardNonC1Test1Report &srcrep,CRowDouble &s,COptGuardNonC1Test1Report &dstrep);`
- Line 478: `static bool       OptGuardAllClear(COptGuardReport &rep);`
- Line 909: `static const double m_ognoiselevelf;`
- Line 910: `static const double m_ognoiselevelg;`
- Line 911: `static const double m_ogminrating0;`
- Line 912: `static const double m_ogminrating1;`
- Line 914: `static void       CheckBcViolation(bool &HasBndL[],CRowDouble &bndl,bool &HasBndU[],CRowDouble &bndu,CRowDouble &x,int n,CRowDouble &s,bool nonunits,double &bcerr,int &bcidx);`
- Line 915: `static void       CheckLcViolation(CMatrixDouble &cleic,CRowInt &lcsrcidx,int nec,int nic,CRowDouble &x,int n,double &lcerr,int &lcidx);`
- Line 916: `static void       CheckNLcViolation(CRowDouble &fi,int ng,int nh,double &nlcerr,int &nlcidx);`
- Line 917: `static void       UnScaleAndCheckNLcViolation(CRowDouble &fi,CRowDouble &fscales,int ng,int nh,double &nlcerr,int &nlcidx);`
- Line 918: `static void       TrimPrepare(double f,double &threshold);`
- Line 919: `static void       TrimFunction(double &f,double &g[],const int n,const double threshold);`
- Line 920: `static void       TrimFunction(double &f,CRowDouble &g,const int n,const double threshold);`
- Line 921: `static bool       EnforceBoundaryConstraints(CRowDouble &x,CRowDouble &bl,bool &havebl[],CRowDouble &bu,bool &havebu[],int nmain,int nslack);`
- Line 922: `static void       ProjectGradientIntoBC(CRowDouble &x,CRowDouble &g,CRowDouble &bl,bool &havebl[],CRowDouble &bu,bool &havebu[],int nmain,int nslack);`
- Line 923: `static void       CalculateStepBound(CRowDouble &x,CRowDouble &d,double alpha,CRowDouble &bndl,bool &havebndl[],CRowDouble &bndu,bool &havebndu[],int nmain,int nslack,int &variabletofreeze,double &valuetofreeze,double &maxsteplen);`
- Line 924: `static int        PostProcessBoundedStep(CRowDouble &x,CRowDouble &xprev,CRowDouble &bndl,bool &havebndl[],CRowDouble &bndu,bool &havebndu[],int nmain,int nslack,int variabletofreeze,double valuetofreeze,double steptaken,double maxsteplen);`
- Line 925: `static void       FilterDirection(CRowDouble &d,CRowDouble &x,CRowDouble &bndl,bool &havebndl[],CRowDouble &bndu,bool &havebndu[],CRowDouble &s,int nmain,int nslack,double droptol);`
- Line 926: `static int        NumberOfChangedConstraints(CRowDouble &x,CRowDouble &xprev,CRowDouble &bndl,bool &havebndl[],CRowDouble &bndu,bool &havebndu[],int nmain,int nslack);`
- Line 927: `static bool       FindFeasiblePoint(CRowDouble &x,CRowDouble &bndl,bool &havebndl[],CRowDouble &bndu,bool &havebndu[],int nmain,int nslack,CMatrixDouble &ce,int k,double epsi,int &qpits,int &gpaits);`
- Line 928: `static bool       DerivativeCheck(double f0,double df0,double f1,double df1,double f,double df,double width);`
- Line 929: `static void       EstimateParabolicModel(double absasum,double absasum2,double mx,double mb,double md,double d1,double d2,int &d1est,int &d2est);`
- Line 930: `static void       InexactLBFGSPreconditioner(CRowDouble &s,int n,CRowDouble &d,CRowDouble &c,CMatrixDouble &w,int k,CPrecBufLBFGS &buf);`
- Line 931: `static void       PrepareLowRankPreconditioner(CRowDouble &d,CRowDouble &c,CMatrixDouble &w,int n,int k,CPrecBufLowRank &buf);`
- Line 932: `static void       ApplyLowRankPreconditioner(CRowDouble &s,CPrecBufLowRank &buf);`
- Line 933: `static void       SmoothnessMonitorInit(CSmoothnessMonitor &monitor,CRowDouble &s,int n,int k,bool checksmoothness);`
- Line 934: `static void       SmoothnessMonitorStartLineSearch(CSmoothnessMonitor &monitor,CRowDouble &x,CRowDouble &fi,CMatrixDouble &jac);`
- Line 935: `static void       SmoothnessMonitorStartLineSearch1u(CSmoothnessMonitor &monitor,CRowDouble &s,CRowDouble &invs,CRowDouble &x,double f0,CRowDouble &j0);`
- Line 936: `static void       SmoothnessMonitorEnqueuePoint(CSmoothnessMonitor &monitor,CRowDouble &d,double stp,CRowDouble &x,CRowDouble &fi,CMatrixDouble &jac);`
- Line 937: `static void       SmoothnessMonitorEnqueuePoint1u(CSmoothnessMonitor &monitor,CRowDouble &s,CRowDouble &invs,CRowDouble &d,double stp,CRowDouble &x,double f0,CRowDouble &j0);`
- Line 938: `static void       SmoothnessMonitorFinalizeLineSearch(CSmoothnessMonitor &monitor);`
- Line 939: `static void       SmoothnessMonitorStartProbing(CSmoothnessMonitor &monitor,double stpmax,int nvalues,double stepscale);`
- Line 940: `static bool       SmoothnessMonitorProbe(CSmoothnessMonitor &monitor);`
- Line 941: `static void       SmoothnessMonitorTraceProbingResults(CSmoothnessMonitor &monitor);`
- Line 942: `static void       SmoothnessMonitorTraceStatus(CSmoothnessMonitor &monitor,bool callersuggeststrace);`
- Line 943: `static void       SmoothnessMonitorExportReport(CSmoothnessMonitor &monitor,COptGuardReport &rep);`
- Line 944: `static bool       SmoothnessMonitorCheckGradientATX0(CSmoothnessMonitor &monitor,CRowDouble &unscaledx0,CRowDouble &s,CRowDouble &bndl,CRowDouble &bndu,bool hasboxconstraints,double teststep);`
- Line 947: `static double     FeasibilityError(CMatrixDouble &ce,CRowDouble &x,int nmain,int nslack,int k,CRowDouble &m_tmp0);`
- Line 948: `static void       FeasibilityErrorGrad(CMatrixDouble &ce,CRowDouble &x,int nmain,int nslack,int k,double &err,CRowDouble &grad,CRowDouble &m_tmp0);`
- Line 949: `static void       TestC0Continuity(double f0,double f1,double f2,double f3,double noise0,double noise1,double noise2,double noise3,double delta0,double delta1,double delta2,bool applyspecialcorrection,double &rating,double &lipschitz);`
- Line 950: `static void       C1ContinuityTest0(CSmoothnessMonitor &monitor,int funcidx,int stpidx,int sortedcnt);`
- Line 951: `static void       C1ContinuityTest1(CSmoothnessMonitor &monitor,int funcidx,int stpidx,int sortedcnt);`
- Line 4419: `static const int  m_rscountdownlen;`
- Line 4420: `static const double m_gtol;`
- Line 4423: `static void       MinCGCreate(const int n,double &x[],CMinCGState &State);`
- Line 4424: `static void       MinCGCreate(const int n,CRowDouble &x,CMinCGState &State);`
- Line 4425: `static void       MinCGCreateF(const int n,double &x[],const double diffstep,CMinCGState &State);`
- Line 4426: `static void       MinCGCreateF(const int n,CRowDouble &x,const double diffstep,CMinCGState &State);`
- Line 4427: `static void       MinCGSetCond(CMinCGState &State,const double epsg,const double epsf,double epsx,const int m_maxits);`
- Line 4428: `static void       MinCGSetScale(CMinCGState &State,double &s[]);`
- Line 4429: `static void       MinCGSetScale(CMinCGState &State,CRowDouble &s);`
- Line 4430: `static void       MinCGSetXRep(CMinCGState &State,const bool needxrep);`
- Line 4431: `static void       MinCGSetDRep(CMinCGState &State,const bool needdrep);`
- Line 4432: `static void       MinCGSetCGType(CMinCGState &State,int cgtype);`
- Line 4433: `static void       MinCGSetStpMax(CMinCGState &State,const double stpmax);`
- Line 4434: `static void       MinCGSuggestStep(CMinCGState &State,const double stp);`
- Line 4435: `static double     MinCGLastGoodStep(CMinCGState &State);`
- Line 4436: `static void       MinCGSetPrecDefault(CMinCGState &State);`
- Line 4437: `static void       MinCGSetPrecDiag(CMinCGState &State,double &d[]);`
- Line 4438: `static void       MinCGSetPrecDiag(CMinCGState &State,CRowDouble &d);`
- Line 4439: `static void       MinCGSetPrecScale(CMinCGState &State);`
- Line 4440: `static void       MinCGOptGuardGradient(CMinCGState &State,double teststep);`
- Line 4441: `static void       MinCGOptGuardSmoothness(CMinCGState &State,int level);`
- Line 4442: `static void       MinCGOptGuardResults(CMinCGState &State,COptGuardReport &rep);`
- Line 4443: `static void       MinCGOptGuardNonC1Test0Results(CMinCGState &State,COptGuardNonC1Test0Report &strrep,COptGuardNonC1Test0Report &lngrep);`
- Line 4444: `static void       MinCGOptGuardNonC1Test1Results(CMinCGState &State,COptGuardNonC1Test1Report &strrep,COptGuardNonC1Test1Report &lngrep);`
- Line 4445: `static void       MinCGResults(CMinCGState &State,double &x[],CMinCGReport &rep);`
- Line 4446: `static void       MinCGResults(CMinCGState &State,CRowDouble &x,CMinCGReport &rep);`
- Line 4447: `static void       MinCGResultsBuf(CMinCGState &State,double &x[],CMinCGReport &rep);`
- Line 4448: `static void       MinCGResultsBuf(CMinCGState &State,CRowDouble &x,CMinCGReport &rep);`
- Line 4449: `static void       MinCGRestartFrom(CMinCGState &State,double &x[]);`
- Line 4450: `static void       MinCGRestartFrom(CMinCGState &State,CRowDouble &x);`
- Line 4451: `static void       MinCGRequestTermination(CMinCGState &State);`
- Line 4452: `static void       MinCGSetPrecDiagFast(CMinCGState &State,double &d[]);`
- Line 4453: `static void       MinCGSetPrecDiagFast(CMinCGState &State,CRowDouble &d);`
- Line 4454: `static void       MinCGSetPrecLowRankFast(CMinCGState &State,double &d1[],double &c[],CMatrixDouble &v,const int vcnt);`
- Line 4455: `static void       MinCGSetPrecLowRankFast(CMinCGState &State,CRowDouble &d1,CRowDouble &c,CMatrixDouble &v,const int vcnt);`
- Line 4456: `static void       MinCGSetPrecVarPart(CMinCGState &State,double &d2[]);`
- Line 4457: `static void       MinCGSetPrecVarPart(CMinCGState &State,CRowDouble &d2);`
- Line 4458: `static bool       MinCGIteration(CMinCGState &State);`
- Line 4461: `static void       ClearRequestFields(CMinCGState &State);`
- Line 4462: `static void       PreconditionedMultiply(CMinCGState &State,CRowDouble &x,CRowDouble &work0,CRowDouble &work1);`
- Line 4463: `static double     PreconditionedMultiply2(CMinCGState &State,CRowDouble &x,CRowDouble &y,CRowDouble &work0,CRowDouble &work1);`
- Line 4464: `static void       MinCGInitInternal(const int n,const double diffstep,CMinCGState &State);`
- Line 6414: `static void       SNNLSInit(int nsmax,int ndmax,int nrmax,CSNNLSSolver &s);`
- Line 6415: `static void       SNNLSSetProblem(CSNNLSSolver &s,CMatrixDouble &a,CRowDouble &b,int ns,int nd,int nr);`
- Line 6416: `static void       SNNLSDropNNC(CSNNLSSolver &s,int idx);`
- Line 6417: `static void       SNNLSSolve(CSNNLSSolver &s,CRowDouble &x);`
- Line 6420: `static void       FuncGradU(CSNNLSSolver &s,CRowDouble &x,CRowDouble &r,CRowDouble &g,double &f);`
- Line 6421: `static void       Func(CSNNLSSolver &s,CRowDouble &x,double &f);`
- Line 6422: `static void       TRDPrepare(CSNNLSSolver &s,CRowDouble &x,CRowDouble &diag,double lambdav,CRowDouble &trdd,CMatrixDouble &trda,CRowDouble &m_tmp0,CRowDouble &m_tmp1,CRowDouble &tmp2,CMatrixDouble &tmplq);`
- Line 6423: `static void       TRDSolve(CRowDouble &trdd,CMatrixDouble &trda,int ns,int nd,CRowDouble &d);`
- Line 6424: `static void       TRDFixVariable(CRowDouble &trdd,CMatrixDouble &trda,int ns,int nd,int idx,CRowDouble &tmp);`
- Line 7319: `static const int m_maxbasisage ;`
- Line 7320: `static const double m_maxbasisdecay;`
- Line 7321: `static const double m_minnormseparation;`
- Line 7323: `static void       SASInit(int n,CSActiveSet &s);`
- Line 7324: `static void       SASSetScale(CSActiveSet &State,CRowDouble &s);`
- Line 7325: `static void       SASSetPrecDiag(CSActiveSet &State,CRowDouble &d);`
- Line 7326: `static void       SASSetBC(CSActiveSet &State,CRowDouble &bndl,CRowDouble &bndu);`
- Line 7327: `static void       SASSetLC(CSActiveSet &State,CMatrixDouble &c,CRowInt &ct,int k);`
- Line 7328: `static void       SASSetLCX(CSActiveSet &State,CMatrixDouble &cleic,int nec,int nic);`
- Line 7329: `static bool       SASStartOptimization(CSActiveSet &State,CRowDouble &x);`
- Line 7330: `static void       SASExploreDirection(CSActiveSet &State,CRowDouble &d,double &stpmax,int &cidx,double &vval);`
- Line 7331: `static int        SASMoveTo(CSActiveSet &State,CRowDouble &xn,bool needact,int cidx,double cval);`
- Line 7332: `static void       SASImmediateActivation(CSActiveSet &State,int cidx,double cval);`
- Line 7333: `static void       SASConstrainedDescent(CSActiveSet &State,CRowDouble &g,CRowDouble &d);`
- Line 7334: `static void       SASConstrainedDescentPrec(CSActiveSet &State,CRowDouble &g,CRowDouble &d);`
- Line 7335: `static void       SASConstrainedDirection(CSActiveSet &State,CRowDouble &d);`
- Line 7336: `static void       SASConstrainedDirectionPrec(CSActiveSet &State,CRowDouble &d);`
- Line 7337: `static void       SASCorrection(CSActiveSet &State,CRowDouble &x,double &penalty);`
- Line 7338: `static double     SASActiveLCPenalty1(CSActiveSet &State,CRowDouble &x);`
- Line 7339: `static double     SASScaledConstrainedNorm(CSActiveSet &State,CRowDouble &d);`
- Line 7340: `static void       SASStopOptimization(CSActiveSet &State);`
- Line 7341: `static void       SASReactivateConstraints(CSActiveSet &State,CRowDouble &gc);`
- Line 7342: `static void       SASReactivateConstraintsPrec(CSActiveSet &State,CRowDouble &gc);`
- Line 7343: `static void       SASRebuildBasis(CSActiveSet &State);`
- Line 7344: `static void       SASAppendToBasis(CSActiveSet &State,bool &newentries[]);`
- Line 7347: `static void       ConstrainedDescent(CSActiveSet &State,CRowDouble &g,CRowDouble &h,CMatrixDouble &ha,bool normalize,CRowDouble &d);`
- Line 7348: `static void       ReactivateConstraints(CSActiveSet &State,CRowDouble &gc,CRowDouble &h);`
- Line 9971: `static const double m_maxnonmonotoniclen;`
- Line 9972: `static const double m_gtol;`
- Line 9973: `static const double m_initialdecay;`
- Line 9974: `static const double m_mindecay;`
- Line 9975: `static const double m_decaycorrection;`
- Line 9976: `static const double m_penaltyfactor;`
- Line 9979: `static void       MinBLEICCreate(const int n,double &x[],CMinBLEICState &State);`
- Line 9980: `static void       MinBLEICCreate(const int n,CRowDouble &x,CMinBLEICState &State);`
- Line 9981: `static void       MinBLEICCreateF(const int n,double &x[],const double diffstep,CMinBLEICState &State);`
- Line 9982: `static void       MinBLEICCreateF(const int n,CRowDouble &x,const double diffstep,CMinBLEICState &State);`
- Line 9983: `static void       MinBLEICSetBC(CMinBLEICState &State,double &bndl[],double &bndu[]);`
- Line 9984: `static void       MinBLEICSetBC(CMinBLEICState &State,CRowDouble &bndl,CRowDouble &bndu);`
- Line 9985: `static void       MinBLEICSetLC(CMinBLEICState &State,CMatrixDouble &c,int &ct[],const int k);`
- Line 9986: `static void       MinBLEICSetLC(CMinBLEICState &State,CMatrixDouble &c,CRowInt &ct,const int k);`
- Line 9987: `static void       MinBLEICSetInnerCond(CMinBLEICState &State,const double epsg,const double epsf,const double epsx);`
- Line 9988: `static void       MinBLEICSetOuterCond(CMinBLEICState &State,const double epsx,const double epsi);`
- Line 9989: `static void       MinBLEICSetCond(CMinBLEICState &State,double epsg,double epsf,double epsx,int m_maxits);`
- Line 9990: `static void       MinBLEICSetScale(CMinBLEICState &State,double &s[]);`
- Line 9991: `static void       MinBLEICSetScale(CMinBLEICState &State,CRowDouble &s);`
- Line 9992: `static void       MinBLEICSetPrecDefault(CMinBLEICState &State);`
- Line 9993: `static void       MinBLEICSetPrecDiag(CMinBLEICState &State,double &d[]);`
- Line 9994: `static void       MinBLEICSetPrecDiag(CMinBLEICState &State,CRowDouble &d);`
- Line 9995: `static void       MinBLEICSetPrecScale(CMinBLEICState &State);`
- Line 9996: `static void       MinBLEICSetMaxIts(CMinBLEICState &State,const int m_maxits);`
- Line 9997: `static void       MinBLEICSetXRep(CMinBLEICState &State,const bool needxrep);`
- Line 9998: `static void       MinBLEICSetDRep(CMinBLEICState &State,bool needdrep);`
- Line 9999: `static void       MinBLEICSetStpMax(CMinBLEICState &State,const double stpmax);`
- Line 10000: `static void       MinBLEICOptGuardGradient(CMinBLEICState &State,double &teststep);`
- Line 10001: `static void       MinBLEICOptGuardSmoothness(CMinBLEICState &State,int level);`
- Line 10002: `static void       MinBLEICOptGuardResults(CMinBLEICState &State,COptGuardReport &rep);`
- Line 10003: `static void       MinBLEICOptGuardNonC1Test0Results(CMinBLEICState &State,COptGuardNonC1Test0Report &strrep,COptGuardNonC1Test0Report &lngrep);`
- Line 10004: `static void       MinBLEICOptGuardNonC1Test1Results(CMinBLEICState &State,COptGuardNonC1Test1Report &strrep,COptGuardNonC1Test1Report &lngrep);`
- Line 10005: `static void       MinBLEICResults(CMinBLEICState &State,double &x[],CMinBLEICReport &rep);`
- Line 10006: `static void       MinBLEICResults(CMinBLEICState &State,CRowDouble &x,CMinBLEICReport &rep);`
- Line 10007: `static void       MinBLEICResultsBuf(CMinBLEICState &State,double &x[],CMinBLEICReport &rep);`
- Line 10008: `static void       MinBLEICResultsBuf(CMinBLEICState &State,CRowDouble &x,CMinBLEICReport &rep);`
- Line 10009: `static void       MinBLEICRestartFrom(CMinBLEICState &State,double &x[]);`
- Line 10010: `static void       MinBLEICRestartFrom(CMinBLEICState &State,CRowDouble &x);`
- Line 10011: `static void       MinBLEICRequestTermination(CMinBLEICState &State);`
- Line 10012: `static void       MinBLEICEmergencyTermination(CMinBLEICState &State);`
- Line 10013: `static bool       MinBLEICIteration(CMinBLEICState &State);`
- Line 10016: `static void       ClearRequestFields(CMinBLEICState &State);`
- Line 10017: `static void       MinBLEICInitInternal(const int n,CRowDouble &x,const double diffstep,CMinBLEICState &State);`
- Line 10018: `static void       UpdateEstimateOfGoodStep(double &estimate,double newstep);`
- Line 12568: `static const double m_gtol;`
- Line 12570: `static void       MinLBFGSCreate(const int n,const int m,double &x[],CMinLBFGSState &State);`
- Line 12571: `static void       MinLBFGSCreate(const int n,const int m,CRowDouble &x,CMinLBFGSState &State);`
- Line 12572: `static void       MinLBFGSCreateF(const int n,const int m,double &x[],const double diffstep,CMinLBFGSState &State);`
- Line 12573: `static void       MinLBFGSSetCond(CMinLBFGSState &State,const double epsg,const double epsf,double epsx,const int m_maxits);`
- Line 12574: `static void       MinLBFGSSetXRep(CMinLBFGSState &State,const bool needxrep);`
- Line 12575: `static void       MinLBFGSSetStpMax(CMinLBFGSState &State,const double stpmax);`
- Line 12576: `static void       MinLBFGSSetScale(CMinLBFGSState &State,double &s[]);`
- Line 12577: `static void       MinLBFGSCreateX(const int n,const int m,double &x[],int flags,const double diffstep,CMinLBFGSState &State);`
- Line 12578: `static void       MinLBFGSCreateX(const int n,const int m,CRowDouble &x,int flags,const double diffstep,CMinLBFGSState &State);`
- Line 12579: `static void       MinLBFGSSetPrecDefault(CMinLBFGSState &State);`
- Line 12580: `static void       MinLBFGSSetPrecCholesky(CMinLBFGSState &State,CMatrixDouble &p,const bool IsUpper);`
- Line 12581: `static void       MinLBFGSSetPrecDiag(CMinLBFGSState &State,double &d[]);`
- Line 12582: `static void       MinLBFGSSetPrecScale(CMinLBFGSState &State);`
- Line 12583: `static void       MinLBFGSSetPrecRankKLBFGSFast(CMinLBFGSState &State,CRowDouble &d,CRowDouble &c,CMatrixDouble &w,int cnt);`
- Line 12584: `static void       MinLBFGSSetPrecLowRankExact(CMinLBFGSState &State,CRowDouble &d,CRowDouble &c,CMatrixDouble &w,int cnt);`
- Line 12585: `static void       MinLBFGSResults(CMinLBFGSState &State,double &x[],CMinLBFGSReport &rep);`
- Line 12586: `static void       MinLBFGSResults(CMinLBFGSState &State,CRowDouble &x,CMinLBFGSReport &rep);`
- Line 12587: `static void       MinLBFGSResultsBuf(CMinLBFGSState &State,double &x[],CMinLBFGSReport &rep);`
- Line 12588: `static void       MinLBFGSResultsBuf(CMinLBFGSState &State,CRowDouble &x,CMinLBFGSReport &rep);`
- Line 12589: `static void       MinLBFGSRestartFrom(CMinLBFGSState &State,double &x[]);`
- Line 12590: `static void       MinLBFGSRestartFrom(CMinLBFGSState &State,CRowDouble &x);`
- Line 12591: `static void       MinLBFGSRequestTermination(CMinLBFGSState &State);`
- Line 12593: `static bool       MinLBFGSIteration(CMinLBFGSState &State);`
- Line 12596: `static void       ClearRequestFields(CMinLBFGSState &State);`
- Line 14224: `static const double m_muquasidense;`
- Line 14225: `static const int  m_maxipmits;`
- Line 14226: `static const double m_initslackval;`
- Line 14227: `static const double m_steplengthdecay;`
- Line 14228: `static const double m_stagnationdelta;`
- Line 14229: `static const double m_primalinfeasible1;`
- Line 14230: `static const double m_dualinfeasible1;`
- Line 14231: `static const double m_bigy;`
- Line 14232: `static const double m_ygrowth;`
- Line 14233: `static const int  m_itersfortoostringentcond;`
- Line 14234: `static const int  m_minitersbeforedroppingbounds;`
- Line 14235: `static const int  m_minitersbeforeinfeasible;`
- Line 14236: `static const int  m_minitersbeforestagnation;`
- Line 14237: `static const int  m_minitersbeforeeworststagnation;`
- Line 14238: `static const int  m_primalstagnationlen;`
- Line 14239: `static const int  m_dualstagnationlen;`
- Line 14240: `static const double m_bigconstrxtol;`
- Line 14241: `static const double m_bigconstrmag;`
- Line 14242: `static const double m_minitersbeforesafeguards;`
- Line 14243: `static const double m_badsteplength;`
- Line 14245: `static void       VIPMInitDense(CVIPMState &State,CRowDouble &s,CRowDouble &xorigin,int n);`
- Line 14246: `static void       VIPMInitDenseWithSlacks(CVIPMState &State,CRowDouble &s,CRowDouble &xorigin,int nmain,int n);`
- Line 14247: `static void       VIPMInitSparse(CVIPMState &State,CRowDouble &s,CRowDouble &xorigin,int n);`
- Line 14248: `static void       VIPMSetQuadraticLinear(CVIPMState &State,CMatrixDouble &denseh,CSparseMatrix &sparseh,int hkind,bool IsUpper,CRowDouble &c);`
- Line 14249: `static void       VIPMSetConstraints(CVIPMState &State,CRowDouble &bndl,CRowDouble &bndu,CSparseMatrix &sparsea,int msparse,CMatrixDouble &densea,int mdense,CRowDouble &cl,CRowDouble &cu);`
- Line 14250: `static void       VIPMSetCond(CVIPMState &State,double epsp,double epsd,double epsgap);`
- Line 14251: `static void       VIPMOptimize(CVIPMState &State,bool dropbigbounds,CRowDouble &xs,CRowDouble &lagbc,CRowDouble &laglc,int &terminationtype);`
- Line 14254: `static void       VARSInitByZero(CVIPMVars &vstate,int n,int m);`
- Line 14255: `static void       VARSInitFrom(CVIPMVars &vstate,CVIPMVars &vsrc);`
- Line 14256: `static void       VarsAddStep(CVIPMVars &vstate,CVIPMVars &vdir,double stpp,double stpd);`
- Line 14257: `static double     VarsComputeComplementarityGap(CVIPMVars &vstate);`
- Line 14258: `static double     VARSComputeMu(CVIPMState &State,CVIPMVars &vstate);`
- Line 14259: `static void       ReducedSystemInit(CVIPMReducedSparseSystem &s,CVIPMState &solver);`
- Line 14260: `static bool       ReducedSystemFactorizeWithAddEnd(CVIPMReducedSparseSystem &s,CRowDouble &d,double modeps,double badchol,double &sumsq,double &errsq);`
- Line 14261: `static void       ReducedSystemSolve(CVIPMReducedSparseSystem &s,CRowDouble &b);`
- Line 14262: `static void       VIPMInit(CVIPMState &State,CRowDouble &s,CRowDouble &xorigin,int n,int nmain,int ftype);`
- Line 14263: `static double     VIPMTarget(CVIPMState &State,CRowDouble &x);`
- Line 14264: `static void       MultiplyGEAX(CVIPMState &State,double alpha,CRowDouble &x,int offsx,double beta,CRowDouble &y,int offsax);`
- Line 14265: `static void       MultiplyGEATX(CVIPMState &State,double alpha,CRowDouble &x,int offsx,double beta,CRowDouble &y,int offsy);`
- Line 14266: `static void       MultiplyHX(CVIPMState &State,CRowDouble &x,CRowDouble &hx);`
- Line 14267: `static void       VIPMMultiply(CVIPMState &State,CRowDouble &x,CRowDouble &y,CRowDouble &hx,CRowDouble &ax,CRowDouble &aty);`
- Line 14268: `static void       VIPMPowerUp(CVIPMState &State,double regfree);`
- Line 14269: `static bool       VIPMFactorize(CVIPMState &State,double alpha0,CRowDouble &d,double beta0,CRowDouble &e,double alpha11,double beta11,double modeps,double dampeps);`
- Line 14270: `static void       SolveReducedKKTSystem(CVIPMState &State,CRowDouble &deltaxy);`
- Line 14271: `static bool       VIPMPrecomputeNewtonFactorization(CVIPMState &State,CVIPMVars &v0,double regeps,double modeps,double dampeps,double dampfree);`
- Line 14272: `static void       SolveKKTSystem(CVIPMState &State,CVIPMRightHandSide &rhs,CVIPMVars &sol);`
- Line 14273: `static bool       VIPMComputeStepDirection(CVIPMState &State,CVIPMVars &v0,double muestimate,CVIPMVars &vdestimate,CVIPMVars &vdresult,double reg,bool isdampepslarge);`
- Line 14274: `static void       VIPMComputeStepLength(CVIPMState &State,CVIPMVars &v0,CVIPMVars &vs,double stepdecay,double &alphap,double &alphad);`
- Line 14275: `static void       VIPMPerformStep(CVIPMState &State,double alphap,double alphad);`
- Line 14276: `static void       ComputeErrors(CVIPMState &State,double &errp2,double &errd2,double &errpinf,double &errdinf,double &egap);`
- Line 14277: `static void       RunIntegrityChecks(CVIPMState &State,CVIPMVars &v0,CVIPMVars &vd,double alphap,double alphad);`
- Line 14278: `static void       TraceProgress(CVIPMState &State,double mu,double muaff,double sigma,double alphap,double alphad);`
- Line 14279: `static void       RHSCompute(CVIPMState &State,CVIPMVars &v0,double muestimate,CVIPMVars &direstimate,CVIPMRightHandSide &rhs,double reg);`
- Line 14280: `static void       RHSSubtract(CVIPMState &State,CVIPMRightHandSide &rhs,CVIPMVars &v0,CVIPMVars &vdcandidate,double reg);`
- Line 14281: `static double     RHSPrimal2(CVIPMRightHandSide &rhs);`
- Line 14282: `static double     RHSDual2(CVIPMRightHandSide &rhs);`
- Line 14283: `static double     RHSPrimalInf(CVIPMRightHandSide &rhs);`
- Line 14284: `static double     RHSDualInf(CVIPMRightHandSide &rhs);`
- Line 14285: `static double     RHSCompl2(CVIPMRightHandSide &rhs);`
- Line 14286: `static double     MinNZ(CRowDouble &x,int n);`
- Line 14287: `static double     MinProdNZ(CRowDouble &x,CRowDouble &y,int n);`
- Line 14288: `static double     MaxProdNZ(CRowDouble &x,CRowDouble &y,int n);`
- Line 18005: `static const int  m_newtonrefinementits;`
- Line 18007: `static void       CQMInit(int n,CConvexQuadraticModel &s);`
- Line 18008: `static void       CQMSetA(CConvexQuadraticModel &s,CMatrixDouble &a,bool IsUpper,double alpha);`
- Line 18009: `static void       CQMGetA(CConvexQuadraticModel &s,CMatrixDouble &a);`
- Line 18010: `static void       CQMRewriteDenseDiagonal(CConvexQuadraticModel &s,CRowDouble &z);`
- Line 18011: `static void       CQMSetD(CConvexQuadraticModel &s,CRowDouble &d,double tau);`
- Line 18012: `static void       CQMDropA(CConvexQuadraticModel &s);`
- Line 18013: `static void       CQMSetB(CConvexQuadraticModel &s,CRowDouble &b);`
- Line 18014: `static void       CQMSetQ(CConvexQuadraticModel &s,CMatrixDouble &q,CRowDouble &r,int k,double theta);`
- Line 18015: `static void       CQMSetActiveSet(CConvexQuadraticModel &s,CRowDouble &x,bool &activeset[]);`
- Line 18016: `static double     CQMEval(CConvexQuadraticModel &s,CRowDouble &x);`
- Line 18017: `static void       CQMEvalX(CConvexQuadraticModel &s,CRowDouble &x,double &r,double &noise);`
- Line 18018: `static void       CQMGradUnconstrained(CConvexQuadraticModel &s,CRowDouble &x,CRowDouble &g);`
- Line 18019: `static double     CQMXTADX2(CConvexQuadraticModel &s,CRowDouble &x,CRowDouble &tmp);`
- Line 18020: `static void       CQMADX(CConvexQuadraticModel &s,CRowDouble &x,CRowDouble &y);`
- Line 18021: `static bool       CQMConstrainedOptimum(CConvexQuadraticModel &s,CRowDouble &x);`
- Line 18022: `static void       CQMScaleVector(CConvexQuadraticModel &s,CRowDouble &x);`
- Line 18023: `static void       CQMGetDiagA(CConvexQuadraticModel &s,CRowDouble &x);`
- Line 18024: `static double     CQMDebugConstrainedEvalT(CConvexQuadraticModel &s,CRowDouble &x);`
- Line 18025: `static double     CQMDebugConstrainedEvalE(CConvexQuadraticModel &s,CRowDouble &x);`
- Line 18028: `static bool       CQMRebuild(CConvexQuadraticModel &s);`
- Line 18029: `static void       CQMSolveEA(CConvexQuadraticModel &s,CRowDouble &x,CRowDouble &tmp);`
- Line 19371: `static const int  m_quickqprestartcg;`
- Line 19372: `static const double m_regz;`
- Line 19374: `static void       QQPLoadDefaults(int n,CQQPSettings &s);`
- Line 19375: `static void       QQPCopySettings(CQQPSettings &src,CQQPSettings &dst);`
- Line 19376: `static void       QQPPreAllocateGrowDense(CQQPBuffers &sstate,int nexpected,int ngrowto);`
- Line 19377: `static void       QQPOptimize(CConvexQuadraticModel &cqmac,CSparseMatrix &sparseac,CMatrixDouble &denseac,int akind,bool IsUpper,CRowDouble &bc,CRowDouble &bndlc,CRowDouble &bnduc,CRowDouble &sc,CRowDouble &xoriginc,int nc,CQQPSettings &Settings,CQQPBuffers &sstate,CRowDouble &xs,int &terminationtype);`
- Line 19380: `static double     ProjectedTargetFunction(CQQPBuffers &sstate,CRowDouble &x,CRowDouble &d,double stp,CRowDouble &m_tmp0,CRowDouble &m_tmp1);`
- Line 19381: `static void       TargetGradient(CQQPBuffers &sstate,CRowDouble &x,CRowDouble &g);`
- Line 19382: `static void       QuadraticModel(CQQPBuffers &sstate,CRowDouble &x,CRowDouble &d,CRowDouble &g,double &d1,int &d1est,double &d2,int &d2est,CRowDouble &m_tmp0);`
- Line 19383: `static void       FindBestStepAndMove(CQQPBuffers &sstate,CSActiveSet &sas,CRowDouble &d,double stp,bool needact,int cidx,double cval,CRowDouble &addsteps,int addstepscnt,bool &activated[],CRowDouble &m_tmp0,CRowDouble &m_tmp1);`
- Line 19384: `static bool       CNewtonBuild(CQQPBuffers &sstate,int sparsesolver,int &ncholesky);`
- Line 19385: `static bool       CNewtonUpdate(CQQPBuffers &sstate,CQQPSettings &Settings,int &ncupdates);`
- Line 19386: `static bool       CNewtonStep(CQQPBuffers &sstate,CQQPSettings &Settings,CRowDouble &gc);`
- Line 21057: `static const double m_evictionlevel;`
- Line 21058: `static const double m_expansionratio;`
- Line 21060: `static void       QPDenseAULLoadDefaults(int nmain,CQPDenseAULSettings &s);`
- Line 21061: `static void       QPDenseAULOptimize(CConvexQuadraticModel &a,CSparseMatrix &sparsea,int akind,bool sparseaupper,CRowDouble &b,CRowDouble &bndl,CRowDouble &bndu,CRowDouble &s,CRowDouble &xorigin,int nn,CMatrixDouble &cleic,int dnec,int dnic,CSparseMatrix &scleic,int snec,int snic,bool renormlc,CQPDenseAULSettings &Settings,CQPDenseAULBuffers &State,CRowDouble &xs,CRowDouble &lagbc,CRowDouble &laglc,int &terminationtype);`
- Line 21064: `static void       GenerateExModel(CMatrixDouble &sclsfta,CRowDouble &sclsftb,int nmain,CRowDouble &sclsftbndl,bool &sclsfthasbndl[],CRowDouble &sclsftbndu,bool &sclsfthasbndu[],CMatrixDouble &sclsftcleic,int sclsftnec,int sclsftnic,CRowDouble &nulc,double rho,CMatrixDouble &exa,CRowDouble &exb,CRowDouble &exbndl,CRowDouble &exbndu,CMatrixDouble &tmp2);`
- Line 21065: `static void       GenerateExInitialPoint(CRowDouble &sclsftxc,int nmain,int nslack,CRowDouble &exxc);`
- Line 21066: `static void       UpdateLagrangeMultipliers(CMatrixDouble &sclsfta,CRowDouble &sclsftb,int nmain,CRowDouble &sclsftbndl,bool &sclsfthasbndl[],CRowDouble &sclsftbndu,bool &sclsfthasbndu[],CMatrixDouble &sclsftcleic,int sclsftnec,int sclsftnic,CRowDouble &exxc,CRowDouble &nulcest,CQPDenseAULBuffers &buffers);`
- Line 21067: `static void       ScaleShiftOriginalPproblem(CConvexQuadraticModel &a,CSparseMatrix &sparsea,int akind,bool sparseaupper,CRowDouble &b,CRowDouble &bndl,CRowDouble &bndu,CRowDouble &s,CRowDouble &xorigin,int nmain,CMatrixDouble &cleic,int dnec,int dnic,CSparseMatrix &scleic,int snec,int snic,bool renormlc,CQPDenseAULBuffers &State,CRowDouble &xs);`
- Line 21069: `static double     NormalizeQuadraticTerm(CMatrixDouble &a,CRowDouble &b,int n,CMatrixDouble &cleic,int nec,int nic,bool usecleic,CMatrixDouble &tmp2);`
- Line 21070: `static void       SelectInitialWorkingSet(CMatrixDouble &a,int nmain,CMatrixDouble &cleic,int nec,int nic,CRowDouble &m_tmp0,CMatrixDouble &tmp2,int &nicwork,bool &allowwseviction);`
- Line 22264: `static void       QPBLEICLoadDefaults(int nmain,CQPBLEICSettings &s);`
- Line 22265: `static void       QPBLEICCopySettings(CQPBLEICSettings &src,CQPBLEICSettings &dst);`
- Line 22266: `static void       QPBLEICOptimize(CConvexQuadraticModel &a,CSparseMatrix &sparsea,int akind,bool sparseaupper,double absasum,double absasum2,CRowDouble &b,CRowDouble &bndl,CRowDouble &bndu,CRowDouble &s,CRowDouble &xorigin,int n,CMatrixDouble &cleic,int nec,int nic,CQPBLEICSettings &Settings,CQPBLEICbuffers &sstate,bool &firstcall,CRowDouble &xs,int &terminationtype);`
- Line 22971: `static void       MinQPCreate(const int n,CMinQPState &State);`
- Line 22972: `static void       MinQPSetLinearTerm(CMinQPState &State,double &b[]);`
- Line 22973: `static void       MinQPSetLinearTerm(CMinQPState &State,CRowDouble &b);`
- Line 22974: `static void       MinQPSetQuadraticTerm(CMinQPState &State,CMatrixDouble &a,const bool IsUpper);`
- Line 22975: `static void       MinQPSetQuadraticTermSparse(CMinQPState &State,CSparseMatrix &a,bool IsUpper);`
- Line 22976: `static void       MinQPSetStartingPoint(CMinQPState &State,double &x[]);`
- Line 22977: `static void       MinQPSetStartingPoint(CMinQPState &State,CRowDouble &x);`
- Line 22978: `static void       MinQPSetOrigin(CMinQPState &State,double &xorigin[]);`
- Line 22979: `static void       MinQPSetOrigin(CMinQPState &State,CRowDouble &xorigin);`
- Line 22980: `static void       MinQPSetScale(CMinQPState &State,CRowDouble &s);`
- Line 22981: `static void       MinQPSetScaleAutoDiag(CMinQPState &State);`
- Line 22982: `static void       MinQPSetAlgoBLEIC(CMinQPState &State,double epsg,double epsf,double epsx,int m_maxits);`
- Line 22983: `static void       MinQPSetAlgoDenseAUL(CMinQPState &State,double epsx,double rho,int itscnt);`
- Line 22984: `static void       MinQPSetAlgoDenseIPM(CMinQPState &State,double eps);`
- Line 22985: `static void       MinQPSetAlgoSparseIPM(CMinQPState &State,double eps);`
- Line 22986: `static void       MinQPSetAlgoQuickQP(CMinQPState &State,double epsg,double epsf,double epsx,int maxouterits,bool usenewton);`
- Line 22987: `static void       MinQPSetAlgoCholesky(CMinQPState &State);`
- Line 22988: `static void       MinQPSetBC(CMinQPState &State,double &bndl[],double &bndu[]);`
- Line 22989: `static void       MinQPSetBC(CMinQPState &State,CRowDouble &bndl,CRowDouble &bndu);`
- Line 22990: `static void       MinQPSetBCAll(CMinQPState &State,double bndl,double bndu);`
- Line 22991: `static void       MinQPSetBCI(CMinQPState &State,int i,double bndl,double bndu);`
- Line 22992: `static void       MinQPSetLC(CMinQPState &State,CMatrixDouble &c,CRowInt &ct,int k);`
- Line 22993: `static void       MinQPSetLCSparse(CMinQPState &State,CSparseMatrix &c,CRowInt &ct,int k);`
- Line 22994: `static void       MinQPSetLCMixed(CMinQPState &State,CSparseMatrix &sparsec,CRowInt &sparsect,int sparsek,CMatrixDouble &densec,CRowInt &densect,int densek);`
- Line 22995: `static void       MinQPSetLCMixedLegacy(CMinQPState &State,CMatrixDouble &densec,CRowInt &densect,int densek,CSparseMatrix &sparsec,CRowInt &sparsect,int sparsek);`
- Line 22996: `static void       MinQPSetLC2Dense(CMinQPState &State,CMatrixDouble &a,CRowDouble &al,CRowDouble &au,int k);`
- Line 22997: `static void       MinQPSetLC2(CMinQPState &State,CSparseMatrix &a,CRowDouble &al,CRowDouble &au,int k);`
- Line 22998: `static void       MinQPSetLC2Mixed(CMinQPState &State,CSparseMatrix &sparsea,int ksparse,CMatrixDouble &densea,int kdense,CRowDouble &al,CRowDouble &au);`
- Line 22999: `static void       MinQPAddLC2Dense(CMinQPState &State,CRowDouble &a,double al,double au);`
- Line 23000: `static void       MinQPAddLC2(CMinQPState &State,CRowInt &idxa,CRowDouble &vala,int nnz,double al,double au);`
- Line 23001: `static void       MinQPAddLC2SparseFromDense(CMinQPState &State,CRowDouble &da,double al,double au);`
- Line 23002: `static void       MinQPOptimize(CMinQPState &State);`
- Line 23003: `static void       MinQPResults(CMinQPState &State,double &x[],CMinQPReport &rep);`
- Line 23004: `static void       MinQPResults(CMinQPState &State,CRowDouble &x,CMinQPReport &rep);`
- Line 23005: `static void       MinQPResultsBuf(CMinQPState &State,double &x[],CMinQPReport &rep);`
- Line 23006: `static void       MinQPResultsBuf(CMinQPState &State,CRowDouble &x,CMinQPReport &rep);`
- Line 23007: `static void       MinQPSetLinearTermFast(CMinQPState &State,double &b[]);`
- Line 23008: `static void       MinQPSetLinearTermFast(CMinQPState &State,CRowDouble &b);`
- Line 23009: `static void       MinQPSetQuadraticTermFast(CMinQPState &State,CMatrixDouble &a,const bool IsUpper,const double s);`
- Line 23010: `static void       MinQPRewriteDiagonal(CMinQPState &State,double &s[]);`
- Line 23011: `static void       MinQPRewriteDiagonal(CMinQPState &State,CRowDouble &s);`
- Line 23012: `static void       MinQPSetStartingPointFast(CMinQPState &State,double &x[]);`
- Line 23013: `static void       MinQPSetStartingPointFast(CMinQPState &State,CRowDouble &x);`
- Line 23014: `static void       MinQPSetOriginFast(CMinQPState &State,double &xorigin[]);`
- Line 23015: `static void       MinQPSetOriginFast(CMinQPState &State,CRowDouble &xorigin);`
- Line 26052: `static const double m_lambdaup;`
- Line 26053: `static const double m_lambdadown;`
- Line 26054: `static const double m_suspiciousnu;`
- Line 26055: `static const int  m_smallmodelage;`
- Line 26056: `static const int  m_additers;`
- Line 26058: `static void       MinLMCreateVJ(const int n,const int m,double &x[],CMinLMState &State);`
- Line 26059: `static void       MinLMCreateVJ(const int n,const int m,CRowDouble &x,CMinLMState &State);`
- Line 26060: `static void       MinLMCreateV(const int n,const int m,double &x[],const double diffstep,CMinLMState &State);`
- Line 26061: `static void       MinLMCreateV(const int n,const int m,CRowDouble &x,const double diffstep,CMinLMState &State);`
- Line 26062: `static void       MinLMCreateFGH(const int n,double &x[],CMinLMState &State);`
- Line 26063: `static void       MinLMCreateFGH(const int n,CRowDouble &x,CMinLMState &State);`
- Line 26064: `static void       MinLMSetCond(CMinLMState &State,double epsx,const int m_maxits);`
- Line 26065: `static void       MinLMSetXRep(CMinLMState &State,const bool needxrep);`
- Line 26066: `static void       MinLMSetStpMax(CMinLMState &State,const double stpmax);`
- Line 26067: `static void       MinLMSetScale(CMinLMState &State,double &s[]);`
- Line 26068: `static void       MinLMSetScale(CMinLMState &State,CRowDouble &s);`
- Line 26069: `static void       MinLMSetBC(CMinLMState &State,double &bndl[],double &bndu[]);`
- Line 26070: `static void       MinLMSetBC(CMinLMState &State,CRowDouble &bndl,CRowDouble &bndu);`
- Line 26071: `static void       MinLMSetLC(CMinLMState &State,CMatrixDouble &c,CRowInt &ct,int k);`
- Line 26072: `static void       MinLMSetAccType(CMinLMState &State,int acctype);`
- Line 26073: `static void       MinLMOptGuardGradient(CMinLMState &State,double teststep);`
- Line 26074: `static void       MinLMOptGuardResults(CMinLMState &State,COptGuardReport &rep);`
- Line 26075: `static void       MinLMResults(CMinLMState &State,double &x[],CMinLMReport &rep);`
- Line 26076: `static void       MinLMResults(CMinLMState &State,CRowDouble &x,CMinLMReport &rep);`
- Line 26077: `static void       MinLMResultsBuf(CMinLMState &State,double &x[],CMinLMReport &rep);`
- Line 26078: `static void       MinLMResultsBuf(CMinLMState &State,CRowDouble &x,CMinLMReport &rep);`
- Line 26079: `static void       MinLMRestartFrom(CMinLMState &State,double &x[]);`
- Line 26080: `static void       MinLMRestartFrom(CMinLMState &State,CRowDouble &x);`
- Line 26081: `static void       MinLMRequestTermination(CMinLMState &State);`
- Line 26082: `static void       MinLMCreateVGJ(const int n,const int m,double &x[],CMinLMState &State);`
- Line 26083: `static void       MinLMCreateVGJ(const int n,const int m,CRowDouble &x,CMinLMState &State);`
- Line 26084: `static void       MinLMCreateFGJ(const int n,const int m,double &x[],CMinLMState &State);`
- Line 26085: `static void       MinLMCreateFGJ(const int n,const int m,CRowDouble &x,CMinLMState &State);`
- Line 26086: `static void       MinLMCreateFJ(const int n,const int m,double &x[],CMinLMState &State);`
- Line 26087: `static void       MinLMCreateFJ(const int n,const int m,CRowDouble &x,CMinLMState &State);`
- Line 26088: `static bool       MinLMIteration(CMinLMState &State);`
- Line 26091: `static void       LMPRepare(const int n,const int m,bool havegrad,CMinLMState &State);`
- Line 26092: `static void       ClearRequestFields(CMinLMState &State);`
- Line 26093: `static bool       IncreaseLambda(double &lambdav,double &nu);`
- Line 26094: `static void       DecreaseLambda(double &lambdav,double &nu);`
- Line 26095: `static int        CheckDecrease(CMatrixDouble &quadraticmodel,CRowDouble &gbase,double fbase,int n,CRowDouble &deltax,double fnew,double &lambdav,double &nu);`
- Line 26096: `static bool       MinLMStepFinderInit(CMinLMStepFinder &State,int n,int m,int maxmodelage,bool hasfi,CRowDouble &xbase,CRowDouble &bndl,CRowDouble &bndu,CMatrixDouble &cleic,int nec,int nic,CRowDouble &s,double stpmax,double epsx);`
- Line 26097: `static void       MinLMStepFinderStart(CMinLMStepFinder &State,CMatrixDouble &quadraticmodel,CRowDouble &gbase,double fbase,CRowDouble &xbase,CRowDouble &fibase,int modelage);`
- Line 26098: `static bool       MinLMStepFinderIteration(CMinLMStepFinder &State,double &lambdav,double &nu,CRowDouble &xnew,CRowDouble &deltax,bool &deltaxready,CRowDouble &deltaf,bool &deltafready,int &iflag,double &fnew,int &ncholesky);`
- Line 29385: `static const int  m_n1;`
- Line 29386: `static const int  m_n2;`
- Line 29387: `static const double m_stpmin;`
- Line 29388: `static const double m_gtol;`
- Line 29389: `static const double m_gpaftol;`
- Line 29390: `static const double m_gpadecay;`
- Line 29391: `static const double m_asarho;`
- Line 29393: `static void       MinLBFGSSetDefaultPreconditioner(CMinLBFGSState &State);`
- Line 29394: `static void       MinLBFGSSetCholeskyPreconditioner(CMinLBFGSState &State,CMatrixDouble &p,const bool IsUpper);`
- Line 29395: `static void       MinBLEICSetBarrierWidth(CMinBLEICState &State,const double mu);`
- Line 29396: `static void       MinBLEICSetBarrierDecay(CMinBLEICState &State,const double mudecay);`
- Line 29397: `static void       MinASACreate(const int n,double &x[],double &bndl[],double &bndu[],CMinASAState &State);`
- Line 29398: `static void       MinASASetCond(CMinASAState &State,const double epsg,const double epsf,double epsx,const int m_maxits);`
- Line 29399: `static void       MinASASetXRep(CMinASAState &State,const bool needxrep);`
- Line 29400: `static void       MinASASetAlgorithm(CMinASAState &State,int algotype);`
- Line 29401: `static void       MinASASetStpMax(CMinASAState &State,const double stpmax);`
- Line 29402: `static void       MinASAResults(CMinASAState &State,double &x[],CMinASAReport &rep);`
- Line 29403: `static void       MinASAResultsBuf(CMinASAState &State,double &x[],CMinASAReport &rep);`
- Line 29404: `static void       MinASARestartFrom(CMinASAState &State,double &x[],double &bndl[],double &bndu[]);`
- Line 29405: `static bool       MinASAIteration(CMinASAState &State);`
- Line 29409: `static double     ASABoundedAntigradNorm(CMinASAState &State);`
- Line 29410: `static double     ASAGINorm(CMinASAState &State);`
- Line 29411: `static double     ASAD1Norm(CMinASAState &State);`
- Line 29412: `static bool       ASAUIsEmpty(CMinASAState &State);`
- Line 29413: `static void       ClearRequestFields(CMinASAState &State);`
- Line 29415: `static void       Func_lbl_rcomm(CMinASAState &State,int n,int i,int mcinfo,int diffcnt,bool b,bool stepfound,double betak,double v,double vv);`
- Line 29416: `static bool       Func_lbl_15(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29417: `static bool       Func_lbl_17(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29418: `static bool       Func_lbl_19(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29419: `static bool       Func_lbl_21(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29420: `static bool       Func_lbl_24(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29421: `static bool       Func_lbl_26(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29422: `static bool       Func_lbl_27(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29423: `static bool       Func_lbl_29(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29424: `static bool       Func_lbl_31(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29425: `static bool       Func_lbl_35(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29426: `static bool       Func_lbl_39(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29427: `static bool       Func_lbl_43(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29428: `static bool       Func_lbl_49(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29429: `static bool       Func_lbl_51(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29430: `static bool       Func_lbl_52(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29431: `static bool       Func_lbl_53(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29432: `static bool       Func_lbl_55(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29433: `static bool       Func_lbl_59(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29434: `static bool       Func_lbl_63(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 29435: `static bool       Func_lbl_65(CMinASAState &State,int &n,int &i,int &mcinfo,int &diffcnt,bool &b,bool &stepfound,double &betak,double &v,double &vv);`
- Line 30773: `static void       ScaleShiftBCInplace(CRowDouble &s,CRowDouble &xorigin,CRowDouble &bndl,CRowDouble &bndu,int n);`
- Line 30774: `static void       ScaleShiftDenseBRLCInplace(CRowDouble &s,CRowDouble &xorigin,int n,CMatrixDouble &densea,CRowDouble &ab,CRowDouble &ar,int m);`
- Line 30775: `static void       ScaleShiftMixedBRLCInplace(CRowDouble &s,CRowDouble &xorigin,int n,CSparseMatrix &sparsea,int msparse,CMatrixDouble &densea,int mdense,CRowDouble &ab,CRowDouble &ar);`
- Line 30776: `static void       ScaleDenseQPInplace(CMatrixDouble &densea,bool IsUpper,int nmain,CRowDouble &denseb,int ntotal,CRowDouble &s);`
- Line 30777: `static void       ScaleSparseQPInplace(CRowDouble &s,int n,CSparseMatrix &sparsea,CRowDouble &denseb);`
- Line 30778: `static void       NormalizeDenseBRLCInplace(CMatrixDouble &densea,CRowDouble &ab,CRowDouble &ar,int n,int m,CRowDouble &rownorms,bool neednorms);`
- Line 30779: `static void       NormalizeMixedBRLCInplace(CSparseMatrix &sparsea,int msparse,CMatrixDouble &densea,int mdense,CRowDouble &ab,CRowDouble &ar,int n,bool limitedamplification,CRowDouble &rownorms,bool neednorms);`
- Line 30780: `static double     NormalizeDenseQPInplace(CMatrixDouble &densea,bool IsUpper,int nmain,CRowDouble &denseb,int ntotal);`
- Line 30781: `static double     NormalizeSparseQPInplace(CSparseMatrix &sparsea,bool IsUpper,CRowDouble &denseb,int n);`
- Line 30782: `static void       UnscaleUnshiftPointBC(CRowDouble &s,CRowDouble &xorigin,CRowDouble &rawbndl,CRowDouble &rawbndu,CRowDouble &sclsftbndl,CRowDouble &sclsftbndu,bool &HasBndL[],bool &HasBndU[],CRowDouble &x,int n);`
- Line 31806: `static const int  m_fstagnationlimit;`
- Line 31807: `static const int  m_penaltymemlen;`
- Line 31808: `static const int  m_trustradstagnationlimit;`
- Line 31809: `static const double m_augmentationfactor;`
- Line 31810: `static const double m_inittrustrad;`
- Line 31811: `static const double m_maxbigc;`
- Line 31812: `static const double m_maxtrustraddecay;`
- Line 31813: `static const double m_maxtrustradgrowth;`
- Line 31814: `static const double m_meritfunctionbase;`
- Line 31815: `static const double m_meritfunctiongain;`
- Line 31816: `static const double m_sqpbigscale;`
- Line 31817: `static const double m_sqpdeltadecrease;`
- Line 31818: `static const double m_sqpdeltaincrease;`
- Line 31819: `static const double m_sqpsmallscale;`
- Line 31820: `static const double m_stagnationepsf;`
- Line 31822: `static void       MinSQPInitBuf(CRowDouble &bndl,CRowDouble &bndu,CRowDouble &s,CRowDouble &x0,int n,CMatrixDouble &cleic,CRowInt &lcsrcidx,int nec,int nic,int nlec,int nlic,double epsx,int m_maxits,CMinSQPState &State);`
- Line 31823: `static bool       MinSQPIteration(CMinSQPState &State,CSmoothnessMonitor &smonitor,bool userterminationneeded);`
- Line 31826: `static void       InitQPSubSolver(CMinSQPState &sstate,CMinSQPSubSolver &subsolver);`
- Line 31827: `static void       QPSubSolverSetAlgoIPM(CMinSQPSubSolver &subsolver);`
- Line 31828: `static bool       QPSubProblemUpdateHessian(CMinSQPState &sstate,CMinSQPSubSolver &subsolver,CRowDouble &x0,CRowDouble &g0,CRowDouble &x1,CRowDouble &g1);`
- Line 31829: `static void       FASSolve(CMinSQPSubSolver &subsolver,CRowDouble &d0,CMatrixDouble &h,int nq,CRowDouble &b,int n,CRowDouble &bndl,CRowDouble &bndu,CSparseMatrix &a,int m,CRowDouble &al,CRowDouble &au,double trustrad,int &terminationtype,CRowDouble &d,CRowDouble &lagmult);`
- Line 31830: `static bool       QPSubproblemSolve(CMinSQPState &State,CMinSQPSubSolver &subsolver,CRowDouble &x,CRowDouble &fi,CMatrixDouble &jac,CRowDouble &d,CRowDouble &lagmult,int &terminationtype);`
- Line 31831: `static void       MeritPhaseInit(CMinSQPMeritPhaseState &meritstate,CRowDouble &curx,CRowDouble &curfi,CMatrixDouble &curj,int n,int nec,int nic,int nlec,int nlic,CMatrixDouble &abslagmemory,int memlen);`
- Line 31832: `static bool       MeritPhaseIteration(CMinSQPState &State,CMinSQPMeritPhaseState &meritstate,CSmoothnessMonitor &smonitor,bool userterminationneeded);`
- Line 31833: `static void       MeritPhaseResults(CMinSQPMeritPhaseState &meritstate,CRowDouble &curx,CRowDouble &curfi,CMatrixDouble &curj,CRowDouble &lagmult,bool &increasebigc,int &status);`
- Line 31834: `static void       SQPSendX(CMinSQPState &State,CRowDouble &xs);`
- Line 31835: `static bool       SQPRetrieveFIJ(CMinSQPState &State,CRowDouble &fis,CMatrixDouble &js);`
- Line 31836: `static void       SQPCopyState(CMinSQPState &State,CRowDouble &x0,CRowDouble &fi0,CMatrixDouble &j0,CRowDouble &x1,CRowDouble &fi1,CMatrixDouble &j1);`
- Line 31837: `static void       LagrangianFG(CMinSQPState &State,CRowDouble &x,double trustrad,CRowDouble &fi,CMatrixDouble &j,CRowDouble &lagmult,CMinSQPTmpLagrangian &tmp,double &f,CRowDouble &g);`
- Line 31838: `static double     MeritFunction(CMinSQPState &State,CRowDouble &x,CRowDouble &fi,CRowDouble &lagmult,CRowDouble &penalties,CMinSQPTmpMerit &tmp);`
- Line 31839: `static double     RawLagrangian(CMinSQPState &State,CRowDouble &x,CRowDouble &fi,CRowDouble &lagmult,CRowDouble &penalties,CMinSQPTmpMerit &tmp);`
- Line 31840: `static void       MeritFunctionAndRawLagrangian(CMinSQPState &State,CRowDouble &x,CRowDouble &fi,CRowDouble &lagmult,CRowDouble &penalties,CMinSQPTmpMerit &tmp,double &meritf,double &rawlag);`
- Line 33900: `static void       PresolveNoneScaleUser(CRowDouble &s,CRowDouble &c,CRowDouble &bndl,CRowDouble &bndu,int n,CSparseMatrix &sparsea,CRowDouble &al,CRowDouble &au,int k,CPresolveInfo &Info);`
- Line 33901: `static void       PresolveBwd(CPresolveInfo &Info,CRowDouble &x,CRowInt &stats,CRowDouble &lagbc,CRowDouble &laglc);`
- Line 34514: `static const int  m_maxforcedrestarts;`
- Line 34515: `static const int  m_safetrfage;`
- Line 34516: `static const int  m_defaultmaxtrfage;`
- Line 34517: `static const double m_minbeta;`
- Line 34518: `static const double m_maxudecay;`
- Line 34519: `static const double m_shiftlen;`
- Line 34520: `static const double m_alphatrigger;`
- Line 34521: `static const double m_alphatrigger2;`
- Line 34522: `static const int  m_ssinvalid;`
- Line 34523: `static const int  m_ssvalidxn;`
- Line 34524: `static const int  m_ssvalid;`
- Line 34525: `static const int  m_ccfixed;`
- Line 34526: `static const int  m_cclower;`
- Line 34527: `static const int  m_ccupper;`
- Line 34528: `static const int  m_ccrange;`
- Line 34529: `static const int  m_ccfree;`
- Line 34530: `static const int  m_ccinfeasible;`
- Line 34532: `static void       DSSSettingsInit(CDualSimplexSettings &Settings);`
- Line 34533: `static void       DSSInit(int n,CDualSimplexState &s);`
- Line 34534: `static void       DSSSetProblem(CDualSimplexState &State,CRowDouble &c,CRowDouble &bndl,CRowDouble &bndu,CMatrixDouble &densea,CSparseMatrix &sparsea,int akind,CRowDouble &al,CRowDouble &au,int k,CDualSimplexBasis &proposedbasis,int basisinittype,CDualSimplexSettings &Settings);`
- Line 34535: `static void       DSSExportBasis(CDualSimplexState &State,CDualSimplexBasis &basis);`
- Line 34536: `static void       DSSOptimize(CDualSimplexState &State,CDualSimplexSettings &Settings);`
- Line 34539: `static void       SubproblemInit(int n,CDualSimplexSubproblem &s);`
- Line 34540: `static void       SubproblemInitPhase1(CDualSimplexSubproblem &s0,CDualSimplexBasis &basis,CDualSimplexSubproblem &s1);`
- Line 34541: `static void       SubproblemInitPhase3(CDualSimplexSubproblem &s0,CDualSimplexSubproblem &s1);`
- Line 34542: `static void       SubproblemInferInitialXN(CDualSimplexState &State,CDualSimplexSubproblem &s);`
- Line 34543: `static void       SubproblemHandleXNUpdate(CDualSimplexState &State,CDualSimplexSubproblem &s);`
- Line 34544: `static double     InitialDualFeasibilityCorrection(CDualSimplexState &State,CDualSimplexSubproblem &s,CDualSimplexSettings &Settings);`
- Line 34545: `static void       Shifting(CDualSimplexState &State,CDualSimplexSubproblem &s,CDSSVector &alphar,double delta,int q,double alpharpiv,double &thetad,CDualSimplexSettings &Settings);`
- Line 34546: `static void       PricingStep(CDualSimplexState &State,CDualSimplexSubproblem &s,bool phase1pricing,int &p,int &r,double &delta,CDualSimplexSettings &Settings);`
- Line 34547: `static void       BTranStep(CDualSimplexState &State,CDualSimplexSubproblem &s,int r,CDSSVector &rhor,CDualSimplexSettings &Settings);`
- Line 34548: `static void       PivotRowStep(CDualSimplexState &State,CDualSimplexSubproblem &s,CDSSVector &rhor,CDSSVector &alphar,CDualSimplexSettings &Settings);`
- Line 34549: `static void       FTranStep(CDualSimplexState &State,CDualSimplexSubproblem &s,CDSSVector &rhor,int q,CRowDouble &alphaq,CRowDouble &alphaqim,CRowDouble &tau,CDualSimplexSettings &Settings);`
- Line 34550: `static void       RatioTest(CDualSimplexState &State,CDualSimplexSubproblem &s,CDSSVector &alphar,double delta,int p,int &q,double &alpharpiv,double &thetad,CRowInt &possibleflips,int &possibleflipscnt,CDualSimplexSettings &Settings);`
- Line 34551: `static void       UpdateStep(CDualSimplexState &State,CDualSimplexSubproblem &s,int p,int q,int r,double delta,double alphapiv,double thetap,double thetad,CRowDouble &alphaq,CRowDouble &alphaqim,CDSSVector &alphar,CRowDouble &tau,CRowInt &possiblealpharflips,int possiblealpharflipscnt,CDualSimplexSettings &Settings);`
- Line 34552: `static bool       RefactorizationRequired(CDualSimplexState &State,CDualSimplexSubproblem &s,int q,double alpharpiv,int r,double alphaqpiv);`
- Line 34553: `static void       CacheBoundInfo(CDualSimplexSubproblem &s,int i,int k,CDualSimplexSettings &Settings);`
- Line 34554: `static void       SolveSubproblemDual(CDualSimplexState &State,CDualSimplexSubproblem &s,bool IsPhase1,CDualSimplexSettings &Settings,int &Info);`
- Line 34555: `static void       SolveSubproblemPrimal(CDualSimplexState &State,CDualSimplexSubproblem &s,CDualSimplexSettings &Settings,int &Info);`
- Line 34556: `static void       InvokePhase1(CDualSimplexState &State,CDualSimplexSettings &Settings);`
- Line 34557: `static void       DSSOptimizeWrk(CDualSimplexState &State,CDualSimplexSettings &Settings);`
- Line 34558: `static void       SolveBoxOnly(CDualSimplexState &State);`
- Line 34559: `static void       SetZeroXYStats(CDualSimplexState &State);`
- Line 34560: `static void       BasisInit(int ns,int m,CDualSimplexBasis &s);`
- Line 34561: `static void       BasisClearStats(CDualSimplexBasis &s);`
- Line 34562: `static bool       BasisTryResize(CDualSimplexBasis &s,int newm,CSparseMatrix &at,CDualSimplexSettings &Settings);`
- Line 34563: `static double     BasisMinimumDiagonalElement(CDualSimplexBasis &s);`
- Line 34564: `static void       BasisExportTo(CDualSimplexBasis &s0,CDualSimplexBasis &s1);`
- Line 34565: `static bool       BasisTryImportFrom(CDualSimplexBasis &s0,CDualSimplexBasis &s1,CSparseMatrix &at,CDualSimplexSettings &Settings);`
- Line 34566: `static void       BasisFreshTrf(CDualSimplexBasis &s,CSparseMatrix &at,CDualSimplexSettings &Settings);`
- Line 34567: `static double     BasisFreshTRFUnsafe(CDualSimplexBasis &s,CSparseMatrix &at,CDualSimplexSettings &Settings);`
- Line 34568: `static void       BasisRequestWeights(CDualSimplexBasis &s,CDualSimplexSettings &Settings);`
- Line 34569: `static void       BasisUpdateTrf(CDualSimplexBasis &s,CSparseMatrix &at,int p,int q,CRowDouble &alphaq,CRowDouble &alphaqim,int r,CRowDouble &tau,CDualSimplexSettings &Settings);`
- Line 34570: `static void       BasisSolve(CDualSimplexBasis &s,CRowDouble &r,CRowDouble &x,CRowDouble &tmpx);`
- Line 34571: `static void       BasisSolveX(CDualSimplexBasis &s,CRowDouble &r,CRowDouble &x,CRowDouble &xim,bool needintermediate,CRowDouble &tx);`
- Line 34572: `static void       BasisSolveT(CDualSimplexBasis &s,CRowDouble &r,CRowDouble &x,CRowDouble &tx);`
- Line 34573: `static void       ComputeAnXn(CDualSimplexState &State,CDualSimplexSubproblem &subproblem,CRowDouble &x,CRowDouble &y);`
- Line 34574: `static void       ComputeAnTV(CDualSimplexState &State,CRowDouble &y,CRowDouble &r);`
- Line 34575: `static bool       HasBndL(CDualSimplexSubproblem &subproblem,int i);`
- Line 34576: `static bool       HasBndU(CDualSimplexSubproblem &subproblem,int i);`
- Line 34577: `static bool       IsFree(CDualSimplexSubproblem &subproblem,int i);`
- Line 34578: `static void       DowngradeState(CDualSimplexSubproblem &subproblem,int s);`
- Line 34579: `static double     DualFeasibilityError(CDualSimplexState &State,CDualSimplexSubproblem &s);`
- Line 34580: `static bool       IsDualFeasible(CDualSimplexState &State,CDualSimplexSubproblem &s,CDualSimplexSettings &Settings);`
- Line 34581: `static void       PivotToBWD(CRowInt &p,int m,CRowInt &bwd);`
- Line 34582: `static void       InverseCyclicPermutation(CRowInt &bwd,int m,int d,CRowInt &tmpi);`
- Line 34583: `static void       OffloadBasicComponents(CDualSimplexSubproblem &s,CDualSimplexBasis &basis,CDualSimplexSettings &Settings);`
- Line 34584: `static void       RecombineBasicNonBasicX(CDualSimplexSubproblem &s,CDualSimplexBasis &basis);`
- Line 34585: `static void       SetXYDStats(CDualSimplexState &State,CDualSimplexSubproblem &s,CDualSimplexBasis &basis,CApBuff &buffers,CRowDouble &x,CRowDouble &lagbc,CRowDouble &laglc,CRowInt &stats);`
- Line 34586: `static void       DVAlloc(CDSSVector &x,int n);`
- Line 34587: `static void       DVInit(CDSSVector &x,int n);`
- Line 34588: `static void       DVDenseToSparse(CDSSVector &x);`
- Line 34589: `static void       DVSparseToDense(CDSSVector &x);`
- Line 34590: `static double     SparsitYOf(CRowDouble &x,int n);`
- Line 34591: `static void       UpdateAvgCounter(double v,double &acc,int &cnt);`
- Line 38949: `static const int  m_alllogicalsbasis;`
- Line 38951: `static void       MinLPCreate(int n,CMinLPState &State);`
- Line 38952: `static void       MinLPSetAlgoDSS(CMinLPState &State,double eps);`
- Line 38953: `static void       MinLPSetAlgoIPM(CMinLPState &State,double eps);`
- Line 38954: `static void       MinLPSetCost(CMinLPState &State,CRowDouble &c);`
- Line 38955: `static void       MinLPSetScale(CMinLPState &State,CRowDouble &s);`
- Line 38956: `static void       MinLPSetBC(CMinLPState &State,CRowDouble &bndl,CRowDouble &bndu);`
- Line 38957: `static void       MinLPSetBCAll(CMinLPState &State,double bndl,double bndu);`
- Line 38958: `static void       MinLPSetBCi(CMinLPState &State,int i,double bndl,double bndu);`
- Line 38959: `static void       MinLPSetLC(CMinLPState &State,CMatrixDouble &a,CRowInt &ct,int k);`
- Line 38960: `static void       MinLPSetLC2Dense(CMinLPState &State,CMatrixDouble &a,CRowDouble &al,CRowDouble &au,int k);`
- Line 38961: `static void       MinLPSetLC2(CMinLPState &State,CSparseMatrix &a,CRowDouble &al,CRowDouble &au,int k);`
- Line 38962: `static void       MinLPAddLC2Dense(CMinLPState &State,CRowDouble &a,double al,double au);`
- Line 38963: `static void       MinLPAddLC2(CMinLPState &State,CRowInt &idxa,CRowDouble &vala,int nnz,double al,double au);`
- Line 38964: `static void       MinLPOptimize(CMinLPState &State);`
- Line 38965: `static void       MinLPResults(CMinLPState &State,CRowDouble &x,CMinLPReport &rep);`
- Line 38966: `static void       MinLPResultsBuf(CMinLPState &State,CRowDouble &x,CMinLPReport &rep);`
- Line 38969: `static void       ClearReportFields(CMinLPState &State);`
- Line 40352: `static const double m_slpstpclosetozero;`
- Line 40353: `static const double m_slpdeltadecrease;`
- Line 40354: `static const double m_slpdeltaincrease;`
- Line 40355: `static const double m_slpstpclosetoone;`
- Line 40356: `static const double m_maxtrustraddecay;`
- Line 40357: `static const double m_maxtrustradgrowth;`
- Line 40358: `static const double m_slpgtol;`
- Line 40359: `static const double m_initbigc;`
- Line 40360: `static const double m_maxbigc;`
- Line 40361: `static const double m_bfgstol;`
- Line 40362: `static const double m_defaultl1penalty;`
- Line 40363: `static const double m_meritfunctionbase;`
- Line 40364: `static const double m_meritfunctiongain;`
- Line 40365: `static const double m_inequalitydampingfactor;`
- Line 40366: `static const double m_augmentationfactor;`
- Line 40367: `static const double m_inittrustrad;`
- Line 40368: `static const double m_stagnationepsf;`
- Line 40369: `static const int  m_lpfailureslimit;`
- Line 40370: `static const int  m_fstagnationlimit;`
- Line 40371: `static const int  m_nondescentlimit;`
- Line 40372: `static const int  m_nonmonotonicphase2limit;`
- Line 40373: `static const double m_slpbigscale;`
- Line 40374: `static const double m_slpsmallscale;`
- Line 40375: `static const double m_defaultmaglagdecay;`
- Line 40377: `static void       MinSLPInitBuf(CRowDouble &bndl,CRowDouble &bndu,CRowDouble &s,CRowDouble &x0,int n,CMatrixDouble &cleic,CRowInt &lcsrcidx,int nec,int nic,int nlec,int nlic,double epsx,int m_maxits,CMinSLPState &State);`
- Line 40378: `static bool       MinSLPIteration(CMinSLPState &State,CSmoothnessMonitor &smonitor,bool userterminationneeded);`
- Line 40381: `static void       InitLPSubsolver(CMinSLPState &sstate,CMinSLPSubsolver &subsolver,int hessiantype);`
- Line 40382: `static void       LPSubproblemRestart(CMinSLPState &sstate,CMinSLPSubsolver &subsolver);`
- Line 40383: `static void       LPSubproblemUpdateHessian(CMinSLPState &sstate,CMinSLPSubsolver &subsolver,CRowDouble &x0,CRowDouble &g0,CRowDouble &x1,CRowDouble &g1);`
- Line 40384: `static bool       LPSubproblemSolve(CMinSLPState &State,CMinSLPSubsolver &subsolver,CRowDouble &x,CRowDouble &fi,CMatrixDouble &jac,int innerk,CRowDouble &d,CRowDouble &lagmult);`
- Line 40385: `static void       LPSubproblemAppendConjugacyConstraint(CMinSLPState &State,CMinSLPSubsolver &subsolver,CRowDouble &d);`
- Line 40386: `static void       Phase13Init(CMinSLPPhase13State &state13,int n,int nec,int nic,int nlec,int nlic,bool usecorrection);`
- Line 40387: `static bool       Phase13Iteration(CMinSLPState &State,CMinSLPPhase13State &state13,CSmoothnessMonitor &smonitor,bool userterminationneeded,CRowDouble &curx,CRowDouble &curfi,CMatrixDouble &curj,CRowDouble &lagmult,int &status,double &dnrm,double &stp);`
- Line 40388: `static void       Phase2Init(CMinSLPPhase2State &state2,int n,int nec,int nic,int nlec,int nlic,CRowDouble &meritlagmult);`
- Line 40389: `static bool       Phase2Iteration(CMinSLPState &State,CMinSLPPhase2State &state2,CSmoothnessMonitor &smonitor,bool userterminationneeded,CRowDouble &curx,CRowDouble &curfi,CMatrixDouble &curj,CRowDouble &lagmult,double &gammamax,int &status);`
- Line 40390: `static void       SLPSendX(CMinSLPState &State,CRowDouble &xs);`
- Line 40391: `static bool       SLPRetrieveFIJ(CMinSLPState &State,CRowDouble &fis,CMatrixDouble &js);`
- Line 40392: `static void       SLPCopyState(CMinSLPState &State,CRowDouble &x0,CRowDouble &fi0,CMatrixDouble &j0,CRowDouble &x1,CRowDouble &fi1,CMatrixDouble &j1);`
- Line 40393: `static void       LagrangianFG(CMinSLPState &State,CRowDouble &x,double trustrad,CRowDouble &fi,CMatrixDouble &j,CRowDouble &lagmult,CMinSLPTmpLagrangian &tmp,double &f,CRowDouble &g,double &lcerr,int &lcidx,double &nlcerr,int &nlcidx);`
- Line 40394: `static double     MeritFunction(CMinSLPState &State,CRowDouble &x,CRowDouble &fi,CRowDouble &lagmult,double mu,CMinSLPTmpMerit &tmp);`
- Line 40395: `static double     RawLagrangian(CMinSLPState &State,CRowDouble &x,CRowDouble &fi,CRowDouble &lagmult,CMinSLPTmpMerit &tmp);`
- Line 40396: `static void       MeritFunctionAndRawLagrangian(CMinSLPState &State,CRowDouble &x,CRowDouble &fi,CRowDouble &lagmult,double mu,CMinSLPTmpMerit &tmp,double &meritf,double &rawlag);`
- Line 43357: `static const int  m_lbfgsfactor;`
- Line 43358: `static const double m_aulmaxgrowth;`
- Line 43359: `static const double m_maxlagmult;`
- Line 43360: `static const double m_hessesttol;`
- Line 43361: `static const double m_initgamma;`
- Line 43362: `static const double m_regprec;`
- Line 43364: `static void       MinNLCCreate(int n,CRowDouble &x,CMinNLCState &State);`
- Line 43365: `static void       MinNLCCreateF(int n,CRowDouble &x,double diffstep,CMinNLCState &State);`
- Line 43366: `static void       MinNLCSetBC(CMinNLCState &State,CRowDouble &bndl,CRowDouble &bndu);`
- Line 43367: `static void       MinNLCSetLC(CMinNLCState &State,CMatrixDouble &c,CRowInt &ct,int k);`
- Line 43368: `static void       MinNLCSetNLC(CMinNLCState &State,int nlec,int nlic);`
- Line 43369: `static void       MinNLCSetCond(CMinNLCState &State,double epsx,int m_maxits);`
- Line 43370: `static void       MinNLCSetScale(CMinNLCState &State,CRowDouble &s);`
- Line 43371: `static void       MinNLCSetPrecInexact(CMinNLCState &State);`
- Line 43372: `static void       MinNLCSetPrecExactLowRank(CMinNLCState &State,int updatefreq);`
- Line 43373: `static void       MinNLCSetPrecExactRobust(CMinNLCState &State,int updatefreq);`
- Line 43374: `static void       MinNLCSetPrecNone(CMinNLCState &State);`
- Line 43375: `static void       MinNLCSetSTPMax(CMinNLCState &State,double stpmax);`
- Line 43376: `static void       MinNLCSetAlgoAUL(CMinNLCState &State,double rho,int itscnt);`
- Line 43377: `static void       MinNLCSetAlgoSLP(CMinNLCState &State);`
- Line 43378: `static void       MinNLCSetAlgoSQP(CMinNLCState &State);`
- Line 43379: `static void       MinNLCSetXRep(CMinNLCState &State,bool needxrep);`
- Line 43380: `static bool       MinNLCIteration(CMinNLCState &State);`
- Line 43381: `static void       MinNLCOptGuardGradient(CMinNLCState &State,double teststep);`
- Line 43382: `static void       MinNLCOptGuardSmoothness(CMinNLCState &State,int level);`
- Line 43383: `static void       MinNLCOptGuardResults(CMinNLCState &State,COptGuardReport &rep);`
- Line 43384: `static void       MinNLCOptGuardNonC1Test0Results(CMinNLCState &State,COptGuardNonC1Test0Report &strrep,COptGuardNonC1Test0Report &lngrep);`
- Line 43385: `static void       MinNLCOptGuardNonC1Test1Results(CMinNLCState &State,COptGuardNonC1Test1Report &strrep,COptGuardNonC1Test1Report  &lngrep);`
- Line 43386: `static void       MinNLCResults(CMinNLCState &State,CRowDouble &x,CMinNLCReport &rep);`
- Line 43387: `static void       MinNLCResultsBuf(CMinNLCState &State,CRowDouble &x,CMinNLCReport &rep);`
- Line 43388: `static void       MinNLCRequestTermination(CMinNLCState &State);`
- Line 43389: `static void       MinNLCRestartFrom(CMinNLCState &State,CRowDouble &x);`
- Line 43390: `static void       MinNLCEqualityPenaltyFunction(double alpha,double &f,double &df,double &d2f);`
- Line 43391: `static void       MinNLCInequalityPenaltyFunction(double alpha,double stabilizingpoint,double &f,double &df,double &d2f);`
- Line 43392: `static void       MinNLCInequalityShiftFunction(double alpha,double &f,double &df,double &d2f);`
- Line 43395: `static void       ClearRequestFields(CMinNLCState &State);`
- Line 43396: `static void       MinNLCInitInternal(int n,CRowDouble &x,double diffstep,CMinNLCState &State);`
- Line 43397: `static void       ClearPreconditioner(CMinLBFGSState &auloptimizer);`
- Line 43398: `static void       UpdatePreconditioner(int prectype,int updatefreq,int &preccounter,CMinLBFGSState &auloptimizer,CRowDouble &x,double rho,double gammak,CRowDouble &bndl,bool &HasBndL[],CRowDouble &bndu,bool &HasBndU[],CRowDouble &nubc,CMatrixDouble &cleic,`
- Line 43400: `static void       PenaltyBC(CRowDouble &x,CRowDouble &bndl,bool &HasBndL[],CRowDouble &bndu,bool &HasBndU[],CRowDouble &nubc,int n,double rho,double stabilizingpoint,double &f,CRowDouble &g);`
- Line 43401: `static void       PenaltyLC(CRowDouble &x,CMatrixDouble &cleic,CRowDouble &nulc,int n,int nec,int nic,double rho,double stabilizingpoint,double &f,CRowDouble &g);`
- Line 43402: `static void       PenaltyNLC(CRowDouble &fi,CMatrixDouble &j,CRowDouble &nunlc,int n,int ng,int nh,double rho,double stabilizingpoint,double &f,CRowDouble &g);`
- Line 43403: `static bool       AULIteration(CMinNLCState &State,CSmoothnessMonitor &smonitor);`
- Line 43404: `static void       UnScale(CMinNLCState &State,CRowDouble &xs,CRowDouble &scaledbndl,CRowDouble &scaledbndu,CRowDouble &xu);`
- Line 46991: `static void       MinNSCreate(int n,CRowDouble &x,CMinNSState &State);`
- Line 46992: `static void       MinNSCreateF(int n,CRowDouble &x,double diffstep,CMinNSState &State);`
- Line 46993: `static void       MinNSSetBC(CMinNSState &State,CRowDouble &bndl,CRowDouble &bndu);`
- Line 46994: `static void       MinNSSetLC(CMinNSState &State,CMatrixDouble &c,CRowInt &ct,int k);`
- Line 46995: `static void       MinNSSetNLC(CMinNSState &State,int nlec,int nlic);`
- Line 46996: `static void       MinNSSetCond(CMinNSState &State,double epsx,int m_maxits);`
- Line 46997: `static void       MinNSSetScale(CMinNSState &State,CRowDouble &s);`
- Line 46998: `static void       MinNSSetAlgoAGS(CMinNSState &State,double radius,double penalty);`
- Line 46999: `static void       MinNSSetXRep(CMinNSState &State,bool needxrep);`
- Line 47000: `static void       MinNSRequestTermination(CMinNSState &State);`
- Line 47001: `static bool       MinNSIteration(CMinNSState &State);`
- Line 47002: `static void       MinNSResults(CMinNSState &State,CRowDouble &x,CMinNSReport &rep);`
- Line 47003: `static void       MinNSResultsBuf(CMinNSState &State,CRowDouble &x,CMinNSReport &rep);`
- Line 47004: `static void       MinNSRestartFrom(CMinNSState &State,CRowDouble &x);`
- Line 47007: `static void       ClearRequestFields(CMinNSState &State);`
- Line 47008: `static void       MinNSInitInternal(int n,CRowDouble &x,double diffstep,CMinNSState &State);`
- Line 47009: `static bool       AGSIteration(CMinNSState &State);`
- Line 47010: `static void       UnscalePointBC(CMinNSState &State,CRowDouble &x);`
- Line 47011: `static void       SolveQP(CMatrixDouble &sampleg,CRowDouble &diagh,int nsample,int nvars,CRowDouble &coeffs,int &dbgncholesky,CMinNSQP &State);`
- Line 47012: `static void       QPCalculateGradFunc(CMatrixDouble &sampleg,CRowDouble &diagh,int nsample,int nvars,CRowDouble &coeffs,CRowDouble &g,double &f,CRowDouble &tmp);`
- Line 47013: `static void       QPCalculateFunc(CMatrixDouble &sampleg,CRowDouble &diagh,int nsample,int nvars,CRowDouble &coeffs,double &f,CRowDouble &tmp);`
- Line 47014: `static void       QPSolveU(CMatrixDouble &a,int n,CRowDouble &x);`
- Line 47015: `static void       QPSolveUT(CMatrixDouble &a,int n,CRowDouble &x);`
- Line 49495: `static const double m_gtol;`
- Line 49496: `static const double m_maxnonmonotoniclen;`
- Line 49497: `static const double m_initialdecay;`
- Line 49498: `static const double m_mindecay;`
- Line 49499: `static const double m_decaycorrection;`
- Line 49501: `static void       MinBCCreate(int n,CRowDouble &x,CMinBCState &State);`
- Line 49502: `static void       MinBCCreateF(int n,CRowDouble &x,double diffstep,CMinBCState &State);`
- Line 49503: `static void       MinBCSetBC(CMinBCState &State,CRowDouble &bndl,CRowDouble &bndu);`
- Line 49504: `static void       MinBCSetCond(CMinBCState &State,double epsg,double epsf,double epsx,int maxits);`
- Line 49505: `static void       MinBCSetScale(CMinBCState &State,CRowDouble &s);`
- Line 49506: `static void       MinBCSetPrecDefault(CMinBCState &State);`
- Line 49507: `static void       MinBCSetPrecDiag(CMinBCState &State,CRowDouble &d);`
- Line 49508: `static void       MinBCSetPrecScale(CMinBCState &State);`
- Line 49509: `static void       MinBCSetXRep(CMinBCState &State,bool needxrep);`
- Line 49510: `static void       MinBCSetStpMax(CMinBCState &State,double stpmax);`
- Line 49511: `static bool       MinBCIteration(CMinBCState &State);`
- Line 49512: `static void       MinBCOptGuardGradient(CMinBCState &State,double teststep);`
- Line 49513: `static void       MinBCOptGuardSmoothness(CMinBCState &State,int level);`
- Line 49514: `static void       MinBCOptGuardResults(CMinBCState &State,COptGuardReport &rep);`
- Line 49515: `static void       MinBCOptGuardNonC1Test0Results(CMinBCState &State,COptGuardNonC1Test0Report &strrep,COptGuardNonC1Test0Report &lngrep);`
- Line 49516: `static void       MinBCOptGuardNonC1Test1Results(CMinBCState &State,COptGuardNonC1Test1Report &strrep,COptGuardNonC1Test1Report &lngrep);`
- Line 49517: `static void       MinBCResults(CMinBCState &State,CRowDouble &x,CMinBCReport &rep);`
- Line 49518: `static void       MinBCResultsBuf(CMinBCState &State,CRowDouble &x,CMinBCReport &rep);`
- Line 49519: `static void       MinBCRestartFrom(CMinBCState &State,CRowDouble &x);`
- Line 49520: `static void       MinBCRequestTermination(CMinBCState &State);`
- Line 49523: `static void       ClearRequestFields(CMinBCState &State);`
- Line 49524: `static void       MinBCInitInternal(int n,CRowDouble &x,double diffstep,CMinBCState &State);`
- Line 49525: `static void       UpdateEstimateOfGoodStep(double &estimate,double newstep);`
- Line 51547: `static void       LPTestProblemCreate(int n,bool hasknowntarget,double targetf,CLPTestProblem &p);`
- Line 51548: `static bool       LPTestProblemHasKnownTarget(CLPTestProblem &p);`
- Line 51549: `static double     LPTestProblemGetTargetF(CLPTestProblem &p);`
- Line 51550: `static int        LPTestProblemGetN(CLPTestProblem &p);`
- Line 51551: `static int        LPTestProblemGetM(CLPTestProblem &p);`
- Line 51552: `static void       LPTestProblemSetScale(CLPTestProblem &p,CRowDouble &s);`
- Line 51553: `static void       LPTestProblemSetCost(CLPTestProblem &p,CRowDouble &c);`
- Line 51554: `static void       LPTestProblemSetBC(CLPTestProblem &p,CRowDouble &bndl,CRowDouble &bndu);`
- Line 51555: `static void       LPTestProblemSetLC2(CLPTestProblem &p,CSparseMatrix &a,CRowDouble &al,CRowDouble &au,int m);`
- Line 51556: `static void       LPTestProblemAlloc(CSerializer &s,CLPTestProblem &p);`
- Line 51557: `static void       LPTestProblemSerialize(CSerializer &s,CLPTestProblem &p);`
- Line 51558: `static void       LPTestProblemUnserialize(CSerializer &s,CLPTestProblem &p);`
- Line 51559: `static void       XDBGMinLPCreateFromTestProblem(CLPTestProblem &p,CMinLPState &State);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/alglibmisc.mqh

### State tracking

- Line 176: `static const int  m_splitnodesize;`
- Line 177: `static const int  m_kdtreefirstversion;`
- Line 180: `static void       KDTreeBuild(CMatrixDouble &xy,const int n,const int nx,const int ny,const int normtype,CKDTree &kdt);`
- Line 181: `static void       KDTreeBuildTagged(CMatrixDouble &xy,int &tags[],const int n,const int nx,const int ny,const int normtype,CKDTree &kdt);`
- Line 182: `static void       KDTreeBuildTagged(CMatrixDouble &xy,CRowInt &tags,const int n,const int nx,const int ny,const int normtype,CKDTree &kdt);`
- Line 183: `static void       KDTreeCreateRequestBuffer(CKDTree &kdt,CKDTreeRequestBuffer &buf);`
- Line 184: `static int        KDTreeQueryKNN(CKDTree &kdt,double &x[],const int k,const bool selfmatch=true);`
- Line 185: `static int        KDTreeQueryKNN(CKDTree &kdt,CRowDouble &x,const int k,const bool selfmatch=true);`
- Line 186: `static int        KDTreeTsQueryKNN(CKDTree &kdt,CKDTreeRequestBuffer &buf,CRowDouble &x,int k,bool selfmatch=true);`
- Line 187: `static int        KDTreeQueryRNN(CKDTree &kdt,double &x[],const double r,const bool selfmatch=true);`
- Line 188: `static int        KDTreeQueryRNN(CKDTree &kdt,CRowDouble &x,const double r,const bool selfmatch=true);`
- Line 189: `static int        KDTreeQueryRNNU(CKDTree &kdt,double &x[],const double r,const bool selfmatch=true);`
- Line 190: `static int        KDTreeQueryRNNU(CKDTree &kdt,CRowDouble &x,const double r,const bool selfmatch=true);`
- Line 191: `static int        KDTreeTsQueryRNN(CKDTree &kdt,CKDTreeRequestBuffer &buf,CRowDouble &x,const double r,const bool selfmatch=true);`
- Line 192: `static int        KDTreeTsQueryRNNU(CKDTree &kdt,CKDTreeRequestBuffer &buf,CRowDouble &x,const double r,const bool selfmatch=true);`
- Line 193: `static int        KDTreeQueryAKNN(CKDTree &kdt,double &x[],int k,const bool selfmatch=true,const double eps=0);`
- Line 194: `static int        KDTreeQueryAKNN(CKDTree &kdt,CRowDouble &x,int k,const bool selfmatch=true,const double eps=0);`
- Line 195: `static int        KDTreeTsQueryAKNN(CKDTree &kdt,CKDTreeRequestBuffer &buf,CRowDouble &x,int k,const bool selfmatch=true,const double eps=0);`
- Line 196: `static int        KDTreeQueryBox(CKDTree &kdt,double &boxmin[],double &boxmax[]);`
- Line 197: `static int        KDTreeQueryBox(CKDTree &kdt,CRowDouble &boxmin,CRowDouble &boxmax);`
- Line 198: `static int        KDTreeTsQueryBox(CKDTree &kdt,CKDTreeRequestBuffer &buf,double &boxmin[],double &boxmax[]);`
- Line 199: `static int        KDTreeTsQueryBox(CKDTree &kdt,CKDTreeRequestBuffer &buf,CRowDouble &boxmin,CRowDouble &boxmax);`
- Line 200: `static void       KDTreeQueryResultsX(CKDTree &kdt,CMatrixDouble &x);`
- Line 201: `static void       KDTreeTsQueryResultsX(CKDTree &kdt,CKDTreeRequestBuffer &buf,CMatrixDouble &x);`
- Line 202: `static void       KDTreeQueryResultsXY(CKDTree &kdt,CMatrixDouble &xy);`
- Line 203: `static void       KDTreeTsQueryResultsXY(CKDTree &kdt,CKDTreeRequestBuffer &buf,CMatrixDouble &xy);`
- Line 204: `static void       KDTreeQueryResultsTags(CKDTree &kdt,int &tags[]);`
- Line 205: `static void       KDTreeQueryResultsTags(CKDTree &kdt,CRowInt &tags);`
- Line 206: `static void       KDTreeTsQueryResultsTags(CKDTree &kdt,CKDTreeRequestBuffer &buf,int &tags[]);`
- Line 207: `static void       KDTreeTsQueryResultsTags(CKDTree &kdt,CKDTreeRequestBuffer &buf,CRowInt &tags);`
- Line 208: `static void       KDTreeQueryResultsDistances(CKDTree &kdt,double &r[]);`
- Line 209: `static void       KDTreeQueryResultsDistances(CKDTree &kdt,CRowDouble &r);`
- Line 210: `static void       KDTreeTsQueryResultsDistances(CKDTree &kdt,CKDTreeRequestBuffer &buf,double &r[]);`
- Line 211: `static void       KDTreeTsQueryResultsDistances(CKDTree &kdt,CKDTreeRequestBuffer &buf,CRowDouble &r);`
- Line 212: `static void       KDTreeQueryResultsXI(CKDTree &kdt,CMatrixDouble &x);`
- Line 213: `static void       KDTreeQueryResultsXYI(CKDTree &kdt,CMatrixDouble &xy);`
- Line 214: `static void       KDTreeQueryResultsTagsI(CKDTree &kdt,int &tags[]);`
- Line 215: `static void       KDTreeQueryResultsTagsI(CKDTree &kdt,CRowInt &tags);`
- Line 216: `static void       KDTreeQueryResultsDistancesI(CKDTree &kdt,double &r[]);`
- Line 217: `static void       KDTreeQueryResultsDistancesI(CKDTree &kdt,CRowDouble &r);`
- Line 219: `static void       KDTreeExploreBox(CKDTree &kdt,CRowDouble &boxmin,CRowDouble &boxmax);`
- Line 220: `static void       KDTreeExploreNodeType(CKDTree &kdt,int node,int &nodetype);`
- Line 221: `static void       KDTreeExploreLeaf(CKDTree &kdt,int node,CMatrixDouble &xy,int &k);`
- Line 222: `static void       KDTreeExploreSplit(CKDTree &kdt,int node,int &d,double &s,int &nodele,int &nodege);`
- Line 224: `static void       KDTreeAlloc(CSerializer &s,CKDTree &tree);`
- Line 225: `static void       KDTreeSerialize(CSerializer &s,CKDTree &tree);`
- Line 226: `static void       KDTreeUnserialize(CSerializer &s,CKDTree &tree);`
- Line 229: `static int        TsQueryRNN(CKDTree &kdt,CKDTreeRequestBuffer &buf,CRowDouble &x,double r,bool selfmatch=true,bool orderedbydist=true);`
- Line 230: `static bool       CheckRequestBufferConsistency(CKDTree &kdt,CKDTreeRequestBuffer &buf);`
- Line 231: `static void       KDTreeSplit(CKDTree &kdt,const int i1,const int i2,const int d,const double s,int &i3);`
- Line 232: `static void       KDTreeGenerateTreeRec(CKDTree &kdt,int &nodesoffs,int &splitsoffs,const int i1,const int i2,const int maxleafsize);`
- Line 233: `static void       KDTreeQueryNNRec(CKDTree &kdt,const int offs);`
- Line 234: `static void       KDTreeQueryNNRec(CKDTree &kdt,CKDTreeRequestBuffer &buf,const int offs);`
- Line 235: `static void       KDTreeQueryBoxRec(CKDTree &kdt,CKDTreeRequestBuffer &buf,int offs);`
- Line 236: `static void       KDTreeInitBox(CKDTree &kdt,CRowDouble &x,CKDTreeRequestBuffer &buf);`
- Line 237: `static void       KDTreeAllocDataSetIndependent(CKDTree &kdt,const int nx,const int ny);`
- Line 238: `static void       KDTreeAllocDataSetDependent(CKDTree &kdt,const int n,const int nx,const int ny);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/ap.mqh

### File writing

- Line 898: `int handle=FileOpen(m_TraceFilename,FILE_READ|FILE_WRITE|FILE_TXT|FILE_ANSI);`

### Time handling

- Line 861: `Trace("# TRACING ENABLED: " + TimeToString(TimeCurrent(),TIME_DATE | TIME_SECONDS) + "\r\n");`

### Duplicate prevention

- Line 899: `if(handle<=0 || !FileSeek(handle,0,SEEK_END))`

### State tracking

- Line 88: `static bool       exception_happened;`
- Line 91: `static int        Len(const T &a[]);`
- Line 92: `static int        Len(const CRowInt &a);`
- Line 93: `static int        Len(const CRowDouble &a);`
- Line 94: `static int        Len(const CRowComplex &a);`
- Line 96: `static int        Rows(const CMatrixInt &a);`
- Line 97: `static int        Rows(const CMatrixDouble &a);`
- Line 98: `static int        Rows(const CMatrixComplex &a);`
- Line 100: `static int        Cols(const CMatrixInt &a);`
- Line 101: `static int        Cols(const CMatrixDouble &a);`
- Line 102: `static int        Cols(const CMatrixComplex &a);`
- Line 105: `static void       Swap(T &a,T &b);`
- Line 107: `static void       Swap(T &a[],T &b[]);`
- Line 108: `static void       Swap(vector<double> &a,vector<double> &b);`
- Line 109: `static void       Swap(vector<float> &a,vector<float> &b);`
- Line 110: `static void       Swap(vector<complex> &a,vector<complex> &b);`
- Line 111: `static void       Swap(CMatrixInt &a,CMatrixInt &b);`
- Line 112: `static void       Swap(CMatrixDouble &a,CMatrixDouble &b);`
- Line 113: `static void       Swap(CMatrixComplex &a,CMatrixComplex &b);`
- Line 115: `static bool       Assert(const bool cond);`
- Line 116: `static bool       Assert(const bool cond,const string s);`
- Line 117: `static bool       SetErrorFlag(bool &flag,bool cond,string xdesc);`
- Line 118: `static void       SetErrorFlagDiff(bool &flag,double val,double refval,double tol,double s);`
- Line 120: `static int        ThresHoldToDPS(const double threshold);`
- Line 122: `static string     StringJoin(const string sep,const string &a[]);`
- Line 124: `static string     Format(const complex &a,const int dps);`
- Line 125: `static string     Format(const bool &a[]);`
- Line 126: `static string     Format(const int &a[]);`
- Line 127: `static string     Format(const double &a[],const int dps);`
- Line 128: `static string     Format(const vector<double> &a,const int dps);`
- Line 129: `static string     Format(const complex &a[],const int dps);`
- Line 130: `static string     Format(const vector<complex> &a,const int dps);`
- Line 131: `static string     FormatB(CMatrixInt &a);`
- Line 132: `static string     Format(CMatrixInt &a);`
- Line 133: `static string     Format(CMatrixDouble &a,const int dps);`
- Line 134: `static string     Format(CMatrixComplex &a,const int dps);`
- Line 136: `static bool       IsSymmetric(const CMatrixDouble &a);`
- Line 137: `static bool       IsHermitian(const CMatrixComplex &a);`
- Line 138: `static bool       ForceSymmetric(CMatrixDouble &a);`
- Line 139: `static bool       ForceHermitian(CMatrixComplex &a);`
- Line 141: `static void       TraceFile(string tags,string filename);`
- Line 142: `static void       TraceDisable(void);`
- Line 143: `static bool       IsTraceEnabled(string tag);`
- Line 144: `static void       Trace(string s);`
- Line 147: `static TRACE_MODE m_TraceMode;`
- Line 148: `static string     m_TraceTags;`
- Line 149: `static string     m_TraceFilename;`
- Line 979: `//--- static class members`
- Line 980: `static const int  m_HQRndMax;`
- Line 981: `static const int  m_HQRndM1;`
- Line 982: `static const int  m_HQRndM2;`
- Line 983: `static const int  m_HQRndMagic;`
- Line 985: `static void       HQRndRandomize(CHighQualityRandState &state);`
- Line 986: `static void       HQRndSeed(const int s1,const int s2,CHighQualityRandState &state);`
- Line 987: `static double     HQRndUniformR(CHighQualityRandState &state);`
- Line 988: `static int        HQRndUniformI(CHighQualityRandState &state,const int n);`
- Line 989: `static double     HQRndNormal(CHighQualityRandState &state);`
- Line 990: `static void       HQRndNormalV(CHighQualityRandState &state,int n,CRowDouble &x);`
- Line 991: `static void       HQRndNormalM(CHighQualityRandState &state,int m,int n,CMatrixDouble &x);`
- Line 992: `static void       HQRndUnit2(CHighQualityRandState &state,double &x,double &y);`
- Line 993: `static void       HQRndNormal2(CHighQualityRandState &state,double &x1,double &x2);`
- Line 994: `static double     HQRndExponential(CHighQualityRandState &state,const double lambdav);`
- Line 995: `static double     HQRndDiscrete(CHighQualityRandState &state,int n,CRowDouble &x);`
- Line 997: `static T          HQRndDiscrete(CHighQualityRandState &state,int n,vector<T> &x);`
- Line 998: `static double     HQRndContinuous(CHighQualityRandState &state,int n,CRowDouble &x);`
- Line 1000: `static T          HQRndContinuous(CHighQualityRandState &state,int n,vector<T> &x);`
- Line 1003: `static int        HQRndIntegerBase(CHighQualityRandState &state);`
- Line 1500: `static bool       m_first_call;`
- Line 1501: `static double     m_last;`
- Line 1502: `static CHighQualityRandState m_state;`
- Line 1504: `static const double m_machineepsilon;`
- Line 1505: `static const double m_maxrealnumber;`
- Line 1506: `static const double m_minrealnumber;`
- Line 1508: `static bool       IsFinite(const double d);`
- Line 1509: `static double     RandomReal(void);`
- Line 1510: `static int        RandomInteger(const int n);`
- Line 1511: `static double     Sqr(const double x) { return(x*x); }`
- Line 1512: `static double     AbsComplex(const complex z);`
- Line 1513: `static double     AbsComplex(const double r);`
- Line 1514: `static complex    Conj(const complex z);`
- Line 1515: `static complex    Csqr(const complex z);`
- Line 1692: `static const int  m_ser_entries_per_row;`
- Line 1693: `static const int  m_ser_entry_length;`
- Line 1709: `static char       SixBits2Char(const int v);`
- Line 1710: `static int        Char2SixBits(const char c);`
- Line 1711: `static void       ThreeBytes2FourSixBits(uchar &src[],const int src_offs,int &dst[],const int dst_offs);`
- Line 1712: `static void       FourSixBits2ThreeBytes(int &src[],const int src_offs,uchar &dst[],const int dst_offs);`
- Line 1713: `static void       Bool2Str(const bool v,char &buf[],int &offs);`
- Line 1714: `static bool       Str2Bool(char &buf[],int &offs);`
- Line 1715: `static void       Int2Str(const int v,char &buf[],int &offs);`
- Line 1716: `static int        Str2Int(char &buf[],int &offs);`
- Line 1717: `static void       Double2Str(const double v,char &buf[],int &offs);`
- Line 1718: `static double     Str2Double(char &buf[],int &offs);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/dataanalysis.mqh

### State tracking

- Line 73: `static void       DSErrAllocate(const int nclasses,double &buf[]);`
- Line 74: `static void       DSErrAllocate(const int nclasses,CRowDouble &buf);`
- Line 75: `static void       DSErrAccumulate(double &buf[],double &y[],double &desiredy[]);`
- Line 76: `static void       DSErrAccumulate(CRowDouble &buf,CRowDouble &y,CRowDouble &desiredy);`
- Line 77: `static void       DSErrFinish(double &buf[]);`
- Line 78: `static void       DSErrFinish(CRowDouble &buf);`
- Line 79: `static void       DSNormalize(CMatrixDouble &xy,const int npoints,const int nvars,int &info,double &means[],double &sigmas[]);`
- Line 80: `static void       DSNormalize(CMatrixDouble &xy,const int npoints,const int nvars,int &info,CRowDouble &means,CRowDouble &sigmas);`
- Line 81: `static void       DSNormalizeC(CMatrixDouble &xy,const int npoints,const int nvars,int &info,double &means[],double &sigmas[]);`
- Line 82: `static void       DSNormalizeC(CMatrixDouble &xy,const int npoints,const int nvars,int &info,CRowDouble &means,CRowDouble &sigmas);`
- Line 83: `static double     DSGetMeanMindIstance(CMatrixDouble &xy,const int npoints,const int nvars);`
- Line 84: `static void       DSTie(double &a[],const int n,int &ties[],int &tiecount,int &p1[],int &p2[]);`
- Line 85: `static void       DSTie(CRowDouble &a,const int n,CRowInt &ties,int &tiecount,CRowInt &p1,CRowInt &p2);`
- Line 86: `static void       DSTieFastI(double &a[],int &b[],const int n,int &ties[],int &tiecount,double &bufr[],int &bufi[]);`
- Line 87: `static void       DSTieFastI(CRowDouble &a,CRowInt &b,const int n,CRowInt &ties,int &tiecount,CRowDouble &bufr,CRowInt &bufi);`
- Line 88: `static void       DSOptimalSplit2(double &ca[],int &cc[],const int n,int &info,double &threshold,double &pal,double &pbl,double &par,double &pbr,double &cve);`
- Line 89: `static void       DSOptimalSplit2(CRowDouble &ca,CRowInt &cc,const int n,int &info,double &threshold,double &pal,double &pbl,double &par,double &pbr,double &cve);`
- Line 90: `static void       DSOptimalSplit2Fast(double &a[],int &c[],int &tiesbuf[],int &cntbuf[],double &bufr[],int &bufi[],const int n,const int nc,double alpha,int &info,double &threshold,double &rms,double &cvrms);`
- Line 91: `static void       DSOptimalSplit2Fast(CRowDouble &a,CRowInt &c,CRowInt &tiesbuf,CRowInt &cntbuf,CRowDouble &bufr,CRowInt &bufi,const int n,const int nc,double alpha,int &info,double &threshold,double &rms,double &cvrms);`
- Line 92: `static void       DSSplitK(double &ca[],int &cc[],const int n,const int nc,int kmax,int &info,double &thresholds[],int &ni,double &cve);`
- Line 93: `static void       DSSplitK(CRowDouble &ca,CRowInt &cc,const int n,const int nc,int kmax,int &info,CRowDouble &thresholds,int &ni,double &cve);`
- Line 94: `static void       DSOptimalSplitK(double &ca[],int &cc[],const int n,const int nc,int kmax,int &info,double &thresholds[],int &ni,double &cve);`
- Line 95: `static void       DSOptimalSplitK(CRowDouble &ca,CRowInt &cc,const int n,const int nc,int kmax,int &info,CRowDouble &thresholds,int &ni,double &cve);`
- Line 98: `static double     XLnY(const double x,const double y);`
- Line 99: `static double     GetCV(CRowInt &cnt,const int nc);`
- Line 100: `static void       TieAddC(CRowInt &c,CRowInt &ties,const int ntie,const int nc,CRowInt &cnt);`
- Line 101: `static void       TieSubC(CRowInt &c,CRowInt &ties,const int ntie,const int nc,CRowInt &cnt);`
- Line 1990: `static const int  m_InnerNodeWidth;`
- Line 1991: `static const int  m_LeafNodeWdth;`
- Line 1992: `static const int  m_DFUseStrongSplits;`
- Line 1993: `static const int  m_DFUseEVS;`
- Line 1994: `static const int  m_DFUncompressedV0;`
- Line 1995: `static const int  m_DFCompressedV0;`
- Line 1996: `static const int  m_NeedTrnGini;`
- Line 1997: `static const int  m_NeedOOBGini;`
- Line 1998: `static const int  m_NeedPermutation;`
- Line 1999: `static const int  m_PermutationImportanceBatchSize;`
- Line 2002: `static void       DFCreateBuffer(CDecisionForest &model,CDecisionForestBuffer &buf);`
- Line 2003: `static void       DFBuilderCreate(CDecisionForestBuilder &s);`
- Line 2004: `static void       DFBuilderSetDataset(CDecisionForestBuilder &s,CMatrixDouble &xy,int npoints,int nvars,int nclasses);`
- Line 2005: `static void       DFBuilderSetRndVars(CDecisionForestBuilder &s,int rndvars);`
- Line 2006: `static void       DFBuilderSetRndVarsRatio(CDecisionForestBuilder &s,double f);`
- Line 2007: `static void       DFBuilderSetRndVarsAuto(CDecisionForestBuilder &s);`
- Line 2008: `static void       DFBuilderSetSubsampleRatio(CDecisionForestBuilder &s,double f);`
- Line 2009: `static void       DFBuilderSetSeed(CDecisionForestBuilder &s,int seedval);`
- Line 2010: `static void       DFBuilderSetRDFAlgo(CDecisionForestBuilder &s,int algotype);`
- Line 2011: `static void       DFBuilderSetRDFSplitStrength(CDecisionForestBuilder &s,int splitstrength);`
- Line 2012: `static void       DFBuilderSetImportanceTrnGini(CDecisionForestBuilder &s);`
- Line 2013: `static void       DFBuilderSetImportanceOOBGini(CDecisionForestBuilder &s);`
- Line 2014: `static void       DFBuilderSetImportancePermutation(CDecisionForestBuilder &s);`
- Line 2015: `static void       DFBuilderSetImportanceNone(CDecisionForestBuilder &s);`
- Line 2016: `static double     DFBuilderGetProgress(CDecisionForestBuilder &s);`
- Line 2017: `static double     DFBuilderPeekProgress(CDecisionForestBuilder &s);`
- Line 2018: `static void       DFBuilderBuildRandomForest(CDecisionForestBuilder &s,int ntrees,CDecisionForest &df,CDFReport &rep);`
- Line 2019: `static double     DFBinaryCompression(CDecisionForest &df);`
- Line 2020: `static double     DFBinaryCompression8(CDecisionForest &df);`
- Line 2021: `static void       DFProcess(CDecisionForest &df,double &x[],double &y[]);`
- Line 2022: `static void       DFProcess(CDecisionForest &df,CRowDouble &x,CRowDouble &y);`
- Line 2023: `static void       DFProcessI(CDecisionForest &df,double &x[],double &y[]);`
- Line 2024: `static void       DFProcessI(CDecisionForest &df,CRowDouble &x,CRowDouble &y);`
- Line 2025: `static double     DFProcess0(CDecisionForest &model,CRowDouble &x);`
- Line 2026: `static int        DFClassify(CDecisionForest &model,CRowDouble &x);`
- Line 2027: `static double     DFRelClsError(CDecisionForest &df,CMatrixDouble &xy,const int npoints);`
- Line 2028: `static double     DFAvgCE(CDecisionForest &df,CMatrixDouble &xy,const int npoints);`
- Line 2029: `static double     DFRMSError(CDecisionForest &df,CMatrixDouble &xy,const int npoints);`
- Line 2030: `static double     DFAvgError(CDecisionForest &df,CMatrixDouble &xy,const int npoints);`
- Line 2031: `static double     DFAvgRelError(CDecisionForest &df,CMatrixDouble &xy,const int npoints);`
- Line 2032: `static void       DFCopy(CDecisionForest &df1,CDecisionForest &df2);`
- Line 2033: `static void       DFAlloc(CSerializer &s,CDecisionForest &forest);`
- Line 2034: `static void       DFSerialize(CSerializer &s,CDecisionForest &forest);`
- Line 2035: `static void       DFUnserialize(CSerializer &s,CDecisionForest &forest);`
- Line 2037: `static void       DFBuildRandomDecisionForest(CMatrixDouble &xy,int npoints,int nvars,int nclasses,int ntrees,double r,int &info,CDecisionForest &df,CDFReport &rep);`
- Line 2038: `static void       DFBuildRandomDecisionForestX1(CMatrixDouble &xy,int npoints,int nvars,int nclasses,int ntrees,int nrndvars,double r,int &info,CDecisionForest &df,CDFReport &rep);`
- Line 2039: `static void       DFBuildInternal(CMatrixDouble &xy,int npoints,int nvars,int nclasses,int ntrees,int samplesize,int nfeatures,int flags,int &info,CDecisionForest &df,CDFReport &rep);`
- Line 2042: `static void       BuildRandomTree(CDecisionForestBuilder &s,int treeidx0,int treeidx1);`
- Line 2043: `static void       BuildRandomTreeRec(CDecisionForestBuilder &s,CDFWorkBuf &workbuf,int workingset,int varstoselect,CRowDouble &treebuf,CDFVoteBuf &votebuf,CHighQualityRandState &rs,int idx0,int idx1,int oobidx0,int oobidx1,double meanloss,double topmostmeanloss,int &treesize);`
- Line 2044: `static void       EstimateVariableImportance(CDecisionForestBuilder &s,int sessionseed,CDecisionForest &df,int ntrees,CDFReport &rep);`
- Line 2045: `static void       EstimatePermutationImportances(CDecisionForestBuilder &s,CDecisionForest &df,int ntrees,CDFPermimpBuf &permimpbuf,int idx0,int idx1);`
- Line 2046: `static void       CleanReport(CDecisionForestBuilder &s,CDFReport &rep);`
- Line 2047: `static double     MeanNRMS2(int nclasses,CRowInt &trnlabelsi,CRowDouble &trnlabelsr,int trnidx0,int trnidx1,CRowInt &tstlabelsi,CRowDouble &tstlabelsr,int tstidx0,int tstidx1,CRowInt &tmpi);`
- Line 2048: `static void       ChooseCurrentSplitDense(CDecisionForestBuilder &s,CDFWorkBuf &workbuf,int &varsinpool,int varstoselect,CHighQualityRandState &rs,int idx0,int idx1,int &varbest,double &splitbest);`
- Line 2049: `static void       EvaluateDenseSplit(CDecisionForestBuilder &s,CDFWorkBuf &workbuf,CHighQualityRandState &rs,int splitvar,int idx0,int idx1,int &info,double &split,double &rms);`
- Line 2050: `static void       ClassifierSplit(CDecisionForestBuilder &s,CDFWorkBuf &workbuf,CRowDouble &x,CRowInt &c,int n,CHighQualityRandState &rs,int &info,double &threshold,double &e,CRowDouble &sortrbuf,CRowInt &sortibuf);`
- Line 2051: `static void       RegressionSplit(CDecisionForestBuilder &s,CDFWorkBuf &workbuf,CRowDouble &x,CRowDouble &y,int n,int &info,double &threshold,double &e,CRowDouble &sortrbuf,CRowDouble &sortrbuf2);`
- Line 2052: `static double     GetSplit(CDecisionForestBuilder &s,double a,double b,CHighQualityRandState &rs);`
- Line 2053: `static void       OutputLeaf(CDecisionForestBuilder &s,CDFWorkBuf &workbuf,CRowDouble &treebuf,CDFVoteBuf &votebuf,int idx0,int idx1,int oobidx0,int oobidx1,int &treesize,double leafval);`
- Line 2054: `static void       AnalyzeAndPreprocessDataset(CDecisionForestBuilder &s);`
- Line 2055: `static void       MergeTrees(CDecisionForestBuilder &s,CDecisionForest &df);`
- Line 2056: `static void       ProcessVotingResults(CDecisionForestBuilder &s,int ntrees,CDFVoteBuf &buf,CDFReport &rep);`
- Line 2057: `static double     BinaryCompression(CDecisionForest &df,bool usemantissa8);`
- Line 2058: `static int        ComputeCompressedSizeRec(CDecisionForest &df,bool usemantissa8,int treeroot,int treepos,CRowInt &compressedsizes,bool savecompressedsizes);`
- Line 2059: `static void       CompressRec(CDecisionForest &df,bool usemantissa8,int treeroot,int treepos,CRowInt &compressedsizes,CRowInt &buf,int &dstoffs);`
- Line 2060: `static int        ComputeCompressedUintSize(int v);`
- Line 2061: `static void       StreamUint(CRowInt &buf,int &offs,int v);`
- Line 2062: `static int        UnstreamUint(CRowInt &buf,int &offs);`
- Line 2063: `static void       StreamFloat(CRowInt &buf,bool usemantissa8,int &offs,double v);`
- Line 2064: `static double     UnstreamFloat(CRowInt &buf,bool usemantissa8,int &off);`
- Line 2066: `static int        DFClsError(CDecisionForest &df,CMatrixDouble &xy,const int npoints);`
- Line 2067: `static void       DFProcessInternalUncompressed(CDecisionForest &df,int subtreeroot,int nodeoffs,CRowDouble &x,CRowDouble &y);`
- Line 2068: `static void       DFProcessInternalCompressed(CDecisionForest &df,int offs,CRowDouble &x,CRowDouble &y);`
- Line 5597: `static void       KMeansGenerate(CMatrixDouble &xy,const int npoints,const int nvars,const int k,const int restarts,int &info,CMatrixDouble &c,int &xyc[]);`
- Line 5600: `static bool       SelectCenterPP(CMatrixDouble &xy,const int npoints,const int nvars,CMatrixDouble &centers,bool &cbusycenters[],const int ccnt,double &d2[],double &p[],double &tmp[]);`
- Line 5902: `static void       FisherLDA(CMatrixDouble &xy,const int npoints,const int nvars,const int nclasses,int &info,double &w[]);`
- Line 5903: `static void       FisherLDA(CMatrixDouble &xy,const int npoints,const int nvars,const int nclasses,int &info,CRowDouble &w);`
- Line 5904: `static void       FisherLDAN(CMatrixDouble &xy,const int npoints,const int nvars,const int nclasses,int &info,CMatrixDouble &w);`
- Line 6457: `static const int  m_lrvnum;`
- Line 6459: `static void       LRBuild(CMatrixDouble &xy,const int npoints,const int nvars,int &info,CLinearModel &lm,CLRReport &ar);`
- Line 6460: `static void       LRBuildS(CMatrixDouble &xy,double &s[],const int npoints,const int nvars,int &info,CLinearModel &lm,CLRReport &ar);`
- Line 6461: `static void       LRBuildS(CMatrixDouble &xy,CRowDouble &s,const int npoints,const int nvars,int &info,CLinearModel &lm,CLRReport &ar);`
- Line 6462: `static void       LRBuildZS(CMatrixDouble &xy,double &s[],const int npoints,const int nvars,int &info,CLinearModel &lm,CLRReport &ar);`
- Line 6463: `static void       LRBuildZS(CMatrixDouble &xy,CRowDouble &s,const int npoints,const int nvars,int &info,CLinearModel &lm,CLRReport &ar);`
- Line 6464: `static void       LRBuildZ(CMatrixDouble &xy,const int npoints,const int nvars,int &info,CLinearModel &lm,CLRReport &ar);`
- Line 6465: `static void       LRUnpack(CLinearModel &lm,double &v[],int &nvars);`
- Line 6466: `static void       LRUnpack(CLinearModel &lm,CRowDouble &v,int &nvars);`
- Line 6467: `static void       LRPack(double &v[],const int nvars,CLinearModel &lm);`
- Line 6468: `static void       LRPack(CRowDouble &v,const int nvars,CLinearModel &lm);`
- Line 6469: `static double     LRProcess(CLinearModel &lm,double &x[]);`
- Line 6470: `static double     LRProcess(CLinearModel &lm,CRowDouble &x);`
- Line 6471: `static double     LRRMSError(CLinearModel &lm,CMatrixDouble &xy,const int npoints);`
- Line 6472: `static double     LRAvgError(CLinearModel &lm,CMatrixDouble &xy,const int npoints);`
- Line 6473: `static double     LRAvgRelError(CLinearModel &lm,CMatrixDouble &xy,const int npoints);`
- Line 6474: `static void       LRCopy(CLinearModel &lm1,CLinearModel &lm2);`
- Line 6475: `static void       LRLines(CMatrixDouble &xy,double &s[],const int n,int &info,double &a,double &b,double &vara,double &varb,double &covab,double &corrab,double &p);`
- Line 6476: `static void       LRLines(CMatrixDouble &xy,CRowDouble &s,const int n,int &info,double &a,double &b,double &vara,double &varb,double &covab,double &corrab,double &p);`
- Line 6477: `static void       LRLine(CMatrixDouble &xy,const int n,int &info,double &a,double &b);`
- Line 6480: `static void       LRInternal(CMatrixDouble &xy,CRowDouble &s,const int npoints,const int nvars,int &info,CLinearModel &lm,CLRReport &ar);`
- Line 7537: `static const int  m_mlpvnum;`
- Line 7538: `static const int  m_mlpfirstversion;`
- Line 7539: `static const int  m_nfieldwidth;`
- Line 7540: `static const int  m_hlconm_nfieldwidth;`
- Line 7541: `static const int  m_hlm_nfieldwidth;`
- Line 7542: `static const int  m_gradbasecasecost;`
- Line 7543: `static const int  m_microbatchsize;`
- Line 7545: `static int        MLPGradSplitCost(void);`
- Line 7546: `static int        MLPGradSplitSize(void);`
- Line 7547: `static void       MLPCreate0(const int nin,const int nout,CMultilayerPerceptron &network);`
- Line 7548: `static void       MLPCreate1(const int nin,const int nhid,const int nout,CMultilayerPerceptron &network);`
- Line 7549: `static void       MLPCreate2(const int nin,const int nhid1,const int nhid2,const int nout,CMultilayerPerceptron &network);`
- Line 7550: `static void       MLPCreateB0(const int nin,const int nout,const double b,double d,CMultilayerPerceptron &network);`
- Line 7551: `static void       MLPCreateB1(const int nin,const int nhid,const int nout,const double b,double d,CMultilayerPerceptron &network);`
- Line 7552: `static void       MLPCreateB2(const int nin,const int nhid1,const int nhid2,const int nout,const double b,double d,CMultilayerPerceptron &network);`
- Line 7553: `static void       MLPCreateR0(const int nin,const int nout,const double a,const double b,CMultilayerPerceptron &network);`
- Line 7554: `static void       MLPCreateR1(const int nin,const int nhid,const int nout,const double a,const double b,CMultilayerPerceptron &network);`
- Line 7555: `static void       MLPCreateR2(const int nin,const int nhid1,const int nhid2,const int nout,const double a,const double b,CMultilayerPerceptron &network);`
- Line 7556: `static void       MLPCreateC0(const int nin,const int nout,CMultilayerPerceptron &network);`
- Line 7557: `static void       MLPCreateC1(const int nin,const int nhid,const int nout,CMultilayerPerceptron &network);`
- Line 7558: `static void       MLPCreateC2(const int nin,const int nhid1,const int nhid2,const int nout,CMultilayerPerceptron &network);`
- Line 7559: `static void       MLPCopy(const CMultilayerPerceptron &network1,CMultilayerPerceptron &network2);`
- Line 7560: `static bool       MLPSameArchitecture(CMultilayerPerceptron &network1,CMultilayerPerceptron &network2);`
- Line 7561: `static void       MLPCopyTunableParameters(CMultilayerPerceptron &network1,CMultilayerPerceptron &network2);`
- Line 7562: `static void       MLPExportTunableParameters(CMultilayerPerceptron &network,CRowDouble &p,int &pcount);`
- Line 7563: `static void       MLPImportTunableParameters(CMultilayerPerceptron &network,CRowDouble &p);`
- Line 7564: `static void       MLPSerializeOld(CMultilayerPerceptron &network,double &ra[],int &rlen);`
- Line 7565: `static void       MLPSerializeOld(CMultilayerPerceptron &network,CRowDouble &ra,int &rlen);`
- Line 7566: `static void       MLPUnserializeOld(double &ra[],CMultilayerPerceptron &network);`
- Line 7567: `static void       MLPUnserializeOld(CRowDouble &ra,CMultilayerPerceptron &network);`
- Line 7568: `static void       MLPRandomize(CMultilayerPerceptron &network);`
- Line 7569: `static void       MLPRandomizeFull(CMultilayerPerceptron &network);`
- Line 7570: `static void       MLPInitPreprocessor(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize);`
- Line 7571: `static void       MLPInitPreprocessorSparse(CMultilayerPerceptron &network,CSparseMatrix &xy,int ssize);`
- Line 7572: `static void       MLPInitPreprocessorSubset(CMultilayerPerceptron &network,CMatrixDouble &xy,int setsize,CRowInt &idx,int subsetsize);`
- Line 7573: `static void       MLPInitPreprocessorSparseSubset(CMultilayerPerceptron &network,CSparseMatrix &xy,int setsize,CRowInt &idx,int subsetsize);`
- Line 7574: `static void       MLPProperties(CMultilayerPerceptron &network,int &nin,int &nout,int &wcount);`
- Line 7575: `static int        MLPNTotal(CMultilayerPerceptron &network);`
- Line 7576: `static int        MLPGetInputsCount(CMultilayerPerceptron &network);`
- Line 7577: `static int        MLPGetOutputsCount(CMultilayerPerceptron &network);`
- Line 7578: `static int        MLPGetWeightsCount(CMultilayerPerceptron &network);`
- Line 7579: `static bool       MLPIsSoftMax(CMultilayerPerceptron &network);`
- Line 7580: `static int        MLPGetLayersCount(CMultilayerPerceptron &network);`
- Line 7581: `static int        MLPGetLayerSize(CMultilayerPerceptron &network,const int k);`
- Line 7582: `static void       MLPGetInputScaling(CMultilayerPerceptron &network,const int i,double &mean,double &sigma);`
- Line 7583: `static void       MLPGetOutputScaling(CMultilayerPerceptron &network,const int i,double &mean,double &sigma);`
- Line 7584: `static void       MLPGetNeuronInfo(CMultilayerPerceptron &network,const int k,const int i,int &fkind,double &threshold);`
- Line 7585: `static double     MLPGetWeight(CMultilayerPerceptron &network,const int k0,const int i0,const int k1,const int i1);`
- Line 7586: `static void       MLPSetInputScaling(CMultilayerPerceptron &network,const int i,const double mean,double sigma);`
- Line 7587: `static void       MLPSetOutputScaling(CMultilayerPerceptron &network,const int i,const double mean,double sigma);`
- Line 7588: `static void       MLPSetNeuronInfo(CMultilayerPerceptron &network,const int k,const int i,const int fkind,const double threshold);`
- Line 7589: `static void       MLPSetWeight(CMultilayerPerceptron &network,const int k0,const int i0,const int k1,const int i1,const double w);`
- Line 7590: `static void       MLPActivationFunction(double net,const int k,double &f,double &df,double &d2f);`
- Line 7591: `static void       MLPProcess(CMultilayerPerceptron &network,double &x[],double &y[]);`
- Line 7592: `static void       MLPProcess(CMultilayerPerceptron &network,CRowDouble &x,CRowDouble &y);`
- Line 7593: `static void       MLPProcessI(CMultilayerPerceptron &network,double &x[],double &y[]);`
- Line 7594: `static void       MLPProcessI(CMultilayerPerceptron &network,CRowDouble &x,CRowDouble &y);`
- Line 7595: `static double     MLPError(CMultilayerPerceptron &network,CMatrixDouble &xy,const int npoints);`
- Line 7596: `static double     MLPErrorSparse(CMultilayerPerceptron &network,CSparseMatrix &xy,int npoints);`
- Line 7597: `static double     MLPErrorN(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize);`
- Line 7598: `static int        MLPClsError(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize);`
- Line 7599: `static double     MLPRelClsError(CMultilayerPerceptron &network,CMatrixDouble &xy,const int npoints);`
- Line 7600: `static double     MLPRelClsErrorSparse(CMultilayerPerceptron &network,CSparseMatrix &xy,int npoints);`
- Line 7601: `static double     MLPAvgCE(CMultilayerPerceptron &network,CMatrixDouble &xy,const int npoints);`
- Line 7602: `static double     MLPAvgCESparse(CMultilayerPerceptron &network,CSparseMatrix &xy,int npoints);`
- Line 7603: `static double     MLPRMSError(CMultilayerPerceptron &network,CMatrixDouble &xy,const int npoints);`
- Line 7604: `static double     MLPRMSErrorSparse(CMultilayerPerceptron &network,CSparseMatrix &xy,int npoints);`
- Line 7605: `static double     MLPAvgError(CMultilayerPerceptron &network,CMatrixDouble &xy,const int npoints);`
- Line 7606: `static double     MLPAvgErrorSparse(CMultilayerPerceptron &network,CSparseMatrix &xy,int npoints);`
- Line 7607: `static double     MLPAvgRelError(CMultilayerPerceptron &network,CMatrixDouble &xy,const int npoints);`
- Line 7608: `static double     MLPAvgRelErrorSparse(CMultilayerPerceptron &network,CSparseMatrix &xy,int npoints);`
- Line 7609: `static void       MLPGrad(CMultilayerPerceptron &network,double &x[],double &desiredy[],double &e,double &grad[]);`
- Line 7610: `static void       MLPGrad(CMultilayerPerceptron &network,CRowDouble &x,CRowDouble &desiredy,double &e,CRowDouble &grad);`
- Line 7611: `static void       MLPGradN(CMultilayerPerceptron &network,double &x[],double &desiredy[],double &e,double &grad[]);`
- Line 7612: `static void       MLPGradN(CMultilayerPerceptron &network,CRowDouble &x,CRowDouble &desiredy,double &e,CRowDouble &grad);`
- Line 7613: `static void       MLPGradBatch(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize,double &e,double &grad[]);`
- Line 7614: `static void       MLPGradBatch(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize,double &e,CRowDouble &grad);`
- Line 7615: `static void       MLPGradBatchSparse(CMultilayerPerceptron &network,CSparseMatrix &xy,int ssize,double &e,CRowDouble &grad);`
- Line 7616: `static void       MLPGradBatchSubset(CMultilayerPerceptron &network,CMatrixDouble &xy,int setsize,CRowInt &idx,int subsetsize,double &e,CRowDouble &grad);`
- Line 7617: `static void       MLPGradBatchSparseSubset(CMultilayerPerceptron &network,CSparseMatrix &xy,int setsize,CRowInt &idx,int subsetsize,double &e,CRowDouble &grad);`
- Line 7618: `static void       MLPGradBatchX(CMultilayerPerceptron &network,CMatrixDouble &densexy,CSparseMatrix &sparsexy,int datasetsize,int datasettype,CRowInt &idx,int subset0,int subset1,int subsettype,double &e,CRowDouble &grad);`
- Line 7619: `static void       MLPGradNBatch(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize,double &e,double &grad[]);`
- Line 7620: `static void       MLPGradNBatch(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize,double &e,CRowDouble &grad);`
- Line 7621: `static void       MLPHessianNBatch(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize,double &e,double &grad[],CMatrixDouble &h);`
- Line 7622: `static void       MLPHessianNBatch(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize,double &e,CRowDouble &grad,CMatrixDouble &h);`
- Line 7623: `static void       MLPHessianBatch(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize,double &e,double &grad[],CMatrixDouble &h);`
- Line 7624: `static void       MLPHessianBatch(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize,double &e,CRowDouble &grad,CMatrixDouble &h);`
- Line 7625: `static void       MLPInternalProcessVector(int &structinfo[],double &weights[],double &columnmeans[],double &columnsigmas[],double &neurons[],double &dfdnet[],double &x[],double &y[]);`
- Line 7626: `static void       MLPInternalProcessVector(CRowInt &structinfo,CRowDouble &weights,CRowDouble &columnmeans,CRowDouble &columnsigmas,CRowDouble &neurons,CRowDouble &dfdnet,CRowDouble &x,CRowDouble &y);`
- Line 7627: `static void       MLPAlloc(CSerializer &s,CMultilayerPerceptron &network);`
- Line 7628: `static void       MLPSerialize(CSerializer &s,CMultilayerPerceptron &network);`
- Line 7629: `static void       MLPUnserialize(CSerializer &s,CMultilayerPerceptron &network);`
- Line 7630: `static void       MLPAllErrorsSubset(CMultilayerPerceptron &network,CMatrixDouble &xy,int setsize,CRowInt &subset,int subsetsize,CModelErrors &rep);`
- Line 7631: `static void       MLPAllErrorsSparseSubset(CMultilayerPerceptron &network,CSparseMatrix &xy,int setsize,CRowInt &subset,int subsetsize,CModelErrors &rep);`
- Line 7632: `static double     MLPErrorSubset(CMultilayerPerceptron &network,CMatrixDouble &xy,int setsize,CRowInt &subset,int subsetsize);`
- Line 7633: `static double     MLPErrorSparseSubset(CMultilayerPerceptron &network,CSparseMatrix &xy,int setsize,CRowInt &subset,int subsetsize);`
- Line 7634: `static void       MLPAllErrorsX(CMultilayerPerceptron &network,CMatrixDouble &densexy,CSparseMatrix &sparsexy,int datasetsize,int datasettype,CRowInt &idx,int subset0,int subset1,int subsettype,CModelErrors &rep);`
- Line 7637: `static void       AddInputLayer(const int ncount,CRowInt &lsizes,CRowInt &ltypes,CRowInt &lconnfirst,CRowInt &lconnlast,int &lastproc);`
- Line 7638: `static void       AddBiasedSummatorLayer(const int ncount,CRowInt &lsizes,CRowInt &ltypes,CRowInt &lconnfirst,CRowInt &lconnlast,int &lastproc);`
- Line 7639: `static void       AddActivationLayer(const int functype,CRowInt &lsizes,CRowInt &ltypes,CRowInt &lconnfirst,CRowInt &lconnlast,int &lastproc);`
- Line 7640: `static void       AddZeroLayer(CRowInt &lsizes,CRowInt &ltypes,CRowInt &lconnfirst,CRowInt &lconnlast,int &lastproc);`
- Line 7641: `static void       HLAddInputLayer(CMultilayerPerceptron &network,int &connidx,int &neuroidx,int &structinfoidx,int nin);`
- Line 7642: `static void       HLAddOutputLayer(CMultilayerPerceptron &network,int &connidx,int &neuroidx,int &structinfoidx,int &weightsidx,const int k,const int nprev,const int nout,const bool iscls,const bool islinearout);`
- Line 7643: `static void       HLAddHiddenLayer(CMultilayerPerceptron &network,int &connidx,int &neuroidx,int &structinfoidx,int &weightsidx,const int k,const int nprev,const int ncur);`
- Line 7644: `static void       FillHighLevelInformation(CMultilayerPerceptron &network,const int nin,const int nhid1,const int nhid2,const int nout,const bool iscls,const bool islinearout);`
- Line 7645: `static void       MLPCreate(const int nin,const int nout,CRowInt &lsizes,CRowInt &ltypes,CRowInt &lconnfirst,CRowInt &lconnlast,const int layerscount,const bool isclsnet,CMultilayerPerceptron &network);`
- Line 7646: `static void       MLPHessianBatchInternal(CMultilayerPerceptron &network,CMatrixDouble &xy,const int ssize,const bool naturalerr,double &e,CRowDouble &grad,CMatrixDouble &h);`
- Line 7647: `static void       MLPInternalCalculateGradient(CMultilayerPerceptron &network,CRowDouble &neurons,CRowDouble &weights,CRowDouble &derror,CRowDouble &grad,const bool naturalerrorfunc);`
- Line 7648: `static void       MLPChunkedGradient(CMultilayerPerceptron &network,CMatrixDouble &xy,const int cstart,const int csize,CRowDouble &batch4buf,CRowDouble &hpcbuf,double &e,const bool naturalerrorfunc);`
- Line 7649: `static void       MLPChunkedProcess(CMultilayerPerceptron &network,CMatrixDouble &xy,int cstart,int csize,CRowDouble &batch4buf,CRowDouble &hpcbuf);`
- Line 7650: `static double     SafeCrossEntropy(const double t,const double z);`
- Line 7651: `static void       RandomizeBackwardPass(CMultilayerPerceptron &network,int neuronidx,double v);`
- Line 13658: `static const double m_xtol;`
- Line 13659: `static const double m_ftol;`
- Line 13660: `static const double m_gtol;`
- Line 13661: `static const int  m_maxfev;`
- Line 13662: `static const double m_stpmin;`
- Line 13663: `static const double m_stpmax;`
- Line 13664: `static const int  m_logitvnum;`
- Line 13666: `static void       MNLTrainH(CMatrixDouble &xy,const int npoints,const int nvars,const int nclasses,int &info,CLogitModel &lm,CMNLReport &rep);`
- Line 13667: `static void       MNLProcess(CLogitModel &lm,double &x[],double &y[]);`
- Line 13668: `static void       MNLProcess(CLogitModel &lm,CRowDouble &x,CRowDouble &y);`
- Line 13669: `static void       MNLProcessI(CLogitModel &lm,double &x[],double &y[]);`
- Line 13670: `static void       MNLProcessI(CLogitModel &lm,CRowDouble &x,CRowDouble &y);`
- Line 13671: `static void       MNLUnpack(CLogitModel &lm,CMatrixDouble &a,int &nvars,int &nclasses);`
- Line 13672: `static void       MNLPack(CMatrixDouble &a,const int nvars,const int nclasses,CLogitModel &lm);`
- Line 13673: `static void       MNLCopy(CLogitModel &lm1,CLogitModel &lm2);`
- Line 13674: `static double     MNLAvgCE(CLogitModel &lm,CMatrixDouble &xy,const int npoints);`
- Line 13675: `static double     MNLRelClsError(CLogitModel &lm,CMatrixDouble &xy,const int npoints);`
- Line 13676: `static double     MNLRMSError(CLogitModel &lm,CMatrixDouble &xy,const int npoints);`
- Line 13677: `static double     MNLAvgError(CLogitModel &lm,CMatrixDouble &xy,const int npoints);`
- Line 13678: `static double     MNLAvgRelError(CLogitModel &lm,CMatrixDouble &xy,const int ssize);`
- Line 13679: `static int        MNLClsError(CLogitModel &lm,CMatrixDouble &xy,const int npoints);`
- Line 13682: `static void       MNLIExp(CRowDouble &w,CRowDouble &x);`
- Line 13683: `static void       MNLAllErrors(CLogitModel &lm,CMatrixDouble &xy,const int npoints,double &relcls,double &avgce,double &rms,double &avg,double &avgrel);`
- Line 13684: `static void       MNLMCSrch(const int n,CRowDouble &x,double &f,CRowDouble &g,CRowDouble &s,double &stp,int &info,int &nfev,CRowDouble &wa,CLogitMCState &state,int &stage);`
- Line 13685: `static void       MNLMCStep(double &stx,double &fx,double &dx,double &sty,double &fy,double &dy,double &stp,const double fp,const double dp,bool &brackt,const double stmin,const double stmax,int &info);`
- Line 15115: `static const double m_xtol;`
- Line 15117: `static void       MCPDCreate(const int n,CMCPDState &s);`
- Line 15118: `static void       MCPDCreateEntry(const int n,const int entrystate,CMCPDState &s);`
- Line 15119: `static void       MCPDCreateExit(const int n,const int exitstate,CMCPDState &s);`
- Line 15120: `static void       MCPDCreateEntryExit(const int n,const int entrystate,const int exitstate,CMCPDState &s);`
- Line 15121: `static void       MCPDAddTrack(CMCPDState &s,CMatrixDouble &xy,const int k);`
- Line 15122: `static void       MCPDSetEC(CMCPDState &s,CMatrixDouble &ec);`
- Line 15123: `static void       MCPDAddEC(CMCPDState &s,const int i,const int j,const double c);`
- Line 15124: `static void       MCPDSetBC(CMCPDState &s,CMatrixDouble &bndl,CMatrixDouble &bndu);`
- Line 15125: `static void       MCPDAddBC(CMCPDState &s,const int i,const int j,double bndl,double bndu);`
- Line 15126: `static void       MCPDSetLC(CMCPDState &s,CMatrixDouble &c,int &ct[],const int k);`
- Line 15127: `static void       MCPDSetLC(CMCPDState &s,CMatrixDouble &c,CRowInt &ct,const int k);`
- Line 15128: `static void       MCPDSetTikhonovRegularizer(CMCPDState &s,const double v);`
- Line 15129: `static void       MCPDSetPrior(CMCPDState &s,CMatrixDouble &cpp);`
- Line 15130: `static void       MCPDSetPredictionWeights(CMCPDState &s,double &pw[]);`
- Line 15131: `static void       MCPDSetPredictionWeights(CMCPDState &s,CRowDouble &pw);`
- Line 15132: `static void       MCPDSolve(CMCPDState &s);`
- Line 15133: `static void       MCPDResults(CMCPDState &s,CMatrixDouble &p,CMCPDReport &rep);`
- Line 15136: `static void       MCPDInit(const int n,const int entrystate,const int exitstate,CMCPDState &s);`
- Line 16672: `static const double m_mindecay;`
- Line 16673: `static const int    m_defaultlbfgsfactor;`
- Line 16675: `static void       MLPTrainLM(CMultilayerPerceptron &network,CMatrixDouble &xy,const int npoints,double decay,const int restarts,int &info,CMLPReport &rep);`
- Line 16676: `static void       MLPTrainLBFGS(CMultilayerPerceptron &network,CMatrixDouble &xy,const int npoints,double decay,const int restarts,const double wstep,int maxits,int &info,CMLPReport &rep);`
- Line 16677: `static void       MLPTrainES(CMultilayerPerceptron &network,CMatrixDouble &trnxy,const int trnsize,CMatrixDouble &valxy,const int valsize,const double decay,int restarts,int &info,CMLPReport &rep);`
- Line 16678: `static void       MLPKFoldCVLBFGS(CMultilayerPerceptron &network,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,const double wstep,const int maxits,const int foldscount,int &info,CMLPReport &rep,CMLPCVReport &cvrep);`
- Line 16679: `static void       MLPKFoldCVLM(CMultilayerPerceptron &network,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,int foldscount,int &info,CMLPReport &rep,CMLPCVReport &cvrep);`
- Line 16680: `static void       MLPCreateTrainer(int nin,int nout,CMLPTrainer &s);`
- Line 16681: `static void       MLPCreateTrainerCls(int nin,int nclasses,CMLPTrainer &s);`
- Line 16682: `static void       MLPSetDataset(CMLPTrainer &s,CMatrixDouble &xy,int npoints);`
- Line 16683: `static void       MLPSetSparseDataset(CMLPTrainer &s,CSparseMatrix &xy,int npoints);`
- Line 16684: `static void       MLPSetDecay(CMLPTrainer &s,double decay);`
- Line 16685: `static void       MLPSetCond(CMLPTrainer &s,double wstep,int maxits);`
- Line 16686: `static void       MLPSetAlgoBatch(CMLPTrainer &s);`
- Line 16687: `static void       MLPTrainNetwork(CMLPTrainer &s,CMultilayerPerceptron &network,int nrestarts,CMLPReport &rep);`
- Line 16688: `static void       MLPStartTraining(CMLPTrainer &s,CMultilayerPerceptron &network,bool randomstart);`
- Line 16689: `static bool       MLPContinueTraining(CMLPTrainer &s,CMultilayerPerceptron &network);`
- Line 16690: `static void       MLPEBaggingLM(CMLPEnsemble &ensemble,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,int &info,CMLPReport &rep,CMLPCVReport &ooberrors);`
- Line 16691: `static void       MLPEBaggingLBFGS(CMLPEnsemble &ensemble,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,const double wstep,const int maxits,int &info,CMLPReport &rep,CMLPCVReport &ooberrors);`
- Line 16692: `static void       MLPETrainES(CMLPEnsemble &ensemble,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,int &info,CMLPReport &rep);`
- Line 16693: `static void       MLPTrainEnsembleES(CMLPTrainer &s,CMLPEnsemble &ensemble,int nrestarts,CMLPReport &rep);`
- Line 16696: `static void       MLPKFoldCVGeneral(CMultilayerPerceptron &n,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,const int foldscount,const bool lmalgorithm,const double wstep,const int maxits,int &info,CMLPReport &rep,CMLPCVReport &cvrep);`
- Line 16697: `static void       MLPKFoldSplit(CMatrixDouble &xy,const int npoints,const int nclasses,const int foldscount,const bool stratifiedsplits,CRowInt &folds);`
- Line 16698: `static void       MLPTrainNetworkX(CMLPTrainer &s,int nrestarts,int algokind,CRowInt &trnsubset,int trnsubsetsize,CRowInt &valsubset,int valsubsetsize,CMultilayerPerceptron &network,CMLPReport &rep);`
- Line 16699: `static void       MLPTrainEnsembleX(CMLPTrainer &s,CMLPEnsemble &ensemble,int idx0,int idx1,int nrestarts,int trainingmethod,int ngrad);`
- Line 16700: `static void       MLPStartTrainingX(CMLPTrainer &s,bool randomstart,int algokind,CRowInt &subset,int subsetsize,CSMLPTrnSession &session);`
- Line 16701: `static bool       MLPContinueTrainingX(CMLPTrainer &s,CRowInt &subset,int subsetsize,int &ngradbatch,CSMLPTrnSession &session);`
- Line 16702: `static bool       MLPContinueTrainingX_lbl1(CMLPTrainer &s,CRowInt &subset,int subsetsize,int &ngradbatch,CSMLPTrnSession &session,double &decay);`
- Line 16703: `static bool       MLPContinueTrainingX_lbl3(CMLPTrainer &s,CRowInt &subset,int subsetsize,int &ngradbatch,CSMLPTrnSession &session,double &decay);`
- Line 16704: `static void       MLPEBaggingInternal(CMLPEnsemble &ensemble,CMatrixDouble &xy,int npoints,double decay,int restarts,double wstep,int maxits,bool lmalgorithm,int &info,CMLPReport &rep,CMLPCVReport &ooberrors);`
- Line 16705: `static void       InitMLPTrnSession(CMultilayerPerceptron &networktrained,bool randomizenetwork,CMLPTrainer &trainer,CSMLPTrnSession &session);`
- Line 18900: `static const int  m_mlpefirstversion;`
- Line 18902: `static void       MLPECreate0(const int nin,const int nout,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18903: `static void       MLPECreate1(const int nin,const int nhid,const int nout,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18904: `static void       MLPECreate2(const int nin,const int nhid1,const int nhid2,const int nout,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18905: `static void       MLPECreateB0(const int nin,const int nout,const double b,const double d,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18906: `static void       MLPECreateB1(const int nin,const int nhid,const int nout,const double b,const double d,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18907: `static void       MLPECreateB2(const int nin,const int nhid1,const int nhid2,const int nout,const double b,const double d,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18908: `static void       MLPECreateR0(const int nin,const int nout,const double a,const double b,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18909: `static void       MLPECreateR1(const int nin,const int nhid,const int nout,const double a,const double b,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18910: `static void       MLPECreateR2(const int nin,const int nhid1,const int nhid2,const int nout,const double a,const double b,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18911: `static void       MLPECreateC0(const int nin,const int nout,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18912: `static void       MLPECreateC1(const int nin,const int nhid,const int nout,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18913: `static void       MLPECreateC2(const int nin,const int nhid1,const int nhid2,const int nout,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18914: `static void       MLPECreateFromNetwork(CMultilayerPerceptron &network,const int ensemblesize,CMLPEnsemble &ensemble);`
- Line 18915: `static void       MLPECopy(CMLPEnsemble &ensemble1,CMLPEnsemble &ensemble2);`
- Line 18916: `static void       MLPEAlloc(CSerializer &s,CMLPEnsemble &ensemble);`
- Line 18917: `static void       MLPESerialize(CSerializer &s,CMLPEnsemble &ensemble);`
- Line 18918: `static void       MLPEUnserialize(CSerializer &s,CMLPEnsemble &ensemble);`
- Line 18919: `static void       MLPERandomize(CMLPEnsemble &ensemble);`
- Line 18920: `static void       MLPEProperties(CMLPEnsemble &ensemble,int &nin,int &nout);`
- Line 18921: `static bool       MLPEIsSoftMax(CMLPEnsemble &ensemble);`
- Line 18922: `static void       MLPEProcess(CMLPEnsemble &ensemble,double &x[],double &y[]);`
- Line 18923: `static void       MLPEProcess(CMLPEnsemble &ensemble,CRowDouble &x,CRowDouble &y);`
- Line 18924: `static void       MLPEProcessI(CMLPEnsemble &ensemble,double &x[],double &y[]);`
- Line 18925: `static void       MLPEProcessI(CMLPEnsemble &ensemble,CRowDouble &x,CRowDouble &y);`
- Line 18926: `static void       MLPEAllErrorsX(CMLPEnsemble &ensemble,CMatrixDouble &densexy,CSparseMatrix &sparsexy,int datasetsize,int datasettype,CRowInt &idx,int subset0,int subset1,int subsettype,CModelErrors &rep);`
- Line 18927: `static void       MLPEAllerrorsSparse(CMLPEnsemble &ensemble,CSparseMatrix &xy,int npoints,double &relcls,double &avgce,double &rms,double &avg,double &avgrel);`
- Line 18928: `static double     MLPERelClsError(CMLPEnsemble &ensemble,CMatrixDouble &xy,const int npoints);`
- Line 18929: `static double     MLPEAvgCE(CMLPEnsemble &ensemble,CMatrixDouble &xy,const int npoints);`
- Line 18930: `static double     MLPERMSError(CMLPEnsemble &ensemble,CMatrixDouble &xy,const int npoints);`
- Line 18931: `static double     MLPEAvgError(CMLPEnsemble &ensemble,CMatrixDouble &xy,const int npoints);`
- Line 18932: `static double     MLPEAvgRelError(CMLPEnsemble &ensemble,CMatrixDouble &xy,const int npoints);`
- Line 18935: `static void       MLPEAllErrors(CMLPEnsemble &ensemble,CMatrixDouble &xy,const int npoints,double &relcls,double &avgce,double &rms,double &avg,double &avgrel);`
- Line 18936: `static void       MLPEBaggingInternal(CMLPEnsemble &ensemble,CMatrixDouble &xy,const int npoints,const double decay,const int restarts,const double wstep,const int maxits,const bool lmalgorithm,int &info,CMLPReport &rep,CMLPCVReport &ooberrors);`
- Line 20120: `static void       PCABuildBasis(CMatrixDouble &x,const int npoints,const int nvars,int &info,double &s2[],CMatrixDouble &v);`
- Line 20121: `static void       PCABuildBasis(CMatrixDouble &x,const int npoints,const int nvars,int &info,CRowDouble &s2,CMatrixDouble &v);`
- Line 20122: `static void       PCATruncatedSubSpace(CMatrixDouble &x,int npoints,int nvars,int nneeded,double eps,int maxits,CRowDouble &s2,CMatrixDouble &v);`
- Line 20123: `static void       PCATruncatedSubSpaceSparse(CSparseMatrix &x,int npoints,int nvars,int nneeded,double eps,int maxits,CRowDouble &s2,CMatrixDouble &v);`
- Line 20750: `static const int  m_kmeansblocksize;`
- Line 20751: `static const int  m_kmeansparalleldim;`
- Line 20752: `static const int  m_kmeansparallelk;`
- Line 20753: `static const double m_complexitymultiplier;`
- Line 20755: `static void       ClusterizerCreate(CClusterizerState &s);`
- Line 20756: `static void       ClusterizerSetPoints(CClusterizerState &s,CMatrixDouble &xy,int npoints,int nfeatures,int disttype);`
- Line 20757: `static void       ClusterizerSetDistances(CClusterizerState &s,CMatrixDouble &d,int npoints,bool IsUpper);`
- Line 20758: `static void       ClusterizerSetAHCAlgo(CClusterizerState &s,int algo);`
- Line 20759: `static void       ClusterizerSetKMeansLimits(CClusterizerState &s,int restarts,int maxits);`
- Line 20760: `static void       ClusterizerSetKMeansInit(CClusterizerState &s,int initalgo);`
- Line 20761: `static void       ClusterizerSetSeed(CClusterizerState &s,int seed);`
- Line 20762: `static void       ClusterizerRunAHC(CClusterizerState &s,CAHCReport &rep);`
- Line 20763: `static void       ClusterizerRunKMeans(CClusterizerState &s,int k,CKmeansReport &rep);`
- Line 20764: `static void       ClusterizerGetDistances(CMatrixDouble &xy,int npoints,int nfeatures,int disttype,CMatrixDouble &d);`
- Line 20765: `static void       ClusterizerGetDistancesBuf(CApBuff &buf,CMatrixDouble &xy,int npoints,int nfeatures,int disttype,CMatrixDouble &d);`
- Line 20766: `static void       ClusterizerGetKClusters(CAHCReport &rep,int k,CRowInt &cidx,CRowInt &cz);`
- Line 20767: `static void       ClusterizerSeparatedByDist(CAHCReport &rep,double r,int &k,CRowInt &cidx,CRowInt &cz);`
- Line 20768: `static void       ClusterizerSeparatedByCorr(CAHCReport &rep,double r,int &k,CRowInt &cidx,CRowInt &cz);`
- Line 20769: `static void       KMeansGenerateInternal(CMatrixDouble &xy,int npoints,int nvars,int k,int initalgo,int seed,int maxits,`
- Line 20772: `static void       KMeansUpdateDistances(CMatrixDouble &xy,int idx0,int idx1,int nvars,CMatrixDouble &ct,int cidx0,int cidx1,CRowInt &xyc,CRowDouble &xydist2);`
- Line 20775: `static void       SelectInitialCenters(CMatrixDouble &xy,int npoints,int nvars,int initalgo,CHighQualityRandState &rs,int k,CMatrixDouble &ct,CApBuff &initbuf);`
- Line 20776: `static bool       FixCenters(CMatrixDouble &xy,int npoints,int nvars,CMatrixDouble &ct,int k,CApBuff &initbuf);`
- Line 20777: `static void       ClusterizerRunAHCInternal(CClusterizerState &s,CMatrixDouble &d,CAHCReport &rep);`
- Line 20778: `static void       EvaluateDistanceMatrixRec(CMatrixDouble &xy,int nfeatures,int disttype,CMatrixDouble &d,int i0,int i1,int j0,int j1);`
- Line 22837: `static void       FilterSMA(CRowDouble &x,int n,int k);`
- Line 22838: `static void       FilterEMA(CRowDouble &x,int n,double alpha);`
- Line 22839: `static void       FilterLRMA(CRowDouble &x,int n,int k);`
- Line 23208: `static void       SSACreate(CSSAModel &s);`
- Line 23209: `static void       SSASetWindow(CSSAModel &s,int windowwidth);`
- Line 23210: `static void       SSASetSeed(CSSAModel &s,int seed);`
- Line 23211: `static void       SSASetPowerUpLength(CSSAModel &s,int pwlen);`
- Line 23212: `static void       SSASetMemoryLimit(CSSAModel &s,int memlimit);`
- Line 23213: `static void       SSAAddSequence(CSSAModel &s,CRowDouble &x,int n);`
- Line 23214: `static void       SSAAppendPointAndUpdate(CSSAModel &s,double x,double updateits);`
- Line 23215: `static void       SSAAppendSequenceAndUpdate(CSSAModel &s,CRowDouble &x,int nticks,double updateits);`
- Line 23216: `static void       SSASetAlgoPrecomputed(CSSAModel &s,CMatrixDouble &a,int windowwidth,int nbasis);`
- Line 23217: `static void       SSASetAlgoTopKDirect(CSSAModel &s,int topk);`
- Line 23218: `static void       SSASetAlgoTopKRealtime(CSSAModel &s,int topk);`
- Line 23219: `static void       SSAClearData(CSSAModel &s);`
- Line 23220: `static void       SSAGetBasis(CSSAModel &s,CMatrixDouble &a,CRowDouble &sv,int &windowwidth,int &nbasis);`
- Line 23221: `static void       SSAGetLRR(CSSAModel &s,CRowDouble &a,int &windowwidth);`
- Line 23222: `static void       SSAAnalyzeLastWindow(CSSAModel &s,CRowDouble &trend,CRowDouble &noise,int &nticks);`
- Line 23223: `static void       SSAAnalyzeLast(CSSAModel &s,int nticks,CRowDouble &trend,CRowDouble &noise);`
- Line 23224: `static void       SSAAnalyzeSequence(CSSAModel &s,CRowDouble &data,int nticks,CRowDouble &trend,CRowDouble &noise);`
- Line 23225: `static void       SSAForecastLast(CSSAModel &s,int nticks,CRowDouble &trend);`
- Line 23226: `static void       SSAForecastSequence(CSSAModel &s,CRowDouble &data,int datalen,int forecastlen,bool applysmoothing,CRowDouble &trend);`
- Line 23227: `static void       SSAForecastAvgLast(CSSAModel &s,int m,int nticks,CRowDouble &trend);`
- Line 23228: `static void       SSAForecastAvgSequence(CSSAModel &s,CRowDouble &data,int datalen,int m,int forecastlen,bool applysmoothing,CRowDouble &trend);`
- Line 23231: `static bool       HasSomethingToAnalyze(CSSAModel &s);`
- Line 23232: `static bool       IsSequenceBigEnough(CSSAModel &s,int i);`
- Line 23233: `static void       UpdateBasis(CSSAModel &s,int appendlen,double updateits);`
- Line 23234: `static void       AnalyzeSequence(CSSAModel &s,CRowDouble &data,int i0,int i1,CRowDouble &trend,CRowDouble &noise,int offs);`
- Line 23235: `static void       ForecastAvgSequence(CSSAModel &s,CRowDouble &data,int i0,int i1,int m,int forecastlen,bool smooth,CRowDouble &trend,int offs);`
- Line 23236: `static void       RealtimeDequeue(CSSAModel &s,double beta,int cnt);`
- Line 23237: `static void       UpdateXXTPrepare(CSSAModel &s,int updatesize,int windowwidth,int memorylimit);`
- Line 23238: `static void       UpdateXXTSend(CSSAModel &s,CRowDouble &u,int i0,CMatrixDouble &xxt);`
- Line 23239: `static void       UpdateXXTFinalize(CSSAModel &s,CMatrixDouble &xxt);`
- Line 23631: `//| few ticks to the end of the last sequence in O(1) time.          |`
- Line 23684: `//| few ticks to the end of the last sequence in O(WINDOW ^ 3) time, |`
- Line 25632: `static         const int m_knnfirstversion;`
- Line 25634: `static void       KNNCreateBuffer(CKNNModel &model,CKNNBuffer &buf);`
- Line 25635: `static void       KNNBuilderCreate(CKNNBuilder &s);`
- Line 25636: `static void       KNNBuilderSetDatasetReg(CKNNBuilder &s,CMatrixDouble &xy,int npoints,int nvars,int nout);`
- Line 25637: `static void       KNNBuilderSetDatasetCLS(CKNNBuilder &s,CMatrixDouble &xy,int npoints,int nvars,int nclasses);`
- Line 25638: `static void       KNNBuilderSetNorm(CKNNBuilder &s,int nrmtype);`
- Line 25639: `static void       KNNBuilderBuildKNNModel(CKNNBuilder &s,int k,double eps,CKNNModel &model,CKNNReport &rep);`
- Line 25640: `static void       KNNRewriteKEps(CKNNModel &model,int k,double eps);`
- Line 25641: `static void       KNNProcess(CKNNModel &model,CRowDouble &x,CRowDouble &y);`
- Line 25642: `static double     KNNProcess0(CKNNModel &model,CRowDouble &x);`
- Line 25643: `static int        KNNClassify(CKNNModel &model,CRowDouble &x);`
- Line 25644: `static void       KNNProcessI(CKNNModel &model,CRowDouble &x,CRowDouble &y);`
- Line 25645: `static void       KNNTsProcess(CKNNModel &model,CKNNBuffer &buf,CRowDouble &x,CRowDouble &y);`
- Line 25646: `static double     KNNRelClsError(CKNNModel &model,CMatrixDouble &xy,int npoints);`
- Line 25647: `static double     KNNAvgCE(CKNNModel &model,CMatrixDouble &xy,int npoints);`
- Line 25648: `static double     KNNRMSError(CKNNModel &model,CMatrixDouble &xy,int npoints);`
- Line 25649: `static double     KNNAvgError(CKNNModel &model,CMatrixDouble &xy,int npoints);`
- Line 25650: `static double     CKNN::KNNAvgRelError(CKNNModel &model,CMatrixDouble &xy,int npoints);`
- Line 25651: `static void       KNNAllErrors(CKNNModel &model,CMatrixDouble &xy,int npoints,CKNNReport &rep);`
- Line 25652: `static void       CKNN::KNNAlloc(CSerializer &s,CKNNModel &model);`
- Line 25653: `static void       KNNSerialize(CSerializer &s,CKNNModel &model);`
- Line 25654: `static void       KNNUnserialize(CSerializer &s,CKNNModel &model);`
- Line 25657: `static void       ClearReport(CKNNReport &rep);`
- Line 25658: `static void       ProcessInternal(CKNNModel &model,CKNNBuffer &buf);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/solvers.mqh

### State tracking

- Line 220: `static void       RMatrixLUSolveInternal(CMatrixDouble &lua,int &p[],const double scalea,const int n,CMatrixDouble &a,const bool havea,CMatrixDouble &b,const int m,int &info,CDenseSolverReport &rep,CMatrixDouble &x);`
- Line 221: `static void       SPDMatrixCholeskySolveInternal(CMatrixDouble &cha,const double sqrtscalea,const int n,const bool IsUpper,CMatrixDouble &a,const bool havea,CMatrixDouble &b,const int m,int &info,CDenseSolverReport &rep,CMatrixDouble &x);`
- Line 222: `static void       CMatrixLUSolveInternal(CMatrixComplex &lua,int &p[],const double scalea,const int n,CMatrixComplex &a,const bool havea,CMatrixComplex &b,const int m,int &info,CDenseSolverReport &rep,CMatrixComplex &x);`
- Line 223: `static void       HPDMatrixCholeskySolveInternal(CMatrixComplex &cha,const double sqrtscalea,const int n,const bool IsUpper,CMatrixComplex &a,const bool havea,CMatrixComplex &b,const int m,int &info,CDenseSolverReport &rep,CMatrixComplex &x);`
- Line 224: `static int        CDenseSolverRFSMax(const int n,const double r1,const double rinf);`
- Line 225: `static int        CDenseSolverRFSMaxV2(const int n,const double r2);`
- Line 226: `static void       RBasicLUSolve(CMatrixDouble &lua,int &p[],const double scalea,const int n,double &xb[],double &tmp[]);`
- Line 227: `static void       SPDBasicCholeskySolve(CMatrixDouble &cha,const double sqrtscalea,const int n,const bool IsUpper,double &xb[],double &tmp[]);`
- Line 228: `static void       CBasicLUSolve(CMatrixComplex &lua,int &p[],const double scalea,const int n,complex &xb[],complex &tmp[]);`
- Line 229: `static void       HPDBasicCholeskySolve(CMatrixComplex &cha,const double sqrtscalea,const int n,const bool IsUpper,complex &xb[],complex &tmp[]);`
- Line 232: `static void       RMatrixSolve(CMatrixDouble &a,const int n,double &b[],int &info,CDenseSolverReport &rep,double &x[]);`
- Line 233: `static void       RMatrixSolve(CMatrixDouble &a,const int n,CRowDouble &b,int &info,CDenseSolverReport &rep,CRowDouble &x);`
- Line 234: `static void       RMatrixSolveM(CMatrixDouble &a,const int n,CMatrixDouble &b,const int m,const bool rfs,int &info,CDenseSolverReport &rep,CMatrixDouble &x);`
- Line 235: `static void       RMatrixLUSolve(CMatrixDouble &lua,int &p[],const int n,double &b[],int &info,CDenseSolverReport &rep,double &x[]);`
- Line 236: `static void       RMatrixLUSolveM(CMatrixDouble &lua,int &p[],const int n,CMatrixDouble &b,const int m,int &info,CDenseSolverReport &rep,CMatrixDouble &x);`
- Line 237: `static void       RMatrixMixedSolve(CMatrixDouble &a,CMatrixDouble &lua,int &p[],const int n,double &b[],int &info,CDenseSolverReport &rep,double &x[]);`
- Line 238: `static void       RMatrixMixedSolveM(CMatrixDouble &a,CMatrixDouble &lua,int &p[],const int n,CMatrixDouble &b,const int m,int &info,CDenseSolverReport &rep,CMatrixDouble &x);`
- Line 239: `static void       CMatrixSolveM(CMatrixComplex &a,const int n,CMatrixComplex &b,const int m,const bool rfs,int &info,CDenseSolverReport &rep,CMatrixComplex &x);`
- Line 240: `static void       CMatrixSolve(CMatrixComplex &a,const int n,complex &b[],int &info,CDenseSolverReport &rep,complex &x[]);`
- Line 241: `static void       CMatrixLUSolveM(CMatrixComplex &lua,int &p[],const int n,CMatrixComplex &b,const int m,int &info,CDenseSolverReport &rep,CMatrixComplex &x);`
- Line 242: `static void       CMatrixLUSolve(CMatrixComplex &lua,int &p[],const int n,complex &b[],int &info,CDenseSolverReport &rep,complex &x[]);`
- Line 243: `static void       CMatrixMixedSolveM(CMatrixComplex &a,CMatrixComplex &lua,int &p[],const int n,CMatrixComplex &b,const int m,int &info,CDenseSolverReport &rep,CMatrixComplex &x);`
- Line 244: `static void       CMatrixMixedSolve(CMatrixComplex &a,CMatrixComplex &lua,int &p[],const int n,complex &b[],int &info,CDenseSolverReport &rep,complex &x[]);`
- Line 245: `static void       SPDMatrixSolveM(CMatrixDouble &a,const int n,const bool IsUpper,CMatrixDouble &b,const int m,int &info,CDenseSolverReport &rep,CMatrixDouble &x);`
- Line 246: `static void       SPDMatrixSolve(CMatrixDouble &a,const int n,const bool IsUpper,double &b[],int &info,CDenseSolverReport &rep,double &x[]);`
- Line 247: `static void       SPDMatrixCholeskySolveM(CMatrixDouble &cha,const int n,const bool IsUpper,CMatrixDouble &b,const int m,int &info,CDenseSolverReport &rep,CMatrixDouble &x);`
- Line 248: `static void       SPDMatrixCholeskySolve(CMatrixDouble &cha,const int n,const bool IsUpper,double &b[],int &info,CDenseSolverReport &rep,double &x[]);`
- Line 249: `static void       SPDMatrixCholeskySolve(CMatrixDouble &cha,const int n,const bool IsUpper,CRowDouble &b,int &info,CDenseSolverReport &rep,CRowDouble &x);`
- Line 250: `static void       HPDMatrixSolveM(CMatrixComplex &a,const int n,const bool IsUpper,CMatrixComplex &b,const int m,int &info,CDenseSolverReport &rep,CMatrixComplex &x);`
- Line 251: `static void       HPDMatrixSolve(CMatrixComplex &a,const int n,const bool IsUpper,complex &b[],int &info,CDenseSolverReport &rep,complex &x[]);`
- Line 252: `static void       HPDMatrixCholeskySolveM(CMatrixComplex &cha,const int n,const bool IsUpper,CMatrixComplex &b,const int m,int &info,CDenseSolverReport &rep,CMatrixComplex &x);`
- Line 253: `static void       HPDMatrixCholeskySolve(CMatrixComplex &cha,const int n,const bool IsUpper,complex &b[],int &info,CDenseSolverReport &rep,complex &x[]);`
- Line 254: `static void       RMatrixSolveLS(CMatrixDouble &a,const int nrows,const int ncols,double &b[],double threshold,int &info,CDenseSolverLSReport &rep,double &x[]);`
- Line 2900: `static void       ClearRequestFields(CNlEqState &state);`
- Line 2901: `static bool       IncreaseLambda(double &lambdav,double &nu,const double lambdaup);`
- Line 2902: `static void       DecreaseLambda(double &lambdav,double &nu,const double lambdadown);`
- Line 2904: `static void       Func_case_rcomm(CNlEqState &state,const int n,const int m,const int i,const bool b,const double lambdaup,const double lambdadown,const double lambdav,const double rho,const double mu,const double stepnorm);`
- Line 2905: `static void       Func_case_7(CNlEqState &state,const int n);`
- Line 2906: `static bool       Func_case_5(CNlEqState &state,double &lambdaup,double &lambdadown,double &lambdav,double &rho);`
- Line 2907: `static bool       Func_case_11(CNlEqState &state,const double stepnorm);`
- Line 2908: `static int        Func_case_10(CNlEqState &state,const int n,const int m,const int i,const bool b,const double lambdaup,const double lambdadown,const double lambdav,const double rho,const double mu,const double stepnorm);`
- Line 2909: `static int        Func_case_9(CNlEqState &state,int &n,int &m,int &i,bool &b,const double lambdaup,const double lambdadown,double &lambdav,const double rho,const double mu,double &stepnorm);`
- Line 2913: `static const int  m_armijomaxfev;`
- Line 2915: `static void       NlEqCreateLM(const int n,const int m,double &x[],CNlEqState &state);`
- Line 2916: `static void       NlEqSetCond(CNlEqState &state,double epsf,const int maxits);`
- Line 2917: `static void       NlEqSetXRep(CNlEqState &state,const bool needxrep);`
- Line 2918: `static void       NlEqSetStpMax(CNlEqState &state,const double stpmax);`
- Line 2919: `static void       NlEqResults(CNlEqState &state,double &x[],CNlEqReport &rep);`
- Line 2920: `static void       NlEqResultsBuf(CNlEqState &state,double &x[],CNlEqReport &rep);`
- Line 2921: `static void       NlEqRestartFrom(CNlEqState &state,double &x[]);`
- Line 2922: `static bool       NlEqIteration(CNlEqState &state);`
- Line 3651: `static void       PolynomialSolve(CRowDouble &a,int n,CRowComplex &x,CPolynomialSolverReport &rep);`
- Line 3806: `static void       SparseSPDSolveSKS(CSparseMatrix &a,bool IsUpper,CRowDouble &b,CRowDouble &x,CSparseSolverReport &rep);`
- Line 3807: `static void       SparseSPDSolve(CSparseMatrix &a,bool IsUpper,CRowDouble &b,CRowDouble &x,CSparseSolverReport &rep);`
- Line 3808: `static void       SparseSPDCholeskySolve(CSparseMatrix &a,bool IsUpper,CRowDouble &b,CRowDouble &x,CSparseSolverReport &rep);`
- Line 3809: `static void       SparseSolve(CSparseMatrix &a,CRowDouble &b,CRowDouble &x,CSparseSolverReport &rep);`
- Line 3810: `static void       SparseLUSolve(CSparseMatrix &a,CRowInt &p,CRowInt &q,CRowDouble &b,CRowDouble &x,CSparseSolverReport &rep);`
- Line 3811: `static void       InitSparseSolverReport(CSparseSolverReport &rep);`
- Line 4282: `static void       SparseSolveSymmetricGMRES(CSparseMatrix &a,bool IsUpper,CRowDouble &b,int k,double epsf,int maxits,CRowDouble &x,CSparseSolverReport &rep);`
- Line 4283: `static void       SparseSolveGMRES(CSparseMatrix &a,CRowDouble &b,int k,double epsf,int maxits,CRowDouble &x,CSparseSolverReport &rep);`
- Line 4284: `static void       SparseSolverCreate(int n,CSparseSolverState &state);`
- Line 4285: `static void       SparseSolverSetAlgoGMRES(CSparseSolverState &state,int k);`
- Line 4286: `static void       SparseSolverSetStartingPoint(CSparseSolverState &state,CRowDouble &x);`
- Line 4287: `static void       SparseSolverSetCond(CSparseSolverState &state,double epsf,int maxits);`
- Line 4288: `static void       SparseSolverSolveSymmetric(CSparseSolverState &state,CSparseMatrix &a,bool IsUpper,CRowDouble &b);`
- Line 4289: `static void       SparseSolverSolve(CSparseSolverState &state,CSparseMatrix &a,CRowDouble &b);`
- Line 4290: `static void       SparseSolverResults(CSparseSolverState &state,CRowDouble &x,CSparseSolverReport &rep);`
- Line 4291: `static void       SparseSolverSetXRep(CSparseSolverState &state,bool needxrep);`
- Line 4292: `static void       SparseSolverOOCStart(CSparseSolverState &state,CRowDouble &b);`
- Line 4293: `static bool       SparseSolverOOCContinue(CSparseSolverState &state);`
- Line 4294: `static void       SparseSolverOOCGetRequestInfo(CSparseSolverState &state,int &requesttype);`
- Line 4295: `static void       SparseSolverOOCGetRequestData(CSparseSolverState &state,CRowDouble &x);`
- Line 4296: `static void       SparseSolverOOCGetRequestData1(CSparseSolverState &state,double &v);`
- Line 4297: `static void       SparseSolverOOCSendResult(CSparseSolverState &state,CRowDouble &ax);`
- Line 4298: `static void       SparseSolverOOCStop(CSparseSolverState &state,CRowDouble &x,CSparseSolverReport &rep);`
- Line 4299: `static void       SparseSolverRequestTermination(CSparseSolverState &state);`
- Line 4300: `static bool       SparseSolverIteration(CSparseSolverState &state);`
- Line 4303: `static void       ClearRequestFields(CSparseSolverState &state);`
- Line 4304: `static void       ClearReportFields(CSparseSolverState &state);`
- Line 5473: `static const double m_defaultprecision;`
- Line 5475: `static void       LinCGCreate(int n,CLinCGState &state);`
- Line 5476: `static void       LinCGSetStartingPoint(CLinCGState &state,CRowDouble &x);`
- Line 5477: `static void       LinCGSetB(CLinCGState &state,CRowDouble &b);`
- Line 5478: `static void       LinCGSetPrecUnit(CLinCGState &state);`
- Line 5479: `static void       LinCGSetPrecDiag(CLinCGState &state);`
- Line 5480: `static void       LinCGSetCond(CLinCGState &state,double epsf,int maxits);`
- Line 5481: `static bool       LinCGIteration(CLinCGState &state);`
- Line 5482: `static void       LinCGSolveSparse(CLinCGState &state,CSparseMatrix &a,bool IsUpper,CRowDouble &b);`
- Line 5483: `static void       LinCGResult(CLinCGState &state,CRowDouble &x,CLinCGReport &rep);`
- Line 5484: `static void       LinCGSetRestartFreq(CLinCGState &state,int srf);`
- Line 5485: `static void       LinCGSetRUpdateFreq(CLinCGState &state,int freq);`
- Line 5486: `static void       LinCGSetXRep(CLinCGState &state,bool needxrep);`
- Line 5487: `static void       LinCGRestart(CLinCGState &state);`
- Line 5490: `static void       ClearrFields(CLinCGState &state);`
- Line 5491: `static void       UpdateItersData(CLinCGState &state);`
- Line 6383: `static const double m_atol;`
- Line 6384: `static const double m_btol;`
- Line 6386: `static void       LinLSQRCreate(int m,int n,CLinLSQRState &state);`
- Line 6387: `static void       LinLSQRCreateBuf(int m,int n,CLinLSQRState &state);`
- Line 6388: `static void       LinLSQRSetB(CLinLSQRState &state,CRowDouble &b);`
- Line 6389: `static void       LinLSQRSetPrecUnit(CLinLSQRState &state);`
- Line 6390: `static void       LinLSQRSetPrecDiag(CLinLSQRState &state);`
- Line 6391: `static void       LinLSQRSetLambdaI(CLinLSQRState &state,double lambdai);`
- Line 6392: `static bool       LinLSQRIteration(CLinLSQRState &state);`
- Line 6393: `static void       LinLSQRSolveSparse(CLinLSQRState &state,CSparseMatrix &a,CRowDouble &b);`
- Line 6394: `static void       LinLSQRSetCond(CLinLSQRState &state,double epsa,double epsb,int maxits);`
- Line 6395: `static void       LinLSQRResults(CLinLSQRState &state,CRowDouble &x,CLinLSQRReport &rep);`
- Line 6396: `static void       LinLSQRSetXRep(CLinLSQRState &state,bool needxrep);`
- Line 6397: `static void       CLinLSQR::LinLSQRRestart(CLinLSQRState &state);`
- Line 6398: `static int        LinLSQRPeekIterationsCount(CLinLSQRState &s);`
- Line 6399: `static void       LinLSQRRequestTermination(CLinLSQRState &state);`
- Line 6402: `static void       ClearrFields(CLinLSQRState &state);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/interpolation.mqh

### State tracking

- Line 281: `static const double m_w0;`
- Line 282: `static const double m_meps;`
- Line 283: `static const int    m_defaultnlayers;`
- Line 284: `static const double m_defaultlambda0;`
- Line 286: `static void       IDWCreateCalcBuffer(CIDWModel &s,CIDWCalcBuffer &buf);`
- Line 287: `static void       IDWBuilderCreate(int nx,int ny,CIDWBuilder &State);`
- Line 288: `static void       IDWBuilderSetNLayers(CIDWBuilder &State,int nlayers);`
- Line 289: `static void       IDWBuilderSetPoints(CIDWBuilder &State,CMatrixDouble &xy,int n);`
- Line 290: `static void       IDWBuilderSetAlgoMSTAB(CIDWBuilder &State,double srad);`
- Line 291: `static void       IDWBuilderSetAlgoTextBookShepard(CIDWBuilder &State,double p);`
- Line 292: `static void       IDWBuilderSetAlgoTextBookModShepard(CIDWBuilder &State,double r);`
- Line 293: `static void       IDWBuilderSetUserTerm(CIDWBuilder &State,double v);`
- Line 294: `static void       IDWBuilderSetConstTerm(CIDWBuilder &State);`
- Line 295: `static void       IDWBuilderSetZeroTerm(CIDWBuilder &State);`
- Line 296: `static double     IDWCalc1(CIDWModel &s,double x0);`
- Line 297: `static double     IDWCalc2(CIDWModel &s,double x0,double x1);`
- Line 298: `static double     IDWCalc3(CIDWModel &s,double x0,double x1,double x2);`
- Line 299: `static void       IDWCalc(CIDWModel &s,CRowDouble &x,CRowDouble &y);`
- Line 300: `static void       IDWCalcBuf(CIDWModel &s,CRowDouble &x,CRowDouble &y);`
- Line 301: `static void       IDWTsCalcBuf(CIDWModel &s,CIDWCalcBuffer &buf,CRowDouble &x,CRowDouble &y);`
- Line 302: `static void       IDWFit(CIDWBuilder &State,CIDWModel &model,CIDWReport &rep);`
- Line 303: `static void       IDWAlloc(CSerializer &s,CIDWModel &model);`
- Line 304: `static void       IDWSerialize(CSerializer &s,CIDWModel &model);`
- Line 305: `static void       CIDWInt::IDWUnserialize(CSerializer &s,CIDWModel &model);`
- Line 308: `static void       CIDWInt::ErrorMetricsViaCalc(CIDWBuilder &State,CIDWModel &model,CIDWReport &rep);`
- Line 1518: `static double     BarycentricCalc(CBarycentricInterpolant &b,const double t);`
- Line 1519: `static void       BarycentricDiff1(CBarycentricInterpolant &b,double t,double &f,double &df);`
- Line 1520: `static void       BarycentricDiff2(CBarycentricInterpolant &b,const double t,double &f,double &df,double &d2f);`
- Line 1521: `static void       BarycentricLinTransX(CBarycentricInterpolant &b,const double ca,const double cb);`
- Line 1522: `static void       BarycentricLinTransY(CBarycentricInterpolant &b,const double ca,const double cb);`
- Line 1523: `static void       BarycentricUnpack(CBarycentricInterpolant &b,int &n,double &x[],double &y[],double &w[]);`
- Line 1524: `static void       BarycentricBuildXYW(double &x[],double &y[],double &w[],const int n,CBarycentricInterpolant &b);`
- Line 1525: `static void       BarycentricBuildFloaterHormann(double &x[],double &y[],const int n,int d,CBarycentricInterpolant &b);`
- Line 1526: `static void       BarycentricCopy(CBarycentricInterpolant &b,CBarycentricInterpolant &b2);`
- Line 1529: `static void       BarycentricNormalize(CBarycentricInterpolant &b);`
- Line 2193: `static void       PolynomialBar2Cheb(CBarycentricInterpolant &p,const double a,const double b,double &t[]);`
- Line 2194: `static void       PolynomialCheb2Bar(double &t[],const int n,const double a,const double b,CBarycentricInterpolant &p);`
- Line 2195: `static void       PolynomialBar2Pow(CBarycentricInterpolant &p,const double c,const double s,double &a[]);`
- Line 2196: `static void       PolynomialPow2Bar(double &a[],const int n,const double c,const double s,CBarycentricInterpolant &p);`
- Line 2197: `static void       PolynomialBuild(double &cx[],double &cy[],const int n,CBarycentricInterpolant &p);`
- Line 2198: `static void       PolynomialBuildEqDist(const double a,const double b,double &y[],const int n,CBarycentricInterpolant &p);`
- Line 2199: `static void       PolynomialBuildCheb1(const double a,const double b,double &y[],const int n,CBarycentricInterpolant &p);`
- Line 2200: `static void       PolynomialBuildCheb2(const double a,const double b,double &y[],const int n,CBarycentricInterpolant &p);`
- Line 2201: `static double     PolynomialCalcEqDist(const double a,const double b,double &f[],const int n,const double t);`
- Line 2202: `static double     PolynomialCalcCheb1(const double a,const double b,double &f[],const int n,double t);`
- Line 2203: `static double     PolynomialCalcCheb2(const double a,const double b,double &f[],const int n,double t);`
- Line 3526: `static const double m_lambdareg;`
- Line 3527: `static const double m_cholreg;`
- Line 3529: `static void       Spline1DBuildLinear(double &cx[],double &cy[],const int n,CSpline1DInterpolant &c);`
- Line 3530: `static void       Spline1DBuildCubic(double &cx[],double &cy[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,CSpline1DInterpolant &c);`
- Line 3531: `static void       Spline1DGridDiffCubic(double &cx[],double &cy[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,double &d[]);`
- Line 3532: `static void       Spline1DGridDiff2Cubic(double &cx[],double &cy[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,double &d1[],double &d2[]);`
- Line 3533: `static void       Spline1DConvCubic(double &cx[],double &cy[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,double &cx2[],const int n2,double &y2[]);`
- Line 3534: `static void       Spline1DConvDiffCubic(double &cx[],double &cy[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,double &cx2[],const int n2,double &y2[],double &d2[]);`
- Line 3535: `static void       Spline1DConvDiff2Cubic(double &cx[],double &cy[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,double &cx2[],const int n2,double &y2[],double &d2[],double &dd2[]);`
- Line 3536: `static void       Spline1DBuildCatmullRom(double &cx[],double &cy[],const int n,const int boundtype,const double tension,CSpline1DInterpolant &c);`
- Line 3537: `static void       Spline1DBuildHermite(double &cx[],double &cy[],double &cd[],const int n,CSpline1DInterpolant &c);`
- Line 3538: `static void       Spline1DBuildAkima(double &cx[],double &cy[],const int n,CSpline1DInterpolant &c);`
- Line 3539: `static double     Spline1DCalc(CSpline1DInterpolant &c,double x);`
- Line 3540: `static void       Spline1DDiff(CSpline1DInterpolant &c,double x,double &s,double &ds,double &d2s);`
- Line 3541: `static void       Spline1DCopy(CSpline1DInterpolant &c,CSpline1DInterpolant &cc);`
- Line 3542: `static void       Spline1DUnpack(CSpline1DInterpolant &c,int &n,CMatrixDouble &tbl);`
- Line 3543: `static void       Spline1DLinTransX(CSpline1DInterpolant &c,const double a,const double b);`
- Line 3544: `static void       Spline1DLinTransY(CSpline1DInterpolant &c,const double a,const double b);`
- Line 3545: `static double     Spline1DIntegrate(CSpline1DInterpolant &c,double x);`
- Line 3546: `static void       Spline1DFit(double &x[],double &y[],int n,int m,double lambdans,CSpline1DInterpolant &s,CSpline1DFitReport &rep);`
- Line 3547: `static void       Spline1DBuildMonotone(double &X[],double &Y[],int n,CSpline1DInterpolant &c);`
- Line 3548: `static void       Spline1DConvDiffInternal(double &xold[],double &yold[],double &dold[],const int n,double &x2[],const int n2,double &y[],const bool needy,double &d1[],const bool needd1,double &d2[],const bool needd2);`
- Line 3549: `static void       HeapSortDPoints(double &x[],double &y[],double &d[],const int n);`
- Line 3550: `static void       HeapSortDPoints(CRowDouble &x,CRowDouble &y,CRowDouble &d,const int n);`
- Line 3553: `static void       Spline1DGridDiffCubicInternal(double &x[],double &y[],const int n,const int boundltype,const double boundl,const int boundrtype,const double boundr,double &d[],double &a1[],double &a2[],double &a3[],double &b[],double &dt[]);`
- Line 3554: `static void       HeapSortPoints(double &x[],double &y[],const int n);`
- Line 3555: `static void       HeapSortPPoints(double &x[],double &y[],int &p[],const int n);`
- Line 3556: `static void       SolveTridiagonal(double &a[],double &cb[],double &c[],double &cd[],const int n,double &x[]);`
- Line 3557: `static void       SolveCyclicTridiagonal(double &a[],double &cb[],double &c[],double &d[],const int n,double &x[]);`
- Line 3558: `static double     DiffThreePoint(double t,const double x0,const double f0,double x1,const double f1,double x2,const double f2);`
- Line 6999: `static const int  m_rfsmax;`
- Line 7001: `static void       PolynomialFit(double &x[],double &y[],const int n,const int m,int &info,CBarycentricInterpolant &p,CPolynomialFitReport &rep);`
- Line 7002: `static void       PolynomialFitWC(double &cx[],double &cy[],double &cw[],const int n,double &cxc[],double &cyc[],int &dc[],const int k,const int m,int &info,CBarycentricInterpolant &p,CPolynomialFitReport &rep);`
- Line 7003: `static void       BarycentricFitFloaterHormannWC(double &x[],double &y[],double &w[],const int n,double &xc[],double &yc[],int &dc[],const int k,const int m,int &info,CBarycentricInterpolant &b,CBarycentricFitReport &rep);`
- Line 7004: `static void       BarycentricFitFloaterHormann(double &x[],double &y[],const int n,const int m,int &info,CBarycentricInterpolant &b,CBarycentricFitReport &rep);`
- Line 7005: `static void       Spline1DFitCubicWC(double &x[],double &y[],double &w[],const int n,double &xc[],double &yc[],int &dc[],const int k,const int m,int &info,CSpline1DInterpolant &s,CSpline1DFitReport &rep);`
- Line 7006: `static void       Spline1DFitHermiteWC(double &x[],double &y[],double &w[],const int n,double &xc[],double &yc[],int &dc[],const int k,const int m,int &info,CSpline1DInterpolant &s,CSpline1DFitReport &rep);`
- Line 7007: `static void       Spline1DFitCubic(double &x[],double &y[],const int n,const int m,int &info,CSpline1DInterpolant &s,CSpline1DFitReport &rep);`
- Line 7008: `static void       Spline1DFitHermite(double &x[],double &y[],const int n,const int m,int &info,CSpline1DInterpolant &s,CSpline1DFitReport &rep);`
- Line 7009: `static void       LSFitLinearW(double &y[],double &w[],CMatrixDouble &fmatrix,const int n,const int m,int &info,double &c[],CLSFitReport &rep);`
- Line 7010: `static void       LSFitLinearWC(double &cy[],double &w[],CMatrixDouble &fmatrix,CMatrixDouble &ccmatrix,const int n,const int m,const int k,int &info,double &c[],CLSFitReport &rep);`
- Line 7011: `static void       LSFitLinear(double &y[],CMatrixDouble &fmatrix,const int n,const int m,int &info,double &c[],CLSFitReport &rep);`
- Line 7012: `static void       LSFitLinear(CRowDouble &y,CMatrixDouble &fmatrix,const int n,const int m,int &info,CRowDouble &c,CLSFitReport &rep);`
- Line 7013: `static void       LSFitLinearC(double &cy[],CMatrixDouble &fmatrix,CMatrixDouble &cmatrix,const int n,const int m,const int k,int &info,double &c[],CLSFitReport &rep);`
- Line 7014: `static void       LSFitCreateWF(CMatrixDouble &x,double &y[],double &w[],double &c[],const int n,const int m,const int k,const double diffstep,CLSFitState &State);`
- Line 7015: `static void       LSFitCreateF(CMatrixDouble &x,double &y[],double &c[],const int n,const int m,const int k,const double diffstep,CLSFitState &State);`
- Line 7016: `static void       LSFitCreateWFG(CMatrixDouble &x,double &y[],double &w[],double &c[],const int n,const int m,const int k,bool cheapfg,CLSFitState &State);`
- Line 7017: `static void       LSFitCreateFG(CMatrixDouble &x,double &y[],double &c[],const int n,const int m,const int k,const bool cheapfg,CLSFitState &State);`
- Line 7018: `static void       LSFitCreateWFGH(CMatrixDouble &x,double &y[],double &w[],double &c[],const int n,const int m,const int k,CLSFitState &State);`
- Line 7019: `static void       LSFitCreateFGH(CMatrixDouble &x,double &y[],double &c[],const int n,const int m,const int k,CLSFitState &State);`
- Line 7020: `static void       LSFitSetCond(CLSFitState &State,const double epsx,const int maxits);`
- Line 7021: `static void       LSFitSetStpMax(CLSFitState &State,const double stpmax);`
- Line 7022: `static void       LSFitSetXRep(CLSFitState &State,const bool needxrep);`
- Line 7023: `static void       LSFitSetScale(CLSFitState &State,double &s[]);`
- Line 7024: `static void       LSFitSetBC(CLSFitState &State,double &bndl[],double &bndu[]);`
- Line 7025: `static void       LSFitResults(CLSFitState &State,int &info,double &c[],CLSFitReport &rep);`
- Line 7026: `static void       LSFitScaleXY(double &x[],double &y[],double &w[],const int n,double &xc[],double &yc[],int &dc[],const int k,double &xa,double &xb,double &sa,double &sb,double &xoriginal[],double &yoriginal[]);`
- Line 7027: `static bool       LSFitIteration(CLSFitState &State);`
- Line 7028: `static double     LogisticCalc4(double x,double a,double b,double c,double d);`
- Line 7029: `static double     LogisticCalc5(double x,double a,double b,double c,double d,double g);`
- Line 7030: `static void       LogisticFit4(CRowDouble &X,CRowDouble &Y,int n,double &a,double &b,double &c,double &d,CLSFitReport &rep);`
- Line 7031: `static void       LogisticFit4ec(CRowDouble &X,CRowDouble &Y,int n,double cnstrleft,double cnstrright,double &a,double &b,double &c,double &d,CLSFitReport &rep);`
- Line 7032: `static void       LogisticFit5(CRowDouble &x,CRowDouble &Y,int n,double &a,double &b,double &c,double &d,double &g,CLSFitReport &rep);`
- Line 7033: `static void       LogisticFit5ec(CRowDouble &X,CRowDouble &Y,int n,double cnstrleft,double cnstrright,double &a,double &b,double &c,double &d,double &g,CLSFitReport &rep);`
- Line 7034: `static void       LogisticFit45x(CRowDouble &x,CRowDouble &y,int n,double cnstrleft,double cnstrright,bool is4pl,double lambdav,double epsx,int rscnt,double &a,double &b,double &c,double &d,double &g,CLSFitReport &rep);`
- Line 7037: `static void       Spline1DFitInternal(const int st,double &cx[],double &cy[],double &cw[],const int n,double &cxc[],double &cyc[],int &dc[],const int k,const int m,int &info,CSpline1DInterpolant &s,CSpline1DFitReport &rep);`
- Line 7038: `static void       LSFitLinearInternal(double &y[],double &w[],CMatrixDouble &fmatrix,const int n,const int m,int &info,double &c[],CLSFitReport &rep);`
- Line 7039: `static void       LSFitClearRequestFields(CLSFitState &State);`
- Line 7040: `static void       BarycentricCalcBasis(CBarycentricInterpolant &b,const double t,double &y[]);`
- Line 7041: `static void       InternalChebyshevFit(double &x[],double &y[],double &w[],const int n,double &cxc[],double &cyc[],int &dc[],const int k,const int m,int &info,double &c[],CLSFitReport &rep);`
- Line 7042: `static void       BarycentricFitWCFixedD(double &cx[],double &cy[],double &cw[],const int n,double &cxc[],double &cyc[],int &dc[],const int k,const int m,const int d,int &info,CBarycentricInterpolant &b,CBarycentricFitReport &rep);`
- Line 7043: `static void       EstimateErrors(CMatrixDouble &f1,CRowDouble &f0,CRowDouble &y,CRowDouble &w,CRowDouble &x,CRowDouble &s,int n,int k,CLSFitReport &rep,CMatrixDouble &z,int zkind);`
- Line 7044: `static void       ClearReport(CLSFitReport &rep);`
- Line 7045: `static void       LogisticFit45Errors(CRowDouble &x,CRowDouble &y,int n,double a,double b,double c,double d,double g,CLSFitReport &rep);`
- Line 7046: `static void       LogisticFitInternal(CRowDouble &x,CRowDouble &y,int n,bool is4pl,double lambdav,CMinLMState &state,CMinLMReport &replm,CRowDouble &p1,double &flast);`
- Line 12748: `static void       PSpline2Build(CMatrixDouble&cxy,const int n,const int st,const int pt,CPSpline2Interpolant&p);`
- Line 12749: `static void       PSpline3Build(CMatrixDouble&cxy,const int n,const int st,const int pt,CPSpline3Interpolant&p);`
- Line 12750: `static void       PSpline2BuildPeriodic(CMatrixDouble&cxy,const int n,const int st,const int pt,CPSpline2Interpolant&p);`
- Line 12751: `static void       PSpline3BuildPeriodic(CMatrixDouble&cxy,const int n,const int st,const int pt,CPSpline3Interpolant&p);`
- Line 12752: `static void       PSpline2ParameterValues(CPSpline2Interpolant&p,int &n,double &t[]);`
- Line 12753: `static void       PSpline3ParameterValues(CPSpline3Interpolant&p,int &n,double &t[]);`
- Line 12754: `static void       PSpline2Calc(CPSpline2Interpolant&p,double t,double&x,double&y);`
- Line 12755: `static void       PSpline3Calc(CPSpline3Interpolant&p,double t,double&x,double&y,double&z);`
- Line 12756: `static void       PSpline2Tangent(CPSpline2Interpolant&p,double t,double&x,double&y);`
- Line 12757: `static void       PSpline3Tangent(CPSpline3Interpolant&p,double t,double&x,double&y,double&z);`
- Line 12758: `static void       PSpline2Diff(CPSpline2Interpolant&p,double t,double&x,double&dx,double&y,double&dy);`
- Line 12759: `static void       PSpline3Diff(CPSpline3Interpolant&p,double t,double&x,double&dx,double&y,double&dy,double&z,double&dz);`
- Line 12760: `static void       PSpline2Diff2(CPSpline2Interpolant&p,double t,double&x,double&dx,double&d2x,double&y,double&dy,double&d2y);`
- Line 12761: `static void       PSpline3Diff2(CPSpline3Interpolant&p,double t,double&x,double&dx,double&d2x,double&y,double&dy,double&d2y,double&z,double&dz,double&d2z);`
- Line 12762: `static double     PSpline2ArcLength(CPSpline2Interpolant&p,const double a,const double b);`
- Line 12763: `static double     PSpline3ArcLength(CPSpline3Interpolant&p,const double a,const double b);`
- Line 12764: `static void       ParametricRDPFixed(CMatrixDouble&x,int n,int d,int stopm,double stopeps,CMatrixDouble&x2,int &idx2[],int &nsections);`
- Line 12767: `static void       PSpline2Par(CMatrixDouble&xy,const int n,const int pt,double &p[]);`
- Line 12768: `static void       PSpline3Par(CMatrixDouble&xy,const int n,const int pt,double &p[]);`
- Line 12769: `static void       RDPAnalyzeSectionPar(CMatrixDouble&xy,int i0,int i1,int d,int &worstidx,double&worsterror);`
- Line 14358: `static const double m_cholreg;`
- Line 14359: `static const double m_lambdaregblocklls;`
- Line 14360: `static const double m_lambdaregfastddm;`
- Line 14361: `static const double m_lambdadecay;`
- Line 14363: `static void       Spline2DBuildBilinear(double &cx[],double &cy[],CMatrixDouble&cf,const int m,const int n,CSpline2DInterpolant&c);`
- Line 14364: `static void       Spline2DBuildBicubic(double &cx[],double &cy[],CMatrixDouble&cf,const int m,const int n,CSpline2DInterpolant&c);`
- Line 14365: `static double     Spline2DCalc(CSpline2DInterpolant&c,const double x,const double y);`
- Line 14366: `static void       Spline2DDiff(CSpline2DInterpolant&c,const double x,const double y,double&f,double&fx,double&fy,double&fxy);`
- Line 14367: `static void       Spline2DCalcVBuf(CSpline2DInterpolant&c,double x,double y,CRowDouble&f);`
- Line 14368: `static double     Spline2DCalcVi(CSpline2DInterpolant&c,double x,double y,int i);`
- Line 14369: `static void       Spline2DCalcV(CSpline2DInterpolant&c,double x,double y,CRowDouble&f);`
- Line 14370: `static void       Spline2DDiffVi(CSpline2DInterpolant&c,double x,double y,int i,double&f,double&fx,double&fy,double&fxy);`
- Line 14371: `static void       Spline2DUnpack(CSpline2DInterpolant&c,int &m,int &n,CMatrixDouble&tbl);`
- Line 14372: `static void       Spline2DLinTransXY(CSpline2DInterpolant&c,double ax,double bx,double ay,double by);`
- Line 14373: `static void       Spline2DLinTransF(CSpline2DInterpolant&c,const double a,const double b);`
- Line 14374: `static void       Spline2DCopy(CSpline2DInterpolant&c,CSpline2DInterpolant&cc);`
- Line 14375: `static void       Spline2DResampleBicubic(CMatrixDouble&a,const int oldheight,const int oldwidth,CMatrixDouble&b,const int newheight,const int newwidth);`
- Line 14376: `static void       Spline2DResampleBilinear(CMatrixDouble&a,const int oldheight,const int oldwidth,CMatrixDouble&b,const int newheight,const int newwidth);`
- Line 14377: `static void       Spline2DBuildBilinearV(CRowDouble&x,int n,CRowDouble&y,int m,CRowDouble&f,int d,CSpline2DInterpolant&c);`
- Line 14378: `static void       Spline2DBuildBicubicV(CRowDouble&x,int n,CRowDouble&y,int m,CRowDouble&f,int d,CSpline2DInterpolant&c);`
- Line 14379: `static void       Spline2DUnpackV(CSpline2DInterpolant&c,int &m,int &n,int &d,CMatrixDouble&tbl);`
- Line 14380: `static void       Spline2DBuilderCreate(int d,CSpline2DBuilder&State);`
- Line 14381: `static void       Spline2DBuilderSetUserTerm(CSpline2DBuilder&State,double v);`
- Line 14382: `static void       Spline2DBuilderSetLinTerm(CSpline2DBuilder&State);`
- Line 14383: `static void       Spline2DBuilderSetConstTerm(CSpline2DBuilder&State);`
- Line 14384: `static void       Spline2DBuilderSetZeroTerm(CSpline2DBuilder&State);`
- Line 14385: `static void       Spline2DBuilderSetPoints(CSpline2DBuilder&State,CMatrixDouble&xy,int n);`
- Line 14386: `static void       Spline2DBuilderSetAreaAuto(CSpline2DBuilder&State);`
- Line 14387: `static void       Spline2DBuilderSetArea(CSpline2DBuilder&State,double xa,double xb,double ya,double yb);`
- Line 14388: `static void       Spline2DBuilderSetGrid(CSpline2DBuilder&State,int kx,int ky);`
- Line 14389: `static void       Spline2DBuilderSetAlgoFastDDM(CSpline2DBuilder&State,int nlayers,double lambdav);`
- Line 14390: `static void       Spline2DBuilderSetAlgoBlockLLS(CSpline2DBuilder&State,double lambdans);`
- Line 14391: `static void       Spline2DBuilderSetAlgoNaiveLLS(CSpline2DBuilder&State,double lambdans);`
- Line 14392: `static void       Spline2DFit(CSpline2DBuilder&State,CSpline2DInterpolant&s,CSpline2DFitReport&rep);`
- Line 14393: `static void       Spline2DAlloc(CSerializer&s,CSpline2DInterpolant&spline);`
- Line 14394: `static void       Spline2DSerialize(CSerializer&s,CSpline2DInterpolant&spline);`
- Line 14395: `static void       Spline2DUnserialize(CSerializer&s,CSpline2DInterpolant&spline);`
- Line 14398: `static void       BicubicCalcDerivatives(CMatrixDouble&a,CRowDouble&x,CRowDouble&y,const int m,const int n,CMatrixDouble&dx,CMatrixDouble&dy,CMatrixDouble&dxy);`
- Line 14399: `static void       GenerateDesignMatrix(CRowDouble&xy,int npoints,int d,int kx,int ky,double smoothing,double lambdareg,CSpline1DInterpolant&basis1,CSparseMatrix&av,CSparseMatrix&ah,int &arows);`
- Line 14400: `static void       UpdateSplineTable(CRowDouble&z,int kx,int ky,int d,CSpline1DInterpolant&basis1,int bfrad,CRowDouble&ftbl,int m,int n,int scalexy);`
- Line 14401: `static void       FastDDMFit(CRowDouble&xy,int npoints,int d,int kx,int ky,int basecasex,int basecasey,int maxcoresize,int interfacesize,int nlayers,double smoothing,int lsqrcnt,CSpline1DInterpolant&basis1,CSpline2DInterpolant&spline,CSpline2DFitReport&rep,double tss);`
- Line 14402: `static void       FastDDMFitLayer(CRowDouble&xy,int d,int scalexy,CRowInt&xyindex,int basecasex,int tilex0,int tilex1,int tilescountx,int basecasey,int tiley0,int tiley1,int tilescounty,int maxcoresize,int interfacesize,int lsqrcnt,double lambdareg,CSpline1DInterpolant&basis1,CSpline2DFastDDMBuf&pool,CSpline2DInterpolant&spline);`
- Line 14403: `static void       BlockLLSFit(CSpline2DXDesignMatrix&xdesign,int lsqrcnt,CRowDouble&z,CSpline2DFitReport&rep,double tss,CSpline2DBlockLLSBuf&buf);`
- Line 14404: `static void       NaiveLLSFit(CSparseMatrix&av,CSparseMatrix&ah,int arows,CRowDouble&xy,int kx,int ky,int npoints,int d,int lsqrcnt,CRowDouble&z,CSpline2DFitReport&rep,double tss);`
- Line 14405: `static int        GetCellOffset(int kx,int ky,int blockbandwidth,int i,int j);`
- Line 14406: `static void       CopyCellTo(int kx,int ky,int blockbandwidth,CMatrixDouble&blockata,int i,int j,CMatrixDouble&dst,int dst0,int dst1);`
- Line 14407: `static void       FlushToZeroCell(int kx,int ky,int blockbandwidth,CMatrixDouble&blockata,int i,int j,double eps);`
- Line 14408: `static void       BlockLLSGenerateATA(CSparseMatrix&ah,int ky0,int ky1,int kx,int ky,CMatrixDouble&blockata,double mxata);`
- Line 14409: `static bool       BlockLLSCholesky(CMatrixDouble&blockata,int kx,int ky,CMatrixDouble&trsmbuf2,CMatrixDouble&cholbuf2,CRowDouble&cholbuf1);`
- Line 14410: `static void       BlockLLSTrsV(CMatrixDouble&blockata,int kx,int ky,bool transu,CRowDouble&b);`
- Line 14411: `static void       ComputeResidualsFromScratch(CRowDouble&xy,CRowDouble&yraw,int npoints,int d,int scalexy,CSpline2DInterpolant&spline);`
- Line 14412: `static void       ComputeResidualsFromScratchRec(CRowDouble&xy,CRowDouble&yraw,int pt0,int pt1,int chunksize,int d,int scalexy,CSpline2DInterpolant&spline,CRowDouble&pool);`
- Line 14413: `static void       ReorderDatasetAndBuildIndex(CRowDouble&xy,int npoints,int d,CRowDouble&shadow,int ns,int kx,int ky,CRowInt&xyindex,CRowInt&bufi);`
- Line 14414: `static void       RescaleDatasetAndRefineIndex(CRowDouble&xy,int npoints,int d,CRowDouble&shadow,int ns,int kx,int ky,CRowInt&xyindex,CRowInt&bufi);`
- Line 14415: `static void       ExpandIndexRows(CRowDouble&xy,int d,CRowDouble&shadow,int ns,CRowInt&cidx,int pt0,int pt1,CRowInt&xyindexprev,int row0,int row1,CRowInt&xyindexnew,int kxnew,int kynew,bool rootcall);`
- Line 14416: `static void       ReorderDatasetAndBuildIndexRec(CRowDouble&xy,int d,CRowDouble&shadow,int ns,CRowInt&cidx,int pt0,int pt1,CRowInt&xyindex,int idx0,int idx1,bool rootcall);`
- Line 14417: `static void       XDesignGenerate(CRowDouble&xy,CRowInt&xyindex,int kx0,int kx1,int kxtotal,int ky0,int ky1,int kytotal,int d,double lambdareg,double lambdans,CSpline1DInterpolant&basis1,CSpline2DXDesignMatrix&a);`
- Line 14418: `static void       XDesignMV(CSpline2DXDesignMatrix&a,CRowDouble&x,CRowDouble&y);`
- Line 14419: `static void       XDesignMTV(CSpline2DXDesignMatrix&a,CRowDouble&x,CRowDouble&y);`
- Line 14420: `static void       XDesignBlockATA(CSpline2DXDesignMatrix&a,CMatrixDouble&blockata,double&mxata);`
- Line 19126: `static void       LSFitScaleXY(CRowDouble&x,CRowDouble&y,CRowDouble&w,int n,CRowDouble&xc,CRowDouble&yc,CRowInt&dc,int k,double&xa,double&xb,double&sa,double&sb,CRowDouble&xoriginal,CRowDouble&yoriginal);`
- Line 19127: `static void       BuildPriorTerm(CMatrixDouble&xy,int n,int nx,int ny,int modeltype,double priorval,CMatrixDouble&v);`
- Line 19128: `static void       BuildPriorTerm1(CRowDouble&xy1,int n,int nx,int ny,int modeltype,double priorval,CMatrixDouble&v);`
- Line 19129: `static void       BuildPriorTerm1(double &xy1[],int n,int nx,int ny,int modeltype,double priorval,CMatrixDouble&v);`
- Line 19531: `static void       FitSphereLS(CMatrixDouble&xy,int npoints,int nx,CRowDouble&cx,double&r);`
- Line 19532: `static void       FitSphereMC(CMatrixDouble&xy,int npoints,int nx,CRowDouble&cx,double&rhi);`
- Line 19533: `static void       FitSphereMI(CMatrixDouble&xy,int npoints,int nx,CRowDouble&cx,double&rlo);`
- Line 19534: `static void       FitSphereMZ(CMatrixDouble&xy,int npoints,int nx,CRowDouble&cx,double&rlo,double&rhi);`
- Line 19535: `static void       FitSphereX(CMatrixDouble&xy,int npoints,int nx,int problemtype,double epsx,int aulits,double penalty,CRowDouble&cx,double&rlo,double&rhi);`
- Line 19536: `static void       FitSphereInternal(CMatrixDouble&xy,int npoints,int nx,int problemtype,int solvertype,double epsx,int aulits,double penalty,CRowDouble&cx,double&rlo,double&rhi,CFitSphereInternalReport&rep);`
- Line 20465: `static const int  m_mxnx;`
- Line 20466: `static const double m_rbffarradius;`
- Line 20467: `static const double m_rbfnearradius;`
- Line 20468: `static const double m_rbfmlradius;`
- Line 20469: `static const double m_minbasecasecost;`
- Line 20471: `static void       RBFV1Create(int nx,int ny,CRBFV1Model&s);`
- Line 20472: `static void       RBFV1CreateCalcBuffer(CRBFV1Model&s,CRBFV1CalcBuffer&buf);`
- Line 20473: `static void       RBFV1BuildModel(CMatrixDouble&x,CMatrixDouble&y,int n,int aterm,int algorithmtype,int nlayers,double radvalue,double radzvalue,double lambdav,double epsort,double epserr,int maxits,CRBFV1Model&s,CRBFV1Report&rep);`
- Line 20474: `static void       RBFV1Alloc(CSerializer&s,CRBFV1Model&model);`
- Line 20475: `static void       RBFV1Serialize(CSerializer&s,CRBFV1Model&model);`
- Line 20476: `static void       RBFV1Unserialize(CSerializer&s,CRBFV1Model&model);`
- Line 20477: `static double     RBFV1Calc2(CRBFV1Model&s,double x0,double x1);`
- Line 20478: `static double     RBFV1Calc3(CRBFV1Model&s,double x0,double x1,double x2);`
- Line 20479: `static void       RBFV1CalcBuf(CRBFV1Model&s,CRowDouble&x,CRowDouble&y);`
- Line 20480: `static void       RBFV1TSCalcBuf(CRBFV1Model&s,CRBFV1CalcBuffer&buf,CRowDouble&x,CRowDouble&y);`
- Line 20481: `static void       RBFV1TSDiffBuf(CRBFV1Model&s,CRBFV1CalcBuffer&buf,CRowDouble&x,CRowDouble&y,CRowDouble&dy);`
- Line 20482: `static void       RBFV1TSHessBuf(CRBFV1Model&s,CRBFV1CalcBuffer&buf,CRowDouble&x,CRowDouble&y,CRowDouble&dy,CRowDouble&d2y);`
- Line 20483: `static void       RBFV1GridCalc2(CRBFV1Model&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CMatrixDouble&y);`
- Line 20484: `static void       RBFV1GridCalc3VRec(CRBFV1Model&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CRowDouble&x2,int n2,CRowInt&blocks0,int block0a,int block0b,CRowInt&blocks1,int block1a,int block1b,CRowInt&blocks2,int block2a,int block2b,bool &flagy[],bool sparsey,double searchradius,double avgfuncpernode,CGridCalc3v1Buf&bufpool,CRowDouble&y);`
- Line 20485: `static void       RBFV1Unpack(CRBFV1Model&s,int &nx,int &ny,CMatrixDouble&xwr,int &nc,CMatrixDouble&v);`
- Line 20488: `static bool       RBFV1BuildLinearModel(CMatrixDouble&x,CMatrixDouble&y,int n,int ny,int modeltype,CMatrixDouble&v);`
- Line 20489: `static void       BuildRDFModellSQR(CMatrixDouble&x,CMatrixDouble&y,CMatrixDouble&xc,CRowDouble&r,int n,int nc,int ny,CKDTree&pointstree,CKDTree&centerstree,double epsort,double epserr,int maxits,int &gnnz,int &snnz,CMatrixDouble&w,int &info,int &iterationscount,int &nmv);`
- Line 20490: `static void       BuildRBFMLayersModellSQR(CMatrixDouble&x,CMatrixDouble&y,CMatrixDouble&xc,double rval,CRowDouble&r,int n,int &nc,int ny,int nlayers,CKDTree&centerstree,double epsort,double epserr,int maxits,double lambdav,int &annz,CMatrixDouble&w,int &info,int &iterationscount,int &nmv);`
- Line 22445: `static const double m_defaultlambdareg;`
- Line 22446: `static const double m_defaultsupportr;`
- Line 22447: `static const int  m_defaultmaxits;`
- Line 22448: `static const int  m_defaultbf;`
- Line 22449: `static const int  m_maxnodesize;`
- Line 22450: `static const double m_complexitymultiplier;`
- Line 22452: `static void       RBFV2Create(int nx,int ny,CRBFV2Model&s);`
- Line 22453: `static void       RBFV2CreateCalcBuffer(CRBFV2Model&s,CRBFV2CalcBuffer&buf);`
- Line 22454: `static void       RBFV2BuildHierarchical(CMatrixDouble&x,CMatrixDouble&y,int n,CRowDouble&scalevec,int aterm,int nh,double rbase,double lambdans,CRBFV2Model&s,int &progress10000,bool&terminationrequest,CRBFV2Report&rep);`
- Line 22455: `static void       RBFV2Alloc(CSerializer&s,CRBFV2Model&model);`
- Line 22456: `static void       RBFV2Serialize(CSerializer&s,CRBFV2Model&model);`
- Line 22457: `static void       RBFV2Unserialize(CSerializer&s,CRBFV2Model&model);`
- Line 22458: `static double     RBFV2FarRadius(int bf);`
- Line 22459: `static double     RBFV2NearRadius(int bf);`
- Line 22460: `static double     RBFV2BasisFunc(int bf,double d2);`
- Line 22461: `static void       RBFV2BasisFuncDiff2(int bf,double d2,double&f,double&df,double&d2f);`
- Line 22462: `static double     RBFV2Calc1(CRBFV2Model&s,double x0);`
- Line 22463: `static double     RBFV2Calc2(CRBFV2Model&s,double x0,double x1);`
- Line 22464: `static double     RBFV2Calc3(CRBFV2Model&s,double x0,double x1,double x2);`
- Line 22465: `static void       RBFV2CalcBuf(CRBFV2Model&s,CRowDouble&x,CRowDouble&y);`
- Line 22466: `static void       RBFV2TsCalcBuf(CRBFV2Model&s,CRBFV2CalcBuffer&buf,CRowDouble&x,CRowDouble&y);`
- Line 22467: `static void       RBFV2TsDiffBuf(CRBFV2Model&s,CRBFV2CalcBuffer&buf,CRowDouble&x,CRowDouble&y,CRowDouble&dy);`
- Line 22468: `static void       RBFV2TSHessBuf(CRBFV2Model&s,CRBFV2CalcBuffer&buf,CRowDouble&x,CRowDouble&y,CRowDouble&dy,CRowDouble&d2y);`
- Line 22469: `static void       RBFV2GridCalc2(CRBFV2Model&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CMatrixDouble&y);`
- Line 22470: `static void       RBFV2GridCalcVX(CRBFV2Model&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CRowDouble&x2,int n2,CRowDouble&x3,int n3,bool &flagy[],bool sparsey,CRowDouble&y);`
- Line 22471: `static void       RBFV2PartialGridCalcRec(CRBFV2Model&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CRowDouble&x2,int n2,CRowDouble&x3,int n3,CRowInt&blocks0,int block0a,int block0b,CRowInt&blocks1,int block1a,int block1b,CRowInt&blocks2,int block2a,int block2b,CRowInt&blocks3,int block3a,int block3b,bool &flagy[],bool sparsey,int levelidx,double avgfuncpernode,CRBFV2GridCalcBuffer &bufpool[],CRowDouble&y);`
- Line 22472: `static void       RBFV2Unpack(CRBFV2Model&s,int &nx,int &ny,CMatrixDouble&xwr,int &nc,CMatrixDouble&v);`
- Line 22475: `static bool       RBFV2BuildLinearModel(CMatrixDouble&x,CMatrixDouble&y,int n,int nx,int ny,int modeltype,CMatrixDouble&v);`
- Line 22476: `static void       AllocateCalcBuffer(CRBFV2Model&s,CRBFV2CalcBuffer&buf);`
- Line 22477: `static void       ConvertAndAppendTree(CKDTree&curtree,int n,int nx,int ny,CRowInt&kdnodes,CRowDouble&kdsplits,CRowDouble&cw);`
- Line 22478: `static void       ConvertTreeRec(CKDTree&curtree,int n,int nx,int ny,int nodeoffset,int nodesbase,int splitsbase,int cwbase,CRowInt&localnodes,int &localnodessize,CRowDouble&localsplits,int &localsplitssize,CRowDouble&localcw,int &localcwsize,CMatrixDouble&xybuf);`
- Line 22479: `static void       PartialCalcRec(CRBFV2Model&s,CRBFV2CalcBuffer&buf,int rootidx,double invr2,double queryr2,CRowDouble&x,CRowDouble&y,CRowDouble&dy,CRowDouble&d2y,int needdy);`
- Line 22480: `static void       PartialRowCalcRec(CRBFV2Model&s,CRBFV2CalcBuffer&buf,int rootidx,double invr2,double rquery2,double rfar2,CRowDouble&cx,CRowDouble&rx,bool &rf[],int rowsize,CRowDouble&ry);`
- Line 22481: `static void       PreparePartialQuery(CRowDouble&x,CRowDouble&kdboxmin,CRowDouble&kdboxmax,int nx,CRBFV2CalcBuffer&buf,int &cnt);`
- Line 22482: `static void       PartialQueryRec(CRowInt&kdnodes,CRowDouble&kdsplits,CRowDouble&cw,int nx,int ny,CRBFV2CalcBuffer&buf,int rootidx,double queryr2,CRowDouble&x,CRowDouble&r2,CRowInt&offs,int &k);`
- Line 22483: `static int        PartialCountRec(CRowInt&kdnodes,CRowDouble&kdsplits,CRowDouble&cw,int nx,int ny,CRBFV2CalcBuffer&buf,int rootidx,double queryr2,CRowDouble&x);`
- Line 22484: `static void       PartialUnpackRec(CRowInt&kdnodes,CRowDouble&kdsplits,CRowDouble&cw,CRowDouble&s,int nx,int ny,int rootidx,double r,CMatrixDouble&xwr,int &k);`
- Line 22485: `static int        DesignMatrixRowSize(CRowInt&kdnodes,CRowDouble&kdsplits,CRowDouble&cw,CRowDouble&ri,CRowInt&kdroots,CRowDouble&kdboxmin,CRowDouble&kdboxmax,int nx,int ny,int nh,int level,double rcoeff,CRowDouble&x0,CRBFV2CalcBuffer&calcbuf);`
- Line 22486: `static void       DesignMatrixGenerateRow(CRowInt&kdnodes,CRowDouble&kdsplits,CRowDouble&cw,CRowDouble&ri,CRowInt&kdroots,CRowDouble&kdboxmin,CRowDouble&kdboxmax,CRowInt&cwrange,int nx,int ny,int nh,int level,int bf,double rcoeff,int rowsperpoint,double penalty,CRowDouble&x0,CRBFV2CalcBuffer&calcbuf,CRowDouble&tmpr2,CRowInt&tmpoffs,CRowInt&rowidx,CRowDouble&rowval,int &rowsize);`
- Line 22487: `static void       ZeroFill(CRBFV2Model&s,int nx,int ny,int bf);`
- Line 26064: `static const double m_epsred;`
- Line 26065: `static const int  m_maxddmits;`
- Line 26066: `static const double m_polyharmonic2scale;`
- Line 26067: `static const int  m_acbfparallelthreshold;`
- Line 26068: `static const int  m_ddmparallelthreshold;`
- Line 26069: `static const int  m_bfparallelthreshold;`
- Line 26071: `static void       RBFV3Create(int nx,int ny,int bf,double bfp,CRBFV3Model&s);`
- Line 26072: `static void       RBFV3CreateCalcBuffer(CRBFV3Model&s,CRBFV3CalcBuffer&buf);`
- Line 26073: `static void       RBFV3Build(CMatrixDouble&xraw,CMatrixDouble&yraw,int nraw,CRowDouble&scaleraw,int bftype,double bfparamraw,double lambdavraw,int aterm,CRBFV3Model&s,int &progress10000,bool&terminationrequest,CRBFV3Report&rep);`
- Line 26074: `static void       RBFV3Alloc(CSerializer&s,CRBFV3Model&model);`
- Line 26075: `static void       RBFV3Serialize(CSerializer&s,CRBFV3Model&model);`
- Line 26076: `static void       RBFV3Unserialize(CSerializer&s,CRBFV3Model&model);`
- Line 26077: `static double     RBFV3Calc1(CRBFV3Model&s,double x0);`
- Line 26078: `static double     RBFV3Calc2(CRBFV3Model&s,double x0,double x1);`
- Line 26079: `static double     RBFV3Calc3(CRBFV3Model&s,double x0,double x1,double x2);`
- Line 26080: `static void       RBFV3CalcBuf(CRBFV3Model&s,CRowDouble&x,CRowDouble&y);`
- Line 26081: `static void       RBFV3TsCalcBuf(CRBFV3Model&s,CRBFV3CalcBuffer&buf,CRowDouble&x,CRowDouble&y);`
- Line 26082: `static void       RBFV3TsDiffBuf(CRBFV3Model&s,CRBFV3CalcBuffer&buf,CRowDouble&x,CRowDouble&y,CRowDouble&dy);`
- Line 26083: `static void       RBFV3TSHessBuf(CRBFV3Model&s,CRBFV3CalcBuffer&buf,CRowDouble&x,CRowDouble&y,CRowDouble&dy,CRowDouble&d2y);`
- Line 26084: `static void       RBFV3GridCalcVX(CRBFV3Model&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CRowDouble&x2,int n2,CRowDouble&x3,int n3,bool &flagy[],bool sparsey,CRowDouble&y);`
- Line 26085: `static void       RBFV3Unpack(CRBFV3Model&s,int &nx,int &ny,CMatrixDouble&xwr,int &nc,CMatrixDouble&v);`
- Line 26088: `static void       CreateFastEvaluator(CRBFV3Model&model);`
- Line 26089: `static void       GridCalcRec(CRBFV3Model&s,int simdwidth,int tileidx0,int tileidx1,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CRowDouble&x2,int n2,CRowDouble&x3,int n3,bool &flagy[],bool sparsey,CRowDouble&y,CRBFV3CalcBuffer &calcpool[]);`
- Line 26090: `static void       ZeroFill(CRBFV3Model&s,int nx,int ny);`
- Line 26091: `static void       AllocateCalcBuffer(CRBFV3Model&s,CRBFV3CalcBuffer&buf);`
- Line 26092: `static void       PreprocessDatasetRec(CMatrixDouble&xbuf,CMatrixDouble&ybuf,CRowInt&initidx,int wrk0,int wrk1,int nx,int ny,double mergetol,CRowDouble&tmpboxmin,CRowDouble&tmpboxmax,CMatrixDouble&xout,CMatrixDouble&yout,CRowInt&raw2wrkmap,CRowInt&wrk2rawmap,int &nout);`
- Line 26093: `static void       PreprocessDataSet(CMatrixDouble&xraw,double mergetol,CMatrixDouble&yraw,CRowDouble&xscaleraw,int nraw,int nx,int ny,int bftype,double bfparamraw,double lambdavraw,CMatrixDouble&xwrk,CMatrixDouble&ywrk,CRowInt&raw2wrkmap,CRowInt&wrk2rawmap,int &nwrk,CRowDouble&xscalewrk,CRowDouble&xshift,double&bfparamwrk,double&lambdavwrk,double&addxrescaleaplied);`
- Line 26094: `static void       SelectGlobalNodes(CMatrixDouble&xx,int n,int nx,CRowInt&existingnodes,int nexisting,int nspec,CRowInt&nodes,int &nchosen,double&maxdist);`
- Line 26095: `static void       BuildSimplifiedKDTree(CMatrixDouble&xx,int n,int nx,int reducefactor,int minsize,CKDTree&kdt);`
- Line 26096: `static void       ComputeTargetScatterDesignMatrices(CMatrixDouble&xx,int ntotal,int nx,int functype,double funcparam,CRowInt&workingnodes,int nwrk,CRowInt&scatternodes,int nscatter,CMatrixDouble&atwrk,CMatrixDouble&atsctr);`
- Line 26097: `static void       ComputeACBFPreconditionerBasecase(CACBFBuilder&builder,CACBFBuffer&buf,int wrk0,int wrk1);`
- Line 26098: `static void       ComputeACBFPreconditionerRecV2(CACBFBuilder&builder,int wrk0,int wrk1);`
- Line 26099: `static void       ComputeACBFPreconditioner(CMatrixDouble&xx,int n,int nx,int functype,double funcparam,int aterm,int batchsize,int nglobal,int nlocal,int ncorrection,int correctorgrowth,int simplificationfactor,double lambdav,CSparseMatrix&sp);`
- Line 26100: `static void       DDMSolverInitBasecase(CRBF3DDMSolver&solver,CMatrixDouble&x,int n,int nx,CRBF3Evaluator&bfmatrix,double lambdav,CSparseMatrix&sp,CRBF3DDMBuffer&buf,CRowInt&tgtidx,int tgt0,int tgt1,int nneighbors,bool dodetailedtrace);`
- Line 26101: `static void       DDMSolverInitRec(CRBF3DDMSolver&solver,CMatrixDouble&x,int n,int nx,CRBF3Evaluator&bfmatrix,double lambdav,CSparseMatrix&sp,CRowInt&wrkidx,int wrk0,int wrk1,int nneighbors,int nbatch,bool dodetailedtrace);`
- Line 26102: `static void       DDMSolverInit(CMatrixDouble&x,double rescaledby,int n,int nx,CRBF3Evaluator&bfmatrix,int bftype,double bfparam,double lambdav,int aterm,CSparseMatrix&sp,int nneighbors,int nbatch,int ncorrector,bool dotrace,bool dodetailedtrace,CRBF3DDMSolver&solver,int &timeddminit,int &timecorrinit);`
- Line 26103: `static void       DDMSolverRunRec(CRBF3DDMSolver&solver,CMatrixDouble&res,int n,int nx,int ny,CMatrixDouble&c,int cnt);`
- Line 26104: `static void       DDMSolverRun(CRBF3DDMSolver&solver,CMatrixDouble&res,int n,int nx,int ny,CSparseMatrix&sp,CRBF3Evaluator&bfmatrix,CMatrixDouble&upd,int &timeddmsolve,int &timecorrsolve);`
- Line 26105: `static void       DDMSolverRun1(CRBF3DDMSolver&solver,CRowDouble&res,int n,int nx,CSparseMatrix&sp,CRBF3Evaluator&bfmatrix,CRowDouble&upd,int &timeddmsolve,int &timecorrsolve);`
- Line 26106: `static double     AutoDetectScaleParameter(CMatrixDouble&xx,int n,int nx);`
- Line 26107: `static void       ComputeBFMatrixRec(CMatrixDouble&xx,int range0,int range1,int n,int nx,int functype,double funcparam,CMatrixDouble&f);`
- Line 26108: `static void       ComputeBFMatrix(CMatrixDouble&xx,int n,int nx,int functype,double funcparam,CMatrixDouble&f);`
- Line 26109: `static void       ModelMatrixInit(CMatrixDouble&xx,int n,int nx,int functype,double funcparam,int storagetype,CRBF3Evaluator&modelmatrix);`
- Line 26110: `static void       ModelMatrixComputePartial(CRBF3Evaluator&modelmatrix,CRowInt&ridx,int m0,CRowInt&cidx,int m1,CMatrixDouble&r);`
- Line 26111: `static void       ComputeRowChunk(CRBF3Evaluator&evaluator,CRowDouble&x,CRBF3EvaluatorBuffer&buf,int chunksize,int chunkidx,double distance0,int needgradinfo);`
- Line 26112: `static void       ModelMatrixComputeProductRec(CRBF3Evaluator&modelmatrix,CRowDouble&c,CRowInt&rowidx,CRowDouble&r,int idx0,int idx1,bool toplevelcall);`
- Line 26113: `static void       ModelMatrixComputeProduct(CRBF3Evaluator&modelmatrix,CRowDouble&c,CRowDouble&r);`
- Line 26114: `static void       ModelMatrixComputeProductAtNodes(CRBF3Evaluator&modelmatrix,CRowDouble&c,CRowInt&idx,int m,CRowDouble&r);`
- Line 26115: `static bool       IsCPDFunction(int functype,int aterm);`
- Line 29958: `static const double m_eps;`
- Line 29959: `static const double m_rbffarradius;`
- Line 29960: `static const int  m_rbffirstversion;`
- Line 29961: `static const int  m_rbfversion2;`
- Line 29962: `static const int  m_rbfversion3;`
- Line 29964: `static void       RBFCreate(int nx,int ny,CRBFModel&s);`
- Line 29965: `static void       RBFCreateCalcBuffer(CRBFModel&s,CRBFCalcBuffer&buf);`
- Line 29966: `static void       RBFSetPoints(CRBFModel&s,CMatrixDouble&xy,int n);`
- Line 29967: `static void       RBFSetPointsAndScales(CRBFModel&r,CMatrixDouble&xy,int n,CRowDouble&s);`
- Line 29968: `static void       RBFSetAlgoQNN(CRBFModel&s,double q,double z);`
- Line 29969: `static void       RBFSetAlgoMultilayer(CRBFModel&s,double rbase,int nlayers,double lambdav);`
- Line 29970: `static void       RBFSetAlgoHierarchical(CRBFModel&s,double rbase,int nlayers,double lambdans);`
- Line 29971: `static void       RBFSetAlgoThinPlateSpline(CRBFModel&s,double lambdav);`
- Line 29972: `static void       RBFSetAlgoMultiQuadricManual(CRBFModel&s,double alpha,double lambdav);`
- Line 29973: `static void       RBFSetAlgoMultiQuadricAuto(CRBFModel&s,double lambdav);`
- Line 29974: `static void       RBFSetAlgoBiharmonic(CRBFModel&s,double lambdav);`
- Line 29975: `static void       RBFSetLinTerm(CRBFModel&s);`
- Line 29976: `static void       RBFSetConstTerm(CRBFModel&s);`
- Line 29977: `static void       RBFSetZeroTerm(CRBFModel&s);`
- Line 29978: `static void       RBFSetV2BF(CRBFModel&s,int bf);`
- Line 29979: `static void       RBFSetV2Its(CRBFModel&s,int maxits);`
- Line 29980: `static void       RBFSetV2SupportR(CRBFModel&s,double r);`
- Line 29981: `static void       RBFSetCond(CRBFModel&s,double epsort,double epserr,int maxits);`
- Line 29982: `static void       RBFBuildModel(CRBFModel&s,CRBFReport&rep);`
- Line 29983: `static double     RBFCalc1(CRBFModel&s,double x0);`
- Line 29984: `static double     RBFCalc2(CRBFModel&s,double x0,double x1);`
- Line 29985: `static double     RBFCalc3(CRBFModel&s,double x0,double x1,double x2);`
- Line 29986: `static void       RBFDiff1(CRBFModel&s,double x0,double&y,double&dy0);`
- Line 29987: `static void       RBFDiff2(CRBFModel&s,double x0,double x1,double&y,double&dy0,double&dy1);`
- Line 29988: `static void       RBFDiff3(CRBFModel&s,double x0,double x1,double x2,double&y,double&dy0,double&dy1,double&dy2);`
- Line 29989: `static void       RBFCalc(CRBFModel&s,CRowDouble&x,CRowDouble&y);`
- Line 29990: `static void       RBFDiff(CRBFModel&s,CRowDouble&x,CRowDouble&y,CRowDouble&dy);`
- Line 29991: `static void       RBFHess(CRBFModel&s,CRowDouble&x,CRowDouble&y,CRowDouble&dy,CRowDouble&d2y);`
- Line 29992: `static void       RBFCalcBuf(CRBFModel&s,CRowDouble&x,CRowDouble&y);`
- Line 29993: `static void       RBFDiffBuf(CRBFModel&s,CRowDouble&x,CRowDouble&y,CRowDouble&dy);`
- Line 29994: `static void       RBFHessBuf(CRBFModel&s,CRowDouble&x,CRowDouble&y,CRowDouble&dy,CRowDouble&d2y);`
- Line 29995: `static void       RBFTSCalcBuf(CRBFModel&s,CRBFCalcBuffer&buf,CRowDouble&x,CRowDouble&y);`
- Line 29996: `static void       RBFTSDiffBuf(CRBFModel&s,CRBFCalcBuffer&buf,CRowDouble&x,CRowDouble&y,CRowDouble&dy);`
- Line 29997: `static void       RBFTSHessBuf(CRBFModel&s,CRBFCalcBuffer&buf,CRowDouble&x,CRowDouble&y,CRowDouble&dy,CRowDouble&d2y);`
- Line 29998: `static void       RBFGridCalc2(CRBFModel&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CMatrixDouble&y);`
- Line 29999: `static void       RBFGridCalc2V(CRBFModel&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CRowDouble&y);`
- Line 30000: `static void       RBFGridCalc2VSubset(CRBFModel&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,bool &flagy[],CRowDouble&y);`
- Line 30001: `static void       RBFGridCalc3V(CRBFModel&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CRowDouble&x2,int n2,CRowDouble&y);`
- Line 30002: `static void       RBFGridCalc3VSubset(CRBFModel&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CRowDouble&x2,int n2,bool &flagy[],CRowDouble&y);`
- Line 30003: `static void       RBFGridCalc2VX(CRBFModel&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,bool &flagy[],bool sparsey,CRowDouble&y);`
- Line 30004: `static void       RBFGridCalc3VX(CRBFModel&s,CRowDouble&x0,int n0,CRowDouble&x1,int n1,CRowDouble&x2,int n2,bool &flagy[],bool sparsey,CRowDouble&y);`
- Line 30005: `static void       RBFUnpack(CRBFModel&s,int &nx,int &ny,CMatrixDouble&xwr,int &nc,CMatrixDouble&v,int &modelversion);`
- Line 30006: `static int        RBFGetModelVersion(CRBFModel&s);`
- Line 30007: `static double     RBFPeekProgress(CRBFModel&s);`
- Line 30008: `static void       RBFRequestTermination(CRBFModel&s);`
- Line 30009: `static void       RBFAlloc(CSerializer&s,CRBFModel&model);`
- Line 30010: `static void       RBFSerialize(CSerializer&s,CRBFModel&model);`
- Line 30011: `static void       RBFUnserialize(CSerializer&s,CRBFModel&model);`
- Line 30014: `static void       RBFPrepareNonSerializableFields(CRBFModel&s);`
- Line 30015: `static void       InitializeV1(int nx,int ny,CRBFV1Model&s);`
- Line 30016: `static void       InitializeV2(int nx,int ny,CRBFV2Model&s);`
- Line 30017: `static void       InitializeV3(int nx,int ny,CRBFV3Model&s);`
- Line 30018: `static void       ClearReportFields(CRBFReport&rep);`
- Line 32925: `static double     Spline3DCalc(CSpline3DInterpolant&c,double x,double y,double z);`
- Line 32926: `static void       Spline3DLinTransXYZ(CSpline3DInterpolant&c,double ax,double bx,double ay,double by,double az,double bz);`
- Line 32927: `static void       Spline3DLinTransF(CSpline3DInterpolant&c,double a,double b);`
- Line 32928: `static void       Spline3DCopy(CSpline3DInterpolant&c,CSpline3DInterpolant&cc);`
- Line 32929: `static void       Spline3DResampleTrilinear(CRowDouble&a,int oldzcount,int oldycount,int oldxcount,int newzcount,int newycount,int newxcount,CRowDouble&b);`
- Line 32930: `static void       Spline3DBuildTrilinearV(CRowDouble&x,int n,CRowDouble&y,int m,CRowDouble&z,int l,CRowDouble&f,int d,CSpline3DInterpolant&c);`
- Line 32931: `static void       Spline3DCalcVBuf(CSpline3DInterpolant&c,double x,double y,double z,CRowDouble&f);`
- Line 32932: `static void       Spline3DCalcV(CSpline3DInterpolant&c,double x,double y,double z,CRowDouble&f);`
- Line 32933: `static void       Spline3DUnpackV(CSpline3DInterpolant&c,int &n,int &m,int &l,int &d,int &stype,CMatrixDouble&tbl);`
- Line 32936: `static void       Spline3DDiff(CSpline3DInterpolant&c,double x,double y,double z,double&f,double&fx,double&fy,double&fxy);`
- Line 33767: `static void       NSFitSphereMCC(CMatrixDouble&xy,int npoints,int nx,CRowDouble&cx,double&rhi);`
- Line 33768: `static void       NSFitSphereMIC(CMatrixDouble&xy,int npoints,int nx,CRowDouble&cx,double&rlo);`
- Line 33769: `static void       NSFitSphereMZC(CMatrixDouble&xy,int npoints,int nx,CRowDouble&cx,double&rlo,double&rhi);`
- Line 33770: `static void       NSFitSphereX(CMatrixDouble&xy,int npoints,int nx,int problemtype,double epsx,int aulits,double penalty,CRowDouble&cx,double&rlo,double&rhi);`
- Line 33771: `static void       Spline1DFitPenalized(double &cx[],double &cy[],const int n,const int m,const double rho,int &info,CSpline1DInterpolant&s,CSpline1DFitReport&rep);`
- Line 33772: `static void       Spline1DFitPenalizedW(double &cx[],double &cy[],double &cw[],const int n,const int m,double rho,int &info,CSpline1DInterpolant&s,CSpline1DFitReport&rep);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Math/Alglib/fasttransforms.mqh

### State tracking

- Line 41: `static void       FFTC1D(complex &a[],const int n);`
- Line 42: `static void       FFTC1DInv(complex &a[],const int n);`
- Line 43: `static void       FFTR1D(double &a[],const int n,complex &f[]);`
- Line 44: `static void       FFTR1DInv(complex &f[],const int n,double &a[]);`
- Line 45: `static void       FFTR1DInternalEven(double &a[],const int n,double &buf[],CFtPlan &plan);`
- Line 46: `static void       FFTR1DInvInternalEven(double &a[],const int n,double &buf[],CFtPlan &plan);`
- Line 47: `static void       FFTC1D(CRowComplex &a,const int n);`
- Line 48: `static void       FFTC1DInv(CRowComplex &a,const int n);`
- Line 49: `static void       FFTR1D(CRowDouble &a,const int n,CRowComplex &f);`
- Line 50: `static void       FFTR1DInv(CRowComplex &f,const int n,CRowDouble &a);`
- Line 51: `static void       FFTR1DInternalEven(CRowDouble &a,const int n,CRowDouble &buf,CFtPlan &plan);`
- Line 52: `static void       FFTR1DInvInternalEven(CRowDouble &a,const int n,CRowDouble &buf,CFtPlan &plan);`
- Line 798: `static void       ConvC1D(complex &a[],const int m,complex &b[],const int n,complex &r[]);`
- Line 799: `static void       ConvC1DInv(complex &a[],const int m,complex &b[],const int n,complex &r[]);`
- Line 800: `static void       ConvC1DCircular(complex &s[],const int m,complex &r[],const int n,complex &c[]);`
- Line 801: `static void       ConvC1DCircularInv(complex &a[],const int m,complex &b[],const int n,complex &r[]);`
- Line 802: `static void       ConvR1D(double &a[],const int m,double &b[],const int n,double &r[]);`
- Line 803: `static void       ConvR1DInv(double &a[],const int m,double &b[],const int n,double &r[]);`
- Line 804: `static void       ConvR1DCircular(double &s[],const int m,double &r[],const int n,double &c[]);`
- Line 805: `static void       ConvR1DCircularInv(double &a[],const int m,double &b[],const int n,double &r[]);`
- Line 806: `static void       ConvC1DX(complex &a[],const int m,complex &b[],const int n,const bool circular,int alg,int q,complex &r[]);`
- Line 807: `static void       ConvR1DX(double &a[],const int m,double &b[],const int n,const bool circular,int alg,int q,double &r[]);`
- Line 2295: `static void       CorrC1D(complex &signal[],const int n,complex &pattern[],const int m,complex &r[]);`
- Line 2296: `static void       CorrC1DCircular(complex &signal[],const int m,complex &pattern[],const int n,complex &c[]);`
- Line 2297: `static void       CorrR1D(double &signal[],const int n,double &pattern[],const int m,double &r[]);`
- Line 2298: `static void       CorrR1DCircular(double &signal[],const int m,double &pattern[],const int n,double &c[]);`
- Line 2595: `static void       FHTR1D(double &a[],const int n);`
- Line 2596: `static void       FHTR1DInv(double &a[],const int n);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Fibonacci_Channel.mq5

### Price history

- Line 127: `static MqlRates LAST_DAY[];    // previous day`
- Line 151: `if(CopyRates(Symbol(), PERIOD_D1, open_time-1, 1, LAST_DAY)!=-1)`
- Line 162: `Print("Failed to get previous day by CopyRates(Symbol(), PERIOD_D1, error ", GetLastError());`

### Time handling

- Line 118: `const datetime &time[],`
- Line 128: `static datetime last_time=0;   // reference time`
- Line 129: `static datetime error_time=0;  // error output time`
- Line 142: `datetime rem_seconds=time[i]%PeriodSeconds(PERIOD_D1);`
- Line 143: `datetime open_time=time[i]-rem_seconds;`
- Line 159: `if(TimeCurrent()>=error_time)`
- Line 161: `error_time=TimeCurrent()+60;`
- Line 217: `void ShowPriceLevels(datetime time, int last_index)`
- Line 236: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 116: `int OnCalculate(const int rates_total,`

### State tracking

- Line 127: `static MqlRates LAST_DAY[];    // previous day`
- Line 128: `static datetime last_time=0;   // reference time`
- Line 129: `static datetime error_time=0;  // error output time`
- Line 146: `if(open_time!=last_time)`
- Line 154: `last_time=open_time;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/DeMark_Channel.mq5

### Price history

- Line 79: `static MqlRates LAST_DAY[];    // previous day`
- Line 103: `if(CopyRates(Symbol(), PERIOD_D1, open_time-1, 1, LAST_DAY)!=-1)`
- Line 114: `Print("Failed to get previous day by CopyRates(Symbol(), PERIOD_D1, error ", GetLastError());`

### Time handling

- Line 70: `const datetime &time[],`
- Line 80: `static datetime last_time=0;   // reference time`
- Line 81: `static datetime error_time=0;  // error output time`
- Line 94: `datetime rem_seconds=time[i]%PeriodSeconds(PERIOD_D1);`
- Line 95: `datetime open_time=time[i]-rem_seconds;`
- Line 111: `if(TimeCurrent()>=error_time)`
- Line 113: `error_time=TimeCurrent()+60;`
- Line 167: `void ShowPriceLevels(datetime time, int last_index)`
- Line 176: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 68: `int OnCalculate(const int rates_total,`

### State tracking

- Line 79: `static MqlRates LAST_DAY[];    // previous day`
- Line 80: `static datetime last_time=0;   // reference time`
- Line 81: `static datetime error_time=0;  // error output time`
- Line 98: `if(open_time!=last_time)`
- Line 106: `last_time=open_time;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/MarketProfile.mq5

### Price history

- Line 77: `MqlRates day_rate[];`
- Line 81: `if(CopyRates(Symbol(), PERIOD_D1, day, 1, day_rate)==-1)`
- Line 100: `MqlRates bars_in_day[];`
- Line 106: `if(CopyRates(Symbol(), PERIOD_CURRENT, start_time, stop_time, bars_in_day)==-1)`

### Time handling

- Line 41: `const datetime &time[],`
- Line 51: `datetime static open_time=0;`
- Line 59: `datetime current_open=iTime(Symbol(), PERIOD_D1, 0);`
- Line 101: `datetime start_time=day_rate[0].time+PeriodSeconds(PERIOD_D1)-1;`
- Line 102: `datetime stop_time=day_rate[0].time;`
- Line 145: `datetime time1=day_rate[0].time;`
- Line 146: `datetime time2=time1+boxes_asia[ind]*box_length*InpMultiplier;`
- Line 159: `datetime time1=day_rate[0].time+boxes_asia[ind]*box_length*InpMultiplier;`
- Line 160: `datetime time2=time1+boxes_europe[ind]*box_length*InpMultiplier;`
- Line 173: `datetime time1=day_rate[0].time+(boxes_asia[ind]+boxes_europe[ind])*box_length*InpMultiplier;`
- Line 174: `datetime time2=time1+boxes_america[ind]*box_length*InpMultiplier;`
- Line 201: `void DrawBox(string bar_prefix, double price, datetime time1, datetime time2, color clr)`

### Timer and repeated execution

- Line 39: `int OnCalculate(const int rates_total,`

### State tracking

- Line 51: `datetime static open_time=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Donchian Channel.mq5

### Time handling

- Line 77: `const datetime &time[],`
- Line 144: `void ShowPriceLevels(datetime time, int last_index)`
- Line 153: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 75: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Woodie Channel.mq5

### Price history

- Line 117: `static MqlRates LAST_DAY[];    // previous day`
- Line 141: `if(CopyRates(Symbol(), PERIOD_D1, open_time-1, 1, LAST_DAY)!=-1)`
- Line 152: `Print("Failed to get previous day by CopyRates(Symbol(), PERIOD_D1, error ", GetLastError());`

### Time handling

- Line 108: `const datetime &time[],`
- Line 118: `static datetime last_time=0;   // reference time`
- Line 119: `static datetime error_time=0;  // error output time`
- Line 132: `datetime rem_seconds=time[i]%PeriodSeconds(PERIOD_D1);`
- Line 133: `datetime open_time=time[i]-rem_seconds;`
- Line 149: `if(TimeCurrent()>=error_time)`
- Line 151: `error_time=TimeCurrent()+60;`
- Line 217: `void ShowPriceLevels(datetime time, int last_index)`
- Line 232: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 106: `int OnCalculate(const int rates_total,`

### State tracking

- Line 117: `static MqlRates LAST_DAY[];    // previous day`
- Line 118: `static datetime last_time=0;   // reference time`
- Line 119: `static datetime error_time=0;  // error output time`
- Line 136: `if(open_time!=last_time)`
- Line 144: `last_time=open_time;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/NRTR Channel.mq5

### Time handling

- Line 100: `const datetime &time[],`
- Line 249: `void ShowPriceLevels(datetime time, int last_index)`
- Line 273: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 98: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Keltner Channel.mq5

### Time handling

- Line 133: `const datetime &time[],`
- Line 230: `void ShowPriceLevels(datetime time, int last_index)`
- Line 239: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 131: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Pivot Channel.mq5

### Price history

- Line 136: `static MqlRates LAST_DAY[];    // previous day`
- Line 160: `if(CopyRates(Symbol(), PERIOD_D1, open_time-1, 1, LAST_DAY)!=-1)`
- Line 171: `Print("Failed to get previous day by CopyRates(Symbol(), PERIOD_D1, error ", GetLastError());`

### Time handling

- Line 127: `const datetime &time[],`
- Line 137: `static datetime last_time=0;   // reference time`
- Line 138: `static datetime error_time=0;  // error output time`
- Line 151: `datetime rem_seconds=time[i]%PeriodSeconds(PERIOD_D1);`
- Line 152: `datetime open_time=time[i]-rem_seconds;`
- Line 168: `if(TimeCurrent()>=error_time)`
- Line 170: `error_time=TimeCurrent()+60;`
- Line 238: `void ShowPriceLevels(datetime time, int last_index)`
- Line 256: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 125: `int OnCalculate(const int rates_total,`

### State tracking

- Line 136: `static MqlRates LAST_DAY[];    // previous day`
- Line 137: `static datetime last_time=0;   // reference time`
- Line 138: `static datetime error_time=0;  // error output time`
- Line 155: `if(open_time!=last_time)`
- Line 163: `last_time=open_time;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Parabolic Channel.mq5

### Time handling

- Line 83: `const datetime &time[],`
- Line 159: `void ShowPriceLevels(datetime time, int last_index)`
- Line 168: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 81: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/MurreyMath Channel.mq5

### Time handling

- Line 161: `const datetime &time[],`
- Line 359: `void ShowPriceLevels(datetime time, int last_index)`
- Line 382: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 159: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Camarilla_Channel.mq5

### Price history

- Line 116: `static MqlRates LAST_DAY[];    // previous day`
- Line 140: `if(CopyRates(Symbol(), PERIOD_D1, open_time-1, 1, LAST_DAY)!=-1)`
- Line 151: `Print("Failed to get previous day by CopyRates(Symbol(), PERIOD_D1, error ", GetLastError());`

### Time handling

- Line 107: `const datetime &time[],`
- Line 117: `static datetime last_time=0;   // reference time`
- Line 118: `static datetime error_time=0;  // error output time`
- Line 131: `datetime rem_seconds=time[i]%PeriodSeconds(PERIOD_D1);`
- Line 132: `datetime open_time=time[i]-rem_seconds;`
- Line 148: `if(TimeCurrent()>=error_time)`
- Line 150: `error_time=TimeCurrent()+60;`
- Line 206: `void ShowPriceLevels(datetime time, int last_index)`
- Line 222: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 105: `int OnCalculate(const int rates_total,`

### State tracking

- Line 116: `static MqlRates LAST_DAY[];    // previous day`
- Line 117: `static datetime last_time=0;   // reference time`
- Line 118: `static datetime error_time=0;  // error output time`
- Line 135: `if(open_time!=last_time)`
- Line 143: `last_time=open_time;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Camarilla Channel.mq5

### Price history

- Line 123: `static MqlRates LAST_DAY[];    // previous day`
- Line 147: `if(CopyRates(Symbol(), PERIOD_D1, open_time-1, 1, LAST_DAY)!=-1)`
- Line 158: `Print("Failed to get previous day by CopyRates(Symbol(), PERIOD_D1, error ", GetLastError());`

### Time handling

- Line 114: `const datetime &time[],`
- Line 124: `static datetime last_time=0;   // reference time`
- Line 125: `static datetime error_time=0;  // error output time`
- Line 138: `datetime rem_seconds=time[i]%PeriodSeconds(PERIOD_D1);`
- Line 139: `datetime open_time=time[i]-rem_seconds;`
- Line 155: `if(TimeCurrent()>=error_time)`
- Line 157: `error_time=TimeCurrent()+60;`
- Line 226: `void ShowPriceLevels(datetime time, int last_index)`
- Line 242: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 112: `int OnCalculate(const int rates_total,`

### State tracking

- Line 123: `static MqlRates LAST_DAY[];    // previous day`
- Line 124: `static datetime last_time=0;   // reference time`
- Line 125: `static datetime error_time=0;  // error output time`
- Line 142: `if(open_time!=last_time)`
- Line 150: `last_time=open_time;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/MurreyMath_Channel.mq5

### Time handling

- Line 161: `const datetime &time[],`
- Line 359: `void ShowPriceLevels(datetime time, int last_index)`
- Line 382: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 159: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Keltner_Channel.mq5

### Time handling

- Line 125: `const datetime &time[],`
- Line 209: `void ShowPriceLevels(datetime time, int last_index)`
- Line 218: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 123: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Parabolic_Channel.mq5

### Time handling

- Line 76: `const datetime &time[],`
- Line 139: `void ShowPriceLevels(datetime time, int last_index)`
- Line 148: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 74: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Pivot_Channel.mq5

### Price history

- Line 129: `static MqlRates LAST_DAY[];    // previous day`
- Line 153: `if(CopyRates(Symbol(), PERIOD_D1, open_time-1, 1, LAST_DAY)!=-1)`
- Line 164: `Print("Failed to get previous day by CopyRates(Symbol(), PERIOD_D1, error ", GetLastError());`

### Time handling

- Line 120: `const datetime &time[],`
- Line 130: `static datetime last_time=0;   // reference time`
- Line 131: `static datetime error_time=0;  // error output time`
- Line 144: `datetime rem_seconds=time[i]%PeriodSeconds(PERIOD_D1);`
- Line 145: `datetime open_time=time[i]-rem_seconds;`
- Line 161: `if(TimeCurrent()>=error_time)`
- Line 163: `error_time=TimeCurrent()+60;`
- Line 218: `void ShowPriceLevels(datetime time, int last_index)`
- Line 236: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 118: `int OnCalculate(const int rates_total,`

### State tracking

- Line 129: `static MqlRates LAST_DAY[];    // previous day`
- Line 130: `static datetime last_time=0;   // reference time`
- Line 131: `static datetime error_time=0;  // error output time`
- Line 148: `if(open_time!=last_time)`
- Line 156: `last_time=open_time;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Woodie_Channel.mq5

### Price history

- Line 110: `static MqlRates LAST_DAY[];    // previous day`
- Line 134: `if(CopyRates(Symbol(), PERIOD_D1, open_time-1, 1, LAST_DAY)!=-1)`
- Line 145: `Print("Failed to get previous day by CopyRates(Symbol(), PERIOD_D1, error ", GetLastError());`

### Time handling

- Line 101: `const datetime &time[],`
- Line 111: `static datetime last_time=0;   // reference time`
- Line 112: `static datetime error_time=0;  // error output time`
- Line 125: `datetime rem_seconds=time[i]%PeriodSeconds(PERIOD_D1);`
- Line 126: `datetime open_time=time[i]-rem_seconds;`
- Line 142: `if(TimeCurrent()>=error_time)`
- Line 144: `error_time=TimeCurrent()+60;`
- Line 197: `void ShowPriceLevels(datetime time, int last_index)`
- Line 212: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 99: `int OnCalculate(const int rates_total,`

### State tracking

- Line 110: `static MqlRates LAST_DAY[];    // previous day`
- Line 111: `static datetime last_time=0;   // reference time`
- Line 112: `static datetime error_time=0;  // error output time`
- Line 129: `if(open_time!=last_time)`
- Line 137: `last_time=open_time;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/NRTR_Channel.mq5

### Time handling

- Line 93: `const datetime &time[],`
- Line 229: `void ShowPriceLevels(datetime time, int last_index)`
- Line 253: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 91: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/MarketProfile_Canvas.mq5

### Price history

- Line 85: `MqlRates day_rate[];`
- Line 89: `if(CopyRates(Symbol(), PERIOD_D1, day, 1, day_rate)==-1)`
- Line 97: `MqlRates bars_in_day[];`
- Line 98: `if(CopyRates(Symbol(), PERIOD_CURRENT, start_time, stop_time, bars_in_day)==-1)`
- Line 213: `CMarketProfile(string prefix, datetime time1, datetime time2, double high, double low, MqlRates &bars[]);`
- Line 219: `void              SetHiLoBars(double high, double low, MqlRates &bars[]);`
- Line 243: `MqlRates          m_bars[];      // current-timeframe bars between m_time1 and m_time2`
- Line 253: `void CMarketProfile::CMarketProfile(string prefix, datetime time1, datetime time2, double high, double low, MqlRates &bars[]):`
- Line 293: `void CMarketProfile::SetHiLoBars(double high, double low, MqlRates &bars[])`

### Time handling

- Line 49: `const datetime &time[],`
- Line 59: `datetime static open_time=0;`
- Line 67: `datetime current_open=iTime(Symbol(), PERIOD_D1, 0);`
- Line 93: `datetime start_time=day_rate[0].time;`
- Line 94: `datetime stop_time=start_time+PeriodSeconds(PERIOD_D1)-1;`
- Line 188: `CMarketProfile* GetMarketProfileByDate(string prefix, datetime time)`
- Line 213: `CMarketProfile(string prefix, datetime time1, datetime time2, double high, double low, MqlRates &bars[]);`
- Line 217: `bool              Check(string prefix, datetime time);`
- Line 238: `datetime          m_time1;       // day beginning`
- Line 239: `datetime          m_time2;       // day end`
- Line 253: `void CMarketProfile::CMarketProfile(string prefix, datetime time1, datetime time2, double high, double low, MqlRates &bars[]):`
- Line 285: `bool CMarketProfile::Check(string prefix, datetime time)`
- Line 347: `datetime left =iTime(Symbol(), Period(), (int)last_bar);`
- Line 348: `datetime right=iTime(Symbol(), Period(), (int)first_bar);`

### Timer and repeated execution

- Line 47: `int OnCalculate(const int rates_total,`

### State tracking

- Line 59: `datetime static open_time=0;`
- Line 344: `long last_bar=ChartGetInteger(0, CHART_FIRST_VISIBLE_BAR);`
- Line 345: `long first_bar=last_bar+-ChartGetInteger(0, CHART_VISIBLE_BARS);`
- Line 347: `datetime left =iTime(Symbol(), Period(), (int)last_bar);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Donchian_Channel.mq5

### Time handling

- Line 69: `const datetime &time[],`
- Line 123: `void ShowPriceLevels(datetime time, int last_index)`
- Line 132: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 67: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/MarketProfile Canvas.mq5

### Price history

- Line 86: `MqlRates day_rate[];`
- Line 90: `if(CopyRates(Symbol(), PERIOD_D1, day, 1, day_rate)==-1)`
- Line 98: `MqlRates bars_in_day[];`
- Line 99: `if(CopyRates(Symbol(), PERIOD_CURRENT, start_time, stop_time, bars_in_day)==-1)`
- Line 214: `CMarketProfile(string prefix, datetime time1, datetime time2, double high, double low, MqlRates &bars[]);`
- Line 220: `void              SetHiLoBars(double high, double low, MqlRates &bars[]);`
- Line 244: `MqlRates          m_bars[];      // current-timeframe bars between m_time1 and m_time2`
- Line 254: `void CMarketProfile::CMarketProfile(string prefix, datetime time1, datetime time2, double high, double low, MqlRates &bars[]):`
- Line 294: `void CMarketProfile::SetHiLoBars(double high, double low, MqlRates &bars[])`

### Time handling

- Line 50: `const datetime &time[],`
- Line 60: `datetime static open_time=0;`
- Line 68: `datetime current_open=iTime(Symbol(), PERIOD_D1, 0);`
- Line 94: `datetime start_time=day_rate[0].time;`
- Line 95: `datetime stop_time=start_time+PeriodSeconds(PERIOD_D1)-1;`
- Line 189: `CMarketProfile* GetMarketProfileByDate(string prefix, datetime time)`
- Line 214: `CMarketProfile(string prefix, datetime time1, datetime time2, double high, double low, MqlRates &bars[]);`
- Line 218: `bool              Check(string prefix, datetime time);`
- Line 239: `datetime          m_time1;       // day beginning`
- Line 240: `datetime          m_time2;       // day end`
- Line 254: `void CMarketProfile::CMarketProfile(string prefix, datetime time1, datetime time2, double high, double low, MqlRates &bars[]):`
- Line 286: `bool CMarketProfile::Check(string prefix, datetime time)`
- Line 348: `datetime left =iTime(Symbol(), Period(), (int)last_bar);`
- Line 349: `datetime right=iTime(Symbol(), Period(), (int)first_bar);`

### Timer and repeated execution

- Line 48: `int OnCalculate(const int rates_total,`

### State tracking

- Line 60: `datetime static open_time=0;`
- Line 345: `long last_bar=ChartGetInteger(0, CHART_FIRST_VISIBLE_BAR);`
- Line 346: `long first_bar=last_bar+-ChartGetInteger(0, CHART_VISIBLE_BARS);`
- Line 348: `datetime left =iTime(Symbol(), Period(), (int)last_bar);`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/DeMark Channel.mq5

### Price history

- Line 86: `static MqlRates LAST_DAY[];    // previous day`
- Line 110: `if(CopyRates(Symbol(), PERIOD_D1, open_time-1, 1, LAST_DAY)!=-1)`
- Line 121: `Print("Failed to get previous day by CopyRates(Symbol(), PERIOD_D1, error ", GetLastError());`

### Time handling

- Line 77: `const datetime &time[],`
- Line 87: `static datetime last_time=0;   // reference time`
- Line 88: `static datetime error_time=0;  // error output time`
- Line 101: `datetime rem_seconds=time[i]%PeriodSeconds(PERIOD_D1);`
- Line 102: `datetime open_time=time[i]-rem_seconds;`
- Line 118: `if(TimeCurrent()>=error_time)`
- Line 120: `error_time=TimeCurrent()+60;`
- Line 187: `void ShowPriceLevels(datetime time, int last_index)`
- Line 196: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 75: `int OnCalculate(const int rates_total,`

### State tracking

- Line 86: `static MqlRates LAST_DAY[];    // previous day`
- Line 87: `static datetime last_time=0;   // reference time`
- Line 88: `static datetime error_time=0;  // error output time`
- Line 105: `if(open_time!=last_time)`
- Line 113: `last_time=open_time;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Free Indicators/Fibonacci Channel.mq5

### Price history

- Line 134: `static MqlRates LAST_DAY[];    // previous day`
- Line 158: `if(CopyRates(Symbol(), PERIOD_D1, open_time-1, 1, LAST_DAY)!=-1)`
- Line 169: `Print("Failed to get previous day by CopyRates(Symbol(), PERIOD_D1, error ", GetLastError());`

### Time handling

- Line 125: `const datetime &time[],`
- Line 135: `static datetime last_time=0;   // reference time`
- Line 136: `static datetime error_time=0;  // error output time`
- Line 149: `datetime rem_seconds=time[i]%PeriodSeconds(PERIOD_D1);`
- Line 150: `datetime open_time=time[i]-rem_seconds;`
- Line 166: `if(TimeCurrent()>=error_time)`
- Line 168: `error_time=TimeCurrent()+60;`
- Line 237: `void ShowPriceLevels(datetime time, int last_index)`
- Line 256: `bool ShowRightPrice(const string name, datetime time, double price, color clr)`

### Timer and repeated execution

- Line 123: `int OnCalculate(const int rates_total,`

### State tracking

- Line 134: `static MqlRates LAST_DAY[];    // previous day`
- Line 135: `static datetime last_time=0;   // reference time`
- Line 136: `static datetime error_time=0;  // error output time`
- Line 153: `if(open_time!=last_time)`
- Line 161: `last_time=open_time;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/ParabolicSAR.mq5

### Time handling

- Line 68: `const datetime &time[],`

### Timer and repeated execution

- Line 66: `int OnCalculate(const int rates_total,`
- Line 175: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Ichimoku.mq5

### Time handling

- Line 65: `const datetime &time[],`

### Timer and repeated execution

- Line 63: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Heiken_Ashi.mq5

### Time handling

- Line 50: `const datetime &time[],`

### Timer and repeated execution

- Line 48: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/ASI.mq5

### Time handling

- Line 58: `const datetime &time[],`

### Timer and repeated execution

- Line 56: `int OnCalculate(const int rates_total,`
- Line 109: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/CHV.mq5

### Time handling

- Line 71: `const datetime &time[],`

### Timer and repeated execution

- Line 69: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/W_AD.mq5

### Time handling

- Line 36: `const datetime &time[],`

### Timer and repeated execution

- Line 34: `int OnCalculate(const int rates_total,`
- Line 77: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/ADXW.mq5

### Time handling

- Line 86: `const datetime &time[],`

### Timer and repeated execution

- Line 84: `int OnCalculate(const int rates_total,`
- Line 186: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/ColorLine.mq5

### Time handling

- Line 39: `const datetime &time[],`

### Timer and repeated execution

- Line 37: `int OnCalculate(const int rates_total,`

### State tracking

- Line 48: `static int ticks=0,modified=0;`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Fractals.mq5

### Time handling

- Line 47: `const datetime &time[],`

### Timer and repeated execution

- Line 45: `int OnCalculate(const int rates_total,`
- Line 84: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Gator.mq5

### Time handling

- Line 101: `const datetime &time[],`

### Timer and repeated execution

- Line 99: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/AD.mq5

### Time handling

- Line 39: `const datetime &time[],`

### Timer and repeated execution

- Line 37: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Volumes.mq5

### Time handling

- Line 40: `const datetime &time[],`

### Timer and repeated execution

- Line 38: `int OnCalculate(const int rates_total,`
- Line 64: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/StdDev.mq5

### Timer and repeated execution

- Line 61: `int OnCalculate(const int rates_total,const int prev_calculated,const int begin,const double &price[])`
- Line 115: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/ColorBars.mq5

### Time handling

- Line 44: `const datetime &time[],`

### Timer and repeated execution

- Line 42: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/TRIX.mq5

### Timer and repeated execution

- Line 48: `int OnCalculate(const int rates_total,`
- Line 79: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Bulls.mq5

### Time handling

- Line 46: `const datetime &time[],`

### Timer and repeated execution

- Line 44: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/RVI.mq5

### Time handling

- Line 50: `const datetime &time[],`

### Timer and repeated execution

- Line 48: `int OnCalculate(const int rates_total,`
- Line 99: `//--- OnCalculate done. Return new prev_calculated.`

### State tracking

- Line 63: `//--- last counted bar will be recounted`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Awesome_Oscillator.mq5

### Time handling

- Line 54: `const datetime &time[],`

### Timer and repeated execution

- Line 52: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Gator_2.mq5

### Time handling

- Line 101: `const datetime &time[],`

### Timer and repeated execution

- Line 99: `int OnCalculate(const int rates_total,`
- Line 221: `//--- OnCalculate done. Return new prev_calculated.`

### State tracking

- Line 157: `//--- last counted bar will be recounted`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/BW-ZoneTrade.mq5

### Time handling

- Line 59: `const datetime &time[],`

### Timer and repeated execution

- Line 57: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/ATR.mq5

### Time handling

- Line 53: `const datetime &time[],`

### Timer and repeated execution

- Line 51: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/MACD.mq5

### Time handling

- Line 59: `const datetime &time[],`

### Timer and repeated execution

- Line 57: `int OnCalculate(const int rates_total,`
- Line 120: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Accelerator.mq5

### Time handling

- Line 60: `const datetime &time[],`

### Timer and repeated execution

- Line 58: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Price_Channel.mq5

### Time handling

- Line 56: `const datetime &time[],`

### Timer and repeated execution

- Line 54: `int OnCalculate(const int rates_total,`
- Line 81: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/ROC.mq5

### Timer and repeated execution

- Line 47: `int OnCalculate(const int rates_total,const int prev_calculated,const int begin,const double &price[])`
- Line 63: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/PVT.mq5

### Time handling

- Line 40: `const datetime &time[],`

### Timer and repeated execution

- Line 38: `int OnCalculate(const int rates_total,`
- Line 64: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/WPR.mq5

### Time handling

- Line 54: `const datetime &time[],`

### Timer and repeated execution

- Line 52: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/DEMA.mq5

### Timer and repeated execution

- Line 47: `int OnCalculate(const int rates_total,`
- Line 67: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/AMA.mq5

### Timer and repeated execution

- Line 83: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/OBV.mq5

### Time handling

- Line 35: `const datetime &time[],`

### Timer and repeated execution

- Line 33: `int OnCalculate(const int rates_total,`
- Line 62: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/DPO.mq5

### Timer and repeated execution

- Line 44: `int OnCalculate(const int rates_total,`
- Line 66: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/ZigZag.mq5

### Time handling

- Line 57: `const datetime &time[],`

### Timer and repeated execution

- Line 55: `int OnCalculate(const int rates_total,`

### State tracking

- Line 87: `//--- searching for the third extremum from the last uncompleted bar`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/ZigzagColor.mq5

### Time handling

- Line 58: `const datetime &time[],`

### Timer and repeated execution

- Line 56: `int OnCalculate(const int rates_total,`

### State tracking

- Line 89: `//--- searching for the third extremum from the last uncompleted bar`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/CCI.mq5

### Timer and repeated execution

- Line 59: `int OnCalculate(const int rates_total,`
- Line 91: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/MI.mq5

### Time handling

- Line 80: `const datetime &time[],`

### Timer and repeated execution

- Line 78: `int OnCalculate(const int rates_total,`
- Line 119: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/DeMarker.mq5

### Time handling

- Line 49: `const datetime &time[],`

### Timer and repeated execution

- Line 47: `int OnCalculate(const int rates_total,`
- Line 108: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/RSI.mq5

### Timer and repeated execution

- Line 55: `int OnCalculate(const int rates_total,`
- Line 112: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/VIDYA.mq5

### Timer and repeated execution

- Line 47: `int OnCalculate(const int rates_total,`
- Line 71: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Momentum.mq5

### Timer and repeated execution

- Line 47: `int OnCalculate(const int rates_total,`
- Line 65: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Envelopes.mq5

### Time handling

- Line 59: `const datetime &time[],`

### Timer and repeated execution

- Line 57: `int OnCalculate(const int rates_total,`
- Line 105: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/VROC.mq5

### Time handling

- Line 55: `const datetime &time[],`

### Timer and repeated execution

- Line 53: `int OnCalculate(const int rates_total,`
- Line 79: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/FrAMA.mq5

### Timer and repeated execution

- Line 42: `int OnCalculate(const int rates_total,`
- Line 78: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/TEMA.mq5

### Timer and repeated execution

- Line 49: `int OnCalculate(const int rates_total,`
- Line 71: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Stochastic.mq5

### Time handling

- Line 59: `const datetime &time[],`

### Timer and repeated execution

- Line 57: `int OnCalculate(const int rates_total,`
- Line 139: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Alligator.mq5

### Time handling

- Line 83: `const datetime &time[],`

### Timer and repeated execution

- Line 79: `//|  Alligator OnCalculate function                                  |`
- Line 81: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/OsMA.mq5

### Time handling

- Line 59: `const datetime &time[],`

### Timer and repeated execution

- Line 57: `int OnCalculate(const int rates_total,`
- Line 123: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Bears.mq5

### Time handling

- Line 46: `const datetime &time[],`

### Timer and repeated execution

- Line 44: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Ultimate_Oscillator.mq5

### Time handling

- Line 77: `const datetime &time[],`

### Timer and repeated execution

- Line 75: `int OnCalculate(const int rates_total,`
- Line 175: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/CHO.mq5

### Time handling

- Line 49: `const datetime &time[],`

### Timer and repeated execution

- Line 47: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Force_Index.mq5

### Time handling

- Line 45: `const datetime &time[],`

### Timer and repeated execution

- Line 43: `int OnCalculate(const int rates_total,`
- Line 98: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/ADX.mq5

### Time handling

- Line 76: `const datetime &time[],`

### Timer and repeated execution

- Line 74: `int OnCalculate(const int rates_total,`
- Line 152: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/MarketFacilitationIndex.mq5

### Time handling

- Line 38: `const datetime &time[],`
- Line 59: `datetime ctm=TimeTradeServer(),lasttm=time[rates_total-1],nexttm=lasttm+datetime(PeriodSeconds());`

### Timer and repeated execution

- Line 36: `int OnCalculate(const int rates_total,`

### State tracking

- Line 59: `datetime ctm=TimeTradeServer(),lasttm=time[rates_total-1],nexttm=lasttm+datetime(PeriodSeconds());`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Custom Moving Average.mq5

### Timer and repeated execution

- Line 60: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/ColorCandlesDaily.mq5

### Time handling

- Line 48: `const datetime &time[],`

### Timer and repeated execution

- Line 46: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/BB.mq5

### Timer and repeated execution

- Line 89: `int OnCalculate(const int rates_total,`
- Line 122: `//--- OnCalculate done. Return new prev_calculated.`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/MFI.mq5

### Time handling

- Line 56: `const datetime &time[],`

### Timer and repeated execution

- Line 54: `int OnCalculate(const int rates_total,`
- Line 79: `//--- OnCalculate done. Return new prev_calculated`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Canvas/FlameChart.mq5

### Time handling

- Line 28: `if(!ExtCanvas.FlameCreate("FlameChart",TimeCurrent(),InpFuturefBars,0))`
- Line 44: `const datetime &time[],`
- Line 53: `datetime xb1=time[rates_total-1];`
- Line 55: `datetime xe1=xb1+InpFuturefBars*PeriodSeconds();`
- Line 57: `datetime xb2=xb1;`
- Line 59: `datetime xe2=xe1;`

### Timer and repeated execution

- Line 42: `int OnCalculate(const int      rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Panels/ChartPanel/PanelDialog.mqh

### State tracking

- Line 293: `static string name[]=`
- Line 298: `static long   value[]=`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Panels/ChartPanel/ChartPanel.mq5

### Timer and repeated execution

- Line 44: `int OnCalculate(const int rates_total,`

## /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Indicators/Examples/Panels/SimplePanel/SimplePanel.mq5

### Timer and repeated execution

- Line 44: `int OnCalculate(const int rates_total,`

