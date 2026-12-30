; Parameters defined by the local generator. All prior call sites remain fixed.
; This compares the same region and territory words in the same order.
bits 64
default rel
org BODY
%define ip(x) ($$ + x - BODY)
mov r11d,1
jmp short .store
times REENTER-BODY-($-$$) db 0x90
mov r11d,[rsp+0x1ca0]
.step:
inc r11d
.store:
mov [rsp+0x1ca0],r11d
mov eax,[rel ip(0x18494d8)]
cmp r11d,eax
jg near ip(FINISH)
movsxd rax,r11d
lea rcx,[rel ip(0x1f19d40)]
mov rax,[rcx+rax*8]
movzx eax,word [rax+0x8c]
mov rcx,[rsp+0x4acf0]
mov rcx,[rcx+8]
movzx ecx,word [rcx]
cmp eax,ecx
jne short .step
times MATCH-BODY-($-$$) db 0x90
