// Small helpers on top of GSAP. Each shot's animation is written in the shot's own time
// (0 = the shot starts), and is placed at that <section>'s data-start. So a shot can move
// or stretch without anyone rewriting the numbers in the shots after it.
window.Film = (() => {
  const main = gsap.timeline({ paused: true });
  const $ = (sel) => document.querySelector(sel);
  const cues = JSON.parse($("#cues").textContent);

  // The local time of a named cue. The sound script reads the same list, so picture and sound agree.
  function at(id) {
    const c = cues.find((x) => x.id === id);
    if (!c) throw new Error("No cue called " + id);
    return c.at;
  }

  function shot(id, build) {
    const s = document.getElementById(id);
    const t = gsap.timeline();
    build(t, Number(s.dataset.duration));
    main.add(t, Number(s.dataset.start));
  }

  function el(tag, cls, text, parent) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }

  // Words drop in one after another.
  const words = (t, sel, start, stagger = 0.09) =>
    t.fromTo(sel, { y: 90, opacity: 0, rotation: -3 }, { y: 0, opacity: 1, rotation: 0, duration: 0.45, ease: "back.out(1.7)", stagger }, start);

  // A line, card or button arrives.
  const rise = (t, sel, start) =>
    t.fromTo(sel, { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.35, ease: "power2.out" }, start);

  // The punchline lands.
  const stamp = (t, sel, start, tilt = -4) =>
    t.fromTo(sel, { scale: 2.4, opacity: 0, rotation: tilt + 10 }, { scale: 1, opacity: 1, rotation: tilt, duration: 0.32, ease: "back.out(1.9)" }, start);

  // Slow drift, so a held shot never looks frozen.
  const drift = (t, sel, len) =>
    t.fromTo(sel, { scale: 0.985 }, { scale: 1.025, duration: len, ease: "none" }, 0);

  // Text typed a character at a time. Returns the time the last character appears.
  function type(t, sel, text, start, step = 0.05) {
    const host = $(sel);
    [...text].forEach((ch, i) => {
      const s = el("span", "", ch, host);
      s.style.opacity = 0;
      t.set(s, { opacity: 1 }, start + i * step);
    });
    return start + (text.length - 1) * step;
  }

  // One caption for one step of the demo, in the band kept free for it.
  function caption(t, hostSel, text, from, to) {
    const c = el("div", "cap", undefined, $(hostSel));
    el("span", "", text, c);
    t.fromTo(c, { y: -30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.22, ease: "back.out(1.8)" }, from);
    t.to(c, { y: -24, opacity: 0, duration: 0.15, ease: "power2.in" }, to);
  }

  // A finger or pointer press on a target. The dot has to be a child of the target.
  function press(t, dotSel, targetSel, time) {
    t.fromTo(dotSel, { scale: 1.8, opacity: 0 }, { scale: 1, opacity: 0.85, duration: 0.25, ease: "power2.out" }, time - 0.3);
    t.to(targetSel, { scale: 0.96, duration: 0.07, yoyo: true, repeat: 1 }, time);
    t.to(dotSel, { scale: 1.6, opacity: 0, duration: 0.3 }, time + 0.08);
  }

  // Call once, after the last shot.
  function finish(compositionId) {
    main.set({}, {}, Number($("#root").dataset.duration));
    window.__timelines = window.__timelines || {};
    window.__timelines[compositionId] = main;
    main.seek(0);
  }

  return { at, shot, el, words, rise, stamp, drift, type, caption, press, finish };
})();
