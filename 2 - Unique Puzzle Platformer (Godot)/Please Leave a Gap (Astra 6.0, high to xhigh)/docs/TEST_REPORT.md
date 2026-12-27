# Verification — five-room puzzle revision

## Automated physics suite

Godot 4.7.2, 120 Hz physics, isolated workspace-local user profile. The latest suite passes **53 assertions and ten physical traversals with zero failures**. Seven additional keyboard checks pass. Results are in `tests/qa_results.json`; rerun with `tools/verify.ps1`.

The harness steers the actual CharacterBody3D controller. It does not force room-completion flags. Tests cover:

- Counterweight moment, ink budget, settled arch clearance, incorrect direct-route torque, recording the solution by physically walking on the board, and walking the raised crossing into its exit.
- Courier travel along printed geometry, suspension above the plate, physical arrival at B, save/restore while held, replacement publication, actual rigid-body fall to the lower plate, and the second crossing.
- A wrong flat archive plan; walking the physical workshop ramps to record elevation; publishing the resulting footsteps; all three light conditions; and walking the resulting elevated crossing.
- A failed release-before-catcher sequence, rewind, physically recording a successful drawing, both actual falling weights, shutter opening, save/restore and physical traversal of the completed construction.
- A straight repair whose enlargement intersects the pillar; a bent repair; recording a physical walk over permanent model geometry plus the player's own ink; replacing the repair with that recorded copy; and crossing the enlargement.
- Completion of all five rooms, pause freezing an active falling object, and rejection of malformed coordinate data.
- Logical keys, physical keys, and the native injection case where logical Enter is paired with a different physical scan code. These exercise Godot's event routing, rather than calling the shortcut handlers directly.

The suite initially found ramp seam collisions, a capsule-clearance discontinuity in recorded heights, insufficient clearance at the enlarged low wall, an archive route that walked back through the side of its descending ramp, and a fragile turnaround at a weight catcher. Collision now uses the rendered triangles, recording samples the actual floor below the player, flat turns have rounded joins, and authored geometry provides clear ramp landings. The final route recordings pass without bypassing traversal.

## Rendering and package

Reference screenshots are rendered on the local NVIDIA RTX 3070 Laptop GPU. The title, live workshop and all five room overviews are inspected for layout and legibility. Lighting is adjusted after an initial capture exposed clipped highlights.

The Windows build uses a compiled PCK beside the bundled installed engine runtime. Development tests, capture scripts, logs and documentation resources are excluded from the PCK. The readme, design document, test report and engine licenses accompany the package.

Godot emits a root-certificate-store warning in the restricted QA profile. These offline tests make no network requests. This warning is separate from GDScript errors or failed assertions.

## Limits

Automated traversal establishes that intended solutions work with real controller and collision behavior. It does not establish how long a new player takes to discover them, the quality of the moment-to-moment game feel, or whether the difficulty is rewarding. There is no independently measured 30-minute playthrough and no claim that an inference-limited keyboard session substitutes for human difficulty testing.

## Native desktop check

The packaged executable was launched on the host and controlled through the computer-use skill's native mouse and keyboard API, separately from the physics harness. All five rooms were opened. Verified mouse selection, request cards, Enter, recording with E, pause/resume, tap-to-toggle walking and stopping, live counterweight feedback, overview, archive side view, optional hints, and missing-prerequisite messages for the courier and recursive recorder.

This found a real shortcut compatibility issue: injected Enter arrived with logical Enter but a different physical scan code. Shortcuts now prefer a valid logical code; movement accepts logical and physical bindings. A regression test covers that exact event. The desktop check also prompted a less obstructed archive inspection camera and a button that hides a hint without exposing the next hint.

**The native playthrough is partial.** All five complete solutions were traversed by the physics harness, not completed end-to-end through native peripheral input. The native API provides discrete key taps; toggle movement allowed a real drawing attempt, but the time between observations is too long for reliable fine route placement. No jump arcs or timing windows were changed to accommodate that latency, and no native completion is claimed. Independent human solution discovery and difficulty testing remain outstanding.
