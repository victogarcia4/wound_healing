"use strict";
const $ = (id) => document.getElementById(id);
const video = $("film"),
  sound = $("listen"),
  experiment = $("explain");
let player = video,
  current = -1,
  shortcuts = true;
try {
  shortcuts = localStorage.getItem("wound_healing-keys") !== "off";
} catch {}
// Browsers commonly block external caption requests under file://.
if (location.protocol === "file:" && typeof VTTCue === "function") {
  const track = video.querySelector("track");
  track.remove();
  const local = video.addTextTrack("captions", "English", "en");
  local.mode = "hidden";
  for (const [start,end,line] of [[1.0, 4.745, "Why can one scrape stay dry while\nanother leaves a spot of blood?"], [4.985, 8.495, "A shallow scrape confined to\nthe epidermis misses blood"], [8.495, 12.144, "vessels. Basal cells can\ndivide to replace lost cells."], [12.384, 16.087, "Watch what changes when the cut\nreaches the vascular dermis."], [16.327, 21.16, "A deeper wound needs both a new surface\nand a repair of its supporting tissue."], [22.57, 25.825, "A damaged vessel briefly\nnarrows, slowing blood loss."], [26.065, 29.319, "Platelets stick to the injured\nsite and gather into a plug."], [29.559, 34.265, "Fine strands of fibrin then reinforce\nthat plug and trap red blood cells."], [34.505, 36.659, "The clot helps seal the leak. At the"], [36.659, 39.253, "surface, dried material can form a scab."], [40.663, 44.388, "Nearby vessels widen and become\nmore permeable. Extra blood"], [44.388, 48.568, "flow brings warmth, and escaping\nfluid contributes to swelling."], [48.808, 51.444, "Watch the pale cell squeeze\nthrough the vessel wall."], [51.684, 55.092, "Neutrophils arrive early.\nMacrophages engulf debris"], [55.092, 58.373, "and release signals that\nhelp organize repair."], [58.613, 61.441, "Inflammation can occur\neven in a clean wound."], [62.851, 65.717, "The next phase overlaps\nwith inflammation. Look at"], [65.717, 68.837, "the spindle-shaped fibroblasts\nmoving into the gap."], [69.077, 73.59, "They deposit collagen and other\ncomponents of the extracellular matrix."], [73.83, 76.496, "This loose framework,\ntogether with new vessels"], [76.496, 79.133, "and repair cells, forms\ngranulation tissue."], [79.373, 82.713, "The wound now has a living\nfoundation for a new surface."], [84.123, 87.12, "Building new tissue costs\nenergy. How do oxygen"], [87.12, 90.001, "and nutrients reach\nthe center of the gap?"], [90.241, 92.538, "Endothelial cells sprout from existing"], [92.538, 95.459, "vessels and grow toward\nsignals in the wound."], [95.699, 99.25200000000001, "As branches connect, blood can\nflow through new capillary loops."], [99.49199999999999, 102.277, "A poor blood supply can\nslow this part of repair."], [103.687, 105.74600000000001, "Look beneath the temporary crust."], [105.74600000000001, 108.755, "Keratinocytes migrate\ninward from both edges."], [108.995, 112.762, "Cell division behind the advancing\nfronts supplies more cells."], [113.00200000000001, 115.393, "Deeper in the wound, myofibroblasts pull"], [115.393, 117.985, "on the matrix and draw the edges closer."], [118.225, 120.612, "When the sheets meet,\nthe barrier begins to"], [120.612, 123.25, "recover. The tissue\nbelow is still changing."], [124.66, 127.525, "A closed wound can still\nbe weak. Over weeks and"], [127.525, 130.411, "months, collagen is\nbroken down and replaced."], [130.651, 134.823, "Watch the loose strands become thicker\nbundles that better resist tension."], [135.063, 138.445, "Many of the extra vessels\nregress as the scar matures."], [138.685, 140.798, "Even a mature scar usually has less"], [140.798, 143.412, "tensile strength than the original skin."], [144.822, 148.333, "Keep track of the two marks at\nthe edges of the original wound."], [148.573, 151.486, "A hypertrophic scar stays\nwithin those boundaries."], [151.726, 155.834, "A keloid can extend beyond them\nas excess collagen accumulates."], [156.074, 159.02100000000002, "To distinguish these patterns,\ncompare the footprint"], [159.02100000000002, 161.995, "of the scar with the size\nof the original injury."]]) local.addCue(new VTTCue(start,end,line));
}
const slides = chapters.map((_, i) => "scene" + i);
const stamp = (t) =>
  String(Math.floor(t / 60)).padStart(2, "0") +
  ":" +
  String(Math.floor(t % 60)).padStart(2, "0");
