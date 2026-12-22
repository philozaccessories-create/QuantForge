# QuantForge — Collector Investigation Report

Generated: 2026-12-21T06:45:48.452118+03:00


## 1. Source File

- File: `/Users/philipkwesiga/Downloads/Mt5Collector.mqh`
- Total lines: 459
- Class declaration: Found

## 2. Collection and Writing Logic


### CSV writing
- Line 75: bool     AppendText(const string rel, const string header, const string body)
- Line 78: int h = FileOpen(rel, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ | FILE_SHARE_WRITE);
- Line 81: FileSeek(h, 0, SEEK_END);
- Line 83: FileWriteString(h, header + "\n");
- Line 84: FileWriteString(h, body);
- Line 94: AppendText(Rel("meta\\events.csv"), "gmt_time,server_time,event,symbol,detail", line);
- Line 100: int h = FileOpen(Rel("state\\" + m_sym[i] + ".state"), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);
- Line 103: FileWriteString(h, IntegerToString(m_lastMsc[i]) + ";" + IntegerToString(m_lastCnt[i]) + ";" + IntegerToString((long)m_lastBar[i]) + "\n");
- Line 115: int h = FileOpen(p, FILE_READ | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);
- Line 162: AppendText(Rel("meta\\symbol_specs.csv"), hdr, body);
- Line 171: int h = FileOpen(Rel("meta\\heartbeat.txt"), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);
- Line 174: FileWriteString(h, Ts(TimeGMT()) + "\n" + Ts(TimeTradeServer()) + "\n" + (m_connected ? "connected" : "disconnected") + "\n");
- Line 230: if(!AppendText(Rel("raw\\ticks\\" + sym + "\\" + curDay + ".csv"), "time_msc,bid,ask,last,volume,flags,volume_real,utc_offset_s", body))
- Line 258: if(!AppendText(Rel("raw\\ticks\\" + sym + "\\" + curDay + ".csv"), "time_msc,bid,ask,last,volume,flags,volume_real,utc_offset_s", body))
- Line 294: if(!AppendText(Rel("raw\\bars_m1\\" + sym + "\\" + curMonth + ".csv"), "time,open,high,low,close,tick_volume,real_volume,spread,utc_offset_s", body))
- Line 314: if(!AppendText(Rel("raw\\bars_m1\\" + sym + "\\" + curMonth + ".csv"), "time,open,high,low,close,tick_volume,real_volume,spread,utc_offset_s", body))

### Bar collection
- Line 275: bool     WriteBars(const int i, MqlRates &r[], const int n)
- Line 322: void     CollectBars(const int i)
- Line 340: n = CopyRates(sym, PERIOD_M1, 1, m_initialBars, r);
- Line 347: n = CopyRates(sym, PERIOD_M1, m_lastBar[i] + 60, lastComplete, r);
- Line 359: if(!WriteBars(i, r, n))
- Line 365: const bool collectTicks, const bool collectBars, const int tickBatch, const int forcedOffsetMin)
- Line 371: m_bars = collectBars;
- Line 439: CollectBars(i);

### Tick collection
- Line 178: void     CollectTicks(const int i)
- Line 192: int n = CopyTicks(sym, t, COPY_TICKS_ALL, (ulong)m_lastMsc[i], (uint)m_batch);
- Line 365: const bool collectTicks, const bool collectBars, const int tickBatch, const int forcedOffsetMin)
- Line 370: m_ticks = collectTicks;
- Line 437: CollectTicks(i);

### State management
- Line 27: long     m_lastMsc[];
- Line 29: datetime m_lastBar[];
- Line 98: void     SaveState(const int i)
- Line 103: FileWriteString(h, IntegerToString(m_lastMsc[i]) + ";" + IntegerToString(m_lastCnt[i]) + ";" + IntegerToString((long)m_lastBar[i]) + "\n");
- Line 107: void     LoadState(const int i)
- Line 109: m_lastMsc[i] = 0;
- Line 111: m_lastBar[i] = 0;
- Line 123: m_lastMsc[i] = StringToInteger(f[0]);
- Line 125: m_lastBar[i] = (datetime)StringToInteger(f[2]);
- Line 182: if(m_lastMsc[i] == 0)
- Line 184: m_lastMsc[i] = (long)TimeCurrent() * 1000;
- Line 186: SaveState(i);
- Line 192: int n = CopyTicks(sym, t, COPY_TICKS_ALL, (ulong)m_lastMsc[i], (uint)m_batch);
- Line 210: long lastMsc = m_lastMsc[i];
- Line 218: if(t[k].time_msc < m_lastMsc[i])
- Line 220: if(t[k].time_msc == m_lastMsc[i] && skip > 0)
- Line 266: m_lastMsc[i] = lastMsc;
- Line 268: SaveState(i);
- Line 283: datetime newest = m_lastBar[i];
- Line 287: if(r[k].time <= m_lastBar[i])
- Line 317: m_lastBar[i] = newest;
- Line 318: SaveState(i);
- Line 332: if(m_lastBar[i] == 0)
- Line 336: m_lastBar[i] = lastComplete;
- Line 337: SaveState(i);
- Line 345: if(m_lastBar[i] >= lastComplete)
- Line 347: n = CopyRates(sym, PERIOD_M1, m_lastBar[i] + 60, lastComplete, r);
- Line 384: ArrayResize(m_lastMsc, k);
- Line 386: ArrayResize(m_lastBar, k);
- Line 410: LoadState(i);
- Line 411: if(m_lastMsc[i] > 0)
- Line 412: LogEvent("RESUME", s, "last_saved_tick_server_time=" + Ts((datetime)(m_lastMsc[i] / 1000)) +
- Line 413: ";gap_s=" + IntegerToString((long)TimeCurrent() - m_lastMsc[i] / 1000));

