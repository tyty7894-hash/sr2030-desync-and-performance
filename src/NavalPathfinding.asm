; Speed 3, primary route search. Specialize ONE POP at a time for the 1376
; 1850 x 760 wrapped map. The original function owns the stack and lists.
; No inter-query cache, altered limits or changes to simulation state formats.
; Here ADDR is the address of this continuation. ROUTE_BASE maps the stock
; route RVAs in the benchmark. The release uses VERSION=4, with the same
; cost-grid markers and the same route base as Speed 3. VERSION 1..3 are
; local comparison builds. Rebuild.cmd uses the verified binary edit data.
bits 64
default rel
org ADDR
%define G(x) ($$-ADDR+(x))
%define J(x) ($$-ADDR+ROUTE_BASE-0x6d8c20+(x))
%define classBase G(0x1849618)
%define countNodes G(0x10a6520)
%define countBuckets G(0x10a6524)
; +0..15 are a chained unwind descriptor and the range for the code.
; UNWIND_INFO, version 1 + chained record, zero additional unwind operations.
db 0x21,0,0,0
dd ROUTE_BASE+0x6d8f72-0x6d8c20,ROUTE_BASE+0x6da475-0x6d8c20,0xcf2a80
dd codeEnd-$$, evenTable-$$, oddTable-$$, 0x344b4157
entry:
 ; Slot was reached with kind 10 at entry. Every original fall-through
 ; requires all live registers except RAX and flags, written at 6d9110.
 cmp dword [r12+0x44],10
 jne .fallback
 cmp r10,[rel G(0x17c9020)]
 jne .fallback
 cmp dword [r10+0x80],1850
 jne .fallback
 cmp dword [r10+0x84],760
 jne .fallback
 cmp dword [r10+0x88],1406000
 jne .fallback
 test byte [r10+0xd8],2
 jz .fallback
 movzx eax,word [rsp+0x38]
 dec eax
 cmp eax,1847
 ja .fallback
 movzx eax,word [rsp+0x3a]
 dec eax
 cmp eax,757
 ja .fallback
 cmp word [r12+4],1850
 jae .fallback
 cmp word [r12+6],760
 jae .fallback
 ; All map seams, any neighbor of the goal, and the goal go through
 ; the regular algorithm, including the alternative endpoint rules.
 movzx eax,word [r12+4]
 sub ax,[rsp+0x38]
 inc ax
 cmp ax,2
 ja .far
 movzx eax,word [r12+6]
 sub ax,[rsp+0x3a]
 inc ax
 cmp ax,2
 ja .far
.fallback:
 jmp near J(0x6d9110)
.far:
 ; Normal open water. Use the same scalar as 6d9676..6d9724. Other
 ; ownership and diplomatic cases retain the normal code as needed.
 movzx eax,byte [r13+6]
 and eax,31
 imul eax,0x308
 add rax,[rel classBase]
 cmp dword [r12+0x40],0
 je .noBonus
 cmp word [r13],0
 jne .fallback
 test byte [rax+0x70],1
 jz .fallback
 mov [rsp+0x40],rax
 mov rax,[rel G(0x1f17ce8)]
 movzx eax,byte [rax+0x730]
 imul eax,[r12+0x40]
 mov [rsp+0x3c],eax
 mov rax,[rsp+0x40]
 jmp short .price
.noBonus:
 mov dword [rsp+0x3c],0
.price:
 mov eax,[rax+0x38]
 test eax,eax
 jnz .base
 mov eax,40
.base:
 add eax,[rsp+0x3c]
 test ax,ax
 jz .fallback
 add ax,[rdi+0x12]
 mov [rsp+0x3c],ax
 mov rax,[r12+0x50]
 test rax,rax
 jz .mask
 mov rax,[rax]
 test rax,rax
 jz .fallback
.mask:
 mov r8,rax
 mov r13,[r10]
 mov r14,[r10+0x18]
 movzx eax,word [r12+6]
 add eax,eax
 movzx edx,word [r12+4]
 and edx,1
 add eax,edx
 mov [rsp+0x40],eax
 lea r15,[rel evenTable]
 lea rdx,[rel oddTable]
 test byte [rsp+0x38],1
 cmovnz r15,rdx
.loop:
 movzx eax,word [rdi+0x10]
 cmp eax,[r15+12]
 je near .next
 mov ebx,[rbp-0x44]
 add ebx,[r15+4]
%if VERSION==3 || VERSION==4
 ; A settled, non-improving cell cannot enqueue on this non-goal path.
 ; A block is readable only if initialized for this query or fully reset.
 movzx r11d,word [rsp+0x3c]
 xor r9d,r9d
 cmp r14,[rel G(WORKSPACE+8)]
 jne .known
 mov eax,ebx
 shr eax,4
 lea rdx,[rel G(WORKSPACE+64)]
 cmp byte [rdx+rax],0
 jne .known
 lea r9,[rdx+rax]
 jmp short .requiresCheck
.known:
 movzx eax,word [r14+rbx*2]
 test eax,eax
 jz .requiresCheck
 cmp r11d,eax
 jae near .next
.requiresCheck:
%endif
 mov eax,ebx
 shl eax,4
 add rax,r13
 test r8,r8
 jz .allowed
 movzx edx,word [rax]
 mov ecx,edx
 shr ecx,6
 mov rcx,[r8+rcx*8]
 bt rcx,rdx
 jnc near .next
