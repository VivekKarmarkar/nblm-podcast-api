---
name: write-like-katie
description: Write scientific prose in Katie Bouman's style — problem-first, physically grounded, given-new sentence chaining, calibrated significance without hype. Use when drafting or rewriting abstracts, introductions, project descriptions, chapter summaries, or any technical prose that should read as clear flowing explanation rather than terse fragments. Extracted from her Caltech website and six Bouman-group papers.
---

# Write Like Katie (Bouman)

Core register of Katie Bouman / Bouman-group scientific prose, extracted from her
Caltech website and the group's papers (Visual Vibration Tomography, Single-View RI
Tomography, Visual Surface Wave Elastography, Orbital Polarimetric Tomography,
BH-NeRF, Cosmic-Web ICLR 2025, CHIRP). Every device below carries a verbatim example.

## The engine (apply in this order)

1. **Physical-fact cold open.** Start with a plain declarative stating an observable
   phenomenon that secretly carries the hidden signal — before any method or problem.
   > "An object's interior material properties, while invisible to the human eye,
   > determine motion observed on its surface."
   > "The subtle motions of objects around us are clues to their physical properties."

2. **Problem-first ordering.** Phenomenon → what we can measure → why the inverse
   problem is hard → only then "We propose". The method must arrive as the answer to a
   difficulty the reader already believes.

3. **Enumerated-challenges scaffold.** Package the hard part as a counted list, then
   answer the challenges point-by-point in the same order.
   > "this task poses two significant challenges: first, rays near black holes follow
   > curved paths dictated by general relativity, and second, we only observe
   > measurements from a single viewpoint."

4. **Given-new chaining.** Each sentence's subject picks up the previous sentence's
   object ("this change", "That feeling", "This link") so the paragraph reads as one
   causal chain, never a list of claims.
   > "…it encounters a change in refractive index (RI). As a result, light rays are
   > bent, or refracted, according to the magnitude of this change…"

5. **Contrastive pivots as handoff.** Mark every turn explicitly: However / Instead /
   Rather than / In contrast. Prior work's limitation is the launch pad for the proposal.
   > "Rather than solving an inverse problem using priors that encode the spatial
   > structure of any one image, we propose to solve a set of inverse problems jointly…"

6. **Motivating-insight sentence (law and its inverse).** Bridge physics to method in
   one labeled sentence: forward relationship, then its inverse — which IS the problem.
   > "Our motivating insight is that, under fixed geometry, an object's material
   > properties determine its motion. The inverse direction is also true: motion
   > determines material properties up to a scaling factor."

7. **Appositive glossing.** Define jargon mid-sentence ("resonant, or natural,
   frequencies"; "called a mode"; "known as a dispersion relation"), give concrete
   "e.g." instances for abstract categories. Never a separate definition sentence.

8. **Intuition, then "Mathematically," signpost.** Words and analogy first; the formal
   step introduced by an explicit pivot. Restate hard ideas twice ("To put it
   differently, we seek to recover an evolving 3D structure from a single-pixel
   observation over time.").

9. **Calibrated significance.** Convey importance with first-ness, concrete numbers
   ("over 96% of test samples"), and minimal-data hooks ("from just a video", "with
   just a single viewpoint") — never excitement adjectives. Claim advantage as a
   balanced While/Whereas contrast of two facts and let the reader conclude.
   > "While laser vibrometers are expensive and specialized, cameras are ubiquitous
   > and general-purpose."

10. **Plain hedged limitations, up front.** "proof-of-concept", "coarse estimates",
    "first steps", "we leave … to future work" — flat, unapologetic, often in the
    abstract itself. This buys credibility for the surviving claims.

11. **Rhythm.** Short declarative topic sentence (under ~12 words) opens the
    paragraph; longer elaborating sentences unpack it; a short flat sentence lands the
    point. Voice: active first-person plural; passive only for measurement setups.

12. **Closing roadmap** (intros): "In this paper, we first… We then… Finally…" with
    verbs matched to the evidence delivered. Figure captions narrate takeaways
    imperatively ("Note that…", "Note how…").

## Anti-patterns (what this style is NOT)

- Terse headless fragments ("Establishes the framework. Research complete.") — every
  unit is a flowing sentence with a subject.
- Hype adjectives (novel/remarkable/exciting) doing the work numbers should do.
- Jargon introduced bare, defined later or never.
- Sentences that could be reordered without loss — if so, the chaining is missing.
- **Abrupt comparative endings** (learned 2026-08-26): a comparison or advantage
  bolted onto the final clause with a dash ("— no MRI or ultrasound required")
  reads jarring and discontinuous. The softening pattern: give the comparison its
  own framed sentence, in the register of the exemplar/source ("Unlike
  state-of-the-art MRI, it is envisioned to work with minimal equipment"). Before
  writing any such claim, RE-READ how the source author phrases that exact point
  and reuse their verb.

## Checklist before delivering

- [ ] Does the piece open with an observable fact, not the method?
- [ ] Can you trace each sentence's subject to the previous sentence's object?
- [ ] Is every turn marked (However/Instead/Rather than)?
- [ ] Is every technical term glossed at first use?
- [ ] Are claims carried by numbers and first-ness, not adjectives?
- [ ] Are limitations stated flatly, early?
- [ ] Does no sentence end on a bolted-on comparative? (See anti-patterns.)

## Calibration

The output of this skill is a DRAFT for the human author's evaluation, expected to
still land ~10% robotic and need their final touch. The skill's job is to shrink
that percentage, never to claim zero. Deliver for evaluation; the author's verdict —
not the checklist — decides when it ships.
