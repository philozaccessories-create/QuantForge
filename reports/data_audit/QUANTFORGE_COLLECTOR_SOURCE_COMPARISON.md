# QuantForge — Collector Source Comparison

Generated: 2026-12-21T06:48:56.058978+03:00

Purpose: Establish which EA writes the audited m1_bars.csv files.


## FILE: /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Mt5DataCollector.mq5

- Size: 14,087 bytes
- Lines: 363
- SHA256: `4d6444039084ae8aff5138da4e9aa3f8b8a8569b0162473782eec5db3e67bc69`

### Important configuration and collection lines
- Line 10: `//--- Input Parameters`
- Line 11: `input string   InpSymbols      = "EURUSD,US100";   // Comma-separated symbols`
- Line 12: `input int      InpBackfillBars = 5000;             // Initial M1 bars to backfill`
- Line 13: `input int      InpTimerMs      = 250;              // Polling interval in milliseconds`
- Line 14: `input string   InpBaseDir      = "mt5_collector";  // Output folder inside MQL5/Files/`
- Line 19: `datetime       g_lastBarTime[];`
- Line 20: `long           g_lastTickTimeMsc[];`
- Line 65: `string path = InpBaseDir + "/collector_events.log";`
- Line 66: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);`
- Line 69: `FileSeek(handle, 0, SEEK_END);`
- Line 72: `FileWriteString(handle, line + "\r\n");`
- Line 81: `string path = InpBaseDir + "/" + symbol + "/symbol_specs.csv";`
- Line 82: `int handle = FileOpen(path, FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ, ',');`
- Line 89: `FileWrite(handle,`
- Line 95: `FileWrite(handle,`
- Line 117: `//| Backfill historical M1 bars                                      |`
- Line 119: `int BackfillM1(int idx, int barsCount)`
- Line 123: `ArraySetAsSeries(rates, false);`
- Line 124: `int copied = CopyRates(symbol, PERIOD_M1, 1, barsCount, rates);`
- Line 127: `LogEvent("ERROR", symbol, StringFormat("BackfillM1 CopyRates failed, err=%d", GetLastError()));`
- Line 131: `string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";`
- Line 133: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 136: `LogEvent("ERROR", symbol, "Cannot open m1_bars.csv for backfill");`
- Line 142: `FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");`
- Line 146: `FileSeek(handle, 0, SEEK_END);`
- Line 163: `FileWrite(handle,`
- Line 177: `g_lastBarTime[idx] = rates[copied - 1].time;`
- Line 179: `LogEvent("INFO", symbol, StringFormat("Backfilled %d M1 bars", copied));`
- Line 184: `//| Append single closed M1 bar                                      |`
- Line 186: `void AppendM1Bar(string symbol, datetime barUtc, const MqlRates &rate, int digits)`
- Line 188: `string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";`
- Line 190: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 195: `FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");`
- Line 197: `FileSeek(handle, 0, SEEK_END);`
- Line 199: `FileWrite(handle,`
- Line 212: `//| Append live ticks                                                |`
- Line 214: `void AppendTicks(string symbol, const MqlTick &ticks[], int count, int offsetSec, int digits)`
- Line 216: `string path = InpBaseDir + "/" + symbol + "/ticks.csv";`
- Line 218: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 223: `FileWrite(handle, "timestamp_utc", "bid", "ask", "last", "volume", "flags");`
- Line 225: `FileSeek(handle, 0, SEEK_END);`
- Line 231: `FileWrite(handle,`
- Line 259: `if(CopyRates(sym, PERIOD_M1, 1, 1, latestBar) == 1)`
- Line 261: `if(latestBar[0].time > g_lastBarTime[i])`
- Line 264: `if(g_lastBarTime[i] > 0 && (latestBar[0].time - g_lastBarTime[i]) > 60)`
- Line 267: `(int)(latestBar[0].time - g_lastBarTime[i])));`
- Line 269: `AppendM1Bar(sym, barUtc, latestBar[0], digits);`
- Line 270: `g_lastBarTime[i] = latestBar[0].time;`
- Line 274: `// 2. Capture new ticks since last tick timestamp`
- Line 275: `long fromMsc = (g_lastTickTimeMsc[i] > 0) ? (g_lastTickTimeMsc[i] + 1) : ((long)(TimeTradeServer() - 5) * 1000);`
- Line 277: `int tickCount = CopyTicks(sym, ticks, COPY_TICKS_ALL, fromMsc, 1000);`
- Line 280: `AppendTicks(sym, ticks, tickCount, offsetSec, digits);`
- Line 281: `g_lastTickTimeMsc[i] = ticks[tickCount - 1].time_msc;`
- Line 289: `int OnInit()`
- Line 299: `if(!FolderCreate(InpBaseDir, 0))`
- Line 301: `Print("Mt5DataCollector: Failed to create directory MQL5/Files/", InpBaseDir);`
- Line 307: `ArrayResize(g_lastBarTime, g_symbolCount);`
- Line 308: `ArrayResize(g_lastTickTimeMsc, g_symbolCount);`
- Line 315: `g_lastBarTime[i] = 0;`
- Line 316: `g_lastTickTimeMsc[i] = 0;`
- Line 324: `FolderCreate(InpBaseDir + "/" + g_symbols[i], 0);`
- Line 326: `BackfillM1(i, InpBackfillBars);`
- Line 331: `EventSetMillisecondTimer(InpTimerMs);`
- Line 332: `Print("Mt5DataCollector: Running (read-only) -> MQL5/Files/", InpBaseDir);`
- Line 339: `void OnDeinit(const int reason)`
- Line 352: `void OnTick()`
- Line 360: `void OnTimer()`

### Complete source code
`0001` //+------------------------------------------------------------------+
`0002` //|                                             Mt5DataCollector.mq5 |
`0003` //|                        Read-Only Market Data Collector EA        |
`0004` //|                                   Target: MQL5/Files/mt5_collector|
`0005` //+------------------------------------------------------------------+
`0006` #property copyright "Tashobya Philo Arinaitwe"
`0007` #property version   "1.10"
`0008` #property strict
`0009` 
`0010` //--- Input Parameters
`0011` input string   InpSymbols      = "EURUSD,US100";   // Comma-separated symbols
`0012` input int      InpBackfillBars = 5000;             // Initial M1 bars to backfill
`0013` input int      InpTimerMs      = 250;              // Polling interval in milliseconds
`0014` input string   InpBaseDir      = "mt5_collector";  // Output folder inside MQL5/Files/
`0015` 
`0016` //--- Global State
`0017` string         g_symbols[];
`0018` int            g_symbolCount = 0;
`0019` datetime       g_lastBarTime[];
`0020` long           g_lastTickTimeMsc[];
`0021` bool           g_initialized = false;
`0022` 
`0023` //+------------------------------------------------------------------+
`0024` //| Format UTC timestamp in ISO-8601 format (YYYY-MM-DDTHH:MM:SSZ)   |
`0025` //+------------------------------------------------------------------+
`0026` string FormatUtcIso(datetime timeUtc)
`0027`   {
`0028`    MqlDateTime dt;
`0029`    TimeToStruct(timeUtc, dt);
`0030`    return StringFormat("%04d-%02d-%02dT%02d:%02d:%02dZ",
`0031`                        dt.year, dt.mon, dt.day, dt.hour, dt.min, dt.sec);
`0032`   }
`0033` 
`0034` //+------------------------------------------------------------------+
`0035` //| Format UTC timestamp with milliseconds                           |
`0036` //+------------------------------------------------------------------+
`0037` string FormatUtcIsoMsc(long timeMsc)
`0038`   {
`0039`    datetime sec = (datetime)(timeMsc / 1000);
`0040`    int msc = (int)(timeMsc % 1000);
`0041`    MqlDateTime dt;
`0042`    TimeToStruct(sec, dt);
`0043`    return StringFormat("%04d-%02d-%02dT%02d:%02d:%02d.%03dZ",
`0044`                        dt.year, dt.mon, dt.day, dt.hour, dt.min, dt.sec, msc);
`0045`   }
`0046` 
`0047` //+------------------------------------------------------------------+
`0048` //| Compute server-to-UTC offset in seconds                          |
`0049` //+------------------------------------------------------------------+
`0050` int GetServerToUtcOffsetSec()
`0051`   {
`0052`    datetime srv = TimeTradeServer();
`0053`    datetime gmt = TimeGMT();
`0054`    if(srv == 0 || gmt == 0)
`0055`       return 0;
`0056`    int diff = (int)(gmt - srv);
`0057`    return (int)MathRound((double)diff / 900.0) * 900;
`0058`   }
`0059` 
`0060` //+------------------------------------------------------------------+
`0061` //| Log gap or interruption events                                   |
`0062` //+------------------------------------------------------------------+
`0063` void LogEvent(string level, string symbol, string message)
`0064`   {
`0065`    string path = InpBaseDir + "/collector_events.log";
`0066`    int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);
`0067`    if(handle == INVALID_HANDLE)
`0068`       return;
`0069`    FileSeek(handle, 0, SEEK_END);
`0070`    string line = StringFormat("%s | %s | %s | %s",
`0071`                               FormatUtcIso(TimeGMT()), level, symbol, message);
`0072`    FileWriteString(handle, line + "\r\n");
`0073`    FileClose(handle);
`0074`   }
`0075` 
`0076` //+------------------------------------------------------------------+
`0077` //| Export symbol contract specifications                            |
`0078` //+------------------------------------------------------------------+
`0079` bool ExportSymbolSpecs(string symbol)
`0080`   {
`0081`    string path = InpBaseDir + "/" + symbol + "/symbol_specs.csv";
`0082`    int handle = FileOpen(path, FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ, ',');
`0083`    if(handle == INVALID_HANDLE)
`0084`      {
`0085`       LogEvent("ERROR", symbol, "Cannot write symbol_specs.csv");
`0086`       return false;
`0087`      }
`0088` 
`0089`    FileWrite(handle,
`0090`              "timestamp_utc", "symbol", "digits", "point", "tick_size",
`0091`              "tick_value", "contract_size", "volume_min", "volume_max",
`0092`              "volume_step", "stops_level", "spread_float", "currency_base",
`0093`              "currency_profit", "currency_margin");
`0094` 
`0095`    FileWrite(handle,
`0096`              FormatUtcIso(TimeGMT()),
`0097`              symbol,
`0098`              (int)SymbolInfoInteger(symbol, SYMBOL_DIGITS),
`0099`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_POINT), 8),
`0100`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_SIZE), 8),
`0101`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_VALUE), 6),
`0102`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_TRADE_CONTRACT_SIZE), 4),
`0103`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_VOLUME_MIN), 4),
`0104`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_VOLUME_MAX), 4),
`0105`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_VOLUME_STEP), 4),
`0106`              (int)SymbolInfoInteger(symbol, SYMBOL_TRADE_STOPS_LEVEL),
`0107`              (int)SymbolInfoInteger(symbol, SYMBOL_SPREAD_FLOAT),
`0108`              SymbolInfoString(symbol, SYMBOL_CURRENCY_BASE),
`0109`              SymbolInfoString(symbol, SYMBOL_CURRENCY_PROFIT),
`0110`              SymbolInfoString(symbol, SYMBOL_CURRENCY_MARGIN));
`0111` 
`0112`    FileClose(handle);
`0113`    return true;
`0114`   }
`0115` 
`0116` //+------------------------------------------------------------------+
`0117` //| Backfill historical M1 bars                                      |
`0118` //+------------------------------------------------------------------+
`0119` int BackfillM1(int idx, int barsCount)
`0120`   {
`0121`    string symbol = g_symbols[idx];
`0122`    MqlRates rates[];
`0123`    ArraySetAsSeries(rates, false);
`0124`    int copied = CopyRates(symbol, PERIOD_M1, 1, barsCount, rates);
`0125`    if(copied <= 0)
`0126`      {
`0127`       LogEvent("ERROR", symbol, StringFormat("BackfillM1 CopyRates failed, err=%d", GetLastError()));
`0128`       return 0;
`0129`      }
`0130` 
`0131`    string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";
`0132`    bool fileExists = FileIsExist(path);
`0133`    int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');
`0134`    if(handle == INVALID_HANDLE)
`0135`      {
`0136`       LogEvent("ERROR", symbol, "Cannot open m1_bars.csv for backfill");
`0137`       return 0;
`0138`      }
`0139` 
`0140`    if(!fileExists || FileSize(handle) == 0)
`0141`      {
`0142`       FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");
`0143`      }
`0144`    else
`0145`      {
`0146`       FileSeek(handle, 0, SEEK_END);
`0147`      }
`0148` 
`0149`    int offsetSec = GetServerToUtcOffsetSec();
`0150`    int digits = (int)SymbolInfoInteger(symbol, SYMBOL_DIGITS);
`0151`    datetime prevBar = 0;
`0152` 
`0153`    for(int i = 0; i < copied; i++)
`0154`      {
`0155`       datetime barUtc = rates[i].time + offsetSec;
`0156`       if(prevBar > 0 && (barUtc - prevBar) > 60)
`0157`         {
`0158`          LogEvent("GAP", symbol, StringFormat("M1 gap detected between %s and %s (%d sec)",
`0159`                   FormatUtcIso(prevBar), FormatUtcIso(barUtc), (int)(barUtc - prevBar)));
`0160`         }
`0161`       prevBar = barUtc;
`0162` 
`0163`       FileWrite(handle,
`0164`                 FormatUtcIso(barUtc),
`0165`                 DoubleToString(rates[i].open, digits),
`0166`                 DoubleToString(rates[i].high, digits),
`0167`                 DoubleToString(rates[i].low, digits),
`0168`                 DoubleToString(rates[i].close, digits),
`0169`                 (long)rates[i].tick_volume,
`0170`                 (int)rates[i].spread,
`0171`                 (long)rates[i].real_volume);
`0172`      }
`0173` 
`0174`    FileClose(handle);
`0175` 
`0176`    if(copied > 0)
`0177`       g_lastBarTime[idx] = rates[copied - 1].time;
`0178` 
`0179`    LogEvent("INFO", symbol, StringFormat("Backfilled %d M1 bars", copied));
`0180`    return copied;
`0181`   }
`0182` 
`0183` //+------------------------------------------------------------------+
`0184` //| Append single closed M1 bar                                      |
`0185` //+------------------------------------------------------------------+
`0186` void AppendM1Bar(string symbol, datetime barUtc, const MqlRates &rate, int digits)
`0187`   {
`0188`    string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";
`0189`    bool fileExists = FileIsExist(path);
`0190`    int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');
`0191`    if(handle == INVALID_HANDLE)
`0192`       return;
`0193` 
`0194`    if(!fileExists || FileSize(handle) == 0)
`0195`       FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");
`0196`    else
`0197`       FileSeek(handle, 0, SEEK_END);
`0198` 
`0199`    FileWrite(handle,
`0200`              FormatUtcIso(barUtc),
`0201`              DoubleToString(rate.open, digits),
`0202`              DoubleToString(rate.high, digits),
`0203`              DoubleToString(rate.low, digits),
`0204`              DoubleToString(rate.close, digits),
`0205`              (long)rate.tick_volume,
`0206`              (int)rate.spread,
`0207`              (long)rate.real_volume);
`0208`    FileClose(handle);
`0209`   }
`0210` 
`0211` //+------------------------------------------------------------------+
`0212` //| Append live ticks                                                |
`0213` //+------------------------------------------------------------------+
`0214` void AppendTicks(string symbol, const MqlTick &ticks[], int count, int offsetSec, int digits)
`0215`   {
`0216`    string path = InpBaseDir + "/" + symbol + "/ticks.csv";
`0217`    bool fileExists = FileIsExist(path);
`0218`    int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');
`0219`    if(handle == INVALID_HANDLE)
`0220`       return;
`0221` 
`0222`    if(!fileExists || FileSize(handle) == 0)
`0223`       FileWrite(handle, "timestamp_utc", "bid", "ask", "last", "volume", "flags");
`0224`    else
`0225`       FileSeek(handle, 0, SEEK_END);
`0226` 
`0227`    long offsetMsc = (long)offsetSec * 1000;
`0228`    for(int i = 0; i < count; i++)
`0229`      {
`0230`       long tickUtcMsc = ticks[i].time_msc + offsetMsc;
`0231`       FileWrite(handle,
`0232`                 FormatUtcIsoMsc(tickUtcMsc),
`0233`                 DoubleToString(ticks[i].bid, digits),
`0234`                 DoubleToString(ticks[i].ask, digits),
`0235`                 DoubleToString(ticks[i].last, digits),
`0236`                 (long)ticks[i].volume,
`0237`                 (int)ticks[i].flags);
`0238`      }
`0239`    FileClose(handle);
`0240`   }
`0241` 
`0242` //+------------------------------------------------------------------+
`0243` //| Poll new closed M1 bars and live ticks                           |
`0244` //+------------------------------------------------------------------+
`0245` void ProcessCollector()
`0246`   {
`0247`    if(!g_initialized)
`0248`       return;
`0249` 
`0250`    int offsetSec = GetServerToUtcOffsetSec();
`0251` 
`0252`    for(int i = 0; i < g_symbolCount; i++)
`0253`      {
`0254`       string sym = g_symbols[i];
`0255`       int digits = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
`0256` 
`0257`       // 1. Capture new closed M1 bars
`0258`       MqlRates latestBar[];
`0259`       if(CopyRates(sym, PERIOD_M1, 1, 1, latestBar) == 1)
`0260`         {
`0261`          if(latestBar[0].time > g_lastBarTime[i])
`0262`            {
`0263`             datetime barUtc = latestBar[0].time + offsetSec;
`0264`             if(g_lastBarTime[i] > 0 && (latestBar[0].time - g_lastBarTime[i]) > 60)
`0265`               {
`0266`                LogEvent("GAP", sym, StringFormat("Live M1 gap: %d sec",
`0267`                         (int)(latestBar[0].time - g_lastBarTime[i])));
`0268`               }
`0269`             AppendM1Bar(sym, barUtc, latestBar[0], digits);
`0270`             g_lastBarTime[i] = latestBar[0].time;
`0271`            }
`0272`         }
`0273` 
`0274`       // 2. Capture new ticks since last tick timestamp
`0275`       long fromMsc = (g_lastTickTimeMsc[i] > 0) ? (g_lastTickTimeMsc[i] + 1) : ((long)(TimeTradeServer() - 5) * 1000);
`0276`       MqlTick ticks[];
`0277`       int tickCount = CopyTicks(sym, ticks, COPY_TICKS_ALL, fromMsc, 1000);
`0278`       if(tickCount > 0)
`0279`         {
`0280`          AppendTicks(sym, ticks, tickCount, offsetSec, digits);
`0281`          g_lastTickTimeMsc[i] = ticks[tickCount - 1].time_msc;
`0282`         }
`0283`      }
`0284`   }
`0285` 
`0286` //+------------------------------------------------------------------+
`0287` //| Expert initialization function                                   |
`0288` //+------------------------------------------------------------------+
`0289` int OnInit()
`0290`   {
`0291`    string rawSymbols[];
`0292`    int count = StringSplit(InpSymbols, ',', rawSymbols);
`0293`    if(count <= 0)
`0294`      {
`0295`       Print("Mt5DataCollector: No valid symbols configured.");
`0296`       return(INIT_PARAMETERS_INCORRECT);
`0297`      }
`0298` 
`0299`    if(!FolderCreate(InpBaseDir, 0))
`0300`      {
`0301`       Print("Mt5DataCollector: Failed to create directory MQL5/Files/", InpBaseDir);
`0302`       return(INIT_FAILED);
`0303`      }
`0304` 
`0305`    g_symbolCount = count;
`0306`    ArrayResize(g_symbols, g_symbolCount);
`0307`    ArrayResize(g_lastBarTime, g_symbolCount);
`0308`    ArrayResize(g_lastTickTimeMsc, g_symbolCount);
`0309` 
`0310`    for(int i = 0; i < g_symbolCount; i++)
`0311`      {
`0312`       StringTrimLeft(rawSymbols[i]);
`0313`       StringTrimRight(rawSymbols[i]);
`0314`       g_symbols[i] = rawSymbols[i];
`0315`       g_lastBarTime[i] = 0;
`0316`       g_lastTickTimeMsc[i] = 0;
`0317` 
`0318`       if(!SymbolSelect(g_symbols[i], true))
`0319`         {
`0320`          LogEvent("WARN", g_symbols[i], "Failed to select symbol in Market Watch");
`0321`          continue;
`0322`         }
`0323` 
`0324`       FolderCreate(InpBaseDir + "/" + g_symbols[i], 0);
`0325`       ExportSymbolSpecs(g_symbols[i]);
`0326`       BackfillM1(i, InpBackfillBars);
`0327`      }
`0328` 
`0329`    g_initialized = true;
`0330`    LogEvent("INFO", "SYSTEM", "Collector initialized");
`0331`    EventSetMillisecondTimer(InpTimerMs);
`0332`    Print("Mt5DataCollector: Running (read-only) -> MQL5/Files/", InpBaseDir);
`0333`    return(INIT_SUCCEEDED);
`0334`   }
`0335` 
`0336` //+------------------------------------------------------------------+
`0337` //| Expert deinitialization function                                 |
`0338` //+------------------------------------------------------------------+
`0339` void OnDeinit(const int reason)
`0340`   {
`0341`    EventKillTimer();
`0342`    if(g_initialized)
`0343`      {
`0344`       LogEvent("INFO", "SYSTEM", "Collector stopped");
`0345`       g_initialized = false;
`0346`      }
`0347`   }
`0348` 
`0349` //+------------------------------------------------------------------+
`0350` //| Expert tick function                                             |
`0351` //+------------------------------------------------------------------+
`0352` void OnTick()
`0353`   {
`0354`    ProcessCollector();
`0355`   }
`0356` 
`0357` //+------------------------------------------------------------------+
`0358` //| Timer function                                                   |
`0359` //+------------------------------------------------------------------+
`0360` void OnTimer()
`0361`   {
`0362`    ProcessCollector();
`0363`   }


