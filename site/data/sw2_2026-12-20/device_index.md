# Which recording is which device

Written by `tools/sitegen/eval_extract.py --index` from the folder of recordings and `devices.yml`.
Do not edit it: change `devices.yml` and run that again. A device is named by its maker and model, as
the owner of the devices stated them; the label in each file name is the part after the input. The
settings are the marks in the file name, spelled out.

| Recording | Input | Name on the pages | Maker | Model | Settings | Note |
|---|---|---|---|---|---|---|
| `tpgSw2_composite_AJA-FS1_sdi.avi` | composite | AJA FS1 | AJA | FS1 |  |  |
| `tpgSw2_svideo_AJA-FS1_sdi.avi` | S-Video | AJA FS1 | AJA | FS1 |  |  |
| `tpgSw2_composite_BlackMagicDecklinkStudio4k_pedestalOn_composite.mov` | composite | Blackmagic Design DeckLink Studio 4K alone | Blackmagic Design | DeckLink Studio 4K | Pedestal: On | The capture card. It recorded every device's output, and in these two recordings the generator was plugged straight into it. |
| `tpgSw2_svideo_BlackMagicDecklinkStudio4k_pedestalOn_svideo.mov` | S-Video | Blackmagic Design DeckLink Studio 4K alone | Blackmagic Design | DeckLink Studio 4K | Pedestal: On | The capture card. It recorded every device's output, and in these two recordings the generator was plugged straight into it. |
| `tpgSw2_composite_DataVideo-SE-900_sdi.avi` | composite | DataVideo SE-900 | DataVideo | SE-900 |  |  |
| `tpgSw2_svideo_DataVideo-SE-900_sdi.avi` | S-Video | DataVideo SE-900 | DataVideo | SE-900 |  |  |
| `tpgSw2_composite_DataVideo-StandardsConverter_component.avi` | composite | DataVideo STC-100 | DataVideo | STC-100 |  |  |
| `tpgSw2_svideo_DataVideo-StandardsConverter_component.avi` | S-Video | DataVideo STC-100 | DataVideo | STC-100 |  |  |
| `tpgSw2_composite_DPS-470_syncmodeSyn_tbcNormal_sdi.avi` | composite | DPS 470 (1) | DPS | 470 | Sync Mode: Synchronizer; TBC Mode: Normal |  |
| `tpgSw2_svideo_DPS-470_syncmodeSyn_tbcNormal_sdi.avi` | S-Video | DPS 470 (1) | DPS | 470 | Sync Mode: Synchronizer; TBC Mode: Normal |  |
| `tpgSw2_composite_DPS-470_syncmodeTbc_tbcExtreme_sdi.avi` | composite | DPS 470 (2) | DPS | 470 | Sync Mode: TBC; TBC Mode: Extreme |  |
| `tpgSw2_svideo_DPS-470_syncmodeTbc_tbcExtreme_sdi.avi` | S-Video | DPS 470 (2) | DPS | 470 | Sync Mode: TBC; TBC Mode: Extreme |  |
| `tpgSw2_composite_FORA-FA-9100_sdi.avi` | composite | For.A FA-9100 | For.A | FA-9100 |  |  |
| `tpgSw2_svideo_FORA-FA-9100_sdi.avi` | S-Video | For.A FA-9100 | For.A | FA-9100 |  |  |
| `tpgSw2_composite_Leitch-X50_combOn_tbcOff_sdi.mov` | composite | Harris X50 (1) | Harris | X50 | 3D Comb Decoding: On; Analog TBC: Off |  |
| `tpgSw2_svideo_Leitch-X50_combOn_tbcOff_sdi.mov` | S-Video | Harris X50 (1) | Harris | X50 | 3D Comb Decoding: On; Analog TBC: Off |  |
| `tpgSw2_composite_Leitch-X50_combOn_tbcOn_sdi.mov` | composite | Harris X50 (2) | Harris | X50 | 3D Comb Decoding: On; Analog TBC: On |  |
| `tpgSw2_svideo_Leitch-X50_combOn_tbcOn_sdi.mov` | S-Video | Harris X50 (2) | Harris | X50 | 3D Comb Decoding: On; Analog TBC: On |  |
| `tpgSw2_composite_Leitch-X75-A3d_frameCombOff_fieldCombOff_lineCombOff_tbcOn_sdi.mov` | composite | Harris X75-A3D (1) | Harris | X75-A3D | Frame Comb: Off; Field Comb: Off; Line Comb: Off; TBC Mode: On |  |
| `tpgSw2_composite_Leitch-X75-A3d_frameCombOn_fieldCombOn_lineCombOn_tbcOff_sdi.mov` | composite | Harris X75-A3D (2) | Harris | X75-A3D | Frame Comb: On; Field Comb: On; Line Comb: On; TBC Mode: Off |  |
| `tpgSw2_svideo_Leitch-X75-A3d_tbcOff_sdi.mov` | S-Video | Harris X75-A3D (3) | Harris | X75-A3D | TBC Mode: Off |  |
| `tpgSw2_svideo_Leitch-X75-A3d_tbcOn_sdi.mov` | S-Video | Harris X75-A3D (4) | Harris | X75-A3D | TBC Mode: On |  |
| `tpgSw2_composite_Hotronic-AT61_normalOn_fieldOn_frameOn_machhdcomposite2sdi.mov` | composite | Hotronic AT61 | Hotronic | AT61 | Normal: On; Field: On; Frame: On | Left out of the pages: its owner found that the unit was not working properly. |
| `tpgSw2_composite_Leitch-X75_tbcOff_sdi.avi` | composite | Leitch X75-PQM (1) | Leitch | X75-PQM | TBC Mode: Off |  |
| `tpgSw2_svideo_Leitch-X75_tbcOff_sdi.avi` | S-Video | Leitch X75-PQM (1) | Leitch | X75-PQM | TBC Mode: Off |  |
| `tpgSw2_composite_Leitch-X75_tbcOn_sdi.avi` | composite | Leitch X75-PQM (2) | Leitch | X75-PQM | TBC Mode: On |  |
| `tpgSw2_svideo_Leitch-X75_tbcOn_sdi.avi` | S-Video | Leitch X75-PQM (2) | Leitch | X75-PQM | TBC Mode: On |  |
| `tpgSw2_composite_Panasonic-ES35V_component.avi` | composite | Panasonic ES35V | Panasonic | ES35V |  | A combined DVD and VCR unit, which also processes a signal passed from its inputs to its outputs. |
| `tpgSw2_svideo_Panasonic-ES35V_component.avi` | S-Video | Panasonic ES35V | Panasonic | ES35V |  | A combined DVD and VCR unit, which also processes a signal passed from its inputs to its outputs. |
| `tpgSw2_composite_Snell-IQ_sdi.avi` | composite | Snell & Wilcox IQDEC05 | Snell & Wilcox | IQDEC05 |  |  |
| `tpgSw2_svideo_Snell-IQ_sdi.avi` | S-Video | Snell & Wilcox IQDEC05 | Snell & Wilcox | IQDEC05 |  |  |
| `tpgSw2_composite_Snell-MachHD_pedOn_combOn_accOn_ctiOff_nrOff_sdi.mov` | composite | Snell & Wilcox MACH HD | Snell & Wilcox | MACH HD | Analog pedestal in: On; Comb filter: On; Analog ACC: On; Analog CTI: Off; Analog NR: Off |  |
| `tpgSw2_svideo_Snell-MachHD_pedOn_combOn_accOn_ctiOff_nrOff_sdi.mov` | S-Video | Snell & Wilcox MACH HD | Snell & Wilcox | MACH HD | Analog pedestal in: On; Comb filter: On; Analog ACC: On; Analog CTI: Off; Analog NR: Off |  |
| `tpgSw2_composite_Snell-MachMSc_sdi.avi` | composite | Snell & Wilcox MACH I M.Sc | Snell & Wilcox | MACH I M.Sc |  |  |
| `tpgSw2_svideo_Snell-MachMSc_sdi.avi` | S-Video | Snell & Wilcox MACH I M.Sc | Snell & Wilcox | MACH I M.Sc |  |  |

## Equipment that is not a device under test

| Maker | Model | What it is |
|---|---|---|
| Snell & Wilcox | TPG21 | the pattern generator that made the chart |
| Red Pitaya | Stemlab 125-14 | a custom RF capture and generation device; in none of the 35 recordings of Part 1 |

## Labels in file names to come

None of the recordings above has one of these. Their owner reads them so:

| In a file name | Means |
|---|---|
| `DataVideo` or `dv` with no other identifier | DataVideo SE-900 |
| `_rp_` (perhaps `_rp_playback_` or `_rp_record_`) | Red Pitaya Stemlab 125-14 |
