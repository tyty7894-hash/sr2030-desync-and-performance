; Set the same one of 1024 membership bits on a valid one-based region match.
; RDX exits as zero and the original stack bookkeeping stays observable.
bits 64
default rel
org BODY
%define addr(x) ($$+x-BODY)
mov r10,[rsp+0x4ad20]
mov rax,[rsp+0x14fc8]
mov [rsp+0x14fd8],rax
mov ecx,[rsp+0x1ca0]
mov edx,ecx
shr edx,6
mov rax,[rax]
lea rax,[rax+rdx*8]
mov [rsp+0x14fe0],rax
mov qword [rsp+0x14fe8],1
mov r11,[rax]
bts r11,rcx
mov [rsp+0x14ff0],r11
mov rcx,[rsp+0x14fc8]
mov rax,[rcx]
lea rax,[rax+rdx*8]
mov rcx,r11
xor edx,edx
mov [rax],rcx
jmp short addr(NEXT_CELL)
times NEXT_CELL-BODY-($-$$) db 0x90
