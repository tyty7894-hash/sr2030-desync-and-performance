; No edits to counts, timers, slot indices, order of visits or game memory.
bits 64
default rel
org HERE
%define game(x) ($$+x-HERE)
%if AHEAD==0
 ; Upcoming fields of the current due unit. No added pointer load.
 prefetcht0 [rcx+0xf4]
 prefetcht0 [rcx+0x230]
 prefetcht0 [rcx+0x1b8]
 cmp qword [rcx+0x138],0
 jmp near game(0xb5613a)
%else
 ; Only the primary current list. RSI counts remaining slots including
 ; this one. Check the live list length too. Slot zero is the header.
 mov rdx,[r14+0xac6ba8]
 cmp rsi,AHEAD
 jbe short .done
 mov r11d,[rdx]
 cmp r11d,1
 jle short .done
 shl r11,4
 sub r11,rbx
 jbe short .done
 cmp r11,AHEAD*16
 jbe short .done
 cmp word [rdx+rbx+AHEAD*16+8],0
 jne short .done
 mov r11,[rdx+rbx+AHEAD*16]
 test r11,r11
 jz short .done
 prefetcht0 [r11+0x138]
 prefetcht0 [r11+0xf4]
 prefetcht0 [r11+0x230]
 prefetcht0 [r11+0x1b8]
 %if WIDE
 prefetcht0 [r11+0x48]
 prefetcht0 [r11+0x18]
 %endif
.done:
 jmp near game(0xb560d7)
%endif
