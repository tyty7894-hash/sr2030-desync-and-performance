; Lookup of states belonging to the tile's owner. Keep stable register values
; on both outputs. An allocation can happen after an equal entry, so re-read
; both owner words each time control comes back from a match.
bits 64
default rel
org BODY
%define addr(x) ($$ + x - BODY)
%define slot rsp+0x1ca0
mov r11d,1
jmp short .head
times REENTER-BODY-($-$$) db 0x90
mov r11d,[slot]
inc r11d
.head:
%if VERSION==1
mov [slot],r11d
mov eax,[rel addr(0x18494d8)]
cmp r11d,eax
jg near addr(FINISH)
mov rcx,[rsp+0x4acf0]
mov rcx,[rcx+8]
movzx ecx,word [rcx]
.loop:
lea rax,[rel addr(0x1f19d40)]
mov rax,[rax+r11*8]
cmp word [rax+0x8c],cx
je short .hit
inc r11d
mov [slot],r11d
mov eax,[rel addr(0x18494d8)]
cmp r11d,eax
jle .loop
jmp near addr(FINISH)
.hit:
mov eax,ecx
%elif VERSION==2 || VERSION==4
mov eax,[rel addr(0x18494d8)]
cmp r11d,eax
jg short .done
mov rcx,[rsp+0x4acf0]
mov rcx,[rcx+8]
movzx ecx,word [rcx]
.loop:
%if VERSION==4
lea rax,[rel addr(0x1f19d40)]
mov rax,[rax+r11*8]
cmp word [rax+0x8c],cx
je short .hit
inc r11d
mov eax,[rel addr(0x18494d8)]
cmp r11d,eax
jg short .done
%endif
lea rax,[rel addr(0x1f19d40)]
mov rax,[rax+r11*8]
cmp word [rax+0x8c],cx
je short .hit
inc r11d
mov eax,[rel addr(0x18494d8)]
cmp r11d,eax
jle .loop
.done:
mov [slot],r11d
jmp near addr(FINISH)
.hit:
mov eax,ecx
mov [slot],r11d
%elif VERSION==3
; Keep the original order of external reads and the original index writes.
.step:
mov [slot],r11d
mov eax,[rel addr(0x18494d8)]
cmp r11d,eax
jg near addr(FINISH)
lea rax,[rel addr(0x1f19d40)]
mov rax,[rax+r11*8]
movzx eax,word [rax+0x8c]
mov rcx,[rsp+0x4acf0]
mov rcx,[rcx+8]
movzx ecx,word [rcx]
cmp eax,ecx
je short .hit
inc r11d
jmp short .step
.hit:
%endif
; The original pre-allocation checks. Calls and unwind points stay fixed.
mov rax,[rsp+0x4ace0]
mov [rsp+0x14fc8],rax
test rax,rax
jz near addr(NEXT_CELL)
cmp qword [rax],0
jmp short addr(MATCH)
times MATCH-BODY-($-$$) db 0x90