const press = (el, b) => el.setAttribute("aria-pressed", String(b));
$("chapters").innerHTML = chapters
  .map(
    (ch, i) =>
      "<button><b>" +
      String(i + 1).padStart(2, "0") +
      "</b><span>" +
      ch.title +
      "</span><time>" +
      stamp(ch.start) +
      "</time></button>",
  )
  .join("");
const buttons = [...$("chapters").children];
buttons.forEach(
  (b, i) =>
    (b.onclick = () =>
      jump(
        chapters[i].start + 0.46,
        !player.paused,
        window.innerWidth <= 1040,
      )),
);
function update() {
  const t = player.currentTime;
  const n = Math.max(
    0,
    chapters.findLastIndex((ch) => ch.start <= t),
  );
  const ch = chapters[n];
  if (n !== current) {
    buttons.forEach((b, i) => b.setAttribute("aria-current", String(i === n)));
    $("where").textContent = String(n + 1).padStart(2, "0") + "  /  " + ch.loc;
    const still = $("still").querySelector("img");
    still.src = "media/" + slides[n] + ".jpg";
    still.alt = descriptions[n];
    current = n;
  }
  const phrase = ch.lines.findLast((l) => l[0] <= t);
  $("words").textContent =
    t >= ch.end
      ? "Created by Dr. Victor Garcia Martinez, MSN-FNP, RN · Lone Star College-North Harris"
      : phrase?.[2] || (n === 0 ? ch.lines[0][2] : descriptions[n]);
  $("watch").textContent = player.ended
    ? "Replay journey"
    : player.paused
      ? "Play journey"
      : "Pause journey";
}
function toggle() {
  if (player.paused)
    player.play().catch(() => {
      $("words").textContent = "Use the media controls to start playback.";
    });
  else player.pause();
}
function jump(t, resume = false, focus = false) {
  experiment.pause();
  player.pause();
  player.currentTime = t;
  update();
  if (resume) toggle();
  if (focus) {
    $("journey").focus();
    $("journey").scrollIntoView({ block: "start" });
  }
}
function mode(reduce) {
  const next = reduce ? sound : video;
  if (next === player) return;
  player.pause();
  const t = player.currentTime;
  next.preload = "metadata";
  next.volume = player.volume;
  next.muted = player.muted;
  next.defaultPlaybackRate = next.playbackRate = player.playbackRate;
  next.currentTime = t;
  player = next;
  video.hidden = reduce;
  $("still").hidden = !reduce;
  press($("motion"), reduce);
  $("cc").hidden = reduce;
  update();
}
$("watch").onclick = toggle;
$("motion").onclick = () => mode(player === video);
document.addEventListener("lsc-accessibility-change", (e) =>
  mode(e.detail.reduceMotion),
);
mode(window.LSCAccessibility?.prefersReducedMotion() || false);
for (const el of [sound, video]) {
  for (const ev of ["play", "timeupdate", "pause", "ended", "seeked"])
    el.addEventListener(ev, () => {
      if (el === player) update();
    });
  el.onplay = () => experiment.pause();
  el.onratechange = () => {
    if (el === player) {
      $("rate").value = el.playbackRate + "×";
      experiment.playbackRate = el.playbackRate;
    }
  };
  el.onvolumechange = () => {
    experiment.volume = el.volume;
    experiment.muted = el.muted;
  };
}
experiment.onplay = () => player.pause();
$("rate").onchange = () =>
  (player.defaultPlaybackRate = player.playbackRate =
    parseFloat($("rate").value));
function captions() {
  const track = video.textTracks[0];
  track.mode = track.mode === "showing" ? "disabled" : "showing";
  press($("cc"), track.mode === "showing");
}
$("cc").onclick = captions;
video.textTracks.onchange = () =>
  press($("cc"), video.textTracks[0].mode === "showing");
