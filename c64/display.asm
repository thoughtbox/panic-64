; Mountain Panic. Original BBC Micro game by Dave Footitt.
; VIC-II multicolour bitmap. Tile index A -> two rows of four cells.
.clear
{
LDA #$2b
STA $d011
LDA #0
STA $d015
LDX #$60
STX wipe+2
LDX #32
LDY #0
.wipe
STA $6000,Y
INY
BNE wipe
INC wipe+2
DEX
BNE wipe
.loop
LDA #$6b
STA $4400,Y
STA $4500,Y
STA $4600,Y
STA $4700,Y
LDA #1
STA $d800,Y
STA $d900,Y
STA $da00,Y
STA $db00,Y
INY
BNE loop
RTS
}
.show
LDA #$3b
STA $d011
RTS
.paintRoom
{
JSR clear
LDA #0
STA shownSigns
STA flakeActiveList
STA dynTextFrames
LDA #255
STA lastHP
STA lastSigns
STA lastLabel
STA lastDrawnPlayerItem
LDX #0
LDA effects
AND #$60
BEQ set
LDX #3
CMP #32
BEQ set
LDX #6
.set
STX palette
LDA #0
.loop
JSR redrawTile
LDA cell
CLC
ADC #1
CMP #96
BCC loop
; Sidebar in the remaining eight columns.
JSR panel
LDA #27
LDY #2
JSR side
LDA #28
LDY #10
JSR side
LDA #29
LDY #15
JSR side
LDA #30
LDY #20
JSR side
LDA playerScreen
LDX #0
.count
CMP #10
BCC digits
SBC #10
INX
BNE count
.digits
PHA
TXA
CLC
ADC #27
LDX #35
LDY #21
JSR single
PLA
CLC
ADC #27
LDX #36
LDY #21
JSR single
JSR hud
JMP show
}
.redrawTile
{
STA cell
TAX
LDA tileData,X
BMI empty
CMP #8
BCS extra
LDY currentTileBank
BEQ check
CLC
ADC #8
BNE check
.extra
CLC
ADC #8
.check
LDY screenDarkFlag
BNE empty
ASL A
STA temp
LDA collData,X
AND #32
BEQ straight
INC temp
.straight
LDY temp
JMP copy
.empty
LDY #40
LDA effects
AND #16
BEQ copy
LDA currentTileBank
BNE copy
CPX #32
BCC copy
CPX #88
BCS copy
TXA
CLC
ADC #9
TAY
.copy
LDA tileLo,Y
STA src
LDA tileHi,Y
STA src+1
LDA bitmapLo,X
STA dest
LDA bitmapHi,X
STA dest+1
LDA screenLo,X
STA attr
STA ink
LDA screenHi,X
STA attr+1
CLC
ADC #$94
STA ink+1
LDY #31
.top
LDA (src),Y
STA (dest),Y
DEY
BPL top
CLC
LDA dest
ADC #32
STA dest
INC dest+1
BCC lower
INC dest+1
.lower
LDY #63
.bottom
LDA (src),Y
STA (dest),Y
DEY
CPY #31
BNE bottom
LDX #7
.colours
TXA
CLC
ADC #64
TAY
LDA (src),Y
CMP #$f0
BCC normal
; Low nibble selects masonry, carvings or spikes. Recolour all three
; inks together without affecting ice, bone, sprite or panel colours.
AND #15
CLC
ADC palette
TAY
LDA themes,Y
STA temp
LDA highlights,Y
LDY offsets,X
STA (ink),Y
LDA temp
STA (attr),Y
JMP nextColour
.normal
LDY offsets,X
STA (attr),Y
TXA
CLC
ADC #72
TAY
LDA (src),Y
LDY offsets,X
STA (ink),Y
.nextColour
DEX
BPL colours
RTS
.offsets
EQUB 0,1,2,3,40,41,42,43
; Cave, abyss and catacomb ramps.
.themes EQUB $b5,$5d,$58, $92,$28,$28, $64,$4a,$4a
.highlights EQUB 13,1,7, 8,7,7, 10,1,7
}
; A label number, Y character row, X left column for text.
.centre
TAX
LDA padding,X
STA pen
TXA
LDX pen
JMP text
.side
LDX #33
.text
JSR position
TAX
LDA stringsLo,X
STA str
LDA stringsHi,X
STA str+1
LDX #0
.nextChar
TXA
TAY
LDA (str),Y
CMP #255
BEQ textOut
JSR glyph
INX
BNE nextChar
.textOut
RTS
.position
PHA
LDA rowHi,Y
STA dest+1
TXA
ASL A
ASL A
ASL A
BCC low
INC dest+1
.low
CLC
ADC rowLo,Y
STA dest
BCC posReady
INC dest+1
.posReady
PLA
RTS
.single
JSR position
.glyph
STX pen
TAX
LDA glyphLo,X
STA src
LDA glyphHi,X
STA src+1
LDY #7
.letter
LDA (src),Y
STA (dest),Y
DEY
BPL letter
CLC
LDA dest
ADC #8
STA dest
BCC same
INC dest+1
.same
LDX pen
RTS
.drawItem
; Original inventory notifications are coalesced by hud once per tick.
RTS
.hud
{
LDA dynTextFrames
BEQ normal
DEC dynTextFrames
LDA dynTextString
JMP check
.normal
LDA location
.check
CMP lastLabel
BEQ hp
STA lastLabel
LDA #0
LDX #0
.wipe
STA $7e00,X
INX
BNE wipe
LDA lastLabel
LDX #2
LDY #24
JSR text
.hp
LDA playerEnergy
CMP lastHP
BEQ item
STA lastHP
LDX #0
LDY #0
.bar
LDA #0
CPX playerEnergy
BCS set
LDA #$fc
.set
STA $64c8,Y
AND #$a8
STA $64c9,Y
LSR A
STA $64ca,Y
INY
INY
INY
INY
INX
CPX #14
BNE bar
; Wrap into second row.
LDX #14
LDY #0
.more
LDA #0
CPX playerEnergy
BCS next
LDA #$fc
.next
STA $6608,Y
AND #$a8
STA $6609,Y
LSR A
STA $660a,Y
INY
INY
INY
INY
INX
CPX #28
BNE more
.item
LDA playerUsingItem
CMP lastDrawnPlayerItem
BEQ signs
STA lastDrawnPlayerItem
LSR A
LSR A
LSR A
LSR A
LSR A
TAX
LDA itemNames,X
PHA
LDA #0
LDX #55
.blank
STA $6ec8,X
DEX
BPL blank
PLA
LDY #11
JSR side
.signs
LDA playerInventory
CMP lastSigns
BEQ eyes
STA lastSigns
LDX #0
.mark
LDA #0
ASL lastSigns
BCC skip
LDA #$30
.skip
STA $7511,X
STA $7515,X
BEQ hollow
LDA #$fc
.hollow
STA $7512,X
STA $7514,X
AND #$cc
STA $7513,X
TXA
CLC
ADC #8
TAX
CPX #32
BNE mark
LDA playerInventory
STA lastSigns
.eyes
LDA effects
BPL done
LDA playerGems
AND #4
BEQ blue
LDA #$3c
STA $789b
STA $789c
LDA #2
STA $db13
.blue
LDA playerGems
AND #8
BEQ done
LDA #$3c
STA $78a3
STA $78a4
LDA #14
STA $db14
.done
RTS
.itemNames
EQUB 80,78,18,26,79,21
}
; Rope segments stay in bitmap RAM until fastEraseRope restores the tiles.
.ropeDot
LDA ropePosX
STA sx
LDA ropePosY
STA sy
JSR pixelAddress
LDA (dest),Y
ORA masks,X
STA (dest),Y
RTS
.masks EQUB 192,48,12,3
.pixelAddress
LDA sy
SEC
SBC #32
LSR A
LSR A
LSR A
TAX
LDA rowHi,X
STA dest+1
LDA sx
AND #$fc
ASL A
CLC
ADC rowLo,X
STA dest
BCC pixelLow
INC dest+1
.pixelLow
LDA sy
AND #7
TAY
LDA sx
AND #3
TAX
RTS
.snow
{
LDA effects
AND #16
BNE active
RTS
.active
LDX #0
.loop
STX actor
LDA flakeHi,X
BEQ advance
STA dest+1
LDA flakeLo,X
STA dest
LDA #0
STA flakeHi,X
TAY
LDA (dest),Y
CMP snowMask,X
BNE advance
LDA #0
STA (dest),Y
.advance
LDA flakeY,X
CMP #32
BCS fall
LDA initialY,X
.fall
CLC
ADC #1
CMP #208
BCC save
LDA #32
.save
STA flakeY,X
STA sy
CMP snowWindow+1
BCC skip
CMP snowWindow+3
BCS skip
LSR A
LSR A
LSR A
AND #7
TAY
LDA drift,Y
CLC
ADC initialX,X
STA sx
CMP snowWindow
BCC skip
CMP snowWindow+2
BCS skip
JSR pixelAddress
LDA (dest),Y
BNE skip
LDA masks,X
STA (dest),Y
LDX actor
STA snowMask,X
TYA
CLC
ADC dest
STA flakeLo,X
LDA dest+1
ADC #0
STA flakeHi,X
.skip
LDX actor
INX
CPX #10
BNE loop
RTS
.drift EQUB 1,3,5,6,5,3,1,0
.initialX EQUB 4,16,28,40,52,64,76,88,100,112
.initialY EQUB 98,174,67,124,39,201,145,102,47,84
.snowMask SKIP 10
}
; Antarctic survey panel. All writes stay inside columns 32-39.
.panel
{
LDX #0
.loop
LDA rowLo,X
STA dest
LDA rowHi,X
CLC
ADC #1
STA dest+1
LDY #7
.edge
LDA #$60
STA (dest),Y
DEY
BPL edge
TXA
AND #3
BNE next
LDY #1
LDA #$fc
STA (dest),Y
.next
INX
CPX #25
BNE loop
LDX #6
.col
LDA #3
STA $d871,X
STA $d9b1,X
STA $da79,X
STA $db41,X
LDA #$b5
STA $4499,X
STA $44c1,X
LDA #13
STA $d899,X
STA $d8c1,X
LDA #$6e
STA $44e9,X
LDA #7
STA $d9d9,X
STA $daa1,X
STA $db69,X
DEX
BPL col
; Inset horizontal rules. One 7-cell row per section.
LDX #55
.rule
LDA #$55
STA $6b02,X
STA $7142,X
STA $7782,X
TXA
SEC
SBC #8
TAX
BPL rule
LDX #55
.ice
LDA crest,X
STA $6748,X
DEX
BPL ice
RTS
.crest
EQUB 0,0,0,0,0,0,1,85
EQUB 0,0,0,0,3,14,41,85
EQUB 0,0,12,58,165,85,85,85
EQUB 48,236,170,105,85,85,85,85
EQUB 0,0,0,3,138,101,85,85
EQUB 0,0,0,48,172,90,85,85
EQUB 0,0,0,0,0,0,128,85
}
; Room 41 has four seals above the gate. In room 45 each successful
; offering leaves one visible mark beneath the boss.
.seals
{
LDA numElderSigns
CMP shownSigns
BEQ out
LDA playerScreen
CMP #41
BEQ gate
CMP #45
BNE out
LDX shownSigns
LDA bossLo,X
STA dest
LDA bossHi,X
STA dest+1
JMP stamp
.gate
LDX shownSigns
LDA gateLo,X
STA dest
LDA gateHi,X
STA dest+1
.stamp
LDY #7
.loop
LDA left,Y
STA (dest),Y
TYA
ORA #8
TAY
LDA right-8,Y
STA (dest),Y
TYA
AND #7
TAY
DEY
BPL loop
INC shownSigns
.out
RTS
.bossLo EQUB $e0,$f0,$20,$30
.bossHi EQUB $7b,$7b,$7d,$7d
.gateLo EQUB $d8,$e8,$00,$10
.gateHi EQUB $6c,$6c,$6d,$6d
.left EQUB 3,3,255,47,11,14,56,32
.right EQUB 192,192,255,248,224,176,44,8
}
