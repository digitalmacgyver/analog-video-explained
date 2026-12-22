"""Real NTSC numbers, from SMPTE 170M-2004.

Every value is cited to the standard's PDF page; the hand-checked list is
`/wintmp/analog_video/docs/_index/facts/ntsc_facts.md`. Other documents quote
slightly different blanking widths (10.9 or 11.1 µs against 10.7 here); see
that file. The differences are invisible at the scale of these drawings.
"""

# ---- rates (section 11, pp.7-8) ---------------------------------------------
FSC_HZ = 5e6 * 63 / 88                 # colour subcarrier, 3.579545... MHz
CYCLES_PER_LINE = 227.5                # subcarrier cycles in one line
FH_HZ = FSC_HZ / CYCLES_PER_LINE       # line rate, 15,734.265... Hz
LINE_US = 1e6 / FH_HZ                  # line period, 63.5556 µs
LINES_PER_FRAME = 525
FIELD_HZ = FH_HZ * 2 / LINES_PER_FRAME  # 59.94006... Hz

# ---- levels in IRE units (Table 1, p.8) -------------------------------------
IRE_WHITE = 100.0
IRE_BLACK = 7.5                        # "setup": black sits a little above blanking
IRE_BLANK = 0.0
IRE_SYNC = -40.0
IRE_BURST_PEAK = 20.0                  # burst is 40 IRE peak to peak, centred on blanking

# ---- one horizontal line (Table 2 and Figures 5-6, pp.9-10) ------------------
# Times are measured from the leading edge of sync, the "horizontal reference".
FRONT_PORCH_US = 1.5                   # blanking start -> reference
HSYNC_US = 4.7                         # sync pulse width
BLANKING_END_US = 9.2                  # reference -> picture start
BURST_START_CYCLES = 19                # reference -> burst start, in subcarrier cycles
BURST_CYCLES = 9                       # burst length

# The same, as fractions of a line (0 = sync leading edge, 1 = the next one).
SYNC_END = HSYNC_US / LINE_US                                   # 0.07395
BURST_START = BURST_START_CYCLES / CYCLES_PER_LINE              # 0.08352
BURST_END = (BURST_START_CYCLES + BURST_CYCLES) / CYCLES_PER_LINE  # 0.12308
ACTIVE_START = BLANKING_END_US / LINE_US                        # 0.14476
ACTIVE_END = 1.0 - FRONT_PORCH_US / LINE_US                     # 0.97640

# ---- vertical sync (13.3 and Table 3, p.13) ----------------------------------
VBLANK_LINES_PER_FIELD = 20            # lines in each field that carry no picture (plus 1.5 µs)
# Between the broad vertical-sync pulses the signal returns to blanking for a
# "serration" as wide as a horizontal sync pulse.
SERRATION = HSYNC_US / LINE_US
