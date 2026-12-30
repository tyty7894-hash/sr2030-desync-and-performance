; 12.1.1376. The 16-qword loop at original 883a52..883fff.
; R11 holds the address of the output pointer, never its pointee across
; writes. RCX = element index. Keep each of the game's object reads and
; writes, including writes to intermediate stack values in the 40h case.
bits 64
default rel
org BODY
%define ip(x) ($$ + x - BODY)
%define iter rsp+0x1ba4
%define opt rsp+0x14a10
%define made rsp+0x14b20
%define given rsp+0x14b28
%macro apply_word 1
 %1 rdx,[rax+rcx*8]
 mov rax,[r11]
 mov [rax+rcx*8],rdx
 lea rdx,[rcx*8]
%endmacro
mov r11,[rsp+0x14a00]
movsxd rcx,dword [rsp+0x1b98]
lea r11,[r11+rcx*8+0x1a7e0]
xor ecx,ecx
.loop:
mov [iter],ecx
cmp ecx,16
jge near .exit
cmp dword [rsp+0x1b98],1
jne short .second
mov rax,[opt]
test dword [rax+0x404],0x800
jnz short .ones
.second:
cmp byte [rsp+0xc8],0
je short .normal
.ones:
mov rax,[r11]
mov qword [rax+rcx*8],-1
jmp near .exclude
.normal:
mov rax,[r11]
mov qword [rax+rcx*8],0
mov rax,[opt]
test dword [rax+0x404],0x20
jz short .test_local
cmp qword [r11-0x30],0
je short .test_local
mov rax,[r11]
mov rdx,[r11-0x30]
mov rdx,[rdx+rcx*8]
apply_word or
.test_local:
mov rax,[opt]
test dword [rax+0x404],0x80
jz short .test_region
cmp qword [rax+0x10],0
je short .test_region
mov rax,[r11]
mov rdx,[opt]
mov rdx,[rdx+0x10]
mov rdx,[rdx+rcx*8]
apply_word or
.test_region:
mov rax,[opt]
test dword [rax+0x404],0x80
jz short .complement
cmp dword [rsp+0x1b90],0
je short .complement
movsxd rax,dword [rsp+0x1b90]
; Temporarily put the table base in RCX, then recover the same index.
lea rcx,[rel ip(0x1f19d40)]
mov rax,[rcx+rax*8]
mov ecx,[iter]
cmp qword [rax+0xa600],0
je short .complement
mov rax,[r11]
lea rdx,[rel ip(0x1f19d40)]
movsxd rcx,dword [rsp+0x1b90]
mov rdx,[rdx+rcx*8]
mov ecx,[iter]
mov rdx,[rdx+0xa600]
mov rdx,[rdx+rcx*8]
apply_word or
.complement:
mov rax,[opt]
test dword [rax+0x404],0x40
jz short .exclude
xor edx,edx
cmp qword [r11-0x30],0
je short .writea
mov rdx,[r11-0x30]
mov rdx,[rdx+rcx*8]
.writea:
mov [made],rdx
xor edx,edx
mov rax,[opt]
cmp qword [rax+0x10],0
je short .writeb
mov rdx,[rax+0x10]
mov rdx,[rdx+rcx*8]
.writeb:
mov [given],rdx
mov rax,[r11]
or rdx,[made]
not rdx
apply_word or
.exclude:
mov rax,[opt]
cmp qword [rax+0x18],0
je short .step
mov rax,[r11]
mov rdx,[opt]
mov rdx,[rdx+0x18]
mov rdx,[rdx+rcx*8]
not rdx
apply_word and
.step:
inc ecx
jmp near .loop
.exit:
mov eax,ecx
jmp near ip(FINISH)
times FINISH-BODY-($-$$) db 0x90
