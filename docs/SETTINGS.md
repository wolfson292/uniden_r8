# Uniden R-series settings map (from R/TACH 1.0.14 assets/R.json)

Write: `BTreqSETC:<write_idx>=<value>` on the command characteristic. Read: byte `settings_blob[read_idx]` (uint16 big-endian at read_idx..+1 when bytes=2); 0xFF = not supported/not connected. `value` is the index into the values list, except 2-byte frequency settings, which are MHz integers within [min,max] GHz. One-shot actions with a single value (`Yes`: factory reset 96, delete-all 97-99) are sent as `=1`.

## User Preferences

| write_idx | read_idx | bytes | item | mode | values |
|---|---|---|---|---|---|
| 1 | 1 | 1 | City Mode | Expert/Basic | 0=Highway, 1=City, 2=Auto, 3=Advanced |
| 5 | 5 | 1 | Auto City Mode Speed | Expert/Basic | 0=0, 1=1, 2=2, 3=3, 4=4, 5=5, 6=6, 7=7, 8=8, 9=9, 10=10, 11=11, 12=12, 13=13, 14=14, 15=15, 16=16, 17=17, 18=18, 19=19, 20=20, 21=21, 22=22, 23=23, 24=24, 25=25, 26=26, 27=27, 28=28, 29=29, 30=30, 31=31, 32=32, 33=33, 34=34, 35=35, 36=36, 37=37, 38=38, 39=39, 40=40, 41=41, 42=42, 43=43, 44=44, 45=45, 46=46, 47=47, 48=48, 49=49, 50=50, 51=51, 52=52, 53=53, 54=54, 55=55, 56=56, 57=57, 58=58, 59=59, 60=60, 61=61, 62=62, 63=63, 64=64, 65=65, 66=66, 67=67, 68=68, 69=69, 70=70, 71=71, 72=72, 73=73, 74=74, 75=75, 76=76, 77=77, 78=78, 79=79, 80=80, 81=81, 82=82, 83=83, 84=84, 85=85, 86=86, 87=87, 88=88, 89=89, 90=90, 91=91, 92=92, 93=93, 94=94, 95=95, 96=96, 97=97, 98=98, 99=99, 100=100, 101=101, 102=102, 103=103, 104=104, 105=105, 106=106, 107=107, 108=108, 109=109, 110=110, 111=111, 112=112, 113=113, 114=114, 115=115, 116=116, 117=117, 118=118, 119=119, 120=120, 121=121, 122=122, 123=123, 124=124, 125=125, 126=126, 127=127, 128=128, 129=129, 130=130, 131=131, 132=132, 133=133, 134=134, 135=135, 136=136, 137=137, 138=138, 139=139, 140=140, 141=141, 142=142, 143=143, 144=144, 145=145, 146=146, 147=147, 148=148, 149=149, 150=150, 151=151, 152=152, 153=153, 154=154, 155=155, 156=156, 157=157, 158=158, 159=159, 160=160, 161=161, 162=162, 163=163, 164=164, 165=165, 166=166, 167=167, 168=168, 169=169, 170=170, 171=171, 172=172, 173=173, 174=174, 175=175, 176=176, 177=177, 178=178, 179=179, 180=180, 181=181, 182=182, 183=183, 184=184, 185=185, 186=186, 187=187, 188=188, 189=189, 190=190, 191=191, 192=192, 193=193, 194=194, 195=195, 196=196, 197=197, 198=198, 199=199, 200=200 |
| 50 | 50 | 1 | Auto Mute Memory | Expert | 0=Off, 1=On |
| 77 | 77 | 1 | Auto Mute | Expert/Basic | 0=Off, 1=On |
| 68 | 68 | 1 | Speed Unit | Expert/Basic | 0=mph, 1=km/h |
| 86 | 86 | 1 | Backlight | Expert | 0=Off, 1=On |
| 91 | 91 | 1 | GMT | Expert | 0=-12, 1=-11, 2=-10, 3=-9, 4=-8, 5=-7, 6=-6, 7=-5, 8=-4, 9=-3, 10=-2, 11=-1, 12=0, 13=1, 14=2, 15=3, 16=4, 17=5, 18=6, 19=7, 20=8, 21=9, 22=10, 23=11, 24=12 |
| 92 | 92 | 1 | DST (Daylight Saving Time) | Expert | 0=Off, 1=On |
| 93 | 93 | 1 | Low Battery Voltage Warning | Expert | 0=Off, 1=On |
| 94 | 94 | 1 | Vehicle Battery Saver | Expert | 0=Off, 1=On |
| 95 | 95 | 1 | Self Test | Expert | 0=Off, 1=On |
| 100 | 100 | 1 | Memory Quota User Mark/Mute Memory | Expert | 0=1750/250, 1=1700/300, 2=1650/350, 3=1600/400, 4=1550/450, 5=1500/500, 6=1450/550, 7=1400/600, 8=1350/650, 9=1300/700, 10=1250/750, 11=1200/800, 12=1150/850, 13=1100/900, 14=1050/950, 15=1000/1000, 16=950/1050, 17=900/1100, 18=850/1150, 19=800/1200, 20=750/1250, 21=700/1300, 22=650/1350, 23=600/1400, 24=550/1450, 25=500/1500, 26=450/1550, 27=400/1600, 28=350/1650, 29=300/1700, 30=250/1750 |

## Laser

