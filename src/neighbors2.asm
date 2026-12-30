; Ordinary direction only. On slow cases the original wrap sequence is
; reconstructed in a free span. R10 refers to the same map throughout.
bits 64
default rel
org 0x6d9174
%define at(x) ($$+x-0x6d9174)
 mov ebx,r9d
 mov eax,r9d
 mov [rbp+0xb0],ebx
 test ebx,ebx
 jle near at(0x6d9223)
 mov ecx,[r10+0x80]
 movsxd rdx,r15d
 lea r9,[rel at(0)]
%if KIND == 5 || KIND == 7
 ; The parity branch can be costly along a jagged route.
 and ebx,1
 shl ebx,4
 add rbx,r9
 movsx ebx,word [rbx+rdx*2+0xccc8a0]
%else
 test al,1
 jz short .even
 movsx ebx,word [r9+rdx*2+0xccc8b0]
 jmp short .have
.even:
 movsx ebx,word [r9+rdx*2+0xccc8a0]
.have:
%endif
 movsx r9d,word [r9+rdx*2+0xccc890]
 ; Calculate y*width at the same time as the step and derive X directly.
 movsx edx,word [rsp+0x3a]
%if KIND == 4 || KIND == 5
 add edx,ebx
 imul ebx,ecx
 add ebx,eax
 add ebx,r9d
 mov eax,edx
 imul edx,ecx
 neg edx
 add edx,ebx
%else
 ; Compute remainder before y+dy. Use a register backed by a private
 ; stack slot. R15D is restored below on both paths.
 mov r15d,edx
 imul edx,ecx
 add r15d,ebx
 imul ebx,ecx
 add eax,r9d
 add ebx,eax
 sub eax,edx
 mov edx,eax
 mov eax,r15d
 mov r15d,[rsp+0x20]
%endif
 cmp ecx,32767
 ja .slow
 cmp eax,32768
 ja .slow
 test edx,edx
 jle .slow
 inc edx
 cmp edx,ecx
 jae .slow
 dec edx
 cmp ebx,[r10+0x88]
 jge .slow
 mov [rbp+0xb0],ebx
 mov rcx,[r10+0x10]
 movsxd r9,ebx
 jmp short at(0x6d9234)
.slow:
 mov edx,r9d
 jmp near at(0x6d9500)
times 0x6d9223-0x6d9174-($-$$) db 0x90
times 0x6d94f8-0x6d9223 db 0xcc
 mov ecx,ebx
 jmp near at(0x6d9589)
times 0x6d9500-0x6d9174-($-$$) db 0x90
times 0x6d9223-0x6d91c8 db 0xcc
jmp near at(0x6d9223)
