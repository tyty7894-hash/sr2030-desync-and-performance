; Local 1376 movement check. Both direction groups read the same BL.
; If bits 0,1,4 and 5 are all clear, neither group can reach a cost.
; Preserve the between-group global read, selected registers and exit flags.
bits 64
default rel
org 0x6d994b
%define ip(x) ($$+x-0x6d994b)
%define accepted ip(0x6d9a76)
%define done ip(0x6d9bbf)
mov rax,[rel ip(0x1f17ce8)]
movzx ebx,byte [rsi+0xd]
mov r15d,[rsp+0x20]
lea r11,[rax+0x14]
lea rdi,[rax+0x12]
xor r10d,r10d
mov eax,ebx
mov ecx,ebx
shr eax,4
test bl,0x33
jnz short .possible
mov r9,[rel ip(0x1849610)]
sub r10,1
jmp near done
.possible:
inc r10d
mov ecx,eax
jmp short .step
.low:
mov ecx,ebx
mov eax,ebx
shr eax,4
.step:
test cl,3
jz .next
test cl,12
jnz .next
test byte [rsi+9],0xf0
jz .next
test byte [r10+rsi+10],0x40
mov rax,rdi
cmovne rax,r11
movzx edx,word [rax+0x6e0]
test edx,edx
jz .next
imul rcx,rdx,0x168
add rcx,r9
cmp r12,10
jne short .test15
movzx ecx,byte [rcx+0x12d]
jmp short .rate
.test15:
cmp r12,15
je short .read
test byte [rcx+0xf0],2
jnz short .empty
.read:
movzx ecx,byte [rcx+0x12c]
jmp short .rate
.empty:
xor ecx,ecx
.rate:
cmp dx,[r11+0x6e0]
jne short .use
shr ecx,1
mov eax,1
cmp ecx,1
cmovb ecx,eax
.use:
test ecx,ecx
jz short .next
movzx edx,byte [rsi+0xd]
mov eax,edx
mov r9d,edx
shr eax,4
test r10,r10
cmovne r9d,eax
test r9b,1
jz short .other
movzx eax,byte [r10+rsi+10]
and eax,7
cmp eax,r15d
je short accepted
.other:
mov eax,edx
shr eax,4
mov edx,r9d
test dl,2
jz short .next
movzx eax,byte [r10+rsi+10]
shr eax,3
and eax,7
cmp eax,r15d
je short accepted
.next:
sub r10,1
js near done
mov r9,[rel ip(0x1849610)]
jmp near .low
times 0x6d9a76-0x6d994b-($-$$) db 0x90
