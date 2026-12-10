;;! target = "x86_64-unknown-linux-gnu"
;;! test = "compile"
;;! flags = "-Ccompiler=cranelift -Ccranelift-has_sse41=false  -Osignals-based-traps=n"

(module
  (func (export "i64.trunc_f64_u") (param f64) (result i64)
    (i64.trunc_f64_u (local.get 0))
  )
)
;; wasm[0]::function[0]:
;;       movq    8(%rdi), %r10
;;       movq    0x10(%r10), %r10
;;       addq    $0x40, %r10
;;       cmpq    %rsp, %r10
;;       ja      0x2de
;;   15: pushq   %rbp
;;       movq    %rsp, %rbp
;;       subq    $0x20, %rsp
;;       movq    %r13, 0x10(%rsp)
;;       movq    %rdi, %r13
;;       ucomisd %xmm0, %xmm0
;;       movdqu  %xmm0, (%rsp)
;;       jp      0x101
;;       jne     0x101
;;   3a: movq    %r13, %rdi
;;       movdqu  (%rsp), %xmm0
;;       callq   0x253
;;       movabsq $13830554455654793216, %rax
;;       movq    %rax, %xmm1
;;       ucomisd %xmm0, %xmm1
;;       jae     0xea
;;   60: ucomisd 0xb8(%rip), %xmm0
;;       jae     0xd3
;;   6e: movdqu  (%rsp), %xmm2
;;       movabsq $0x43e0000000000000, %rax
;;       movq    %rax, %xmm1
;;       ucomisd %xmm1, %xmm2
;;       jae     0xa3
;;       jp      0x118
;;   92: cvttsd2si %xmm2, %rcx
;;       cmpq    $0, %rcx
;;       jge     0xc6
;;   a1: ud2
;;       movaps  %xmm2, %xmm0
;;       subsd   %xmm1, %xmm0
;;       cvttsd2si %xmm0, %rcx
;;       cmpq    $0, %rcx
;;       jl      0x11a
;;   b9: movabsq $9223372036854775808, %rax
;;       addq    %rax, %rcx
;;       movq    %rcx, %rax
;;       movq    0x10(%rsp), %r13
;;       movq    %rbp, %rsp
;;       popq    %rbp
;;       retq
;;   d3: movl    $6, %esi
;;   d8: movq    %r13, %rdi
;;   db: callq   0x280
;;   e0: movq    %r13, %rdi
;;   e3: callq   0x2b1
;;   e8: ud2
;;   ea: movl    $6, %esi
;;   ef: movq    %r13, %rdi
;;   f2: callq   0x280
;;   f7: movq    %r13, %rdi
;;   fa: callq   0x2b1
;;   ff: ud2
;;  101: movl    $8, %esi
;;  106: movq    %r13, %rdi
;;  109: callq   0x280
;;  10e: movq    %r13, %rdi
;;  111: callq   0x2b1
;;  116: ud2
;;  118: ud2
;;  11a: ud2
;;  11c: addb    %al, (%rax)
;;  11e: addb    %al, (%rax)
;;  120: addb    %al, (%rax)
;;  122: addb    %al, (%rax)
;;  124: addb    %al, (%rax)
;;  126: lock addb %al, (%r8)
;;  12a: addb    %al, (%rax)
;;  12c: addb    %al, (%rax)
;;  12e: addb    %al, (%rax)
