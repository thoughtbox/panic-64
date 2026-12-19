; Mountain Panic. Original BBC Micro game by Dave Footitt.
; Commodore 64 conversion by Tor 'Looks Legit' Houghton.
; ZP follows memory.asm. All temporary storage belongs to the foreground.
.effects SKIP 1
.location SKIP 1
.random SKIP 1
.shownSigns SKIP 1
.phase SKIP 1
.src SKIP 2
.dest SKIP 2
.attr SKIP 2
.ink SKIP 2
.cell SKIP 1
.palette SKIP 1
.sx SKIP 1
.sy SKIP 1
.visible SKIP 1
.highX SKIP 1
.frame SKIP 1
.accent SKIP 1
.actor SKIP 1
.ptr SKIP 2
.str SKIP 2
.pen SKIP 1
.pageLine SKIP 1
.pageEnd SKIP 1
.menuIndex SKIP 1
.button SKIP 1
.tick SKIP 1
.lastHP SKIP 1
.lastSigns SKIP 1
.lastLabel SKIP 1
.temp SKIP 1
.zpEnd
ORG $0200
.collData SKIP 96
.tileData SKIP 96
.ropeTileList SKIP 24
.flakeActiveList SKIP 1
.flakeLo SKIP 10
.flakeHi SKIP 10
.flakeY SKIP 10
ORG $0801
EQUW $080b,10
EQUB $9e,50,48,54,49,0
EQUW 0
.boot
SEI
CLD
LDX #255
TXS
LDA #$7f
STA $dc0d
STA $dd0d
LDA $dc0d
LDA $dd0d
LDA #$35
STA 1
LDA #LO(nmi)
STA $fffa
LDA #HI(nmi)
STA $fffb
LDA $dd02
ORA #3
STA $dd02
LDA $dd00
AND #$fc
ORA #2
STA $dd00
LDA #$18
STA $d018
LDA #$18
STA $d016
LDA #$2b
STA $d011
LDA #0
STA $d020
STA $d021
STA $d015
STA $d017
STA $d01b
STA $d01d
STA $d01a
STA $dc02
STA $dc03
STA $dc00
LDX #24
.sidClear
STA $d400,X
DEX
BPL sidClear
LDA #15
STA $d418
LDA #255
STA $d01c
LDA #1
STA $d025
LDA #6
STA $d026
; Preserve converted BBC loading art in RAM under BASIC.
LDX #$60
LDY #$a0
JSR copyBitmap
LDA #0
STA ntscFlag
.waitLow
BIT $d011
BMI waitLow
.waitHigh
BIT $d011
BPL waitHigh
.detect
LDA $d012
CMP #20
BCS title
BIT $d011
BMI detect
INC ntscFlag
JMP title
.nmi
RTI
.ntscFlag EQUB 0
.copyBitmap
{
STX read+2
STY write+2
LDX #32
LDY #0
.read
LDA $6000,Y
.write
STA $a000,Y
INY
BNE read
INC read+2
INC write+2
DEX
BNE read
RTS
}
; Raster rendezvous once per frame. On NTSC skip one display frame in six.
.sync
{
.leave
LDA $d012
CMP #250
BEQ leave
.wait
LDA $d012
CMP #250
BNE wait
LDA ntscFlag
BEQ done
INC phase
LDA phase
CMP #6
BCC done
LDA #0
STA phase
BEQ leave
.done
RTS
}
.title
JSR mute
LDX #255
TXS
LDA #0
.clearZP
STA 0,X
DEX
CPX #1
BNE clearZP
JSR clear
LDX #$a0
LDY #$60
JSR copyBitmap
LDX #0
.titlePalette
; Last 256 cells overlap the middle block by eight. Stop at cell 759
; so the first line of credits retains its own ink.
LDA titleInks,X
STA $4400,X
LDA titleInks+256,X
STA $4500,X
LDA titleInks+504,X
STA $45f8,X
LDA titleInks+760,X
STA $d800,X
LDA titleInks+1016,X
STA $d900,X
LDA titleInks+1264,X
STA $d9f8,X
INX
BNE titlePalette
LDA #3
LDX #39
.menuInk
STA $db48,X
DEX
BPL menuInk
LDA #37
LDY #19
JSR centre
LDA #38
LDY #21
JSR centre
LDA #39
LDY #23
JSR centre
JSR show
JSR released
JSR musicInit
.menu
JSR sync
JSR musicPlay
JSR input
LDA keyFlags
AND #4
BNE launch
JSR scan
CMP #17
BEQ launch
CMP #20
BEQ credits
CMP #13
BEQ story
CMP #18
BNE menu
JMP define
.launch
JSR mute
JMP startGame
.credits
JSR mute
JSR clear
LDX #0
.creditLoop
STX menuIndex
LDA creditsList,X
LDY creditsList+1,X
JSR centre
LDX menuIndex
INX
INX
CPX #26
BNE creditLoop
JSR prompt
JMP title
.creditsList
EQUB 0,1,51,3,37,5,41,7,42,9,43,11,44,12,45,13,46,15,49,18,50,19,9,2,47,23
.story
JSR mute
LDA #52
LDX #65
JSR storyPage
LDA #65
LDX #78
JSR storyPage
JMP title
.storyPage
STA pageLine
STX pageEnd
JSR clear
LDA #4
STA menuIndex
.storyLoop
LDA pageLine
LDY menuIndex
JSR centre
INC menuIndex
INC pageLine
LDA pageLine
CMP pageEnd
BNE storyLoop
LDA #82
LDY #21
JSR centre
.prompt
JSR show
JSR released
.promptWait
JSR sync
JSR input
LDA keyFlags
AND #4
BEQ promptWait
JMP released
.define
JSR mute
LDA #0
STA menuIndex
.nextKey
JSR clear
LDA #48
LDY #9
JSR centre
LDA menuIndex
CLC
ADC #31
LDY #12
JSR centre
JSR show
JSR released
.waitKey
JSR scan
CMP #64
BCS waitKey
LDX menuIndex
STA bindings,X
INC menuIndex
CPX #5
BNE nextKey
JMP title
.mute
LDA #0
STA $d404
STA $d40b
STA $d412
RTS
.startGame
JSR released
JSR driftInit
JSR setupPlayer
LDA #$a5
STA random
LDA #5
STA animDelay
LDA #4
STA hpLossFrameDelay
LDA #1
STA playerCollFlag
STA playerScreen
JSR drawScreen
.gameLoop
JSR sync
JSR input
; panic.asm gameLoop. Preserve the alternating player / enemy cadence.
INC tick
ASL random
BCC rngDone
LDA random
EOR #$1d
STA random
.rngDone
JSR updateInventory
LDA effects
BPL noGems
JSR effectGems
.noGems
JSR updateShoggoth
LDA #0
STA redrawPlayerFlag
LDA unused1
BEQ enemies
JSR updatePlayer
JMP common
.enemies
JSR updateEnemies
.common
LDA unused1
EOR #255
STA unused1
JSR updateRope
JSR updateHPAndSan
JSR driftPlay
JSR sound
JSR actors
JSR seals
JSR snow
JSR hud
LDA playerEnergy
BNE gameLoop
; Silence only the score during the game-over wait.
LDA cueLength
BNE keepLow
STA sidControl
.keepLow
LDA cueLength+4
BNE keepHigh
STA sidControl+14
.keepHigh
; Opaque banner so the game-over message survives bright cave tiles.
LDA #0
STA $d015
LDX #31
.banner
LDA #1
STA $d9e0,X
DEX
BPL banner
LDA #22
LDY #12
JSR centre
LDX #200
.over
JSR sync
JSR sound
DEX
BNE over
JMP title
.victory
LDX #255
TXS
LDA #49
STA playerScreen
JSR drawScreen
JSR mute
LDA #25
LDY #5
JSR centre
LDA #24
LDY #7
JSR centre
LDA #47
LDY #9
JSR centre
JSR prompt
JMP title

