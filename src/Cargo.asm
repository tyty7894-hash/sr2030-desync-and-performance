; Authored logic only. Build 12.1.1376, private EscortTrial on Windows x64.
; Assemble with NASM -f bin -DRECORD=0 or -DRECORD=1.
bits 64
default rel
%if RECORD
org 0x2382c70
image equ $$ - 0x2382c70
%else
org 0x2378700
image equ $$ - 0x2378700
%endif
%define GAME(x) (image + x)
%define LOCAL(x) (image + 0x2388000 + x)
; The local builder supplies the original eight bytes here. They load
; this tile-list candidate into RAX. Its successor is already saved.
times 8 db 0xcc
cmp byte [rel GAME(0xf39674)],0         ; multiplayer only
je normal
test byte [rax+0x1cc],1               ; still in live reserve
jz normal
test byte [rax+0x179],4               ; deployment preview pending (+178 bit 10)
jz normal
test byte [rax+0x214],1               ; local preview marked active
jnz normal
cmp byte [rax+0x224],1                ; land (0) or air (1)
ja normal
cmp word [rax+0x1c],0                 ; design present
je normal
test dword [rax+0xf4],0x4000a820      ; exclude spies, missiles, facilities, retired and invalid
jnz normal
%if RECORD
; Store only a local session count and the last unit ID. No game stores.
mov rax,[gs:0x30]
cmp rax,[rel LOCAL(8)]
jne next
mov rax,[rsp+0x44088]
mov eax,[rax+0x18]
mov [rel LOCAL(284)],eax
inc dword [rel LOCAL(280)]
%endif
next:
jmp near GAME(0xaccf6c)               ; original advance to the saved successor
normal:
jmp near GAME(0xaccfac)               ; original next instruction sets arithmetic flags
%if RECORD
; Two previously zero fields at end of event 29, local only. Original game
; data and all fields used for paired simulation comparison are unchanged.
%macro AUXILIARY 1
mov eax,[rel LOCAL(280)]
or eax,0xc3000000
mov [r11+24],eax
mov eax,[rel LOCAL(284)]
mov [r11+28],eax
xor eax,eax
jmp near GAME(%1)
%endmacro
times 0x90-($-$$) db 0
AUXILIARY 0x237a911
times 0xc0-($-$$) db 0
AUXILIARY 0x237bb79
%endif
