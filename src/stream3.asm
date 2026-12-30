; Windows x64, RCX = normal head, RDX = private hint buffer,
; R8D = requested ID. RAX returns the first match or null.
; This is the same forward scan, even for unordered or duplicate IDs.
; Every key and next pointer comes from that live scan. Values from the
; hint buffer may feed PREFETCHT0 only. No architectural load follows an
; old hint. Stop recording short of the end, keeping even lookahead in bounds.
bits 64
default rel
mov rax,rcx
test rax,rax
jz short .return
test r8d,r8d
js short .linear
xor r9d,r9d
.next:
cmp [rax+0x18],r8d
je short .return
mov r11,[rdx+r9*8+DISTANCE*8]
mov [rdx+r9*8],rax
mov rax,[rax+0x10]
test r11,r11
jz short .empty
prefetcht0 [r11+0x10]
.empty:
test rax,rax
jz short .return
inc r9d
cmp r9d,CAPACITY-DISTANCE
jb short .next
.linear:
cmp [rax+0x18],r8d
je short .return
mov rax,[rax+0x10]
test rax,rax
jnz short .linear
.return:
ret
