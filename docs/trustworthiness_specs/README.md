# ScrewDetection specifications

The current paper roots and their native-journal property interface are in
[`screw-detection/`](screw-detection/README.md). They use the classic Phase and
Knowledge journals and retain the later callback, evidence, service and domain
checks. Set `TC_ROOTS` to that directory for the integration tests.

Sahar's original [`maple_k.dsrv`](maple_k.dsrv), [`maple_k.lola`](maple_k.lola)
and [P1–P15 catalogue](original-p1-p15.md) are preserved byte for byte from
upstream `dec31d4ef96d99034f384cfadf0fc0dab8bf49c0`. Those specifications use
the original event/latest-value input contract. The current `sahar.dsrv` is a
journal-based formulation of the same finding families; it is not a substitute
for the original specification when comparing property sets.

The [TC event profile](events/README.md) includes the Redis input configuration,
P1–P15 dashboard and fault scenarios from the TC integration branch.