update();
function showDialog(script) {
  player.pause();
  experiment.pause();
  $("dialogtitle").textContent = script ? "Transcript" : "Keyboard shortcuts";
  $("inside").innerHTML = script
    ? '<a href="transcript.txt">Descriptive transcript</a>' +
      chapters
        .map(
          (ch, i) =>
            "<h3>" +
            ch.title +
            '</h3><p class="muted">' +
            descriptions[i] +
            "</p>" +
            ch.lines
              .map(
                ([t, end, s]) =>
                  '<button data-sec="' +
                  t +
                  '"><time>' +
                  stamp(t) +
                  "</time>" +
                  s +
                  "</button>",
              )
              .join(""),
        )
        .join("")
    : "<p><b>K</b> plays or pauses the journey.</p><p><b>J</b> goes back 10 seconds. <b>L</b> skips ahead 10 seconds.</p><p><b>C</b> toggles video captions.</p><p><b>T</b> opens the transcript. Select a line to hear it.</p><p><b>Alt + A</b> opens accessibility preferences.</p><p><b>Escape</b> closes a dialog.</p><p>These shortcuts are active outside media controls, form fields and dialogs.</p>";
  if (!script) {
    const label = document.createElement("label"),
      checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = shortcuts;
    checkbox.onchange = () => {
      shortcuts = checkbox.checked;
      try {
        localStorage.setItem("wound_healing-keys", shortcuts ? "on" : "off");
      } catch {}
    };
    label.append(checkbox, "Enable single-letter shortcuts");
    $("inside").prepend(label);
  }
  $("modal").showModal();
  $("modal").scrollTop = 0;
}
$("inside").onclick = (e) => {
  const b = e.target.closest("[data-sec]");
  if (b) {
    $("modal").close();
    jump(+b.dataset.sec, true, true);
  }
};
$("script").onclick = () => showDialog(true);
$("keys").onclick = () => showDialog(false);
$("close").onclick = () => $("modal").close();
document.addEventListener("keydown", (e) => {
  if (
    !shortcuts ||
    e.altKey ||
    e.ctrlKey ||
    e.metaKey ||
    document.querySelector("dialog[open]") ||
    e.target.closest("input,select,audio,video,textarea")
  )
    return;
  const key = e.key.toLowerCase();
  if (key === "k") toggle();
  if (key === "j" || key === "l")
    jump(
      Math.max(
        0,
        Math.min(
          player.duration || chapters.at(-1).end + 4,
          player.currentTime + (key === "j" ? -10 : 10),
        ),
      ),
      !player.paused,
    );
  if (key === "c" && player === video) captions();
  if (key === "t") showDialog(true);
});

