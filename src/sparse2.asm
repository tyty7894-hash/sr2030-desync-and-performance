; 12.1.1376 normal route-cost workspace, 1850*760 words.
; 1 byte per 32 bytes of disposable search state. No path decisions saved.
; Each first read in this search is explicitly zeroed, even if another
; writer were to leave old cost bytes between calls. Reset all tags on
; each supported clear. All other grids and paths keep the stock clear.
bits 64
default rel
%define COUNT 87875
%define TAG_BYTES 87936
%ifndef NATIVE
 org HERE
 %define game(x) ($$+x-HERE)
 %define mem(x) ($$+DATA+x-HERE)
 %define stock game(0xc533b0)
%else
 %define game(x) (memory+x)
 %define mem(x) (workspace+x)
 %define stock clear
%endif
%define scope mem(0)
%define dest mem(8)
%define flagsTable mem(64)
openBlock:
 mov [rel scope],rsp
 mov qword [rel dest],0
 %ifndef NATIVE
 jmp near game(0xb56080)
 %else
 ret
 %endif
times 0x20-($-openBlock) db 0x90
endBlock:
 mov qword [rel scope],0
 mov qword [rel dest],0
 %ifndef NATIVE
 mov rbx,[rsp+0x80]
 jmp near game(0xb5624e)
 %else
 ret
 %endif
times 0x50-($-openBlock) db 0x90
invalidate:
 mov qword [rel dest],0
 jmp near stock
times 0x70-($-openBlock) db 0x90
clearCosts:
 test edx,edx
 jnz short invalidate
 cmp qword [rel scope],0
 je short invalidate
 cmp r8,2812000
 jne short invalidate
 mov rax,[rel game(0x17c9020)]
 cmp rax,[r12+0x20]
 jne short invalidate
 test rax,rax
 jz short invalidate
 cmp dword [rax+0x80],1850
 jne short invalidate
 cmp dword [rax+0x84],760
 jne near invalidate
 cmp dword [rax+0x88],1406000
 jne near invalidate
 cmp rcx,[rax+0x18]
 jne near invalidate
 lea rax,[rel flagsTable]
 xor r9d,r9d
 pxor xmm0,xmm0
 cmp [rel dest],rcx
 jne near .first
 ; 16 bytes describe 512 bytes of grid. Reset every tag unconditionally.
.scan:
 movdqa xmm1,[rax+r9]
 pcmpeqb xmm1,xmm0
 movdqa [rax+r9],xmm0
 pmovmskb r10d,xmm1
 xor r10d,0xffff
 jnz short .clear
.next:
 add r9d,16
 cmp r9d,TAG_BYTES
 jb short .scan
 mov rax,rcx
 ret
.clear:
 bsf r11d,r10d
 add r11d,r9d
 cmp r11d,COUNT
 jae near invalidate
 shl r11d,5
 movdqu [rcx+r11],xmm0
 movdqu [rcx+r11+16],xmm0
 lea r11d,[r10-1]
 and r10d,r11d
 jnz short .clear
 jmp short .next
.first:
 movdqa [rax+r9],xmm0
 movdqa [rax+r9+16],xmm0
 movdqa [rax+r9+32],xmm0
 movdqa [rax+r9+48],xmm0
 add r9d,64
 cmp r9d,TAG_BYTES
 jb short .first
 mov [rel dest],rcx
 jmp near stock
times 0x190-($-openBlock) db 0x90
readCost:
 ; The call replaces the original 5-byte word load only. The original
 ; TEST and both conditional branches are still in the caller. R9 is the
 ; signed extension of EBX. No other register besides RAX is changed.
 cmp [rel dest],r10
 jne short .ordinary
 cmp r9,1406000
 jae short .ordinary
 mov eax,r9d
 shr eax,4
 lea r9,[rel flagsTable]
 cmp byte [r9+rax],0
 jne short .reload
 mov byte [r9+rax],1
 shl eax,5
 mov qword [r10+rax],0
 mov qword [r10+rax+8],0
 mov qword [r10+rax+16],0
 mov qword [r10+rax+24],0
 movsxd r9,ebx
 xor eax,eax
 ret
.reload:
 movsxd r9,ebx
.ordinary:
 movzx eax,word [r10+r9*2]
 ret
times 0x200-($-openBlock) db 0x90
