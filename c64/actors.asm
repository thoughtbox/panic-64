; Mountain Panic. Original BBC Micro game by Dave Footitt.
; Normal rooms use channels 0-1 for parka detail, 2-3 for the body,
; 4-5 for enemies. In room 45 use the complete base art on 0-1 so the
; Shoggoth has four channels. 6 is for items or ice, 7 for the hook.
; A = frame pointer, X = channel, Y = accent. Logical sx,sy include BBC HUD.
.sprite
STA $47f8,X
TYA
STA $d027,X
LDA bits,X
ORA visible
STA visible
TXA
ASL A
TAY
LDA sx
ASL A
CLC
ADC #24
STA $d000,Y
BCC xLow
LDA highX
ORA bits,X
STA highX
.xLow
LDA sy
CLC
ADC #18
STA $d001,Y
INX
RTS
.pair
STA frame
STY accent
JSR sprite
CLC
LDA sx
ADC #12
STA sx
LDA frame
CLC
ADC #1
LDY accent
JMP sprite
.actors
LDA #0
STA visible
STA highX
LDA playerPosX
STA sx
LDA playerPosY
STA sy
LDY #3
LDA playerHPLoss
BEQ normalSuit
LDY #10
.normalSuit
; Reload frame after selecting the damage colour.
STY accent
LDA playerFlags
AND #1
EOR #1
ASL A
STA temp
LDA playerState
LSR A
TAX
LDA playerAnimDrawTable,X
CPX #4
BCS fixed
CLC
ADC animFlag
.fixed
ASL A
ASL A
ORA #32
ORA temp
; Pointers 32-59 hold the base art and 82-109 the registration masks.
LDX #0
LDY playerScreen
CPY #45
BEQ body
PHA
LDY accent
STY temp
CLC
ADC #50
LDY #8
JSR pair
LDA playerPosX
STA sx
LDA temp
STA accent
PLA
.body
LDY accent
JSR pair
LDA screenDarkFlag
BEQ lit
JMP finishActors
.lit
LDA playerScreen
CMP #45
BNE normalEnemies
LDA shogState
CMP #4
BNE alive
JMP icicle
.alive
LDA shogX
STA sx
LDA shogY
STA sy
LDY #13
LDA shogState
CMP #1
BEQ bossColour
LDY #10
.bossColour
STY accent
LDX #2
.bossPart
TXA
CLC
ADC #68
LDY accent
CPY #13
BNE tint
CPX #2
BEQ outer
CPX #5
BNE tint
.outer
LDY #5
.tint
JSR sprite
LDA sx
CLC
ADC #12
STA sx
CPX #6
BNE bossPart
JMP icicle
.normalEnemies
LDA #0
STA actor
.alien
LDX actor
CPX numAliens
BCS pickup
LDA alienPointerTable,X
STA ptr
LDY #0
STY ptr+1
LDA (ptr),Y
CLC
ADC #2
STA sx
INY
LDA (ptr),Y
STA sy
INY
LDA (ptr),Y
AND #16
LSR A
LSR A
LSR A
LSR A
STA temp
LDY #6
LDA (ptr),Y
TAY
CLC
ADC #60
ORA temp
PHA
TXA
CLC
ADC #4
TAX
LDA alienColours,Y
TAY
PLA
JSR sprite
INC actor
JMP alien
.pickup
LDA itemTile
CMP #255
BEQ icicle
LDA itemX
STA sx
LDA itemY
STA sy
LDA itemID
LSR A
LSR A
LSR A
LSR A
LSR A
TAX
LDY itemColours,X
CLC
ADC #74
LDX #6
JSR sprite
.icicle
LDA icicleDropFlag
BEQ hook
LDA icicleDropX
STA sx
LDA icicleDropY
STA sy
LDX #6
LDY #3
LDA #81
JSR sprite
.hook
LDA ropeState
BEQ finishActors
LDA ropePosX
SEC
SBC #4
STA sx
LDA ropePosY
SEC
SBC #6
STA sy
LDX #7
LDY #7
LDA #74
JSR sprite
.finishActors
LDA highX
STA $d010
LDA visible
STA $d015
RTS
.alienColours EQUB 8,0,8,0,13,0,13,0,3
.itemColours EQUB 7,10,7,2,14,7,13

; Map BBC notereq channels to SID voices. X preserved for game-over wait.
.sound
{
TXA
PHA
LDX #4
.loop
LDY offsets,X
LDA notereq+1,X
BEQ decay
STA ptr+1
LDA notereq,X
STA ptr
LDA #0
STA notereq+1,X
STA $d404,Y
STY temp
LDY #0
LDA (ptr),Y
TAY
LDA freqLo,Y
STA src
LDA freqHi,Y
STA src+1
LDY #2
LDA (ptr),Y
TAY
LDA duration,Y
STA length,X
LDA waveform,Y
STA wave,X
LDY temp
LDA src
STA $d400,Y
LDA src+1
STA $d401,Y
LDA #$08
STA $d403,Y
LDA #$03
STA $d405,Y
LDA #$a6
STA $d406,Y
LDA wave,X
ORA #1
STA $d404,Y
JMP next
.decay
LDA length,X
BEQ next
DEC length,X
BNE next
LDA wave,X
STA $d404,Y
.next
DEX
DEX
BPL loop
PLA
TAX
RTS
.offsets EQUB 0,0,7,0,14
.length SKIP 6
.wave SKIP 6
.duration EQUB 0,8,6,2,3,5,48
.waveform EQUB 0,32,16,128,64,32,16
}
