; Secondary map routine in build 1376, 7a6210..7a6330.
; Input table x, even and odd y deltas are fixed signed 16-bit constants.
; Dimension fields stay constant during this calculation. No call, persistent
; state, loop count, cost decision, queue operation or score changes.
bits 64
default rel
org 0x7a6210
%define game(x) ($$+x-0x7a6210)
%define after game(0x7a6331)
%define skip game(0x7a6a31)
%define width r9d
%define limit r11+0x88
 lea r13,[rel game(0)]
 mov r12d,r14d
 mov eax,r14d
 test r14d,r14d
 jle near .divide
 mov ecx,[rsi]
%if VERSION=1 || VERSION=3
 test al,1
 jz .even
 movsx r12d,word [r13+rdi*2+0xccc8b0]
 jmp .dy
.even:
 movsx r12d,word [r13+rdi*2+0xccc8a0]
.dy:
%else
 and r12d,1
 shl r12d,4
 add r12,r13
 movsx r12d,word [r12+rdi*2+0xccc8a0]
%endif
%if VERSION=3 || VERSION=4
 ; Use the saved coordinate only for a verified interior column.
 ; 3<=width<=32767. 16-bit signed x and y and direction in 0..5.
 ; -32768*32767 fits, as does (32767+1)*32767 + 32766.
 lea r9d,[rcx-3]
 cmp r9d,32764
 ja .parity
 movsx edx,word [rbp-0x48]
 dec edx
 cmp edx,r9d
 ja .parity
 inc edx
 movsx r9d,word [rbp-0x46]
 imul r9d,ecx
 add r9d,edx
 cmp r9d,eax
 jne .parity
 movsx r9d,word [r13+rdi*2+0xccc890]
 movsx eax,word [rbp-0x46]
 add eax,r12d
 add edx,r9d
 mov r12d,eax
 imul r12d,ecx
 add r12d,edx
 test r12d,r12d
 js short .invalid
 cmp r12d,[limit]
 jge short .invalid
 jmp .ready
.parity:
%endif
 movsx edx,word [r13+rdi*2+0xccc890]
 imul r12d,ecx
 add r12d,eax
 add r12d,edx
%if VERSION=5 || VERSION=6
 ; Exact quotient of nonnegative tile indices for this map. If n is
 ; within [0,1405999], 1850*2321604 - 2^32 = 104. The error in n/1850
 ; using this reciprocal is strictly less than 1/1850 on that interval.
 cmp ecx,1850
 jne .wrap
 cmp r12d,1406000
 jae .wrap
 mov eax,r12d
 imul rax,rax,2321604
 shr rax,32
 imul r9d,eax,1850
 neg r9d
 add r9d,r12d
 ; Keep the original wrap logic on either side of the seam.
 dec r9d
 cmp r9d,1848
 jae .wrap
 cmp r12d,[limit]
 jge short .invalid
 lea edx,[r9+1]
 jmp short .ready
.wrap:
%endif
 test byte [r11+0xd8],2
 jz short .bound
 test dx,dx
 jle short .left
 mov eax,r12d
 cdq
 idiv ecx
 test edx,edx
 jnz short .bound
 sub r12d,ecx
 jmp short .bound
.left:
 jns short .bound
 lea eax,[r12+1]
 cdq
 idiv ecx
 test edx,edx
 jnz short .bound
 add r12d,ecx
.bound:
 test r12d,r12d
 js short .invalid
 cmp r12d,[limit]
 jl short .keep
.invalid:
 mov r12d,r15d
.keep:
 mov ecx,[rbp+0x160]
.divide:
 mov r9d,[rsi]
 mov eax,r12d
 cdq
 idiv r9d
 jmp short .store
.ready:
 mov ecx,[rbp+0x160]
 mov r9d,[rsi]
.store:
 mov [rsp+0x70],edx
 mov [rbp-0x60],eax
 test r12d,r12d
 jle near skip
 mov r10,[rel game(0xf35b28)]
 mov r8d,r14d
 ; The second calculation reads exactly the same width, index, direction,
 ; wrapping mode, extent and sentinel as the first with no intervening call.
 mov ecx,r12d
 jmp short after
times (0x7a6331-0x7a6210)-($-$$) db 0x90
