// One shared <audio> for the whole page, so only one preview can ever play.
// Clicking another song stops the current one and starts the new one from 0:00.
(function () {
  const audio = new Audio();
  audio.preload = "none";
  let current = null; // the .track element that owns the audio right now

  const bar = document.getElementById("now-playing");
  const npTitle = document.getElementById("np-title");
  const npArtist = document.getElementById("np-artist");
  const npArt = document.getElementById("np-art");
  const npToggle = document.getElementById("np-toggle");
  const npBar = document.getElementById("np-bar");

  function setState(track, state) {
    track.classList.toggle("is-playing", state === "playing");
    track.classList.toggle("is-paused", state === "paused");
    track.classList.toggle("is-loading", state === "loading");
    const btn = track.querySelector(".play-btn");
    if (btn) btn.setAttribute("aria-label", (state === "playing" ? "Pause " : "Play ") + track.dataset.title);
  }

  function resetTrack(track) {
    setState(track, "stopped");
    const fill = track.querySelector(".track-bar span");
    if (fill) fill.style.width = "0%";
  }

  function showBar(track) {
    npTitle.textContent = track.dataset.title;
    npArtist.textContent = track.dataset.artist;
    npArt.src = track.dataset.art || "";
    npArt.hidden = !track.dataset.art;
    bar.hidden = false;
    document.body.classList.add("has-player");
  }

  function playTrack(track) {
    if (current && current !== track) {
      audio.pause();          // stop the old song straight away
      resetTrack(current);
    }
    if (current !== track) {
      current = track;
      audio.src = track.dataset.preview; // new src always starts at the beginning
      setState(track, "loading");
      showBar(track);
    }
    const p = audio.play();
    if (p && p.catch) p.catch(err => { if (err.name !== "AbortError") markBroken(track); });
  }

  function markBroken(track) {
    resetTrack(track);
    track.classList.add("no-preview");
    track.removeAttribute("data-preview");
    const btn = track.querySelector(".play-btn");
    if (btn) btn.disabled = true;
    let status = track.querySelector(".track-status");
    if (!status) {
      status = document.createElement("div");
      status.className = "track-status";
      track.querySelector(".track-main").appendChild(status);
    }
    status.textContent = "This preview isn't available anymore.";
    if (current === track) { current = null; bar.hidden = true; document.body.classList.remove("has-player"); }
  }

  function toggle(track) {
    if (track === current && !audio.paused) audio.pause();
    else playTrack(track);
  }

  // Event delegation: also works for songs added later (the local section)
  document.addEventListener("click", e => {
    const btn = e.target.closest(".play-btn");
    if (!btn || btn.disabled) return;
    const track = btn.closest(".track");
    if (track && track.dataset.preview) toggle(track);
  });

  npToggle.addEventListener("click", () => { if (current) toggle(current); });

  audio.addEventListener("playing", () => { if (current) setState(current, "playing"); npToggle.classList.remove("paused"); npToggle.setAttribute("aria-label", "Pause"); });
  audio.addEventListener("pause", () => { if (current) setState(current, "paused"); npToggle.classList.add("paused"); npToggle.setAttribute("aria-label", "Play"); });
  audio.addEventListener("waiting", () => { if (current) setState(current, "loading"); });
  audio.addEventListener("error", () => { if (current && audio.src) markBroken(current); });

  audio.addEventListener("timeupdate", () => {
    if (!current || !audio.duration) return;
    const pct = (audio.currentTime / audio.duration) * 100 + "%";
    npBar.style.width = pct;
    const fill = current.querySelector(".track-bar span");
    if (fill) fill.style.width = pct;
  });

  // When a preview ends, move on to the next playable song in the same list
  audio.addEventListener("ended", () => {
    const done = current;
    resetTrack(done);
    let next = done.nextElementSibling;
    while (next && !next.dataset.preview) next = next.nextElementSibling;
    if (next) playTrack(next);
    else { npToggle.classList.add("paused"); npBar.style.width = "0%"; }
  });

  // Space bar toggles playback (unless typing in a box)
  document.addEventListener("keydown", e => {
    if (e.code === "Space" && current && !/INPUT|TEXTAREA|BUTTON|A/.test(document.activeElement.tagName)) {
      e.preventDefault();
      toggle(current);
    }
  });
})();
