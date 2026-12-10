const status = document.querySelector("#status");
const fader = document.querySelector("#fade");
let context;

const decks = ["A", "B"].map(name => {
  const view = document.querySelector("#deck").content.firstElementChild.cloneNode(true);
  document.querySelector("#decks").append(view);
  view.querySelector("h2").textContent = `デッキ ${name}`;
  const audio = new Audio();
  const play = view.querySelector(".play");
  const cue = view.querySelector(".cue");
  const bpm = view.querySelector(".bpm");
  const rate = view.querySelector(".rate");
  const track = view.querySelector(".track");
  let url;
  let playRequest = 0;
  let lastTap = 0;
  let intervals = [];

  function resetTempo() {
    audio.playbackRate = 1;
    rate.textContent = "";
  }

  view.querySelector("input[type=file]").addEventListener("change", ({target}) => {
    const file = target.files[0];
    if (!file) return;
    stop();
    if (url) URL.revokeObjectURL(url);
    url = URL.createObjectURL(file);
    audio.src = url;
    bpm.value = "";
    lastTap = 0;
    intervals = [];
    resetTempo();
    track.textContent = file.name;
    play.disabled = cue.disabled = false;
    status.textContent = "";
  });
  function stop() {
    playRequest += 1;
    audio.pause();
  }

  play.addEventListener("click", async () => {
    if (!audio.paused) {
      stop();
      return;
    }
    const request = ++playRequest;
    try {
      if (!context) {
        context = new AudioContext();
        for (const deck of decks) {
          deck.gain = context.createGain();
          context.createMediaElementSource(deck.audio).connect(deck.gain);
          deck.gain.connect(context.destination);
        }
        applyFade();
      }
      await context.resume();
      if (request === playRequest) await audio.play();
    } catch {
      if (request === playRequest) {
        status.textContent = `デッキ ${name} を再生できませんでした。`;
      }
    }
  });
  cue.addEventListener("click", () => { audio.currentTime = 0; });
  audio.addEventListener("error", () => {
    status.textContent = `デッキ ${name} の音源を読み込めませんでした。`;
    play.disabled = cue.disabled = true;
  });
  for (const event of ["play", "pause", "ended"]) {
    audio.addEventListener(event, () => {
      const playing = !audio.paused && !audio.ended;
      view.classList.toggle("playing", playing);
      play.textContent = playing ? "一時停止" : "再生";
    });
  }
  view.querySelector(".tap").addEventListener("click", () => {
    const now = performance.now();
    const elapsed = now - lastTap;
    if (lastTap && elapsed >= 200 && elapsed <= 2000) {
      intervals = [...intervals.slice(-5), elapsed];
      const total = intervals.reduce((sum, interval) => sum + interval, 0);
      bpm.value = (60000 * intervals.length / total).toFixed(1);
      resetTempo();
    } else {
      intervals = [];
    }
    lastTap = now;
  });
  bpm.addEventListener("input", resetTempo);
  return {audio, bpm, rate, stop};
});

function applyFade() {
  if (!context) return;
  const angle = Number(fader.value) / 100 * Math.PI / 2;
  decks[0].gain.gain.setTargetAtTime(Math.cos(angle), context.currentTime, 0.015);
  decks[1].gain.gain.setTargetAtTime(Math.sin(angle), context.currentTime, 0.015);
}

fader.addEventListener("input", applyFade);
document.querySelector("#stop").addEventListener("click", () => {
  for (const deck of decks) deck.stop();
  status.textContent = "両デッキを停止しました。";
});
document.querySelector("#match").addEventListener("click", () => {
  const [a, b] = decks;
  if (!a.bpm.validity.valid || !b.bpm.validity.valid || !a.bpm.value || !b.bpm.value) {
    status.textContent = "両デッキに30〜300のBPMを入力してください。";
    return;
  }
  const ratio = a.bpm.valueAsNumber / b.bpm.valueAsNumber;
  if (ratio < 0.75 || ratio > 1.25) {
    status.textContent = "テンポ差が25%を超えるため、調整を保留しました。";
    return;
  }
  b.audio.playbackRate = ratio;
  b.rate.textContent = `再生テンポ ${a.bpm.valueAsNumber.toFixed(1)} BPM`;
  status.textContent = "Bのテンポを合わせました。拍位置はキューで合わせてください。";
});