## FILE: /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Mt5DataCollector.mq5

- Size: 14,126 bytes
- Lines: 363
- SHA256: `01b5549f7853219f163896fc03c6a238851b528a66e226392473a209d845f49f`

### Important configuration and collection lines
- Line 10: `//--- Input Parameters`
- Line 11: `input string InpSymbols      = "EURUSD,GBPUSD,USDJPY,USDCHF,USDCAD,AUDUSD,NZDUSD,EURGBP,EURJPY,GBPJPY,AUDJPY,NZDJPY,CADJPY,AUDNZD,AUDCAD,EURAUD,GBPAUD,EURCHF";`
- Line 12: `input int    InpBackfillBars = 100000;`
- Line 13: `input int      InpTimerMs      = 250;              // Polling interval in milliseconds`
- Line 14: `input string   InpBaseDir      = "mt5_collector";  // Output folder inside MQL5/Files/`
- Line 19: `datetime       g_lastBarTime[];`
- Line 20: `long           g_lastTickTimeMsc[];`
- Line 65: `string path = InpBaseDir + "/collector_events.log";`
- Line 66: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);`
- Line 69: `FileSeek(handle, 0, SEEK_END);`
- Line 72: `FileWriteString(handle, line + "\r\n");`
- Line 81: `string path = InpBaseDir + "/" + symbol + "/symbol_specs.csv";`
- Line 82: `int handle = FileOpen(path, FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ, ',');`
- Line 89: `FileWrite(handle,`
- Line 95: `FileWrite(handle,`
- Line 117: `//| Backfill historical M1 bars                                      |`
- Line 119: `int BackfillM1(int idx, int barsCount)`
- Line 123: `ArraySetAsSeries(rates, false);`
- Line 124: `int copied = CopyRates(symbol, PERIOD_M1, 1, barsCount, rates);`
- Line 127: `LogEvent("ERROR", symbol, StringFormat("BackfillM1 CopyRates failed, err=%d", GetLastError()));`
- Line 131: `string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";`
- Line 133: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 136: `LogEvent("ERROR", symbol, "Cannot open m1_bars.csv for backfill");`
- Line 142: `FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");`
- Line 146: `FileSeek(handle, 0, SEEK_END);`
- Line 163: `FileWrite(handle,`
- Line 177: `g_lastBarTime[idx] = rates[copied - 1].time;`
- Line 179: `LogEvent("INFO", symbol, StringFormat("Backfilled %d M1 bars", copied));`
- Line 184: `//| Append single closed M1 bar                                      |`
- Line 186: `void AppendM1Bar(string symbol, datetime barUtc, const MqlRates &rate, int digits)`
- Line 188: `string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";`
- Line 190: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 195: `FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");`
- Line 197: `FileSeek(handle, 0, SEEK_END);`
- Line 199: `FileWrite(handle,`
- Line 212: `//| Append live ticks                                                |`
- Line 214: `void AppendTicks(string symbol, const MqlTick &ticks[], int count, int offsetSec, int digits)`
- Line 216: `string path = InpBaseDir + "/" + symbol + "/ticks.csv";`
- Line 218: `int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');`
- Line 223: `FileWrite(handle, "timestamp_utc", "bid", "ask", "last", "volume", "flags");`
- Line 225: `FileSeek(handle, 0, SEEK_END);`
- Line 231: `FileWrite(handle,`
- Line 259: `if(CopyRates(sym, PERIOD_M1, 1, 1, latestBar) == 1)`
- Line 261: `if(latestBar[0].time > g_lastBarTime[i])`
- Line 264: `if(g_lastBarTime[i] > 0 && (latestBar[0].time - g_lastBarTime[i]) > 60)`
- Line 267: `(int)(latestBar[0].time - g_lastBarTime[i])));`
- Line 269: `AppendM1Bar(sym, barUtc, latestBar[0], digits);`
- Line 270: `g_lastBarTime[i] = latestBar[0].time;`
- Line 274: `// 2. Capture new ticks since last tick timestamp`
- Line 275: `long fromMsc = (g_lastTickTimeMsc[i] > 0) ? (g_lastTickTimeMsc[i] + 1) : ((long)(TimeTradeServer() - 5) * 1000);`
- Line 277: `int tickCount = CopyTicks(sym, ticks, COPY_TICKS_ALL, fromMsc, 1000);`
- Line 280: `AppendTicks(sym, ticks, tickCount, offsetSec, digits);`
- Line 281: `g_lastTickTimeMsc[i] = ticks[tickCount - 1].time_msc;`
- Line 289: `int OnInit()`
- Line 299: `if(!FolderCreate(InpBaseDir, 0))`
- Line 301: `Print("Mt5DataCollector: Failed to create directory MQL5/Files/", InpBaseDir);`
- Line 307: `ArrayResize(g_lastBarTime, g_symbolCount);`
- Line 308: `ArrayResize(g_lastTickTimeMsc, g_symbolCount);`
- Line 315: `g_lastBarTime[i] = 0;`
- Line 316: `g_lastTickTimeMsc[i] = 0;`
- Line 324: `FolderCreate(InpBaseDir + "/" + g_symbols[i], 0);`
- Line 326: `BackfillM1(i, InpBackfillBars);`
- Line 331: `EventSetMillisecondTimer(InpTimerMs);`
- Line 332: `Print("Mt5DataCollector: Running (read-only) -> MQL5/Files/", InpBaseDir);`
- Line 339: `void OnDeinit(const int reason)`
- Line 352: `void OnTick()`
- Line 360: `void OnTimer()`

### Complete source code
`0001` //+------------------------------------------------------------------+
`0002` //|                                             Mt5DataCollector.mq5 |
`0003` //|                        Read-Only Market Data Collector EA        |
`0004` //|                                   Target: MQL5/Files/mt5_collector|
`0005` //+------------------------------------------------------------------+
`0006` #property copyright "Tashobya Philo Arinaitwe"
`0007` #property version   "1.10"
`0008` #property strict
`0009` 
`0010` //--- Input Parameters
`0011` input string InpSymbols      = "EURUSD,GBPUSD,USDJPY,USDCHF,USDCAD,AUDUSD,NZDUSD,EURGBP,EURJPY,GBPJPY,AUDJPY,NZDJPY,CADJPY,AUDNZD,AUDCAD,EURAUD,GBPAUD,EURCHF";
`0012` input int    InpBackfillBars = 100000;
`0013` input int      InpTimerMs      = 250;              // Polling interval in milliseconds
`0014` input string   InpBaseDir      = "mt5_collector";  // Output folder inside MQL5/Files/
`0015` 
`0016` //--- Global State
`0017` string         g_symbols[];
`0018` int            g_symbolCount = 0;
`0019` datetime       g_lastBarTime[];
`0020` long           g_lastTickTimeMsc[];
`0021` bool           g_initialized = false;
`0022` 
`0023` //+------------------------------------------------------------------+
`0024` //| Format UTC timestamp in ISO-8601 format (YYYY-MM-DDTHH:MM:SSZ)   |
`0025` //+------------------------------------------------------------------+
`0026` string FormatUtcIso(datetime timeUtc)
`0027`   {
`0028`    MqlDateTime dt;
`0029`    TimeToStruct(timeUtc, dt);
`0030`    return StringFormat("%04d-%02d-%02dT%02d:%02d:%02dZ",
`0031`                        dt.year, dt.mon, dt.day, dt.hour, dt.min, dt.sec);
`0032`   }
`0033` 
`0034` //+------------------------------------------------------------------+
`0035` //| Format UTC timestamp with milliseconds                           |
`0036` //+------------------------------------------------------------------+
`0037` string FormatUtcIsoMsc(long timeMsc)
`0038`   {
`0039`    datetime sec = (datetime)(timeMsc / 1000);
`0040`    int msc = (int)(timeMsc % 1000);
`0041`    MqlDateTime dt;
`0042`    TimeToStruct(sec, dt);
`0043`    return StringFormat("%04d-%02d-%02dT%02d:%02d:%02d.%03dZ",
`0044`                        dt.year, dt.mon, dt.day, dt.hour, dt.min, dt.sec, msc);
`0045`   }
`0046` 
`0047` //+------------------------------------------------------------------+
`0048` //| Compute server-to-UTC offset in seconds                          |
`0049` //+------------------------------------------------------------------+
`0050` int GetServerToUtcOffsetSec()
`0051`   {
`0052`    datetime srv = TimeTradeServer();
`0053`    datetime gmt = TimeGMT();
`0054`    if(srv == 0 || gmt == 0)
`0055`       return 0;
`0056`    int diff = (int)(gmt - srv);
`0057`    return (int)MathRound((double)diff / 900.0) * 900;
`0058`   }
`0059` 
`0060` //+------------------------------------------------------------------+
`0061` //| Log gap or interruption events                                   |
`0062` //+------------------------------------------------------------------+
`0063` void LogEvent(string level, string symbol, string message)
`0064`   {
`0065`    string path = InpBaseDir + "/collector_events.log";
`0066`    int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);
`0067`    if(handle == INVALID_HANDLE)
`0068`       return;
`0069`    FileSeek(handle, 0, SEEK_END);
`0070`    string line = StringFormat("%s | %s | %s | %s",
`0071`                               FormatUtcIso(TimeGMT()), level, symbol, message);
`0072`    FileWriteString(handle, line + "\r\n");
`0073`    FileClose(handle);
`0074`   }
`0075` 
`0076` //+------------------------------------------------------------------+
`0077` //| Export symbol contract specifications                            |
`0078` //+------------------------------------------------------------------+
`0079` bool ExportSymbolSpecs(string symbol)
`0080`   {
`0081`    string path = InpBaseDir + "/" + symbol + "/symbol_specs.csv";
`0082`    int handle = FileOpen(path, FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ, ',');
`0083`    if(handle == INVALID_HANDLE)
`0084`      {
`0085`       LogEvent("ERROR", symbol, "Cannot write symbol_specs.csv");
`0086`       return false;
`0087`      }
`0088` 
`0089`    FileWrite(handle,
`0090`              "timestamp_utc", "symbol", "digits", "point", "tick_size",
`0091`              "tick_value", "contract_size", "volume_min", "volume_max",
`0092`              "volume_step", "stops_level", "spread_float", "currency_base",
`0093`              "currency_profit", "currency_margin");
`0094` 
`0095`    FileWrite(handle,
`0096`              FormatUtcIso(TimeGMT()),
`0097`              symbol,
`0098`              (int)SymbolInfoInteger(symbol, SYMBOL_DIGITS),
`0099`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_POINT), 8),
`0100`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_SIZE), 8),
`0101`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_VALUE), 6),
`0102`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_TRADE_CONTRACT_SIZE), 4),
`0103`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_VOLUME_MIN), 4),
`0104`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_VOLUME_MAX), 4),
`0105`              DoubleToString(SymbolInfoDouble(symbol, SYMBOL_VOLUME_STEP), 4),
`0106`              (int)SymbolInfoInteger(symbol, SYMBOL_TRADE_STOPS_LEVEL),
`0107`              (int)SymbolInfoInteger(symbol, SYMBOL_SPREAD_FLOAT),
`0108`              SymbolInfoString(symbol, SYMBOL_CURRENCY_BASE),
`0109`              SymbolInfoString(symbol, SYMBOL_CURRENCY_PROFIT),
`0110`              SymbolInfoString(symbol, SYMBOL_CURRENCY_MARGIN));
`0111` 
`0112`    FileClose(handle);
`0113`    return true;
`0114`   }
`0115` 
`0116` //+------------------------------------------------------------------+
`0117` //| Backfill historical M1 bars                                      |
`0118` //+------------------------------------------------------------------+
`0119` int BackfillM1(int idx, int barsCount)
`0120`   {
`0121`    string symbol = g_symbols[idx];
`0122`    MqlRates rates[];
`0123`    ArraySetAsSeries(rates, false);
`0124`    int copied = CopyRates(symbol, PERIOD_M1, 1, barsCount, rates);
`0125`    if(copied <= 0)
`0126`      {
`0127`       LogEvent("ERROR", symbol, StringFormat("BackfillM1 CopyRates failed, err=%d", GetLastError()));
`0128`       return 0;
`0129`      }
`0130` 
`0131`    string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";
`0132`    bool fileExists = FileIsExist(path);
`0133`    int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');
`0134`    if(handle == INVALID_HANDLE)
`0135`      {
`0136`       LogEvent("ERROR", symbol, "Cannot open m1_bars.csv for backfill");
`0137`       return 0;
`0138`      }
`0139` 
`0140`    if(!fileExists || FileSize(handle) == 0)
`0141`      {
`0142`       FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");
`0143`      }
`0144`    else
`0145`      {
`0146`       FileSeek(handle, 0, SEEK_END);
`0147`      }
`0148` 
`0149`    int offsetSec = GetServerToUtcOffsetSec();
`0150`    int digits = (int)SymbolInfoInteger(symbol, SYMBOL_DIGITS);
`0151`    datetime prevBar = 0;
`0152` 
`0153`    for(int i = 0; i < copied; i++)
`0154`      {
`0155`       datetime barUtc = rates[i].time + offsetSec;
`0156`       if(prevBar > 0 && (barUtc - prevBar) > 60)
`0157`         {
`0158`          LogEvent("GAP", symbol, StringFormat("M1 gap detected between %s and %s (%d sec)",
`0159`                   FormatUtcIso(prevBar), FormatUtcIso(barUtc), (int)(barUtc - prevBar)));
`0160`         }
`0161`       prevBar = barUtc;
`0162` 
`0163`       FileWrite(handle,
`0164`                 FormatUtcIso(barUtc),
`0165`                 DoubleToString(rates[i].open, digits),
`0166`                 DoubleToString(rates[i].high, digits),
`0167`                 DoubleToString(rates[i].low, digits),
`0168`                 DoubleToString(rates[i].close, digits),
`0169`                 (long)rates[i].tick_volume,
`0170`                 (int)rates[i].spread,
`0171`                 (long)rates[i].real_volume);
`0172`      }
`0173` 
`0174`    FileClose(handle);
`0175` 
`0176`    if(copied > 0)
`0177`       g_lastBarTime[idx] = rates[copied - 1].time;
`0178` 
`0179`    LogEvent("INFO", symbol, StringFormat("Backfilled %d M1 bars", copied));
`0180`    return copied;
`0181`   }
`0182` 
`0183` //+------------------------------------------------------------------+
`0184` //| Append single closed M1 bar                                      |
`0185` //+------------------------------------------------------------------+
`0186` void AppendM1Bar(string symbol, datetime barUtc, const MqlRates &rate, int digits)
`0187`   {
`0188`    string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";
`0189`    bool fileExists = FileIsExist(path);
`0190`    int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');
`0191`    if(handle == INVALID_HANDLE)
`0192`       return;
`0193` 
`0194`    if(!fileExists || FileSize(handle) == 0)
`0195`       FileWrite(handle, "timestamp_utc", "open", "high", "low", "close", "tick_volume", "spread", "real_volume");
`0196`    else
`0197`       FileSeek(handle, 0, SEEK_END);
`0198` 
`0199`    FileWrite(handle,
`0200`              FormatUtcIso(barUtc),
`0201`              DoubleToString(rate.open, digits),
`0202`              DoubleToString(rate.high, digits),
`0203`              DoubleToString(rate.low, digits),
`0204`              DoubleToString(rate.close, digits),
`0205`              (long)rate.tick_volume,
`0206`              (int)rate.spread,
`0207`              (long)rate.real_volume);
`0208`    FileClose(handle);
`0209`   }
`0210` 
`0211` //+------------------------------------------------------------------+
`0212` //| Append live ticks                                                |
`0213` //+------------------------------------------------------------------+
`0214` void AppendTicks(string symbol, const MqlTick &ticks[], int count, int offsetSec, int digits)
`0215`   {
`0216`    string path = InpBaseDir + "/" + symbol + "/ticks.csv";
`0217`    bool fileExists = FileIsExist(path);
`0218`    int handle = FileOpen(path, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE, ',');
`0219`    if(handle == INVALID_HANDLE)
`0220`       return;
`0221` 
`0222`    if(!fileExists || FileSize(handle) == 0)
`0223`       FileWrite(handle, "timestamp_utc", "bid", "ask", "last", "volume", "flags");
`0224`    else
`0225`       FileSeek(handle, 0, SEEK_END);
`0226` 
`0227`    long offsetMsc = (long)offsetSec * 1000;
`0228`    for(int i = 0; i < count; i++)
`0229`      {
`0230`       long tickUtcMsc = ticks[i].time_msc + offsetMsc;
`0231`       FileWrite(handle,
`0232`                 FormatUtcIsoMsc(tickUtcMsc),
`0233`                 DoubleToString(ticks[i].bid, digits),
`0234`                 DoubleToString(ticks[i].ask, digits),
`0235`                 DoubleToString(ticks[i].last, digits),
`0236`                 (long)ticks[i].volume,
`0237`                 (int)ticks[i].flags);
`0238`      }
`0239`    FileClose(handle);
`0240`   }
`0241` 
`0242` //+------------------------------------------------------------------+
`0243` //| Poll new closed M1 bars and live ticks                           |
`0244` //+------------------------------------------------------------------+
`0245` void ProcessCollector()
`0246`   {
`0247`    if(!g_initialized)
`0248`       return;
`0249` 
`0250`    int offsetSec = GetServerToUtcOffsetSec();
`0251` 
`0252`    for(int i = 0; i < g_symbolCount; i++)
`0253`      {
`0254`       string sym = g_symbols[i];
`0255`       int digits = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
`0256` 
`0257`       // 1. Capture new closed M1 bars
`0258`       MqlRates latestBar[];
`0259`       if(CopyRates(sym, PERIOD_M1, 1, 1, latestBar) == 1)
`0260`         {
`0261`          if(latestBar[0].time > g_lastBarTime[i])
`0262`            {
`0263`             datetime barUtc = latestBar[0].time + offsetSec;
`0264`             if(g_lastBarTime[i] > 0 && (latestBar[0].time - g_lastBarTime[i]) > 60)
`0265`               {
`0266`                LogEvent("GAP", sym, StringFormat("Live M1 gap: %d sec",
`0267`                         (int)(latestBar[0].time - g_lastBarTime[i])));
`0268`               }
`0269`             AppendM1Bar(sym, barUtc, latestBar[0], digits);
`0270`             g_lastBarTime[i] = latestBar[0].time;
`0271`            }
`0272`         }
`0273` 
`0274`       // 2. Capture new ticks since last tick timestamp
`0275`       long fromMsc = (g_lastTickTimeMsc[i] > 0) ? (g_lastTickTimeMsc[i] + 1) : ((long)(TimeTradeServer() - 5) * 1000);
`0276`       MqlTick ticks[];
`0277`       int tickCount = CopyTicks(sym, ticks, COPY_TICKS_ALL, fromMsc, 1000);
`0278`       if(tickCount > 0)
`0279`         {
`0280`          AppendTicks(sym, ticks, tickCount, offsetSec, digits);
`0281`          g_lastTickTimeMsc[i] = ticks[tickCount - 1].time_msc;
`0282`         }
`0283`      }
`0284`   }
`0285` 
`0286` //+------------------------------------------------------------------+
`0287` //| Expert initialization function                                   |
`0288` //+------------------------------------------------------------------+
`0289` int OnInit()
`0290`   {
`0291`    string rawSymbols[];
`0292`    int count = StringSplit(InpSymbols, ',', rawSymbols);
`0293`    if(count <= 0)
`0294`      {
`0295`       Print("Mt5DataCollector: No valid symbols configured.");
`0296`       return(INIT_PARAMETERS_INCORRECT);
`0297`      }
`0298` 
`0299`    if(!FolderCreate(InpBaseDir, 0))
`0300`      {
`0301`       Print("Mt5DataCollector: Failed to create directory MQL5/Files/", InpBaseDir);
`0302`       return(INIT_FAILED);
`0303`      }
`0304` 
`0305`    g_symbolCount = count;
`0306`    ArrayResize(g_symbols, g_symbolCount);
`0307`    ArrayResize(g_lastBarTime, g_symbolCount);
`0308`    ArrayResize(g_lastTickTimeMsc, g_symbolCount);
`0309` 
`0310`    for(int i = 0; i < g_symbolCount; i++)
`0311`      {
`0312`       StringTrimLeft(rawSymbols[i]);
`0313`       StringTrimRight(rawSymbols[i]);
`0314`       g_symbols[i] = rawSymbols[i];
`0315`       g_lastBarTime[i] = 0;
`0316`       g_lastTickTimeMsc[i] = 0;
`0317` 
`0318`       if(!SymbolSelect(g_symbols[i], true))
`0319`         {
`0320`          LogEvent("WARN", g_symbols[i], "Failed to select symbol in Market Watch");
`0321`          continue;
`0322`         }
`0323` 
`0324`       FolderCreate(InpBaseDir + "/" + g_symbols[i], 0);
`0325`       ExportSymbolSpecs(g_symbols[i]);
`0326`       BackfillM1(i, InpBackfillBars);
`0327`      }
`0328` 
`0329`    g_initialized = true;
`0330`    LogEvent("INFO", "SYSTEM", "Collector initialized");
`0331`    EventSetMillisecondTimer(InpTimerMs);
`0332`    Print("Mt5DataCollector: Running (read-only) -> MQL5/Files/", InpBaseDir);
`0333`    return(INIT_SUCCEEDED);
`0334`   }
`0335` 
`0336` //+------------------------------------------------------------------+
`0337` //| Expert deinitialization function                                 |
`0338` //+------------------------------------------------------------------+
`0339` void OnDeinit(const int reason)
`0340`   {
`0341`    EventKillTimer();
`0342`    if(g_initialized)
`0343`      {
`0344`       LogEvent("INFO", "SYSTEM", "Collector stopped");
`0345`       g_initialized = false;
`0346`      }
`0347`   }
`0348` 
`0349` //+------------------------------------------------------------------+
`0350` //| Expert tick function                                             |
`0351` //+------------------------------------------------------------------+
`0352` void OnTick()
`0353`   {
`0354`    ProcessCollector();
`0355`   }
`0356` 
`0357` //+------------------------------------------------------------------+
`0358` //| Timer function                                                   |
`0359` //+------------------------------------------------------------------+
`0360` void OnTimer()
`0361`   {
`0362`    ProcessCollector();
`0363`   }


