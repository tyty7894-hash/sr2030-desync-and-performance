; Local build 12.1.1376. Only ordinary directions arrive here.
; At 6d91b2 eax = base, ebx = dy, ecx = width, rdx = direction,
; r9 = image base, r10 = map. Same read from the stock direction table.
bits 64
default rel
org 0x6d91b2
%define ip(x) ($$ + x - 0x6d91b2)
%if VARIANT == 2
 movsx r9d,word [r9+rdx*2+0xccc890] ; dx
 movsx edx,word [rsp+0x3a]          ; candidate row, only a hint
 add edx,ebx
 imul ebx,ecx
 add ebx,eax
 add ebx,r9d                        ; original 32-bit linear cell
 mov eax,edx
 imul edx,ecx
 neg edx
 add edx,ebx                        ; candidate remainder
 cmp ecx,32767
 ja .original
 cmp eax,32768
 ja .original
 test edx,edx
 jle .original
 inc edx
 cmp edx,ecx
 jae .original
 dec edx                            ; proven strictly inside the row
 cmp ebx,[r10+0x88]
 jge .original
 mov [rbp+0xb0],ebx
 mov rcx,[r10+0x10]
 movsxd r9,ebx
 jmp short ip(0x6d9234)
.original:
 mov edx,r9d
 jmp near ip(0x6d9500)
%elif VARIANT == 3
 movsx r9d,word [r9+rdx*2+0xccc890]
 imul ebx,ecx
 add ebx,eax
 add ebx,r9d
 test ebx,ebx
 js .original
 cmp ebx,[r10+0x88]
 jge .original
 test ecx,ecx
 jle .original
 mov eax,ebx
 cdq
 idiv ecx
 test edx,edx
 jz .original
 inc edx
 cmp edx,ecx
 jae .original
 dec edx
 mov [rbp+0xb0],ebx
 mov rcx,[r10+0x10]
 movsxd r9,ebx
 jmp short ip(0x6d9234)
.original:
 mov edx,r9d
 jmp near ip(0x6d9500)
%endif
times 0x6d9223-0x6d91b2-($-$$) db 0x90
; The builder retains the game's instructions in the following gap.
times 0x6d94f8-0x6d91b2-($-$$) db 0xcc
; 6d94f8. The previous positive neighbor remains in EBX. It is
; computed once, then passed through the original address calculation.
mov ecx,ebx
jmp near ip(0x6d9589)
align 1
times 0x6d9500-0x6d91b2-($-$$) db 0x90
; Restore the original wrap and bounds checks from the local image here.
times 0x6d9223-0x6d91c8 db 0xcc
jmp near ip(0x6d9223)
