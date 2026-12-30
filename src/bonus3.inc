; Per-unit modifier lookup. The original checks eight slots, even when only
; one bit in the flag byte is set. This follows that behavior exactly.
; All external reads and floating-point instructions retain their ordering.
; The original stack results (including intermediate writes) stay visible.
%macro factor 1
 %if %1==0
 mov [rsp+inner],edx
 %else
 mov dword [rsp+inner],%1
 %endif
 %if variable
 movsx edx,word [rax+12+2*%1]
 cmp edx,ecx
 %else
 cmp word [rax+12+2*%1],selector
 %endif
 jne short %%miss
 movss xmm0,[rel local(0xc748dc)]
 addss xmm0,[rax+20+4*%1]
 movss xmm1,[rsp+product]
 mulss xmm1,xmm0
 movaps xmm0,xmm1
 movss [rsp+product],xmm0
 %if %1==3 && variable
 mov ecx,3
 %endif
%%miss:
%endmacro
%macro span 17
%define product %1
%define root %2
%define outer %3
%define flagbase %4
%define row %5
%define owner %6
%define rights %7
%define member %8
%define aliasp %9
%define wordp %10
%define mask %11
%define bits %12
%define inner %13
%define selector %14
%define variable %15
%define local(x) (%%base+x-%16)
%define done local(%17)
%%base:
 movss xmm0,[rel local(0xc748dc)]
 movss [rsp+product],xmm0
 mov rax,[r10+0x230]
 mov [rsp+root],rax
 xor eax,eax
%%repeat:
 mov [rsp+outer],eax
 cmp eax,8
 je near done
 mov dword [rsp+flagbase],1
 movzx ecx,byte [r10+0xe7]
 ; The original 32-bit product is 2^index * zero_extend(flag).
 ; Index 0..7 and flag 0..255. There is no overflow and only zero skips.
 test ecx,ecx
 je near %%after
 mov rcx,[rsp+root]
 movzx eax,word [rcx+rax*2+0x38]
 imul rax,0x88
 mov rcx,[rel local(0x1849620)]
 add rcx,rax
 mov [rsp+row],rcx
 movzx eax,word [r10+0x1e]
 mov [rsp+owner],eax
 lea rax,[rcx+0x50]
 mov [rsp+rights],rax
 test rax,rax
 jz short %%absent
 cmp qword [rax],0
 jnz short %%have
%%absent:
 mov byte [rsp+member],0
 jmp near %%after
%%have:
 mov [rsp+aliasp],rax
 mov ecx,[rsp+owner]
 ; The owner comes from a 16-bit unsigned load. Both ways of
 ; dividing it by 64 give the same answer and leave EDX zero.
 mov r11,[rax]
 mov eax,ecx
 shr eax,6
 lea r11,[r11+rax*8]
 mov [rsp+wordp],r11
 mov eax,1
 mov [rsp+mask],rax
 shl rax,cl
 xor edx,edx
 mov rcx,[r11]
 and rcx,rax
 mov [rsp+bits],rcx
 setne al
 mov [rsp+member],al
 je near %%after
 mov rax,[rsp+row]
 %if VERSION==2
 %if variable
 mov ecx,[rsp+selector]
 add ecx,0x96
 %endif
 factor 0
 factor 1
 factor 2
 factor 3
 mov dword [rsp+inner],4
 %if variable
 xor edx,edx
 %else
 mov ecx,3
 %endif
 %else
 xor ecx,ecx
%%next:
 mov [rsp+inner],ecx
 %if variable
 movsx edx,word [rax+rcx*2+12]
 mov ecx,[rsp+selector]
 add ecx,0x96
 cmp edx,ecx
 %else
 cmp word [rax+rcx*2+12],selector
 %endif
 jne short %%miss
 %if variable
 mov ecx,[rsp+inner]
 %endif
 movss xmm0,[rel local(0xc748dc)]
 addss xmm0,[rax+rcx*4+20]
 movss xmm1,[rsp+product]
 mulss xmm1,xmm0
 movaps xmm0,xmm1
 movss [rsp+product],xmm0
%%miss:
 %if variable
 xor edx,edx
 cmp dword [rsp+inner],3
 je short %%endloop
 mov ecx,[rsp+inner]
 %else
 cmp ecx,3
 je short %%endloop
 %endif
 inc ecx
 jmp short %%next
%%endloop:
 mov dword [rsp+inner],4
 %endif
%%after:
 mov eax,[rsp+outer]
 inc eax
 jmp near %%repeat
 times %17-%16-($-%%base) db 0x90
%endmacro
