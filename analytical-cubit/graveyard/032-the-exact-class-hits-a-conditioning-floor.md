# 032 · "The 0.93× leaf is a conditioning floor: ε_mach · |ε_off| · T_hold" (v0+21 Rec 2, my derivation)
WHAT IT WAS: The worst leaf on CI moved 9.2e-10. I derived a floor for every P computed through ~10⁷ radians of parked phase, ε_mach·|ε|·T ≈ 4.5e-9, and planned to widen the exact class to it.
KILLED BY: the kernel probe without SkylakeX. Haswell, Sandybridge and Prescott agree to 1e-13, four orders under the floor, and the spread does not grow with |ε_off| (S3 DEAD, ×0.2). Only the AVX-512 kernel disagrees, and it disagrees with all of them by the same 9.2e-10 CI saw.
CAUSE: The first probe included the odd kernel, so its spread was the odd kernel's offset, and it happened to sit under my bound and scale the way I expected (×8.6). A bound that is never reached can't be the cause, only a ceiling.
REPLACED BY: OPENBLAS_CORETYPE=Haswell pinned in the gate and CI (this machine already ran Haswell). No tolerance widened.
WHY IT'S KEPT: The derivation passed three of its own tests on the first run. One kernel removed from the sample killed it. Check what's IN the sample before trusting what it agrees with.