| write_idx | read_idx | bytes | item | mode | values |
|---|---|---|---|---|---|
| 18 | 18 | 1 | Laser | Expert/Basic | 0=Off, 1=On |
| 19 | 19 | 1 | Laser Gun ID | Expert | 0=Off, 1=On |
| 138 | 138 | 1 | Laser Gun ID Voice On/Off | Expert | 0=Off, 1=On |
| 20 | 20 | 1 | Laser TP | Expert | 0=Off, 1=On |
| 186 | 202 | 1 | Laser TP A | Expert | 0=Off, 1=On |
| 187 | 203 | 1 | Laser TP B | Expert | 0=Off, 1=On |
| 21 | 21 | 1 | Laser TP Mode | Expert | 0=Constant Mode, 1=Pulse Mode, 2=Receive Mode |
| 139 | 139 | 1 | Laser Pulse Mode On Time Set | Expert | 0=3 sec, 1=4 sec, 2=5 sec, 3=6 sec, 4=7 sec, 5=8 sec, 6=9 sec, 7=10 sec |
| 140 | 140 | 1 | Laser Pulse Mode Off Time Set | Expert | 0=30 sec, 1=40 sec, 2=50 sec, 3=60 sec |
| 22 | 22 | 1 | Laser TP1 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 23 | 23 | 1 | Laser TP2 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 24 | 24 | 1 | Laser TP3 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 25 | 25 | 1 | Laser TP4 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 26 | 26 | 1 | Laser TP5 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 27 | 27 | 1 | Laser TP6 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 188 | 204 | 1 | Laser TP A1 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 189 | 205 | 1 | Laser TP A2 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 190 | 206 | 1 | Laser TP A3 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 191 | 207 | 1 | Laser TP A4 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 192 | 208 | 1 | Laser TP A5 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 193 | 209 | 1 | Laser TP A6 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 194 | 210 | 1 | Laser TP B1 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 195 | 211 | 1 | Laser TP B2 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 196 | 212 | 1 | Laser TP B3 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 197 | 213 | 1 | Laser TP B4 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 198 | 214 | 1 | Laser TP B5 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 199 | 215 | 1 | Laser TP B6 Setting | Expert | 0=Front Rx, 1=Front Tx, 2=Rear Rx, 3=Rear Tx, 4=Off |
| 174 | 190 | 1 | Power Button Rx Mode | Expert | 0=Toggle, 1=10sec, 2=15sec, 3=20sec, 4=25sec, 5=30sec |
| 175 | 191 | 1 | Any Button Rx Mode | Expert | 0=Off, 1=On |

## Band Settings

