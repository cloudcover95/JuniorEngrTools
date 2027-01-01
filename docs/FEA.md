# FEA x web3node

JuniorEngrTools slot8: `fea/fea.py` (truss;
`fea/basic_fea.py` beam/3D estimate unchanged),
tests `tests/test_fea.py`. Same module as
JuniorAssets fea190, MIT.

Linear-elastic 2D truss, stdlib solver, quantized
receipt. Structured model in, exact ints out.

- Nodes milli-mm, area milli-mm2, E MPa, load
  milli-N. Float internal only; seals carry disp
  micro-mm + stress milli-MPa ints. No numpy/SVD.
- Web3node: stress sign trit (+ tension / -
  compression / 0 deadband), magnitude milli
  outside, prob never off trit. Trit dim64,
  scorer 11dot-9ham gate-320 etched/photon/passed,
  margin0 photon-held. Slot13 web3node.
- Singular = mechanism, refused, no silent
  regularization. Equilibrium residual reported.
- Flagstaff 6-vote pore deny=held, 45W deny,
  close-linked, flags false, JUNIOR_SVD=0.
  Deformed nodes milli for CAD189 emit, render
  skip_absent, glb_claim=false.
- Honest: bench solver only. No nonlinear, contact,
  buckling, fatigue, dynamics, certification.
- Compliance: MIT AS IS, not responsible. Not
  engineering/safety advice, no certification a
  structure is safe/fit. Operator verifies model,
  loads, material, code. If unsure, do not build.