## FILE: /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/my bot.mq5

- Size: 3,012 bytes
- Lines: 69
- SHA256: `f24901e7c3cdf2bb385af5cc47fd47af6608e8b42b89f5cb6a2c5dd29678d4c9`

### Important configuration and collection lines
- Line 15: `input string InpSymbols         = "EURUSD,US100"; // Comma-separated exact broker symbols`
- Line 16: `input string InpRootFolder      = "mt5_collector"; // Folder inside MQL5\Files\`
- Line 17: `input int    InpPollMs          = 500;             // Timer polling interval (ms)`
- Line 18: `input int    InpInitialBarsM1   = 10000;           // Initial M1 backfill bars on first run`
- Line 19: `input bool   InpCollectTicks    = true;            // Capture raw ticks`
- Line 20: `input bool   InpCollectBarsM1   = true;            // Capture completed M1 bars`
- Line 21: `input int    InpTickBatchSize   = 5000;            // Max ticks copied per poll cycle`
- Line 22: `input int    InpForcedOffsetMin = MT5C_AUTO_OFFSET;// -99999 = Auto (Server - GMT), or fixed minutes`
- Line 29: `int OnInit()`
- Line 32: `InpCollectTicks, InpCollectBarsM1, InpTickBatchSize, InpForcedOffsetMin))`
- Line 38: `EventSetMillisecondTimer(g_collector.PollMs());`
- Line 48: `void OnDeinit(const int reason)`
- Line 57: `void OnTick()`
- Line 65: `void OnTimer()`