; CIA1. Only the selected PA column drives low, avoiding output contention.
; The DDR returns to inputs between reads. Matrix codes = column * 8 + row.
.bindings
EQUB 10,18,9,13,60,33
.keyBits
EQUB 1,2,8,16,4,32
.bits
EQUB 1,2,4,8,16,32,64,128
.readKey
{
TAY
AND #7
TAX
TYA
LSR A
LSR A
LSR A
TAY
LDA bits,Y
STA $dc02
LDA $dc01
AND bits,X
LDX #0
STX $dc02
CMP #0
RTS
}
.scan
LDA #0
.scanLoop
STA button
JSR readKey
BEQ found
INC button
LDA button
CMP #64
BCC scanLoop
.found
LDA button
RTS
.released
JSR scan
CMP #64
BCC released
LDA $dc00
AND #16
BEQ released
RTS
.input
{
LDA #0
STA $dc00
STA keyFlags
LDA $dc00
EOR #255
STA temp
LDX #5
.loop
STX button
LDA bindings,X
JSR readKey
LDX button
CMP #0
BNE next
LDA keyFlags
ORA keyBits,X
STA keyFlags
.next
DEX
BPL loop
LDX #3
.joy
LDA temp
AND bits,X
BEQ skip
LDA keyFlags
ORA joyBits,X
STA keyFlags
.skip
DEX
BPL joy
LDA temp
AND #16
BEQ done
LDA keyFlags
ORA #4
STA keyFlags
.done
RTS
.joyBits
EQUB 8,16,1,2
}