.allowed:
 movzx eax,byte [rax+6]
 and eax,31
 imul eax,0x308
 mov rcx,[rel classBase]
 cmp dword [rcx+rax+0x38],0
 je near .next
%if VERSION==3 || VERSION==4
 test r9,r9
 jz .better
 mov byte [r9],1
 mov eax,ebx
 and eax,-16
 movdqu [r14+rax*2],xmm7
 movdqu [r14+rax*2+16],xmm7
%else
%if VERSION==2
 cmp r14,[rel G(WORKSPACE+8)]
 jne .loaded
 mov edx,ebx
 lea r10,[rel G(WORKSPACE+64)]
 shr edx,4
 cmp byte [r10+rdx],0
 jne .loaded
 mov byte [r10+rdx],1
 shl edx,5
 movdqu [r14+rdx],xmm7
 movdqu [r14+rdx+16],xmm7
 movzx r11d,word [rsp+0x3c]
 jmp short .better
.loaded:
 movzx eax,word [r14+rbx*2]
%else
 mov r10,r14
 mov r9d,ebx
 call near G(READ_COST)
%endif
 movzx r11d,word [rsp+0x3c]
 test ax,ax
 jz .better
 cmp r11w,ax
 jae near .next
%endif
.better:
 ; Every accepted entry, including all revisits, is materialized.
 mov [r14+rbx*2],r11w
 mov edx,[rel countNodes]
 lea rsi,[rel G(0x10a6530)]
 lea rax,[rdx+rdx*2]
 inc edx
 lea rsi,[rsi+rax*8]
 mov [rel countNodes],edx
 mov [rsi],rdi
 mov qword [rsi+8],0
 mov eax,[r15+8]
 mov [rsi+0x10],ax
 mov [rsi+0x12],r11w
 mov edx,[rsp+0x38]
 add edx,[r15]
 mov [rsi+0x14],edx
 ; Integer equivalent of the exactly representable half-tile metric.
 movzx ebx,dx
 shr edx,16
 movzx eax,word [r12+4]
 sub eax,ebx
 mov ecx,eax
 neg eax
 cmovs eax,ecx
 mov ecx,1850
 sub ecx,eax
 cmp eax,925
 cmovg eax,ecx
 and ebx,1
 lea edx,[rbx+rdx*2]
 sub edx,[rsp+0x40]
 mov ecx,edx
 neg edx
 cmovs edx,ecx
 lea r10d,[rax+rdx]
 shr r10d,1
 cmp r10d,eax
 cmovb r10d,eax
 imul r10d,[r12+0x68]
 cmp r10d,[rsp+0x4c]
 jae .notClosest
 mov [rsp+0x4c],r10d
 mov [rsp+0x28],rsi
.notClosest:
 ; The engine's sort order is unsigned priority ascending, then cost
 ; descending. A new node precedes all equal-cost nodes in a bucket.
 add r10d,r11d
 lea r11,[r12+0x28]
 mov r9,[r11]
 test r9,r9
 jz .new
.find:
 cmp r10d,[r9]
 je .tie
 jb .new
 lea r11,[r9+0x10]
%if VERSION==4
 ; Same 8-byte read, using the original base without waiting for LEA.
 mov r9,[r9+0x10]
%else
 mov r9,[r11]
%endif
 test r9,r9
 jnz .find
.new:
 mov edx,[rel countBuckets]
 lea rax,[rel G(0xf46c20)]
 lea rcx,[rdx+rdx*2]
 inc edx
 lea rax,[rax+rcx*8]
 mov [rel countBuckets],edx
 mov [rax],r10d
 mov [rax+8],rsi
 mov [rax+0x10],r9
 mov [r11],rax
 cmp edx,60000
 jge .done
 jmp short .limits
.tie:
 lea rcx,[r9+8]
 mov rax,[rcx]
 movzx edx,word [rsi+0x12]
 test rax,rax
 jz .insert
.scan:
 cmp [rax+0x12],dx
 jbe .insert
 lea rcx,[rax+8]
%if VERSION==4
 mov rax,[rax+8]
%else
 mov rax,[rcx]
%endif
 test rax,rax
 jnz .scan
.insert:
 mov [rsi+8],rax
 mov [rcx],rsi
.limits:
 cmp dword [rel countNodes],300000
 jge .done
.next:
 add r15,16
 cmp dword [r15+12],6
 jne near .loop
.done:
 mov eax,[rel countNodes]
 mov rbx,[rsp+0x28]
 xor r14d,r14d
 jmp near J(0x6da255)
codeEnd:
align 16, db 0xcc
; dy/dx follow the immutable eight-word padded vectors at CCC890, A0 and B0.
; Packed coordinate delta, cell stride, backwards link, direction.
%macro step 3
 dd (%2)+65536*(%3),(%2)+1850*(%3),5-(%1),%1
%endmacro
evenTable:
 step 0,-1,-1
 step 1,0,-1
 step 2,1,-1
 step 3,-1,0
 step 4,0,1
 step 5,1,0
 dd 0,0,0,6
oddTable:
 step 5,1,1
 step 4,0,1
 step 3,-1,1
 step 2,1,0
 step 1,0,-1
 step 0,-1,0
 dd 0,0,0,6