### Polling
- Line 165: void     Heartbeat(const bool force)
- Line 171: int h = FileOpen(Rel("meta\\heartbeat.txt"), FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);
- Line 418: Heartbeat(true);
- Line 422: void     Poll()
- Line 449: Heartbeat(false);
- Line 455: Heartbeat(true);

### Time handling
- Line 50: int      UtcOffsetSec()
- Line 55: double d = (double)(TimeTradeServer() - TimeGMT());
- Line 93: string line = Ts(TimeGMT()) + "," + Ts(TimeTradeServer()) + "," + ev + "," + sym + "," + detail + "\n";
- Line 142: body += Ts(TimeGMT()) + "," + s + "," +
- Line 174: FileWriteString(h, Ts(TimeGMT()) + "\n" + Ts(TimeTradeServer()) + "\n" + (m_connected ? "connected" : "disconnected") + "\n");
- Line 184: m_lastMsc[i] = (long)TimeCurrent() * 1000;
- Line 209: int off = UtcOffsetSec();
- Line 279: int off = UtcOffsetSec();
- Line 393: ";connected=" + (m_connected ? "1" : "0") + ";offset_s=" + IntegerToString(UtcOffsetSec()));
- Line 413: ";gap_s=" + IntegerToString((long)TimeCurrent() - m_lastMsc[i] / 1000));
- Line 442: TimeToStruct(TimeGMT(), g);

## 3. Output File Paths and Formats

- Line 20: `bool     m_ticks;`
- Line 94: `AppendText(Rel("meta\\events.csv"), "gmt_time,server_time,event,symbol,detail", line);`
- Line 162: `AppendText(Rel("meta\\symbol_specs.csv"), hdr, body);`
- Line 178: `void     CollectTicks(const int i)`
- Line 192: `int n = CopyTicks(sym, t, COPY_TICKS_ALL, (ulong)m_lastMsc[i], (uint)m_batch);`
- Line 230: `if(!AppendText(Rel("raw\\ticks\\" + sym + "\\" + curDay + ".csv"), "time_msc,bid,ask,last,volume,flags,volume_real,utc_offset_s", body))`
- Line 258: `if(!AppendText(Rel("raw\\ticks\\" + sym + "\\" + curDay + ".csv"), "time_msc,bid,ask,last,volume,flags,volume_real,utc_offset_s", body))`
- Line 294: `if(!AppendText(Rel("raw\\bars_m1\\" + sym + "\\" + curMonth + ".csv"), "time,open,high,low,close,tick_volume,real_volume,spread,utc_offset_s", body))`
- Line 314: `if(!AppendText(Rel("raw\\bars_m1\\" + sym + "\\" + curMonth + ".csv"), "time,open,high,low,close,tick_volume,real_volume,spread,utc_offset_s", body))`
- Line 365: `const bool collectTicks, const bool collectBars, const int tickBatch, const int forcedOffsetMin)`
- Line 370: `m_ticks = collectTicks;`
- Line 376: `EnsureDir(Rel("raw\\ticks"));`
- Line 377: `EnsureDir(Rel("raw\\bars_m1"));`
- Line 415: `LogEvent("FIRST_RUN", s, "no saved state; ticks start from now");`
- Line 436: `if(m_ticks)`
- Line 437: `CollectTicks(i);`

## 4. Collector Users and Related Source Files


### `/Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Mt5DataCollector.mq5`
  - Line 131: string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";
  - Line 136: LogEvent("ERROR", symbol, "Cannot open m1_bars.csv for backfill");
  - Line 188: string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";

### `/Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/my bot.mq5`
  - Line 13: #include <Mt5Collector.mqh>
  - Line 24: CMt5Collector g_collector;

### `/Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Include/Mt5Collector.mqh`
  - Line 2: //| Mt5Collector.mqh                                                 |
  - Line 9: //| Place in: MQL5\Include\Mt5Collector.mqh                          |
  - Line 14: class CMt5Collector
  - Line 294: if(!AppendText(Rel("raw\\bars_m1\\" + sym + "\\" + curMonth + ".csv"), "time,open,high,low,close,tick_volume,real_volume,spread,utc_offset_s", body))
  - Line 314: if(!AppendText(Rel("raw\\bars_m1\\" + sym + "\\" + curMonth + ".csv"), "time,open,high,low,close,tick_volume,real_volume,spread,utc_offset_s", body))
  - Line 377: EnsureDir(Rel("raw\\bars_m1"));

### `/Users/philipkwesiga/Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Experts/Mt5DataCollector.mq5`
  - Line 131: string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";
  - Line 136: LogEvent("ERROR", symbol, "Cannot open m1_bars.csv for backfill");
  - Line 188: string path = InpBaseDir + "/" + symbol + "/m1_bars.csv";

## 5. Important Source-Code Blocks


### Lines 178–274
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

### Lines 275–320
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

### Lines 322–459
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

## 6. Investigation Limitations

- This report inspects source code; it does not prove which program generated existing CSV files.
- The collector's actual runtime configuration and calling EA must still be verified.
- No market-data files have been modified.
- Duplicate counts from the earlier deep audit remain unverified.

## 7. Next Investigation Steps

1. Identify the EA that instantiates and calls CMt5Collector.
2. Compare its configured output paths against the actual m1_bars.csv locations.
3. Validate timestamps and duplicate records using a corrected audit.
4. Establish data provenance before any cleaning or merging.