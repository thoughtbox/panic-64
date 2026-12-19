; Whiteout. Original C64 title music for Mountain Panic.
; Original BBC Micro game by Dave Footitt.
; Standalone PSID entry points. Foreground only, no ZP or nested calls.
; Init once, play once per logical frame. Both clobber A/X/Y and flags.
sidFreq = $d400
sidWidth = $d403
sidControl = $d404
sidAttack = $d405
sidSustain = $d406
.musicInit
LDA #0
LDX #24
.clearMusic
STA sidFreq,X
DEX
BPL clearMusic
STA musicStep
STA musicTick
STA musicPhase
STA leadPitch
LDA #15
STA $d418
LDA #$04
STA sidAttack
LDA #$85
STA sidSustain
LDA #$03
STA sidAttack+7
LDA #$16
STA sidSustain+7
LDA #$68
STA sidAttack+14
LDA #$ba
STA sidSustain+14
RTS

.musicPlay
{
; Sweep the two pulse widths in opposite directions.
INC musicPhase
LDA musicPhase
LSR A
LSR A
LSR A
TAX
LDA sweep,X
STA sidWidth
EOR #7
STA sidWidth+7
LDX musicStep
LDA musicTick
BEQ onset
CMP #6
BNE advance
; Two frames of release before a fresh attack. Ties keep the gate high.
INX
LDA bassLine,X
CMP #255
BEQ keepBass
LDA #$40
STA sidControl
.keepBass
LDA iceLine,X
CMP #255
BEQ keepIce
LDA #$40
STA sidControl+7
.keepIce
LDA leadLine,X
CMP #255
BEQ advance
LDA #$10
STA sidControl+14
JMP advance
.onset
LDY bassLine,X
BEQ iceNote
BMI iceNote
LDA pitchLo,Y
STA sidFreq
LDA pitchHi,Y
STA sidFreq+1
LDA #$41
STA sidControl
.iceNote
LDY iceLine,X
BEQ leadNote
BMI leadNote
LDA pitchLo,Y
STA sidFreq+7
LDA pitchHi,Y
STA sidFreq+8
LDA #$41
STA sidControl+7
.leadNote
LDY leadLine,X
BEQ advance
BMI advance
STY leadPitch
LDA #$11
STA sidControl+14
.advance
; A slow, shallow wavering tone over the mechanical pulse.
LDY leadPitch
LDA musicPhase
AND #15
TAX
LDA wobble,X
LDX #0
CMP #128
BCC positive
DEX
.positive
CLC
ADC pitchLo,Y
STA sidFreq+14
TXA
ADC pitchHi,Y
STA sidFreq+15
INC musicTick
LDA musicTick
CMP #8
BCC done
LDA #0
STA musicTick
INC musicStep
.done
RTS
}
.leadPitch EQUB 0
.wobble EQUB 0,6,11,15,16,15,11,6,0,250,245,241,240,241,245,250
.musicStep EQUB 0
.musicTick EQUB 0
.musicPhase EQUB 0
.sweep EQUB 2,2,2,3,3,3,4,4,4,5,5,5,6,6,6,6
EQUB 6,6,6,5,5,5,4,4,4,3,3,3,2,2,2,2