// Keep each exercise in progress when learners switch to the atlas or another activity.
document.querySelector(".studyLink").onclick = () => {
  player.pause();
  experiment.pause();
};
document.querySelectorAll("[data-view]").forEach((button) => {
  button.onclick = () => {
    player.pause();
    experiment.pause();
    document
      .querySelectorAll("[data-view]")
      .forEach((b) => press(b, b === button));
    document
      .querySelectorAll(".activity")
      .forEach((panel) => (panel.hidden = panel.id !== button.dataset.view));
  };
});
function shuffle(items) {
  const pool = [...items];
  for (let j = pool.length - 1; j > 0; j--) {
    const i = Math.floor(Math.random() * (j + 1));
    [pool[i], pool[j]] = [pool[j], pool[i]];
  }
  return pool;
}
function photo(pic, tissue) {
  pic.src = "slides/" + tissue.id + ".jpg";
  pic.alt = tissue.shape;
}
function deck(root, title, build) {
  let cards, n, points;
  function restart(focus = true) {
    cards = build();
    n = points = 0;
    render(focus);
  }
  function render(focus) {
    const { item, prompt, choices, why, correct } = cards[n];
    if (item) photo($("specimen"), item);
    root.innerHTML =
      '<div class="row"><h2 class="grow">' +
      title +
      '</h2><button class="reset">Restart</button></div>' +
      '<p class="muted">' +
      (n + 1) +
      " of " +
      cards.length +
      ' · <span class="points">' +
      points +
      "</span> correct on the first try</p>" +
      '<h3 tabindex="-1">' +
      prompt +
      '</h3><div class="answers"></div>' +
      '<p class="feedback" role="status"></p><button class="primary advance" hidden>Next</button>';
    const next = root.querySelector(".advance");
    const status = root.querySelector(".feedback");
    const answers = root.querySelector(".answers");
    root.querySelector(".reset").onclick = () => restart();
    if (focus) {
      root.querySelector("h3").focus({ preventScroll: true });
      (item ? $("identify") : root).scrollIntoView({ block: "start" });
    }
    let first = true,
      solved = false;
    choices.forEach((choice, i) => {
      const b = document.createElement("button");
      b.textContent = choice;
      b.onclick = () => {
        if (solved || b.getAttribute("aria-disabled") === "true") return;
        b.setAttribute("aria-disabled", "true");
        if (i !== correct) {
          first = false;
          b.textContent = choice + " · Try again";
          b.className = "miss";
          status.textContent =
            "Try another answer. " +
            (item
              ? item.shape
              : "Use the atlas to compare the choices, then try again.");
          return;
        }
        solved = true;
        if (first) points++;
        root.querySelector(".points").textContent = points;
        b.textContent = choice + " · Correct";
        b.className = "success";
        for (const other of answers.children)
          other.setAttribute("aria-disabled", "true");
        status.textContent = "Correct. " + why;
        if (n === cards.length - 1) {
          status.textContent +=
            " You finished with " +
            points +
            " of " +
            cards.length +
            " correct on the first try.";
          next.textContent = "Try a new round";
        }
        next.hidden = false;
      };
      answers.append(b);
    });
    next.onclick = () => {
      n++;
      if (n === cards.length) restart();
      else render(true);
    };
  }
  restart(false);
}
function specimenCard(t, show) {
  const similar = shuffle(atlas.filter((a) => a !== t && a.group === t.group));
  const rest = shuffle([]);
  const options = shuffle([t, ...similar.concat(rest).slice(0, 3)]);
  return {
    item: show ? t : null,
    prompt: show ? t.prompt : t.job,
    choices: options.map((x) => x.name),
    correct: options.indexOf(t),
    why: t.name + ". " + (show ? t.job : t.shape),
  };
}
deck($("idRound"), "Identify a model", () => {
  return shuffle(atlas.filter(t=>t.prompt)).slice(0,8).map(t=>specimenCard(t,true));
});
deck($("jobRound"), "Match the function or process", () =>
  shuffle(atlas.filter(t=>t.prompt)).map(t=>specimenCard(t,false)),
);
deck($("testRound"), "Check your understanding", () =>
  shuffle(questions).map(([prompt, choices, correct, why]) => ({
    prompt,
    choices,
    correct,
    why,
  })),
);

atlas.forEach((t, i) => $("slide").add(new Option(t.id + " · " + t.name, i)));
function selectSlide(i) {
  i = (i + atlas.length) % atlas.length;
  $("slide").selectedIndex = i;
  const t = atlas[i];
  photo($("atlasPic"), t);
  $("full").href = $("atlasPic").src;
  $("facts").innerHTML =
    '<p class="muted">' +
    t.group +
    " · View " +
    t.id +
    "</p><h3>" +
    t.name +
    "</h3><p><b>Look for</b> " +
    t.shape +
    "</p><p><b>Video chapter</b> " +
    t.site +
    ".</p><p><b>Connection</b> " +
    t.job +
    "</p>";
  $("revisit").hidden = t.chapter === undefined;
  $("revisit").onclick = () =>
    jump(chapters[t.chapter].start + 0.38, true, true);
}
$("slide").onchange = () => selectSlide($("slide").selectedIndex);
$("nextSlide").onclick = () => selectSlide($("slide").selectedIndex + 1);
$("prevSlide").onclick = () => selectSlide($("slide").selectedIndex - 1);
selectSlide(0);
problems.forEach(([s], i) => $("condition").add(new Option(s, i)));
function reveal(visible) {
  $("effect").hidden = !visible;
  $("reveal").textContent = visible ? "Hide explanation" : "Reveal explanation";
  $("reveal").setAttribute("aria-expanded", String(visible));
  if (!visible) experiment.pause();
}
function setCase() {
  const i = $("condition").selectedIndex;
  reveal(false);
  const [, question, scene] = problems[i];
  $("predict").textContent = question;
  $("result").textContent = cases[i];
  experiment.src = "media/case" + i + ".mp3";
  experiment.playbackRate=player.playbackRate;
  $("casepic").src = "media/scene" + scene + ".jpg";
  $("casepic").alt = descriptions[scene];
}
$("condition").onchange = setCase;
$("caseReset").onclick=()=>{$("condition").selectedIndex=0; setCase(); $("condition").focus();};
$("reveal").onclick = () => reveal($("effect").hidden);
setCase();