### Complete source code
`0001` 
`0002` //+------------------------------------------------------------------+
`0003` //| Mt5DataCollector.mq5                                             |
`0004` //| version 0.2 - 2026-12-07                                         |
`0005` //| Read-only continuous market-data collector runner.               |
`0006` //| NO trading functions are imported, enabled, or called.           |
`0007` //| Place in: MQL5\Experts\Mt5DataCollector.mq5                      |
`0008` //+------------------------------------------------------------------+
`0009` #property copyright "Trading Model Foundation"
`0010` #property version   "0.20"
`0011` #property strict
`0012` 
`0013` #include <Mt5Collector.mqh>
`0014` 
`0015` input string InpSymbols         = "EURUSD,US100"; // Comma-separated exact broker symbols
`0016` input string InpRootFolder      = "mt5_collector"; // Folder inside MQL5\Files\
`0017` input int    InpPollMs          = 500;             // Timer polling interval (ms)
`0018` input int    InpInitialBarsM1   = 10000;           // Initial M1 backfill bars on first run
`0019` input bool   InpCollectTicks    = true;            // Capture raw ticks
`0020` input bool   InpCollectBarsM1   = true;            // Capture completed M1 bars
`0021` input int    InpTickBatchSize   = 5000;            // Max ticks copied per poll cycle
`0022` input int    InpForcedOffsetMin = MT5C_AUTO_OFFSET;// -99999 = Auto (Server - GMT), or fixed minutes
`0023` 
`0024` CMt5Collector g_collector;
`0025` 
`0026` //+------------------------------------------------------------------+
`0027` //| Expert initialization                                            |
`0028` //+------------------------------------------------------------------+
`0029` int OnInit()
`0030`   {
`0031`    if(!g_collector.Init(InpSymbols, InpRootFolder, InpPollMs, InpInitialBarsM1,
`0032`                         InpCollectTicks, InpCollectBarsM1, InpTickBatchSize, InpForcedOffsetMin))
`0033`      {
`0034`       Print("Mt5DataCollector: Initialization failed. Check symbol names in Market Watch.");
`0035`       return(INIT_FAILED);
`0036`      }
`0037` 
`0038`    EventSetMillisecondTimer(g_collector.PollMs());
`0039` 
`0040`    Print("Mt5DataCollector v", MT5C_VERSION, " started -> MQL5\\Files\\", InpRootFolder);
`0041` 
`0042`    return(INIT_SUCCEEDED);
`0043`   }
`0044` 
`0045` //+------------------------------------------------------------------+
`0046` //| Expert deinitialization                                           |
`0047` //+------------------------------------------------------------------+
`0048` void OnDeinit(const int reason)
`0049`   {
`0050`    EventKillTimer();
`0051`    g_collector.Shutdown();
`0052`   }
`0053` 
`0054` //+------------------------------------------------------------------+
`0055` //| Tick event                                                        |
`0056` //+------------------------------------------------------------------+
`0057` void OnTick()
`0058`   {
`0059`    g_collector.Poll();
`0060`   }
`0061` 
`0062` //+------------------------------------------------------------------+
`0063` //| Timer event                                                       |
`0064` //+------------------------------------------------------------------+
`0065` void OnTimer()
`0066`   {
`0067`    g_collector.Poll();
`0068`   }
`0069` //+------------------------------------------------------------------+


