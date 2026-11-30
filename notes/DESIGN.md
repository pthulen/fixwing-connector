---
title: Design notes
product: VTOL wing connector
status: draft
tags: [design, cad, rc, vtol]
---

# Design notes

## Problem

Foam-board fixed-wing VTOL (AeroStuff FPV style) with a three-piece wing. A
square dowel spar runs through the centre section and into both outer
sections. The dowel aligns the sections but doesn't stop the outer wings
sliding off or twisting, so they are taped on. Replace the tape with a
printed connector that clicks together and can be released for transport.

## Requirements

- One two-piece connector per wing joint (two joints).
- Fits around the square dowel; reaches no more than 10 mm fore and aft of
  it (the wing is flat there, curving beyond).
- Replaces the foam around the dowel, flush with both wing skins.
- Clicks together; stops the wing sliding off the dowel and rotating.
- Releasable by hand for transport.
- Centre half glued to the dowel; outer half glued into the outer wing.
- Test prints in PLA, final parts in PETG.

## Key measurements

| What | Measured (mm) | Notes |
| --- | --- | --- |
| Square dowel side | 9.54 | calipers, several spots and sides |
| Foam board (Readi-Board) | 5.0 | |
| Wing thickness at the dowel | 19.5 | 2 x 5 mm foam + dowel; dowel touches both skins |

## Decisions

- **Side-release-buckle style latch.** Two springy arms on the centre half
  slide into channels in the outer half; their hooks pop up into windows in
  the top skin. The hook's flat face holds the wing on; pressing both hooks
  down (fingernail or pen tip) releases it. The windows also show that both
  hooks are latched.
- **Arms on the centre half**, flat face on the outer wing: the outer wings get
  handled and stacked in transport, so they carry nothing that sticks out.
- **One arm per flange** (fore and aft of the dowel), keeping everything
  within 10 mm of the dowel. The square dowel plus the flat joint faces resist
  rotation; the arms in their channels add more.
- **Both halves print upside down** (top skin on the bed): smooth flush outer
  face, no supports (short bridges only), and the arms bend along the layers,
  which is much stronger than bending across them.
- **Arms 18 mm long, 1.6 mm thick**: 1.7% peak strain when clicking, below
  PLA's ~2% (PETG manages ~4%). `model.build()` refuses designs over
  `printer.SNAP_MAX_STRAIN`.
- **Dowel holes = dowel + `CLEARANCE_SLIP` per side** (9.94 mm): a sliding fit
  in the outer half, a glue gap in the centre half.
- **Spanwise play = `CLEARANCE_PRESS`** (0.1 mm) between hook and window edge.

## Fitting

1. Cut both foam skins away over the connector footprint: 29.5 mm (chord) by
   15 mm on the centre section and by 22 mm on the outer wing, at the root.
2. Glue the centre half onto the dowel with its joint face flush with the end
   of the centre section, windows/hooks on the TOP skin side.
3. Slide the outer half onto the dowel, click it onto the centre half, and
   glue it into the outer wing in that position, so both line up exactly.
   Keep glue out of the channels and windows.
