# Wound healing · Production handoff

## Production · December 15, 2026

[Open the live lesson](https://dr-garcia-wound-healing.netlify.app/) · [GitHub](https://github.com/victogarcia4/wound_healing) · [Chapter 6 portal](https://dr-garcia-integumentary-system.netlify.app/)

Netlify publishes the `app` directory automatically from `main`. In production, Chrome played the 720p video, loaded 46 English caption cues, tested all 8 scene links, and exercised speed, transcript seeking and listening mode. All five study activities, 14 atlas views, four case recordings, scoring, retries and resets were checked. Keyboard, narrow-screen and enlarged-text checks passed. The six axe scans reported no violations under the selected rules. Checks also verified the published video size, byte-range seeking, caption files and transcripts. Automated checks do not establish full accessibility. Screen reader and physical device review are still advisable.

Instructor approved the videos on December 15, 2026.

Created by Dr. Victor Garcia Martinez, MSN-FNP, RN  
Associate Professor  
Lone Star College-North Harris

## Local files

- The 1080p master is in `Video/Wound healing.mp4` with selectable English captions and 8 chapters plus closing credits. The folder includes a VTT file and Transcript.txt.
- The app uses `app/media/lesson.mp4`, external WebVTT over HTTP and an equivalent inline caption track when opened from disk. The transcript uses individual narration start times. The listening mode uses the same audio track and one still per chapter.
- The 4,002 frames run at 24 fps. Duration is 166.750 seconds. The master is 243,548,025 bytes and the 720p file is 41,147,068 bytes. The local `production/cache/media-report.json` records hashes.
- ModernGL rendered the cutaway models. Kokoro v1 af_heart narrated the English script at speed 1.02. The master, caches and voice weights are excluded from Git.
- The local chapter workspace holds shared authoring scripts, original materials, media checks and CH05 template adaptation. The standalone app runs independently. See `production/lesson.json` for narration, case prompts and explanations.

## Interpretation

The three-phase course outline groups initial hemostasis with early inflammation. The video separates hemostasis for clarity. Fibroblasts lay down matrix, myofibroblasts contribute to contraction and many extra capillaries regress. A scar can retain vessels.

The model uses simplified spatial relationships, enlarged details, compressed time and symbolic movement. Anatomical reference panels show normal structures. Public redistribution rights for supplied and third-party images have not been independently confirmed.

## Validation on December 15, 2026

Both encodes decoded end to end. The 46 ordered VTT cues reproduce the script text. Chrome 159.0.8154.59 exercised all chapters, 14 atlas views, every scored item, wrong answers, retries, restart, transcript seeking, media controls and all four case recordings. Desktop and narrow viewport checks found no page overflow. Six axe scans returned no violations in the selected WCAG rules. See the chapter test report for limits.

OpenStax, *Anatomy and Physiology 2e*, sections [4.6](https://openstax.org/books/anatomy-and-physiology-2e/pages/4-6-tissue-injury-and-aging), [5.1](https://openstax.org/books/anatomy-and-physiology-2e/pages/5-1-layers-of-the-skin), [5.4](https://openstax.org/books/anatomy-and-physiology-2e/pages/5-4-diseases-disorders-and-injuries-of-the-integumentary-system).