## FILE: /Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Mt5Collector.mqh

- Size: 16,224 bytes
- Lines: 459
- SHA256: `b457b2b17007a1335a42e5add3e57ba292927fb10d8d19cf6e2dee1510621d64`

### Important configuration and collection lines
- Line 29: `datetime m_lastBar[];`
- Line 75: `bool     AppendText(const string rel, const string header, const string body)`
- Line 78: `int h = FileOpen(rel, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);`
- Line 81: `FileSeek(h, 0, SEEK_END);`
- Line 83: `FileWriteString(h, header + "\n");`
- Line 84: `FileWriteString(h, body);`
- Line 94: `AppendText(Rel("meta\\events.csv"), "gmt_time,server_time,event,symbol,detail", line);`
- Line 100: `int h = FileOpen(Rel("state\\" + m_sym[i] + ".state"), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);`
- Line 103: `FileWriteString(h, IntegerToString(m_lastMsc[i]) + ";" + IntegerToString(m_lastCnt[i]) + ";" + IntegerToString((long)m_lastBar[i]) + "\n");`
- Line 111: `m_lastBar[i] = 0;`
- Line 115: `int h = FileOpen(p, FILE_READ | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);`
- Line 125: `m_lastBar[i] = (datetime)StringToInteger(f[2]);`
- Line 162: `AppendText(Rel("meta\\symbol_specs.csv"), hdr, body);`
- Line 171: `int h = FileOpen(Rel("meta\\heartbeat.txt"), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);`
- Line 174: `FileWriteString(h, Ts(TimeGMT()) + "\n" + Ts(TimeTradeServer()) + "\n" + (m_connected ? "connected" : "disconnected") + "\n");`
- Line 184: `m_lastMsc[i] = (long)TimeCurrent() * 1000;`
- Line 192: `int n = CopyTicks(sym, t, COPY_TICKS_ALL, (ulong)m_lastMsc[i], (uint)m_batch);`
- Line 230: `if(!AppendText(Rel("raw\\ticks\\" + sym + "\\" + curDay + ".csv"), "time_msc,bid,ask,last,volume,flags,volume_real,utc_offset_s", body))`
- Line 251: `lastMsc = t[k].time_msc;`
- Line 258: `if(!AppendText(Rel("raw\\ticks\\" + sym + "\\" + curDay + ".csv"), "time_msc,bid,ask,last,volume,flags,volume_real,utc_offset_s", body))`
- Line 275: `bool     WriteBars(const int i, MqlRates &r[], const int n)`
- Line 283: `datetime newest = m_lastBar[i];`
- Line 287: `if(r[k].time <= m_lastBar[i])`
- Line 294: `if(!AppendText(Rel("raw\\bars_m1\\" + sym + "\\" + curMonth + ".csv"), "time,open,high,low,close,tick_volume,real_volume,spread,utc_offset_s", body))`
- Line 314: `if(!AppendText(Rel("raw\\bars_m1\\" + sym + "\\" + curMonth + ".csv"), "time,open,high,low,close,tick_volume,real_volume,spread,utc_offset_s", body))`
- Line 317: `m_lastBar[i] = newest;`
- Line 322: `void     CollectBars(const int i)`
- Line 332: `if(m_lastBar[i] == 0)`
- Line 336: `m_lastBar[i] = lastComplete;`
- Line 340: `n = CopyRates(sym, PERIOD_M1, 1, m_initialBars, r);`
- Line 341: `LogEvent("BACKFILL_M1", sym, "requested=" + IntegerToString(m_initialBars) + ";received=" + IntegerToString(n));`
- Line 345: `if(m_lastBar[i] >= lastComplete)`
- Line 347: `n = CopyRates(sym, PERIOD_M1, m_lastBar[i] + 60, lastComplete, r);`
- Line 359: `if(!WriteBars(i, r, n))`
- Line 365: `const bool collectTicks, const bool collectBars, const int tickBatch, const int forcedOffsetMin)`
- Line 371: `m_bars = collectBars;`
- Line 386: `ArrayResize(m_lastBar, k);`
- Line 412: `LogEvent("RESUME", s, "last_saved_tick_server_time=" + Ts((datetime)(m_lastMsc[i] / 1000)) +`
- Line 439: `CollectBars(i);`

