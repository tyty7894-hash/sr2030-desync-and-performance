; Compact mode 0 mirrors the receiving machine's normal ID lookups, in order.
; Resolving the ship first also replaces any last-lookup cache of the transport.
; Restrict both decisions to active multiplayer follow orders with both IDs.
; Do not write to the order or either object. Observation mode and previews
; take the original pair of decisions. The two macro arguments name aliases.
%macro RESOLVE_FOLLOW 2
%if VARIANT = 0
 test %1,%1
 jz %%done
 test r14b,r14b
 jz %%normal
 cmp byte [rel G(0xf39674)],0
 je %%normal
 cmp dword [rsi+0x28],0x80000
 jne %%normal
 cmp dword [rsi+0x2c],0
 jne %%normal
 cmp dword [rsi+0x20],0
 je %%normal
 cmp dword [rsi+0x30],0
 je %%normal
 xor %2,%2
 jmp %%done
%%normal:
 test %1,%1
%%done:
%endif
%endmacro

; Simulation-visible resolution, then local reference provenance as separate context.
%macro FOLLOW_RESOLVED 0
 test r14b,r14b
 jz %%out
 cmp dword [rsi+0x28],0x80000
 jne %%out
 cmp dword [rsi+0x2c],0
 jne %%out
 cmp dword [rsi+0x30],0
 je %%out
 EVENT 37,%%out
 mov eax,[rsi+0x14]
 mov [r11+4],eax
 mov eax,[rdi+0x18]
 mov [r11+8],eax
 mov eax,[rsi+0x30]
 mov [r11+12],eax
 xor eax,eax
 test rbx,rbx
 setnz al
 mov [r11+16],eax
 mov eax,[rsi+0x18]
 mov [r11+20],eax
 mov eax,[rsi+0x28]
 mov [r11+24],eax
 movzx eax,word [rsi+0x10]
 mov [r11+28],eax
 EVENT 38,%%out
 mov eax,[rsi+0x14]
 mov [r11+4],eax
 mov eax,[rdi+0x18]
 mov [r11+8],eax
 mov eax,[rsi+0x30]
 mov [r11+12],eax
 xor eax,eax
 cmp qword [rsi+0x48],0
 setnz al
 mov [r11+16],eax
 xor eax,eax
 test rbx,rbx
 setnz al
 mov [r11+20],eax
 xor eax,eax
 cmp rbx,[rsi+0x48]
 sete al
 mov [r11+24],eax
 mov dword [r11+28],VARIANT
%%out:
%endmacro

; RAX is the scheduled unit. Observe the first guard at the common update.
%macro FOLLOW_CHECK 0
 mov r8,rax
 test dword [r8+0x1b8],0x80000
 jz %%out
 cmp qword [r8+0x1a8],0
 je %%sample
 mov eax,[rel G(TICK)]
 sub eax,[r8+0x38]
 cmp eax,1
 ja %%out
%%sample:
 EVENT 39,%%out
 mov rax,[r8+0x18]
 mov [r11+4],rax
 mov eax,[r8+0x1b8]
 mov [r11+12],eax
 xor eax,eax
 cmp qword [r8+0x1a8],0
 setnz al
 mov [r11+16],eax
 mov eax,[r8+0x38]
 mov [r11+20],eax
 mov eax,[r8+0x190]
 mov [r11+24],eax
 movzx eax,byte [r8+0x1b4]
 mov [r11+28],eax
%%out:
%endmacro

; Sample raw scalar data during the opening three updates of any order 14.
; Compare presence bits only. No addresses are recorded.
%macro FOLLOW_FIRST 0
 cmp byte [rcx+0x1b4],14
 jne %%out
 mov eax,[rel G(TICK)]
 sub eax,[rcx+0x38]
 cmp eax,2
 ja %%out
 EVENT 40,%%out
 mov rax,[rcx+0x18]
 mov [r11+4],rax
 mov eax,[rcx+0x38]
 mov [r11+12],eax
 mov rax,[rcx+0x48]
 mov [r11+16],rax
 mov eax,[rcx+0x190]
 mov [r11+24],eax
 mov eax,[rcx+0x1b8]
 mov [r11+28],eax
 EVENT 41,%%out
 mov eax,[rcx+0x18]
 mov [r11+4],eax
 mov eax,[rcx+0xf4]
 mov [r11+8],eax
 mov eax,[rcx+0x9c]
 mov [r11+12],eax
 mov eax,[rcx+0x1bc]
 mov [r11+16],eax
 mov eax,[rcx+0x1c0]
 mov [r11+20],eax
 movzx eax,byte [rcx+0x1cc]
 and eax,3
 mov [r11+24],eax
 xor eax,eax
 cmp qword [rcx+0x120],0
 setne al
 shl eax,1
 xor edx,edx
 cmp qword [rcx+0x128],0
 setne dl
 or eax,edx
 xor edx,edx
 cmp qword [rcx+0x1a8],0
 setne dl
 shl edx,2
 or eax,edx
 mov [r11+28],eax
%%out:
%endmacro
