; Specialize only the private mode and region values. Check game flags,
; pointer presence and every source word in their original order, including
; flag checks whose answer is unused on a zero-region path. A different
; decision continues at exactly the old stage, then takes the old loop.
%macro commonword 0
mov [iter],ecx
mov rax,[r11]
mov qword [rax+rcx*8],0
mov rax,[opt]
test dword [rax+0x404],0x20
jz near .test_local
cmp qword [r11-0x30],0
je near .test_local
mov rax,[r11]
mov rdx,[r11-0x30]
mov rdx,[rdx+rcx*8]
apply_word or
mov rax,[opt]
test dword [rax+0x404],0x80
jz short %%region
cmp qword [rax+0x10],0
je short %%region
mov rax,[r11]
mov rdx,[opt]
mov rdx,[rdx+0x10]
mov rdx,[rdx+rcx*8]
apply_word or
mov rax,[opt]
%%region:
test dword [rax+0x404],0x80
test dword [rax+0x404],0x40
jnz near .calculate_complement
cmp qword [rax+0x18],0
jne near .calculate_exclusion
inc ecx
%endmacro
cmp dword [rsp+0x1b98],1
je near .loop
%ifndef SECOND
cmp byte [rsp+0xc8],0
jne near .loop
%endif
cmp dword [rsp+0x1b90],0
jne near .loop
.fast_word:
%rep VERSION
commonword
%endrep
cmp ecx,16
jb near .fast_word
mov [iter],ecx
mov eax,ecx
jmp near ip(FINISH)