### Complete source code
`0001` //+------------------------------------------------------------------+
`0002` //| Mt5Collector.mqh                                                 |
`0003` //| version 0.1  -  2026-12-07                                       |
`0004` //| Strategy-independent market-data collector core.                 |
`0005` //| Writes raw tick and completed M1 bar data to CSV files under      |
`0006` //| MQL5\Files\<root>\ . NO trading functions are used or allowed.   |
`0007` //|                                                                  |
`0008` //| STATUS: written but NOT compiled and NOT run by its author.      |
`0009` //| Place in: MQL5\Include\Mt5Collector.mqh                          |
`0010` //+------------------------------------------------------------------+
`0011` #define MT5C_VERSION "0.1"
`0012` #define MT5C_AUTO_OFFSET -99999
`0013` 
`0014` class CMt5Collector
`0015`   {
`0016` private:
`0017`    string   m_root;
`0018`    int      m_pollMs;
`0019`    int      m_initialBars;
`0020`    bool     m_ticks;
`0021`    bool     m_bars;
`0022`    int      m_batch;
`0023`    int      m_forcedOffsetMin;
`0024`    string   m_sym[];
`0025`    int      m_n;
`0026`    bool     m_ok[];
`0027`    long     m_lastMsc[];
`0028`    int      m_lastCnt[];
`0029`    datetime m_lastBar[];
`0030`    bool     m_errTick[];
`0031`    bool     m_errBar[];
`0032`    bool     m_connected;
`0033`    ulong    m_lastHbMs;
`0034`    int      m_specDay;
`0035` 
`0036`    string   Rel(const string tail) { return m_root + "\\" + tail; }
`0037` 
`0038`    void     EnsureDir(const string path)
`0039`      {
`0040`       string parts[];
`0041`       int k = StringSplit(path, '\\', parts);
`0042`       string cur = "";
`0043`       for(int i = 0; i < k; i++)
`0044`         {
`0045`          cur = (i == 0) ? parts[i] : cur + "\\" + parts[i];
`0046`          FolderCreate(cur);
`0047`         }
`0048`      }
`0049` 
`0050`    int      UtcOffsetSec()
`0051`      {
`0052`       if(m_forcedOffsetMin != MT5C_AUTO_OFFSET)
`0053`          return m_forcedOffsetMin * 60;
`0054`       // server time minus GMT, rounded to 15 minutes to cancel local clock drift
`0055`       double d = (double)(TimeTradeServer() - TimeGMT());
`0056`       return (int)(MathRound(d / 900.0) * 900.0);
`0057`      }
`0058` 
`0059`    string   Ts(const datetime t) { return TimeToString(t, TIME_DATE | TIME_SECONDS); }
`0060` 
`0061`    string   DayStr(const datetime t)
`0062`      {
`0063`       MqlDateTime d;
`0064`       TimeToStruct(t, d);
`0065`       return StringFormat("%04d-%02d-%02d", d.year, d.mon, d.day);
`0066`      }
`0067` 
`0068`    string   MonthStr(const datetime t)
`0069`      {
`0070`       MqlDateTime d;
`0071`       TimeToStruct(t, d);
`0072`       return StringFormat("%04d-%02d", d.year, d.mon);
`0073`      }
`0074` 
`0075`    bool     AppendText(const string rel, const string header, const string body)
`0076`      {
`0077`       ResetLastError();
`0078`       int h = FileOpen(rel, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);
`0079`       if(h == INVALID_HANDLE)
`0080`          return false;
`0081`       FileSeek(h, 0, SEEK_END);
`0082`       if(FileSize(h) == 0 && header != "")
`0083`          FileWriteString(h, header + "\n");
`0084`       FileWriteString(h, body);
`0085`       FileClose(h);
`0086`       return true;
`0087`      }
`0088` 
`0089`    void     LogEvent(const string ev, const string sym, string detail)
`0090`      {
`0091`       StringReplace(detail, ",", ";");
`0092`       StringReplace(detail, "\n", " ");
`0093`       string line = Ts(TimeGMT()) + "," + Ts(TimeTradeServer()) + "," + ev + "," + sym + "," + detail + "\n";
`0094`       AppendText(Rel("meta\\events.csv"), "gmt_time,server_time,event,symbol,detail", line);
`0095`       Print("Mt5Collector ", ev, " ", sym, " ", detail);
`0096`      }
`0097` 
`0098`    void     SaveState(const int i)
`0099`      {
`0100`       int h = FileOpen(Rel("state\\" + m_sym[i] + ".state"), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);
`0101`       if(h == INVALID_HANDLE)
`0102`          return;
`0103`       FileWriteString(h, IntegerToString(m_lastMsc[i]) + ";" + IntegerToString(m_lastCnt[i]) + ";" + IntegerToString((long)m_lastBar[i]) + "\n");
`0104`       FileClose(h);
`0105`      }
`0106` 
`0107`    void     LoadState(const int i)
`0108`      {
`0109`       m_lastMsc[i] = 0;
`0110`       m_lastCnt[i] = 0;
`0111`       m_lastBar[i] = 0;
`0112`       string p = Rel("state\\" + m_sym[i] + ".state");
`0113`       if(!FileIsExist(p))
`0114`          return;
`0115`       int h = FileOpen(p, FILE_READ | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);
`0116`       if(h == INVALID_HANDLE)
`0117`          return;
`0118`       string line = FileReadString(h);
`0119`       FileClose(h);
`0120`       string f[];
`0121`       if(StringSplit(line, ';', f) >= 3)
`0122`         {
`0123`          m_lastMsc[i] = StringToInteger(f[0]);
`0124`          m_lastCnt[i] = (int)StringToInteger(f[1]);
`0125`          m_lastBar[i] = (datetime)StringToInteger(f[2]);
`0126`         }
`0127`      }
`0128` 
`0129`    void     WriteSpecs()
`0130`      {
`0131`       string hdr = "gmt_time,symbol,digits,point,tick_size,tick_value,tick_value_profit,tick_value_loss,contract_size,volume_min,volume_max,volume_step,currency_base,currency_profit,currency_margin,calc_mode,path,description,server,company,terminal,build";
`0132`       string body = "";
`0133`       for(int i = 0; i < m_n; i++)
`0134`         {
`0135`          if(!m_ok[i])
`0136`             continue;
`0137`          string s = m_sym[i];
`0138`          string desc = SymbolInfoString(s, SYMBOL_DESCRIPTION);
`0139`          string path = SymbolInfoString(s, SYMBOL_PATH);
`0140`          StringReplace(desc, ",", ";");
`0141`          StringReplace(path, ",", ";");
`0142`          body += Ts(TimeGMT()) + "," + s + "," +
`0143`                  IntegerToString(SymbolInfoInteger(s, SYMBOL_DIGITS)) + "," +
`0144`                  DoubleToString(SymbolInfoDouble(s, SYMBOL_POINT), 10) + "," +
`0145`                  DoubleToString(SymbolInfoDouble(s, SYMBOL_TRADE_TICK_SIZE), 10) + "," +
`0146`                  DoubleToString(SymbolInfoDouble(s, SYMBOL_TRADE_TICK_VALUE), 10) + "," +
`0147`                  DoubleToString(SymbolInfoDouble(s, SYMBOL_TRADE_TICK_VALUE_PROFIT), 10) + "," +
`0148`                  DoubleToString(SymbolInfoDouble(s, SYMBOL_TRADE_TICK_VALUE_LOSS), 10) + "," +
`0149`                  DoubleToString(SymbolInfoDouble(s, SYMBOL_TRADE_CONTRACT_SIZE), 4) + "," +
`0150`                  DoubleToString(SymbolInfoDouble(s, SYMBOL_VOLUME_MIN), 4) + "," +
`0151`                  DoubleToString(SymbolInfoDouble(s, SYMBOL_VOLUME_MAX), 4) + "," +
`0152`                  DoubleToString(SymbolInfoDouble(s, SYMBOL_VOLUME_STEP), 4) + "," +
`0153`                  SymbolInfoString(s, SYMBOL_CURRENCY_BASE) + "," +
`0154`                  SymbolInfoString(s, SYMBOL_CURRENCY_PROFIT) + "," +
`0155`                  SymbolInfoString(s, SYMBOL_CURRENCY_MARGIN) + "," +
`0156`                  IntegerToString(SymbolInfoInteger(s, SYMBOL_TRADE_CALC_MODE)) + "," +
`0157`                  path + "," + desc + "," +
`0158`                  AccountInfoString(ACCOUNT_SERVER) + "," + AccountInfoString(ACCOUNT_COMPANY) + "," +
`0159`                  TerminalInfoString(TERMINAL_NAME) + "," + IntegerToString(TerminalInfoInteger(TERMINAL_BUILD)) + "\n";
`0160`         }
`0161`       if(body != "")
`0162`          AppendText(Rel("meta\\symbol_specs.csv"), hdr, body);
`0163`      }
`0164` 
`0165`    void     Heartbeat(const bool force)
`0166`      {
`0167`       ulong now = GetTickCount64();
`0168`       if(!force && now - m_lastHbMs < 30000)
`0169`          return;
`0170`       m_lastHbMs = now;
`0171`       int h = FileOpen(Rel("meta\\heartbeat.txt"), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);
`0172`       if(h == INVALID_HANDLE)
`0173`          return;
`0174`       FileWriteString(h, Ts(TimeGMT()) + "\n" + Ts(TimeTradeServer()) + "\n" + (m_connected ? "connected" : "disconnected") + "\n");
`0175`       FileClose(h);
`0176`      }
`0177` 
`0178`    void     CollectTicks(const int i)
`0179`      {
`0180`       string sym = m_sym[i];
`0181`       int digits = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
`0182`       if(m_lastMsc[i] == 0)
`0183`         {
`0184`          m_lastMsc[i] = (long)TimeCurrent() * 1000;
`0185`          m_lastCnt[i] = 0;
`0186`          SaveState(i);
`0187`         }
`0188`       MqlTick t[];
`0189`       for(int guard = 0; guard < 20; guard++)
`0190`         {
`0191`          ResetLastError();
`0192`          int n = CopyTicks(sym, t, COPY_TICKS_ALL, (ulong)m_lastMsc[i], (uint)m_batch);
`0193`          if(n < 0)
`0194`            {
`0195`             if(!m_errTick[i])
`0196`               {
`0197`                m_errTick[i] = true;
`0198`                LogEvent("TICK_COPY_ERROR", sym, "code=" + IntegerToString(GetLastError()));
`0199`               }
`0200`             return;
`0201`            }
`0202`          if(m_errTick[i])
`0203`            {
`0204`             m_errTick[i] = false;
`0205`             LogEvent("TICK_COPY_OK", sym, "recovered");
`0206`            }
`0207`          if(n == 0)
`0208`             return;
`0209`          int off = UtcOffsetSec();
`0210`          long lastMsc = m_lastMsc[i];
`0211`          int cnt = m_lastCnt[i];
`0212`          int skip = m_lastCnt[i];
`0213`          string body = "";
`0214`          string curDay = "";
`0215`          int written = 0;
`0216`          for(int k = 0; k < n; k++)
`0217`            {
`0218`             if(t[k].time_msc < m_lastMsc[i])
`0219`                continue;
`0220`             if(t[k].time_msc == m_lastMsc[i] && skip > 0)
`0221`               {
`0222`                skip--;
`0223`                continue;
`0224`               }
`0225`             string day = DayStr((datetime)(t[k].time_msc / 1000));
`0226`             if(day != curDay)
`0227`               {
`0228`                if(body != "")
`0229`                  {
`0230`                   if(!AppendText(Rel("raw\\ticks\\" + sym + "\\" + curDay + ".csv"), "time_msc,bid,ask,last,volume,flags,volume_real,utc_offset_s", body))
`0231`                     {
`0232`                      LogEvent("FILE_ERROR", sym, "code=" + IntegerToString(GetLastError()));
`0233`                      return;
`0234`                     }
`0235`                   body = "";
`0236`                  }
`0237`                curDay = day;
`0238`               }
`0239`             body += IntegerToString(t[k].time_msc) + "," +
`0240`                     DoubleToString(t[k].bid, digits) + "," +
`0241`                     DoubleToString(t[k].ask, digits) + "," +
`0242`                     DoubleToString(t[k].last, digits) + "," +
`0243`                     IntegerToString((long)t[k].volume) + "," +
`0244`                     IntegerToString((long)t[k].flags) + "," +
`0245`                     DoubleToString(t[k].volume_real, 2) + "," +
`0246`                     IntegerToString(off) + "\n";
`0247`             if(t[k].time_msc == lastMsc)
`0248`                cnt++;
`0249`             else
`0250`               {
`0251`                lastMsc = t[k].time_msc;
`0252`                cnt = 1;
`0253`               }
`0254`             written++;
`0255`            }
`0256`          if(body != "")
`0257`            {
`0258`             if(!AppendText(Rel("raw\\ticks\\" + sym + "\\" + curDay + ".csv"), "time_msc,bid,ask,last,volume,flags,volume_real,utc_offset_s", body))
`0259`               {
`0260`                LogEvent("FILE_ERROR", sym, "code=" + IntegerToString(GetLastError()));
`0261`                return;
`0262`               }
`0263`            }
`0264`          if(written > 0)
`0265`            {
`0266`             m_lastMsc[i] = lastMsc;
`0267`             m_lastCnt[i] = cnt;
`0268`             SaveState(i);
`0269`            }
`0270`          if(written == 0 || n < m_batch)
`0271`             return;
`0272`         }
`0273`      }
`0274` 
`0275`    bool     WriteBars(const int i, MqlRates &r[], const int n)
`0276`      {
`0277`       string sym = m_sym[i];
`0278`       int digits = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
`0279`       int off = UtcOffsetSec();
`0280`       bool asc = (r[0].time <= r[n - 1].time);
`0281`       string body = "";
`0282`       string curMonth = "";
`0283`       datetime newest = m_lastBar[i];
`0284`       for(int c = 0; c < n; c++)
`0285`         {
`0286`          int k = asc ? c : (n - 1 - c);
`0287`          if(r[k].time <= m_lastBar[i])
`0288`             continue;
`0289`          string mon = MonthStr(r[k].time);
`0290`          if(mon != curMonth)
`0291`            {
`0292`             if(body != "")
`0293`               {
`0294`                if(!AppendText(Rel("raw\\bars_m1\\" + sym + "\\" + curMonth + ".csv"), "time,open,high,low,close,tick_volume,real_volume,spread,utc_offset_s", body))
`0295`                   return false;
`0296`                body = "";
`0297`               }
`0298`             curMonth = mon;
`0299`            }
`0300`          body += IntegerToString((long)r[k].time) + "," +
`0301`                  DoubleToString(r[k].open, digits) + "," +
`0302`                  DoubleToString(r[k].high, digits) + "," +
`0303`                  DoubleToString(r[k].low, digits) + "," +
`0304`                  DoubleToString(r[k].close, digits) + "," +
`0305`                  IntegerToString((long)r[k].tick_volume) + "," +
`0306`                  IntegerToString((long)r[k].real_volume) + "," +
`0307`                  IntegerToString(r[k].spread) + "," +
`0308`                  IntegerToString(off) + "\n";
`0309`          if(r[k].time > newest)
`0310`             newest = r[k].time;
`0311`         }
`0312`       if(body != "")
`0313`         {
`0314`          if(!AppendText(Rel("raw\\bars_m1\\" + sym + "\\" + curMonth + ".csv"), "time,open,high,low,close,tick_volume,real_volume,spread,utc_offset_s", body))
`0315`             return false;
`0316`         }
`0317`       m_lastBar[i] = newest;
`0318`       SaveState(i);
`0319`       return true;
`0320`      }
`0321` 
`0322`    void     CollectBars(const int i)
`0323`      {
`0324`       string sym = m_sym[i];
`0325`       datetime cur = iTime(sym, PERIOD_M1, 0);
`0326`       if(cur == 0)
`0327`          return;
`0328`       datetime lastComplete = cur - 60;
`0329`       MqlRates r[];
`0330`       int n = 0;
`0331`       ResetLastError();
`0332`       if(m_lastBar[i] == 0)
`0333`         {
`0334`          if(m_initialBars <= 0)
`0335`            {
`0336`             m_lastBar[i] = lastComplete;
`0337`             SaveState(i);
`0338`             return;
`0339`            }
`0340`          n = CopyRates(sym, PERIOD_M1, 1, m_initialBars, r);
`0341`          LogEvent("BACKFILL_M1", sym, "requested=" + IntegerToString(m_initialBars) + ";received=" + IntegerToString(n));
`0342`         }
`0343`       else
`0344`         {
`0345`          if(m_lastBar[i] >= lastComplete)
`0346`             return;
`0347`          n = CopyRates(sym, PERIOD_M1, m_lastBar[i] + 60, lastComplete, r);
`0348`         }
`0349`       if(n <= 0)
`0350`         {
`0351`          if(!m_errBar[i])
`0352`            {
`0353`             m_errBar[i] = true;
`0354`             LogEvent("BAR_COPY_ERROR", sym, "n=" + IntegerToString(n) + ";code=" + IntegerToString(GetLastError()));
`0355`            }
`0356`          return;
`0357`         }
`0358`       m_errBar[i] = false;
`0359`       if(!WriteBars(i, r, n))
`0360`          LogEvent("FILE_ERROR", sym, "bars;code=" + IntegerToString(GetLastError()));
`0361`      }
`0362` 
`0363` public:
`0364`    bool     Init(const string symbols, const string root, const int pollMs, const int initialBars,
`0365`                  const bool collectTicks, const bool collectBars, const int tickBatch, const int forcedOffsetMin)
`0366`      {
`0367`       m_root = root;
`0368`       m_pollMs = pollMs;
`0369`       m_initialBars = initialBars;
`0370`       m_ticks = collectTicks;
`0371`       m_bars = collectBars;
`0372`       m_batch = tickBatch;
`0373`       m_forcedOffsetMin = forcedOffsetMin;
`0374`       m_lastHbMs = 0;
`0375`       m_specDay = -1;
`0376`       EnsureDir(Rel("raw\\ticks"));
`0377`       EnsureDir(Rel("raw\\bars_m1"));
`0378`       EnsureDir(Rel("meta"));
`0379`       EnsureDir(Rel("state"));
`0380`       string list[];
`0381`       int k = StringSplit(symbols, ',', list);
`0382`       ArrayResize(m_sym, k);
`0383`       ArrayResize(m_ok, k);
`0384`       ArrayResize(m_lastMsc, k);
`0385`       ArrayResize(m_lastCnt, k);
`0386`       ArrayResize(m_lastBar, k);
`0387`       ArrayResize(m_errTick, k);
`0388`       ArrayResize(m_errBar, k);
`0389`       m_n = k;
`0390`       m_connected = (bool)TerminalInfoInteger(TERMINAL_CONNECTED);
`0391`       LogEvent("START", "", "version=" + MT5C_VERSION + ";server=" + AccountInfoString(ACCOUNT_SERVER) +
`0392`                ";company=" + AccountInfoString(ACCOUNT_COMPANY) + ";build=" + IntegerToString(TerminalInfoInteger(TERMINAL_BUILD)) +
`0393`                ";connected=" + (m_connected ? "1" : "0") + ";offset_s=" + IntegerToString(UtcOffsetSec()));
`0394`       int good = 0;
`0395`       for(int i = 0; i < k; i++)
`0396`         {
`0397`          string s = list[i];
`0398`          StringTrimLeft(s);
`0399`          StringTrimRight(s);
`0400`          m_sym[i] = s;
`0401`          m_errTick[i] = false;
`0402`          m_errBar[i] = false;
`0403`          m_ok[i] = SymbolSelect(s, true);
`0404`          if(!m_ok[i])
`0405`            {
`0406`             LogEvent("SYMBOL_ERROR", s, "SymbolSelect failed; check the broker symbol name");
`0407`             continue;
`0408`            }
`0409`          good++;
`0410`          LoadState(i);
`0411`          if(m_lastMsc[i] > 0)
`0412`             LogEvent("RESUME", s, "last_saved_tick_server_time=" + Ts((datetime)(m_lastMsc[i] / 1000)) +
`0413`                      ";gap_s=" + IntegerToString((long)TimeCurrent() - m_lastMsc[i] / 1000));
`0414`          else
`0415`             LogEvent("FIRST_RUN", s, "no saved state; ticks start from now");
`0416`         }
`0417`       WriteSpecs();
`0418`       Heartbeat(true);
`0419`       return (good > 0);
`0420`      }
`0421` 
`0422`    void     Poll()
`0423`      {
`0424`       bool conn = (bool)TerminalInfoInteger(TERMINAL_CONNECTED);
`0425`       if(conn != m_connected)
`0426`         {
`0427`          m_connected = conn;
`0428`          LogEvent(conn ? "CONNECTED" : "DISCONNECTED", "", "");
`0429`         }
`0430`       if(conn)
`0431`         {
`0432`          for(int i = 0; i < m_n; i++)
`0433`            {
`0434`             if(!m_ok[i])
`0435`                continue;
`0436`             if(m_ticks)
`0437`                CollectTicks(i);
`0438`             if(m_bars)
`0439`                CollectBars(i);
`0440`            }
`0441`          MqlDateTime g;
`0442`          TimeToStruct(TimeGMT(), g);
`0443`          if(g.day_of_year != m_specDay)
`0444`            {
`0445`             m_specDay = g.day_of_year;
`0446`             WriteSpecs();
`0447`            }
`0448`         }
`0449`       Heartbeat(false);
`0450`      }
`0451` 
`0452`    void     Shutdown()
`0453`      {
`0454`       LogEvent("STOP", "", "clean stop");
`0455`       Heartbeat(true);
`0456`      }
`0457` 
`0458`    int      PollMs() { return m_pollMs; }
`0459`   };


## Investigation questions
1. Which EA writes m1_bars.csv?
2. Does it append, overwrite, or rebuild the file?
3. Does it prevent duplicate timestamps?
4. Does it save collection state between restarts?
5. Does it backfill overlapping historical ranges?
6. Are the two Mt5DataCollector copies identical?
7. Which EA is actually configured to run?