| write_idx | read_idx | bytes | item | mode | values |
|---|---|---|---|---|---|
| 2 | 2 | 1 | X Band Sensitivity | Expert/Basic | 0=30%, 1=40%, 2=50%, 3=60%, 4=70%, 5=80%, 6=90%, 7=100% |
| 3 | 3 | 1 | K Band Sensitivity | Expert/Basic | 0=30%, 1=40%, 2=50%, 3=60%, 4=70%, 5=80%, 6=90%, 7=100% |
| 4 | 4 | 1 | Ka Band Sensitivity | Expert/Basic | 0=30%, 1=40%, 2=50%, 3=60%, 4=70%, 5=80%, 6=90%, 7=100% |
| 118 | 118 | 1 | Rear X Band Sensitivity | Expert/Basic | 0=30%, 1=40%, 2=50%, 3=60%, 4=70%, 5=80%, 6=90%, 7=100% |
| 119 | 119 | 1 | Rear K Band Sensitivity | Expert/Basic | 0=30%, 1=40%, 2=50%, 3=60%, 4=70%, 5=80%, 6=90%, 7=100% |
| 120 | 120 | 1 | Rear Ka Band Sensitivity | Expert/Basic | 0=30%, 1=40%, 2=50%, 3=60%, 4=70%, 5=80%, 6=90%, 7=100% |
| 177 | 193 | 1 | Rear K Band Balance | Expert | 0=30%, 1=40%, 2=50%, 3=60%, 4=70%, 5=80%, 6=90%, 7=100% |
| 178 | 194 | 1 | Rear Ka Band Balance | Expert | 0=30%, 1=40%, 2=50%, 3=60%, 4=70%, 5=80%, 6=90%, 7=100% |
| 179 | 195 | 1 | Rear X Band Balance | Expert | 0=30%, 1=40%, 2=50%, 3=60%, 4=70%, 5=80%, 6=90%, 7=100% |
| 6 | 6 | 1 | Rear Balance | Expert | 0=30%, 1=40%, 2=50%, 3=60%, 4=70%, 5=80%, 6=90%, 7=100% |
| 121 | 121 | 1 | Front Radar | Expert/Basic | 0=Off, 1=On |
| 15 | 15 | 1 | X Band | Expert/Basic | 0=Off, 1=On |
| 16 | 16 | 1 | K Band | Expert/Basic | 0=Off, 1=On |
| 17 | 17 | 1 | Ka Band | Expert/Basic | 0=Off, 1=On |
| 122 | 122 | 1 | Rear Radar | Expert/Basic | 0=Off, 1=On |
| 123 | 123 | 1 | Rear X Band | Expert/Basic | 0=Off, 1=On |
| 124 | 124 | 1 | Rear K Band | Expert/Basic | 0=Off, 1=On |
| 125 | 125 | 1 | Rear Ka Band | Expert/Basic | 0=Off, 1=On |
| 28 | 28 | 1 | K POP | Expert | 0=Off, 1=On |
| 29 | 29 | 1 | MRCD | Expert/Basic | 0=Off, 1=On |
| 30 | 30 | 1 | Gatso | Expert/Basic | 0=Off, 1=On |
| 31 | 31 | 1 | Ka POP | Expert | 0=Off, 1=On |
| 32 | 32 | 1 | K Band Filter | Expert | 0=Off, 1=On |
| 33 | 33 | 1 | Ka Band Filter | Expert | 0=Off, 1=On |
| 34 | 34 | 1 | TSF | Expert | 0=Off, 1=On |
| 141 | 141 | 1 | K Block1 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Max, 3=Mute, 4=Level 0.5, 5=Level 1.0, 6=Level 1.5, 7=Level 2.0, 8=Level 2.5, 9=Level 3.0, 10=Level 3.5, 11=Level 4.0, 12=Level 4.5, 13=Level 5.0, 14=Level 5.5, 15=Level 6.0, 16=Level 6.5, 17=Level 7.0, 18=Level 7.5, 19=Level 8.0 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Off', 'Weak', 'Max', 'Mute', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5', 'Level 4.0', 'Level 4.5', 'Level 5.0'] |
| 142 | 142 | 1 | K Block1 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 143 | 143 | 2 | K Block1 Filter Minimum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 144 | 145 | 2 | K Block1 Filter Maximum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 145 | 147 | 1 | K Block2 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Max, 3=Mute, 4=Level 0.5, 5=Level 1.0, 6=Level 1.5, 7=Level 2.0, 8=Level 2.5, 9=Level 3.0, 10=Level 3.5, 11=Level 4.0, 12=Level 4.5, 13=Level 5.0, 14=Level 5.5, 15=Level 6.0, 16=Level 6.5, 17=Level 7.0, 18=Level 7.5, 19=Level 8.0 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Off', 'Weak', 'Max', 'Mute', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5', 'Level 4.0', 'Level 4.5', 'Level 5.0'] |
| 146 | 148 | 1 | K Block2 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 147 | 149 | 2 | K Block2 Filter Minimum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 148 | 151 | 2 | K Block2 Filter Maximum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 149 | 153 | 1 | K Block3 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Max, 3=Mute, 4=Level 0.5, 5=Level 1.0, 6=Level 1.5, 7=Level 2.0, 8=Level 2.5, 9=Level 3.0, 10=Level 3.5, 11=Level 4.0, 12=Level 4.5, 13=Level 5.0, 14=Level 5.5, 15=Level 6.0, 16=Level 6.5, 17=Level 7.0, 18=Level 7.5, 19=Level 8.0 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Off', 'Weak', 'Max', 'Mute', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5', 'Level 4.0', 'Level 4.5', 'Level 5.0'] |
| 150 | 154 | 1 | K Block3 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 151 | 155 | 2 | K Block3 Filter Minimum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 152 | 157 | 2 | K Block3 Filter Maximum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 153 | 159 | 1 | User K Block1 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Max, 3=Mute, 4=Level 0.5, 5=Level 1.0, 6=Level 1.5, 7=Level 2.0, 8=Level 2.5, 9=Level 3.0, 10=Level 3.5, 11=Level 4.0, 12=Level 4.5, 13=Level 5.0, 14=Level 5.5, 15=Level 6.0, 16=Level 6.5, 17=Level 7.0, 18=Level 7.5, 19=Level 8.0 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Off', 'Weak', 'Max', 'Mute', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5', 'Level 4.0', 'Level 4.5', 'Level 5.0'] |
| 154 | 160 | 1 | User K Block1 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 155 | 161 | 2 | User K Block1 Filter Minimum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 156 | 163 | 2 | User K Block1 Filter Maximum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 157 | 165 | 1 | User K Block2 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Max, 3=Mute, 4=Level 0.5, 5=Level 1.0, 6=Level 1.5, 7=Level 2.0, 8=Level 2.5, 9=Level 3.0, 10=Level 3.5, 11=Level 4.0, 12=Level 4.5, 13=Level 5.0, 14=Level 5.5, 15=Level 6.0, 16=Level 6.5, 17=Level 7.0, 18=Level 7.5, 19=Level 8.0 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Off', 'Weak', 'Max', 'Mute', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5', 'Level 4.0', 'Level 4.5', 'Level 5.0'] |
| 158 | 166 | 1 | User K Block2 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 159 | 167 | 2 | User K Block2 Filter Minimum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 160 | 169 | 2 | User K Block2 Filter Maximum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 161 | 171 | 1 | User K Block3 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Max, 3=Mute, 4=Level 0.5, 5=Level 1.0, 6=Level 1.5, 7=Level 2.0, 8=Level 2.5, 9=Level 3.0, 10=Level 3.5, 11=Level 4.0, 12=Level 4.5, 13=Level 5.0, 14=Level 5.5, 15=Level 6.0, 16=Level 6.5, 17=Level 7.0, 18=Level 7.5, 19=Level 8.0 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Off', 'Weak', 'Max', 'Mute', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5', 'Level 4.0', 'Level 4.5', 'Level 5.0'] |
| 162 | 172 | 1 | User K Block3 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 163 | 173 | 2 | User K Block3 Filter Minimum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 164 | 175 | 2 | User K Block3 Filter Maximum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 165 | 177 | 1 | User K Block4 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Max, 3=Mute, 4=Level 0.5, 5=Level 1.0, 6=Level 1.5, 7=Level 2.0, 8=Level 2.5, 9=Level 3.0, 10=Level 3.5, 11=Level 4.0, 12=Level 4.5, 13=Level 5.0, 14=Level 5.5, 15=Level 6.0, 16=Level 6.5, 17=Level 7.0, 18=Level 7.5, 19=Level 8.0 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Off', 'Weak', 'Max', 'Mute', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5', 'Level 4.0', 'Level 4.5', 'Level 5.0'] |
| 166 | 178 | 1 | User K Block4 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 167 | 179 | 2 | User K Block4 Filter Minimum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 168 | 181 | 2 | User K Block4 Filter Maximum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 169 | 183 | 1 | User K Block5 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Max, 3=Mute, 4=Level 0.5, 5=Level 1.0, 6=Level 1.5, 7=Level 2.0, 8=Level 2.5, 9=Level 3.0, 10=Level 3.5, 11=Level 4.0, 12=Level 4.5, 13=Level 5.0, 14=Level 5.5, 15=Level 6.0, 16=Level 6.5, 17=Level 7.0, 18=Level 7.5, 19=Level 8.0 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Off', 'Weak', 'Max', 'Mute', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5', 'Level 4.0', 'Level 4.5', 'Level 5.0'] |
| 170 | 184 | 1 | User K Block5 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 171 | 185 | 2 | User K Block5 Filter Minimum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 172 | 187 | 2 | User K Block5 Filter Maximum Frequency | Expert | MHz, range 23.900–24.250 GHz |
| 208 | 228 | 1 | Ka Block1 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Mute, 3=-P, 4=Level 0.5, 5=Level 1.0, 6=Level 1.5, 7=Level 2.0, 8=Level 2.5, 9=Level 3.0, 10=Level 3.5 — alt values for R4,R4EU,R4W,R4NZ: ['Off', 'Weak', 'Mute', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5'] |
| 209 | 229 | 1 | Ka Block1 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 210 | 230 | 2 | Ka Block1 Filter Minimum Frequency | Expert | MHz, range 33.399–35.701 GHz |
| 211 | 232 | 2 | Ka Block1 Filter Maximum Frequency | Expert | MHz, range 33.399–35.701 GHz |
| 212 | 234 | 1 | Ka Block2 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Mute, 3=-P, 4=Level 0.5, 5=Level 1.0, 6=Level 1.5, 7=Level 2.0, 8=Level 2.5, 9=Level 3.0, 10=Level 3.5 — alt values for R4,R4EU,R4W,R4NZ: ['Off', 'Weak', 'Mute', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5'] |
| 213 | 235 | 1 | Ka Block2 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 214 | 236 | 2 | Ka Block2 Filter Minimum Frequency | Expert | MHz, range 33.399–35.701 GHz |
| 215 | 238 | 2 | Ka Block2 Filter Maximum Frequency | Expert | MHz, range 33.399–35.701 GHz |
| 35 | 35 | 1 | K Block 24.199(±0.005) Filter | Expert/Basic | 0=Off, 1=On, 2=Weak, 3=Mute |
| 36 | 36 | 1 | K Block 24.168(±0.002) Filter | Expert/Basic | 0=Off, 1=On, 2=Weak, 3=Mute |
| 37 | 37 | 1 | K Scan Range | Expert | 0=Wide, 1=Narrow, 2=Extended |
| 38 | 38 | 1 | Ka Scan Range | Expert | 0=Wide, 1=Narrow, 2=Segmentation |
| 39 | 39 | 1 | Ka Seg1(33.399~33.705) | Expert | 0=Off, 1=On |
| 40 | 40 | 1 | Ka Seg2(33.705~33.903) | Expert | 0=Off, 1=On |
| 41 | 41 | 1 | Ka Seg3(33.903~34.191) | Expert | 0=Off, 1=On |
| 42 | 42 | 1 | Ka Seg4(34.191~34.587) | Expert | 0=Off, 1=On |
| 43 | 43 | 1 | Ka Seg5(34.587~34.803) | Expert | 0=Off, 1=On |
| 44 | 44 | 1 | Ka Seg6(34.803~35.163) | Expert | 0=Off, 1=On |
| 45 | 45 | 1 | Ka Seg7(35.163~35.379) | Expert | 0=Off, 1=On |
| 46 | 46 | 1 | Ka Seg8(35.379~35.613) | Expert | 0=Off, 1=On |
| 47 | 47 | 1 | Ka Seg9(35.613~35.701) | Expert | 0=Off, 1=On |
| 48 | 48 | 1 | Priority | Expert | 0=Signal Priority, 1=Ka/MRCD Priority, 2=MRCD/Ka Priority — alt values for R4IL,R8IL: ['Signal Priority', 'Ka Priority'] |
| 49 | 49 | 1 | Mute Memory Option | Expert | 0=X & K, 1=X & K & Ka — alt values for R4IL,R8IL: ['X', 'X & Ka'] |
| 51 | 51 | 1 | Auto Mute Memory Option | Expert | 0=X & K, 1=X & K & Ka — alt values for R4IL,R8IL: ['X', 'X & Ka'] |
| 79 | 79 | 1 | Rear K Mute Mode | Expert | 0=Mute Off, 1=Mute On |

## GPS

| write_idx | read_idx | bytes | item | mode | values |
|---|---|---|---|---|---|
| 7 | 7 | 1 | GPS | Expert | 0=Off, 1=On |
| 8 | 8 | 1 | Speed Camera Alarm | Expert/Basic | 0=Off, 1=On |
| 9 | 9 | 1 | Speed Camera Alarm Range | Expert/Basic | 0=1000ft/300m, 1=2000ft/600m, 2=2500ft/760m, 3=3000ft/900m, 4=Auto — alt values for R4IL,R8IL: ['1000ft/300m', '2000ft/600m', '2300ft/700m', '2600ft/900m', 'Auto'] |
| 10 | 10 | 1 | Red Light Camera | Expert/Basic | 0=Off, 1=On |
| 11 | 11 | 1 | Red Light Camera Quiet Ride | Expert/Basic | 0=Off, 1=1, 2=2, 3=3, 4=4, 5=5, 6=6, 7=7, 8=8, 9=9, 10=10, 11=11, 12=12, 13=13, 14=14, 15=15, 16=16, 17=17, 18=18, 19=19, 20=20, 21=21, 22=22, 23=23, 24=24, 25=25, 26=26, 27=27, 28=28, 29=29, 30=30, 31=31, 32=32, 33=33, 34=34, 35=35, 36=36, 37=37, 38=38, 39=39, 40=40, 41=41, 42=42, 43=43, 44=44, 45=45, 46=46, 47=47, 48=48, 49=49, 50=50, 51=51, 52=52, 53=53, 54=54, 55=55, 56=56, 57=57, 58=58, 59=59, 60=60, 61=61, 62=62, 63=63, 64=64, 65=65, 66=66, 67=67, 68=68, 69=69, 70=70, 71=71, 72=72, 73=73, 74=74, 75=75, 76=76, 77=77, 78=78, 79=79, 80=80, 81=81, 82=82, 83=83, 84=84, 85=85, 86=86, 87=87, 88=88, 89=89, 90=90, 91=91, 92=92, 93=93, 94=94, 95=95, 96=96, 97=97, 98=98, 99=99, 100=100, 101=101, 102=102, 103=103, 104=104, 105=105, 106=106, 107=107, 108=108, 109=109, 110=110, 111=111, 112=112, 113=113, 114=114, 115=115, 116=116, 117=117, 118=118, 119=119, 120=120, 121=121, 122=122, 123=123, 124=124, 125=125, 126=126, 127=127, 128=128, 129=129, 130=130, 131=131, 132=132, 133=133, 134=134, 135=135, 136=136, 137=137, 138=138, 139=139, 140=140, 141=141, 142=142, 143=143, 144=144, 145=145, 146=146, 147=147, 148=148, 149=149, 150=150, 151=151, 152=152, 153=153, 154=154, 155=155, 156=156, 157=157, 158=158, 159=159, 160=160, 161=161, 162=162, 163=163, 164=164, 165=165, 166=166, 167=167, 168=168, 169=169, 170=170, 171=171, 172=172, 173=173, 174=174, 175=175, 176=176, 177=177, 178=178, 179=179, 180=180, 181=181, 182=182, 183=183, 184=184, 185=185, 186=186, 187=187, 188=188, 189=189, 190=190, 191=191, 192=192, 193=193, 194=194, 195=195, 196=196, 197=197, 198=198, 199=199, 200=200 |
| 12 | 12 | 1 | POI Passchime On/Off | Expert/Basic | 0=Off, 1=On |
| 87 | 87 | 1 | Quiet Ride | Expert/Basic | 0=Off, 1=1, 2=2, 3=3, 4=4, 5=5, 6=6, 7=7, 8=8, 9=9, 10=10, 11=11, 12=12, 13=13, 14=14, 15=15, 16=16, 17=17, 18=18, 19=19, 20=20, 21=21, 22=22, 23=23, 24=24, 25=25, 26=26, 27=27, 28=28, 29=29, 30=30, 31=31, 32=32, 33=33, 34=34, 35=35, 36=36, 37=37, 38=38, 39=39, 40=40, 41=41, 42=42, 43=43, 44=44, 45=45, 46=46, 47=47, 48=48, 49=49, 50=50, 51=51, 52=52, 53=53, 54=54, 55=55, 56=56, 57=57, 58=58, 59=59, 60=60, 61=61, 62=62, 63=63, 64=64, 65=65, 66=66, 67=67, 68=68, 69=69, 70=70, 71=71, 72=72, 73=73, 74=74, 75=75, 76=76, 77=77, 78=78, 79=79, 80=80, 81=81, 82=82, 83=83, 84=84, 85=85, 86=86, 87=87, 88=88, 89=89, 90=90, 91=91, 92=92, 93=93, 94=94, 95=95, 96=96, 97=97, 98=98, 99=99, 100=100, 101=101, 102=102, 103=103, 104=104, 105=105, 106=106, 107=107, 108=108, 109=109, 110=110, 111=111, 112=112, 113=113, 114=114, 115=115, 116=116, 117=117, 118=118, 119=119, 120=120, 121=121, 122=122, 123=123, 124=124, 125=125, 126=126, 127=127, 128=128, 129=129, 130=130, 131=131, 132=132, 133=133, 134=134, 135=135, 136=136, 137=137, 138=138, 139=139, 140=140, 141=141, 142=142, 143=143, 144=144, 145=145, 146=146, 147=147, 148=148, 149=149, 150=150, 151=151, 152=152, 153=153, 154=154, 155=155, 156=156, 157=157, 158=158, 159=159, 160=160, 161=161, 162=162, 163=163, 164=164, 165=165, 166=166, 167=167, 168=168, 169=169, 170=170, 171=171, 172=172, 173=173, 174=174, 175=175, 176=176, 177=177, 178=178, 179=179, 180=180, 181=181, 182=182, 183=183, 184=184, 185=185, 186=186, 187=187, 188=188, 189=189, 190=190, 191=191, 192=192, 193=193, 194=194, 195=195, 196=196, 197=197, 198=198, 199=199, 200=200 — alt values for R4IL,R8IL: None |
| 88 | 88 | 1 | Quiet Ride MRCD | Expert | 0=Off, 1=On |
| 90 | 90 | 1 | Limit Speed | Expert/Basic | 0=Off, 1=1, 2=2, 3=3, 4=4, 5=5, 6=6, 7=7, 8=8, 9=9, 10=10, 11=11, 12=12, 13=13, 14=14, 15=15, 16=16, 17=17, 18=18, 19=19, 20=20, 21=21, 22=22, 23=23, 24=24, 25=25, 26=26, 27=27, 28=28, 29=29, 30=30, 31=31, 32=32, 33=33, 34=34, 35=35, 36=36, 37=37, 38=38, 39=39, 40=40, 41=41, 42=42, 43=43, 44=44, 45=45, 46=46, 47=47, 48=48, 49=49, 50=50, 51=51, 52=52, 53=53, 54=54, 55=55, 56=56, 57=57, 58=58, 59=59, 60=60, 61=61, 62=62, 63=63, 64=64, 65=65, 66=66, 67=67, 68=68, 69=69, 70=70, 71=71, 72=72, 73=73, 74=74, 75=75, 76=76, 77=77, 78=78, 79=79, 80=80, 81=81, 82=82, 83=83, 84=84, 85=85, 86=86, 87=87, 88=88, 89=89, 90=90, 91=91, 92=92, 93=93, 94=94, 95=95, 96=96, 97=97, 98=98, 99=99, 100=100, 101=101, 102=102, 103=103, 104=104, 105=105, 106=106, 107=107, 108=108, 109=109, 110=110, 111=111, 112=112, 113=113, 114=114, 115=115, 116=116, 117=117, 118=118, 119=119, 120=120, 121=121, 122=122, 123=123, 124=124, 125=125, 126=126, 127=127, 128=128, 129=129, 130=130, 131=131, 132=132, 133=133, 134=134, 135=135, 136=136, 137=137, 138=138, 139=139, 140=140, 141=141, 142=142, 143=143, 144=144, 145=145, 146=146, 147=147, 148=148, 149=149, 150=150, 151=151, 152=152, 153=153, 154=154, 155=155, 156=156, 157=157, 158=158, 159=159, 160=160, 161=161, 162=162, 163=163, 164=164, 165=165, 166=166, 167=167, 168=168, 169=169, 170=170, 171=171, 172=172, 173=173, 174=174, 175=175, 176=176, 177=177, 178=178, 179=179, 180=180, 181=181, 182=182, 183=183, 184=184, 185=185, 186=186, 187=187, 188=188, 189=189, 190=190, 191=191, 192=192, 193=193, 194=194, 195=195, 196=196, 197=197, 198=198, 199=199, 200=200 |

## Sound

| write_idx | read_idx | bytes | item | mode | values |
|---|---|---|---|---|---|
| 101 | 101 | 1 | Volume | Expert/Basic | 0=Vol Level: 0, 1=Vol Level: 1, 2=Vol Level: 2, 3=Vol Level: 3, 4=Vol Level: 4, 5=Vol Level: 5, 6=Vol Level: 6, 7=Vol Level: 7, 8=Vol Level: 8 |
| 13 | 13 | 1 | Voice | Expert/Basic | 0=Off, 1=On |
| 14 | 14 | 1 | Ka Frequency Voice | Expert/Basic | 0=Off, 1=On |
| 69 | 69 | 1 | X Band Tone | Expert | 0=Tone: 1, 1=Tone: 2, 2=Tone: 3, 3=Tone: 4, 4=Tone: 5, 5=Tone: 6, 6=Tone: 7, 7=Tone: 8, 8=Tone: 9, 9=Tone: 10, 10=Tone: 11, 11=Tone: 12 |
| 70 | 70 | 1 | K Band Tone | Expert | 0=Tone: 1, 1=Tone: 2, 2=Tone: 3, 3=Tone: 4, 4=Tone: 5, 5=Tone: 6, 6=Tone: 7, 7=Tone: 8, 8=Tone: 9, 9=Tone: 10, 10=Tone: 11, 11=Tone: 12 |
| 71 | 71 | 1 | K Bogey Tone | Expert | 0=Tone: 1, 1=Tone: 2, 2=Tone: 3, 3=Tone: 4, 4=Tone: 5, 5=Off |
| 103 | 103 | 1 | K Bogey Level | Expert | 0=Level: 1, 1=Level: 2, 2=Level: 3, 3=Level: 4, 4=Level: 5, 5=Level: 6, 6=Level: 7, 7=Level: 8 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Level: 1', 'Level: 2', 'Level: 3', 'Level: 4', 'Level: 5'] |
| 72 | 72 | 1 | MRCD Band Tone | Expert | 0=Tone: 1, 1=Tone: 2, 2=Tone: 3, 3=Tone: 4, 4=Tone: 5, 5=Tone: 6, 6=Tone: 7, 7=Tone: 8, 8=Tone: 9, 9=Tone: 10, 10=Tone: 11, 11=Tone: 12 |
| 73 | 73 | 1 | Gatso Band Tone | Expert | 0=Tone: 1, 1=Tone: 2, 2=Tone: 3, 3=Tone: 4, 4=Tone: 5, 5=Tone: 6, 6=Tone: 7, 7=Tone: 8, 8=Tone: 9, 9=Tone: 10, 10=Tone: 11, 11=Tone: 12 |
| 74 | 74 | 1 | Ka Band Tone | Expert | 0=Tone: 1, 1=Tone: 2, 2=Tone: 3, 3=Tone: 4, 4=Tone: 5, 5=Tone: 6, 6=Tone: 7, 7=Tone: 8, 8=Tone: 9, 9=Tone: 10, 10=Tone: 11, 11=Tone: 12 |
| 75 | 75 | 1 | Ka Bogey Tone | Expert | 0=Tone: 1, 1=Tone: 2, 2=Tone: 3, 3=Tone: 4, 4=Tone: 5, 5=Off |
| 76 | 76 | 1 | Laser Tone | Expert | 0=Tone: 1, 1=Tone: 2, 2=Tone: 3, 3=Tone: 4, 4=Tone: 5, 5=Tone: 6, 6=Tone: 7, 7=Tone: 8, 8=Tone: 9, 9=Tone: 10, 10=Tone: 11, 11=Tone: 12 |
| 176 | 192 | 1 | Laser Rx Mode Tone | Expert | 0=Tone: 1, 1=Tone: 2, 2=Tone: 3, 3=Tone: 4, 4=Tone: 5, 5=Tone: 6, 6=Tone: 7, 7=Tone: 8, 8=Tone: 9, 9=Tone: 10, 10=Tone: 11, 11=Tone: 12 |
| 180 | 196 | 1 | Auto Mute Alert Level | Expert/Basic | 0=Off, 1=Level: 1, 2=Level: 2, 3=Level: 3, 4=Level: 4, 5=Level: 5, 6=Level: 6, 7=Level: 7, 8=Level: 8 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Off', 'Level: 1', 'Level: 2', 'Level: 3', 'Level: 4', 'Level: 5'] |
| 78 | 78 | 1 | Auto Mute Volume | Expert/Basic | 0=VolLevel: 0, 1=VolLevel: 1, 2=VolLevel: 2, 3=VolLevel: 3, 4=VolLevel: 4, 5=VolLevel: 5, 6=VolLevel: 6, 7=VolLevel: 7 |
| 181 | 197 | 1 | Alert Temporary Volume | Expert | 0=Off, 1=On |
| 89 | 89 | 1 | Quiet Ride Beep Volume | Expert/Basic | 0=VolLevel: 0, 1=VolLevel: 1, 2=VolLevel: 2, 3=VolLevel: 3, 4=VolLevel: 4, 5=VolLevel: 5, 6=VolLevel: 6, 7=VolLevel: 7, 8=VolLevel: 8 |
| 104 | 104 | 1 | External Keypad Controller | Expert/Basic | 0=Off, 1=On |
| 105 | 105 | 1 | K Band1 On/Off | Expert/Basic | 0=Off, 1=On |
| 106 | 106 | 1 | K Band2 On/Off | Expert/Basic | 0=Off, 1=On |
| 107 | 107 | 1 | GPS Connection Voice Option | Expert | 0=Off, 1=Tone, 2=Voice |
| 108 | 108 | 1 | Speed Camera Beep | Expert/Basic | 0=Off, 1=On |
| 109 | 109 | 1 | Speed Camera Quiet Ride | Expert/Basic | 0=Off, 1=1, 2=2, 3=3, 4=4, 5=5, 6=6, 7=7, 8=8, 9=9, 10=10, 11=11, 12=12, 13=13, 14=14, 15=15, 16=16, 17=17, 18=18, 19=19, 20=20, 21=21, 22=22, 23=23, 24=24, 25=25, 26=26, 27=27, 28=28, 29=29, 30=30, 31=31, 32=32, 33=33, 34=34, 35=35, 36=36, 37=37, 38=38, 39=39, 40=40, 41=41, 42=42, 43=43, 44=44, 45=45, 46=46, 47=47, 48=48, 49=49, 50=50, 51=51, 52=52, 53=53, 54=54, 55=55, 56=56, 57=57, 58=58, 59=59, 60=60, 61=61, 62=62, 63=63, 64=64, 65=65, 66=66, 67=67, 68=68, 69=69, 70=70, 71=71, 72=72, 73=73, 74=74, 75=75, 76=76, 77=77, 78=78, 79=79, 80=80, 81=81, 82=82, 83=83, 84=84, 85=85, 86=86, 87=87, 88=88, 89=89, 90=90, 91=91, 92=92, 93=93, 94=94, 95=95, 96=96, 97=97, 98=98, 99=99, 100=100, 101=101, 102=102, 103=103, 104=104, 105=105, 106=106, 107=107, 108=108, 109=109, 110=110, 111=111, 112=112, 113=113, 114=114, 115=115, 116=116, 117=117, 118=118, 119=119, 120=120, 121=121, 122=122, 123=123, 124=124, 125=125, 126=126, 127=127, 128=128, 129=129, 130=130, 131=131, 132=132, 133=133, 134=134, 135=135, 136=136, 137=137, 138=138, 139=139, 140=140, 141=141, 142=142, 143=143, 144=144, 145=145, 146=146, 147=147, 148=148, 149=149, 150=150, 151=151, 152=152, 153=153, 154=154, 155=155, 156=156, 157=157, 158=158, 159=159, 160=160, 161=161, 162=162, 163=163, 164=164, 165=165, 166=166, 167=167, 168=168, 169=169, 170=170, 171=171, 172=172, 173=173, 174=174, 175=175, 176=176, 177=177, 178=178, 179=179, 180=180, 181=181, 182=182, 183=183, 184=184, 185=185, 186=186, 187=187, 188=188, 189=189, 190=190, 191=191, 192=192, 193=193, 194=194, 195=195, 196=196, 197=197, 198=198, 199=199, 200=200 |
| 110 | 110 | 1 | Red Light Camera Alarm | Expert/Basic | 0=Off, 1=On |
| 111 | 111 | 1 | Speed Green Camera Alarm | Expert/Basic | 0=Off, 1=On |
| 112 | 112 | 1 | Speed Green Camera Beep | Expert/Basic | 0=Off, 1=On |
| 113 | 113 | 1 | Bus Lane Camera Alarm | Expert/Basic | 0=Off, 1=On |
| 114 | 114 | 1 | Laser Location Alarm | Expert/Basic | 0=Off, 1=On |
| 115 | 115 | 1 | Laser Location Beep | Expert/Basic | 0=Off, 1=On |
| 116 | 116 | 1 | Average Speed Camera | Expert/Basic | 0=Off, 1=On |
| 117 | 117 | 1 | Average Speed Camera Beep Option | Expert/Basic | 0=Only Beep, 1=Lower Only Beep, 2=Only Voice, 3=Beep+Voice |

## Display

| write_idx | read_idx | bytes | item | mode | values |
|---|---|---|---|---|---|
| 52 | 52 | 1 | All Threat Display | Expert | 0=Off, 1=On |
| 53 | 53 | 1 | Background Color | Expert | 0=Blue, 1=Amber, 2=Green, 3=Pink, 4=Gray, 5=Red, 6=White, 7=Violet |
| 126 | 126 | 1 | Front Laser Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 54 | 54 | 1 | X Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 55 | 55 | 1 | K Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 56 | 56 | 1 | MRCD Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 57 | 57 | 1 | Gatso Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 58 | 58 | 1 | Ka Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 127 | 127 | 1 | Rear Laser Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 128 | 128 | 1 | Rear X Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 129 | 129 | 1 | Rear K Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 130 | 130 | 1 | Rear MRCD Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 131 | 131 | 1 | Rear Gatso Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 132 | 132 | 1 | Rear Ka Arrow Color | Expert | 0=Red, 1=Blue, 2=Green, 3=Orange, 4=Yellow, 5=White, 6=Violet |
| 59 | 59 | 1 | X Band Color | Expert | 0=Signal, 1=Red, 2=Blue, 3=Green, 4=Orange, 5=Yellow, 6=White, 7=Violet, 8=Arrow — alt values for R4,R4IL,R4EU,R4W,R4NZ: ['Signal', 'Red', 'Blue', 'Green', 'Orange', 'Yellow', 'White', 'Violet'] |
| 60 | 60 | 1 | K Band Color | Expert | 0=Signal, 1=Red, 2=Blue, 3=Green, 4=Orange, 5=Yellow, 6=White, 7=Violet, 8=Arrow — alt values for R4,R4IL,R4EU,R4W,R4NZ: ['Signal', 'Red', 'Blue', 'Green', 'Orange', 'Yellow', 'White', 'Violet'] |
| 61 | 61 | 1 | MRCD Band Color | Expert | 0=Signal, 1=Red, 2=Blue, 3=Green, 4=Orange, 5=Yellow, 6=White, 7=Violet, 8=Arrow — alt values for R4,R4IL,R4EU,R4W,R4NZ: ['Signal', 'Red', 'Blue', 'Green', 'Orange', 'Yellow', 'White', 'Violet'] |
| 62 | 62 | 1 | Gatso Band Color | Expert | 0=Signal, 1=Red, 2=Blue, 3=Green, 4=Orange, 5=Yellow, 6=White, 7=Violet, 8=Arrow — alt values for R4,R4IL,R4EU,R4W,R4NZ: ['Signal', 'Red', 'Blue', 'Green', 'Orange', 'Yellow', 'White', 'Violet'] |
| 63 | 63 | 1 | Ka Band Color | Expert | 0=Signal, 1=Red, 2=Blue, 3=Green, 4=Orange, 5=Yellow, 6=White, 7=Violet, 8=Arrow — alt values for R4,R4IL,R4EU,R4W,R4NZ: ['Signal', 'Red', 'Blue', 'Green', 'Orange', 'Yellow', 'White', 'Violet'] |
| 133 | 133 | 1 | Rear X Band Color | Expert | 0=Signal, 1=Arrow, 2=Red, 3=Blue, 4=Green, 5=Orange, 6=Yellow, 7=White, 8=Violet |
| 134 | 134 | 1 | Rear K Band Color | Expert | 0=Signal, 1=Arrow, 2=Red, 3=Blue, 4=Green, 5=Orange, 6=Yellow, 7=White, 8=Violet |
| 135 | 135 | 1 | Rear MRCD Band Color | Expert | 0=Signal, 1=Arrow, 2=Red, 3=Blue, 4=Green, 5=Orange, 6=Yellow, 7=White, 8=Violet |
| 136 | 136 | 1 | Rear Gatso Band Color | Expert | 0=Signal, 1=Arrow, 2=Red, 3=Blue, 4=Green, 5=Orange, 6=Yellow, 7=White, 8=Violet |
| 137 | 137 | 1 | Rear Ka Band Color | Expert | 0=Signal, 1=Arrow, 2=Red, 3=Blue, 4=Green, 5=Orange, 6=Yellow, 7=White, 8=Violet |
| 182 | 198 | 1 | Direction Bar Mode | Expert | 0=Off, 1=On |
| 183 | 199 | 1 | Front Direction Bar Color  | Expert | 0=Blue, 1=Amber, 2=Green, 3=Pink, 4=Gray, 5=Red, 6=White, 7=Violet |
| 184 | 200 | 1 | Side Direction Bar Color | Expert | 0=Blue, 1=Amber, 2=Green, 3=Pink, 4=Gray, 5=Red, 6=White, 7=Violet |
| 185 | 201 | 1 | Rear Direction Bar Color | Expert | 0=Blue, 1=Amber, 2=Green, 3=Pink, 4=Gray, 5=Red, 6=White, 7=Violet |
| 64 | 64 | 1 | Display Mode | Expert/Basic | 0=Scan Display, 1=Mode Display, 2=Time Display |
| 65 | 65 | 1 | Scan Icon | Expert/Basic | 0=Off, 1=On |
| 66 | 66 | 1 | Left Display | Expert/Basic | 0=Speed, 1=Speed + Compass, 2=Compass, 3=Voltage, 4=Altitude |
| 67 | 67 | 1 | Alert Display Mode | Expert/Basic | 0=Alert Display #1, 1=Alert Display #2, 2=Alert Display #3 — alt values for R4,R4IL,R4EU,R4W,R4NZ,R9,R9W: ['Alert Display #1', 'Alert Display #2'] |
| 173 | 189 | 1 | LED Initial Mode | Expert/Basic | 0=Off, 1=On |
| 80 | 80 | 1 | Dark Mode | Expert | 0=Dimmer, 1=Dim, 2=Bright |
| 81 | 81 | 1 | Auto Dim Mode | Expert | 0=Sensor, 1=Time |
| 82 | 82 | 1 | Bright Time Set | Expert | 0=5: 30AM, 1=5: 45AM, 2=6: 00AM, 3=6: 15AM, 4=6: 30AM, 5=6: 45AM, 6=7: 00AM, 7=7: 15AM, 8=7: 30AM |
| 83 | 83 | 1 | Bright Brightness Set | Expert | 0=Dimmer, 1=Dim, 2=Bright |
| 84 | 84 | 1 | Dim Time Set | Expert | 0=5: 00PM, 1=5: 15PM, 2=5: 30PM, 3=5: 45PM, 4=6: 00PM, 5=6: 15PM, 6=6: 30PM, 7=6: 45PM, 8=7: 00PM, 9=7: 15PM, 10=7: 30PM, 11=7: 45PM, 12=8: 00PM |
| 85 | 85 | 1 | Dim Brightness Set | Expert | 0=Off, 1=Dark, 2=Dimmer, 3=Dim, 4=Bright |
| 102 | 102 | 1 | Dim | Expert/Basic | 0=Off, 1=Dark, 2=Dimmer, 3=Dim, 4=Bright, 5=Auto |

## Reset

| write_idx | read_idx | bytes | item | mode | values |
|---|---|---|---|---|---|
| 96 | 96 | 1 | Factory Reset? | Expert/Basic | 0=Yes |
| 97 | 97 | 1 | Delete All Mute Memory? | Expert/Basic | 0=Yes |
| 98 | 98 | 1 | Delete All Auto Mute Memory? | Expert/Basic | 0=Yes |
| 99 | 99 | 1 | Delete All User Mark Point? | Expert/Basic | 0=Yes |

## Not in any menu category

| write_idx | read_idx | bytes | item | mode | values |
|---|---|---|---|---|---|
| 0 | 0 | 1 | Basic/Expert Mode | Expert/Basic | 0=Basic, 1=Expert |
| 200 | 216 | 1 | Ka Block1 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Max, 3=Mute, 4=-P, 5=Level 0.5, 6=Level 1.0, 7=Level 1.5, 8=Level 2.0, 9=Level 2.5, 10=Level 3.0, 11=Level 3.5, 12=Level 4.0, 13=Level 4.5, 14=Level 5.0, 15=Level 5.5, 16=Level 6.0, 17=Level 6.5, 18=Level 7.0, 19=Level 7.5, 20=Level 8.0 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Off', 'Weak', 'Max', 'Mute', '-P', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5', 'Level 4.0', 'Level 4.5', 'Level 5.0'] |
| 201 | 217 | 1 | Ka Block1 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 202 | 218 | 2 | Ka Block1 Filter Minimum Frequency | Expert | MHz, range 33.399–35.701 GHz |
| 203 | 220 | 2 | Ka Block1 Filter Maximum Frequency | Expert | MHz, range 33.399–35.701 GHz |
| 204 | 222 | 1 | Ka Block2 Filter Operate Mode | Expert | 0=Off, 1=Weak, 2=Max, 3=Mute, 4=-P, 5=Level 0.5, 6=Level 1.0, 7=Level 1.5, 8=Level 2.0, 9=Level 2.5, 10=Level 3.0, 11=Level 3.5, 12=Level 4.0, 13=Level 4.5, 14=Level 5.0, 15=Level 5.5, 16=Level 6.0, 17=Level 6.5, 18=Level 7.0, 19=Level 7.5, 20=Level 8.0 — alt values for R4,R4EU,R4W,R4NZ,R9,R9W: ['Off', 'Weak', 'Max', 'Mute', '-P', 'Level 0.5', 'Level 1.0', 'Level 1.5', 'Level 2.0', 'Level 2.5', 'Level 3.0', 'Level 3.5', 'Level 4.0', 'Level 4.5', 'Level 5.0'] |
| 205 | 223 | 1 | Ka Block2 Filter Direction | Expert | 0=Front, 1=Rear, 2=Side |
| 206 | 224 | 2 | Ka Block2 Filter Minimum Frequency | Expert | MHz, range 33.399–35.701 GHz |
| 207 | 226 | 2 | Ka Block2 Filter Maximum Frequency | Expert | MHz, range 33.399–35.701 GHz |
