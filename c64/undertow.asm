; Undertow. Original gameplay music for Dave Footitt's Mountain Panic.
; PSID init and frame update. Foreground, clobbers A/X/Y and flags.
; No scratch ZP or nested calls. See sound.asm:notereq for cue assignments.
.driftInit
LDA #0
LDX #24
.driftClear
STA sidFreq,X
DEX
BPL driftClear
STA driftStep
STA driftTick
STA cueLength
STA cueLength+2
STA cueLength+4
LDA #15
STA $d418
RTS

; Called before sound so new requests always win. An active cue owns
; its oscillator through gate-off. Rejoin on the next articulated note.
.driftPlay
{
LDX driftStep
LDA driftTick
BEQ onset
CMP #14
BNE advance
INX
CPX #144
BCC release
LDX #0
.release
LDA cueLength
BNE upper
LDA tide,X
CMP #255
BEQ upper
LDA #$10
STA sidControl
.upper
LDA cueLength+4
BNE advance
LDA beacon,X
CMP #255
BEQ advance
LDA #$40
STA sidControl+14
JMP advance
.onset
LDA cueLength
BNE bell
LDY tide,X
BEQ bell
BMI bell
LDA driftPitchLo,Y
STA sidFreq
LDA driftPitchHi,Y
STA sidFreq+1
LDA #$67
STA sidAttack
LDA #$68
STA sidSustain
LDA #$11
STA sidControl
.bell
LDA cueLength+4
BNE advance
LDY beacon,X
BEQ advance
BMI advance
LDA driftPitchLo,Y
STA sidFreq+14
LDA driftPitchHi,Y
STA sidFreq+15
LDA #2
STA sidWidth+14
LDA #$35
STA sidAttack+14
LDA #$19
STA sidSustain+14
LDA #$41
STA sidControl+14
.advance
INC driftTick
LDA driftTick
CMP #17
BCC done
LDA #0
STA driftTick
INC driftStep
LDA driftStep
CMP #144
BCC done
LDA #0
STA driftStep
.done
RTS
}
.driftTick EQUB 0
.driftStep EQUB 0
.cueLength SKIP 6
