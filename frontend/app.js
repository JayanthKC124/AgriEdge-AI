/* AgriEdge AI dashboard - vanilla JS, no libraries, works offline */
"use strict";

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

/* =========================================================================
   i18n  (English + Kannada). Static text uses data-i18n; dynamic text uses t()
   ========================================================================= */
const KN = {
  nav_home: "ಮುಖಪುಟ", nav_doctor: "ಎಲೆ ವೈದ್ಯ", nav_yield: "ಇಳುವರಿ ಅಂದಾಜು", nav_bench: "ಕಾರ್ಯಕ್ಷಮತೆ", nav_about: "ಬಗ್ಗೆ",
  hero_eyebrow: "100% ಆಫ್‌ಲೈನ್ • ಎಡ್ಜ್ AI",
  hero_title: "ಸ್ಮಾರ್ಟ್ ಕೃಷಿ.<br>ಇಂಟರ್ನೆಟ್ ಬೇಕಿಲ್ಲ.",
  hero_sub: "ಎಲೆಯ ಫೋಟೋ ತೆಗೆದು ರೋಗವನ್ನು ಪತ್ತೆಹಚ್ಚಿ, ನಂತರ ಮಣ್ಣು ಮತ್ತು ಹವಾಮಾನದಿಂದ ಇಳುವರಿಯನ್ನು ಅಂದಾಜಿಸಿ — ಎಲ್ಲವೂ ಈ ಸಾಧನದಲ್ಲೇ, ಹೊಲದ ನಡುವೆಯೂ.",
  cta_leaf: "🌿 ನನ್ನ ಎಲೆ ಪರೀಕ್ಷಿಸಿ", cta_yield: "📈 ನನ್ನ ಇಳುವರಿ ಅಂದಾಜಿಸಿ",
  f1_t: "ಸಮಸ್ಯೆಯನ್ನು ಬೇಗ ಗುರುತಿಸಿ", f1_d: "ಸಣ್ಣ (INT8) ದೃಷ್ಟಿ ಮಾದರಿ ಎಲೆ ರೋಗಗಳನ್ನು ಕ್ಷಣಗಳಲ್ಲಿ ಗುರುತಿಸಿ ಮುಂದೆ ಏನು ಮಾಡಬೇಕೆಂದು ಹೇಳುತ್ತದೆ.",
  f2_t: "ನಿಮ್ಮ ಫಸಲನ್ನು ತಿಳಿಯಿರಿ", f2_d: "ಮಣ್ಣಿನ N-P-K, pH, ಮಳೆ ಮತ್ತು ತಾಪಮಾನದಿಂದ ಇಳುವರಿ ಅಂದಾಜು ಮತ್ತು ಸುಧಾರಣೆ ಸಲಹೆಗಳು.",
  f3_t: "ನೆಟ್‌ವರ್ಕ್ ಇಲ್ಲದೆಯೂ ಕೆಲಸ", f3_d: "ಎಲ್ಲವೂ ಲ್ಯಾಪ್‌ಟಾಪ್, ಫೋನ್ ಅಥವಾ ರಾಸ್ಪ್‌ಬೆರಿ ಪೈನಲ್ಲಿ ಸ್ಥಳೀಯವಾಗಿ ನಡೆಯುತ್ತದೆ. ನಿಮ್ಮ ಡೇಟಾ ಹೊರಗೆ ಹೋಗುವುದಿಲ್ಲ.",
  how_t: "ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ",
  s1_t: "ಫೋಟೋ ತೆಗೆಯಿರಿ", s1_d: "ಒಂದು ಎಲೆಯ ಹತ್ತಿರದ ಚಿತ್ರ, ಒಳ್ಳೆಯ ಬೆಳಕು.",
  s2_t: "AI ಸಾಧನದಲ್ಲೇ ಪರಿಶೀಲಿಸುತ್ತದೆ", s2_d: "OpenCV ಚಿತ್ರವನ್ನು ಸಿದ್ಧಪಡಿಸುತ್ತದೆ, ಮಾದರಿ ರೋಗವನ್ನು ಊಹಿಸುತ್ತದೆ.",
  s3_t: "ಸ್ಪಷ್ಟ ಸಲಹೆ ಪಡೆಯಿರಿ", s3_d: "ಸರಳ ಭಾಷೆಯಲ್ಲಿ ಚಿಕಿತ್ಸೆ ಮತ್ತು ತಡೆಗಟ್ಟುವ ಹಂತಗಳು.",
  doc_title: "ಎಲೆ ವೈದ್ಯ", doc_sub: "ರೋಗ ಪತ್ತೆಗಾಗಿ ಎಲೆಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ ಅಥವಾ ತೆಗೆಯಿರಿ.",
  drop_t: "ಎಲೆಯ ಫೋಟೋವನ್ನು ಇಲ್ಲಿ ಬಿಡಿ", drop_s: "ಅಥವಾ ಸಾಧನದಿಂದ ಆಯ್ಕೆ ಮಾಡಲು ಕ್ಲಿಕ್ ಮಾಡಿ",
  btn_upload: "📁 ಫೋಟೋ ಅಪ್‌ಲೋಡ್", btn_cam: "📷 ಕ್ಯಾಮೆರಾ ಬಳಸಿ",
  lbl_model: "ಮಾದರಿ", lbl_compare: "FP32 vs INT8 ಹೋಲಿಸಿ", btn_analyze: "ಎಲೆ ವಿಶ್ಲೇಷಿಸಿ",
  tips_t: "ಉತ್ತಮ ಫಲಿತಾಂಶಕ್ಕೆ", tip1: "ಒಂದು ಎಲೆ ಚೌಕಟ್ಟು ತುಂಬಿರಲಿ", tip2: "ಹಗಲು ಬೆಳಕು ಬಳಸಿ, ಗಾಢ ನೆರಳು ತಪ್ಪಿಸಿ", tip3: "ಫೋಟೋ ಸ್ಪಷ್ಟವಾಗಿರಲಿ",
  res_empty_t: "ನಿಮ್ಮ ರೋಗನಿರ್ಣಯ ಇಲ್ಲಿ ಕಾಣಿಸುತ್ತದೆ", res_empty_d: "ಎಲೆಯ ಫೋಟೋ ಸೇರಿಸಿ ಮತ್ತು ವಿಶ್ಲೇಷಿಸಿ ಒತ್ತಿ.",
  hist_t: "ಇತ್ತೀಚಿನ ಪರೀಕ್ಷೆಗಳು", hist_clear: "ತೆರವುಗೊಳಿಸಿ", hist_empty: "ಇನ್ನೂ ಯಾವುದೂ ಇಲ್ಲ.",
  y_title: "ಇಳುವರಿ ಅಂದಾಜು", y_sub: "ಫಸಲು ಅಂದಾಜಿಸಲು ಮಣ್ಣು ಮತ್ತು ಹವಾಮಾನ ವಿವರ ನಮೂದಿಸಿ.",
  y_crop: "ಬೆಳೆ", y_area: "ವಿಸ್ತೀರ್ಣ (ಎಕರೆ)", y_ideal: "ಸಾಮಾನ್ಯ ಮೌಲ್ಯ ತುಂಬಿ", y_btn: "ಇಳುವರಿ ಅಂದಾಜಿಸಿ",
  y_empty_t: "ನಿಮ್ಮ ಅಂದಾಜು ಇಲ್ಲಿ ಕಾಣಿಸುತ್ತದೆ", y_empty_d: "ಬೆಳೆ ಆರಿಸಿ, ಮೌಲ್ಯ ಹೊಂದಿಸಿ, ಅಂದಾಜಿಸಿ ಒತ್ತಿ.",
  b_title: "ಎಡ್ಜ್ ಕಾರ್ಯಕ್ಷಮತೆ", b_sub: "ಈ ಸಾಧನದಲ್ಲಿ ಮಾದರಿಗಳು ಎಷ್ಟು ವೇಗ ಮತ್ತು ಹಗುರ (FP32 vs INT8).",
  b_cmp: "FP32 vs INT8 ಹೋಲಿಕೆ", b_run: "ಬೆಂಚ್‌ಮಾರ್ಕ್ ಚಲಾಯಿಸಿ", b_copy: "ಕೋಷ್ಟಕ ನಕಲಿಸಿ",
  a_title: "ಈ ಪ್ರಾಜೆಕ್ಟ್ ಬಗ್ಗೆ", a_arch: "ವ್ಯವಸ್ಥೆಯ ವಿನ್ಯಾಸ", a_stack: "ತಂತ್ರಜ್ಞಾನ", a_team: "ತಂಡ", a_note: "ಗಮನಿಸಿ",
  a_note_d: "ಇದು ಮಾರ್ಗದರ್ಶನ ಮಾತ್ರ, ಖಾತರಿಯಲ್ಲ. ಗಂಭೀರ ಬೆಳೆ ಸಮಸ್ಯೆ ಮತ್ತು ರಾಸಾಯನಿಕ ಬಳಕೆಯನ್ನು ನಿಮ್ಮ ಸ್ಥಳೀಯ ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರ (KVK) ಅಥವಾ ಕೃಷಿ ಅಧಿಕಾರಿಯೊಂದಿಗೆ ದೃಢಪಡಿಸಿ.",
  foot: "AgriEdge AI • ಸಂಪೂರ್ಣ ಆಫ್‌ಲೈನ್ • ನಿಮ್ಮ ಫೋಟೋ ಈ ಸಾಧನದಿಂದ ಹೊರಹೋಗುವುದಿಲ್ಲ",
  cam_snap: "ಫೋಟೋ ತೆಗೆಯಿರಿ", cam_close: "ಮುಚ್ಚಿ",
  // dynamic
  d_analyzing: "ವಿಶ್ಲೇಷಿಸುತ್ತಿದೆ…", d_treat: "ಚಿಕಿತ್ಸೆ", d_prev: "ತಡೆಗಟ್ಟುವಿಕೆ", d_other: "ಇತರ ಸಾಧ್ಯತೆಗಳು",
  d_conf: "ವಿಶ್ವಾಸ", d_pre: "ಪೂರ್ವಸಿದ್ಧತೆ", d_inf: "ಅನುಮಾನ", d_fps: "FPS", d_mode: "ಮಾದರಿ",
  sev_none: "ಆರೋಗ್ಯಕರ", sev_low: "ಕಡಿಮೆ ಅಪಾಯ", sev_medium: "ಮಧ್ಯಮ ಅಪಾಯ", sev_high: "ಹೆಚ್ಚು ಅಪಾಯ",
  y_exp: "ನಿರೀಕ್ಷಿತ ಇಳುವರಿ", y_peracre: "ಪ್ರತಿ ಎಕರೆಗೆ", y_total: "ಒಟ್ಟು", y_range: "ಸಾಧ್ಯತೆಯ ವ್ಯಾಪ್ತಿ",
  y_pot: "ಸೂಕ್ತ ಪೋಷಕಾಂಶಗಳೊಂದಿಗೆ ಸಾಧ್ಯ", y_adv: "ಇಳುವರಿ ಹೆಚ್ಚಿಸಲು ಸಲಹೆ",
  n: "ಸಾರಜನಕ (N)", p: "ರಂಜಕ (P)", k: "ಪೊಟ್ಯಾಶ್ (K)", ph: "ಮಣ್ಣಿನ pH", rain: "ಮಳೆ", temp: "ತಾಪಮಾನ", hum: "ತೇವಾಂಶ",
  mode_int8: "INT8 ಮಾದರಿ", mode_fp32: "FP32 ಮಾದರಿ", mode_demo: "ಡೆಮೊ ಮೋಡ್",
  size: "ಮಾದರಿ ಗಾತ್ರ", latency: "ಸರಾಸರಿ ವಿಳಂಬ", speed: "ವೇಗ (FPS)", ram: "RAM ಬಳಕೆ", acc: "ನಿಖರತೆ",
  copied: "ಕೋಷ್ಟಕ ನಕಲಾಗಿದೆ", saved: "ಉಳಿಸಲಾಗಿದೆ",
};
const EN_CACHE = {};
let LANG = "en";
try { LANG = localStorage.getItem("lang") || "en"; } catch (e) {}

const CROP_KN = { Rice: "ಭತ್ತ", Wheat: "ಗೋಧಿ", Maize: "ಮೆಕ್ಕೆಜೋಳ", Ragi: "ರಾಗಿ", Jowar: "ಜೋಳ", Cotton: "ಹತ್ತಿ", Sugarcane: "ಕಬ್ಬು", Tomato: "ಟೊಮೆಟೊ", Potato: "ಆಲೂಗಡ್ಡೆ" };
const CROP_EM = { Rice: "🌾", Wheat: "🌿", Maize: "🌽", Ragi: "🌱", Jowar: "🌾", Cotton: "☁️", Sugarcane: "🎋", Tomato: "🍅", Potato: "🥔" };
const EN = {
  d_analyzing: "Analyzing...", d_treat: "What to do", d_prev: "Prevention", d_other: "Other possibilities",
  d_conf: "confidence", d_pre: "Preprocess", d_inf: "Inference", d_fps: "FPS", d_mode: "Model",
  sev_none: "Healthy", sev_low: "Low risk", sev_medium: "Medium risk", sev_high: "High risk",
  y_exp: "Expected yield", y_peracre: "per acre", y_total: "Total", y_range: "Likely range",
  y_pot: "Possible with ideal nutrients", y_adv: "How to improve",
  n: "Nitrogen (N)", p: "Phosphorus (P)", k: "Potassium (K)", ph: "Soil pH", rain: "Rainfall", temp: "Temperature", hum: "Humidity",
  mode_int8: "INT8 model", mode_fp32: "FP32 model", mode_demo: "Demo mode",
  size: "Model size", latency: "Avg latency", speed: "Speed (FPS)", ram: "RAM after load", acc: "Accuracy",
  copied: "Table copied", saved: "Saved",
};
const t = (k) => (LANG === "kn" && KN[k]) || EN[k] || k;
const cropName = (c) => (LANG === "kn" && CROP_KN[c] ? `${CROP_KN[c]} (${c})` : c);

function applyLang() {
  document.documentElement.lang = LANG === "kn" ? "kn" : "en";
  $$("[data-i18n]").forEach((el) => {
    const k = el.dataset.i18n;
    if (!(k in EN_CACHE)) EN_CACHE[k] = el.innerHTML;
    el.innerHTML = LANG === "kn" && KN[k] ? KN[k] : EN_CACHE[k];
  });
  $$(".lang button").forEach((b) => b.classList.toggle("active", b.dataset.lang === LANG));
  buildCropGrid();
  buildSliders();
  renderStatus();
  if (lastDisease) renderDisease(lastDisease);
  if (lastYield) renderYield(lastYield);
  loadBench(true);
}

/* =========================================================================
   helpers
   ========================================================================= */
function toast(msg, err = false) {
  const el = document.createElement("div");
  el.className = "toast" + (err ? " err" : "");
  el.textContent = msg;
  $("#toasts").appendChild(el);
  setTimeout(() => el.remove(), 4200);
}

async function api(path, opts) {
  let res;
  try { res = await fetch(path, opts); }
  catch (e) { throw new Error("Cannot reach the local server. Is it still running?"); }
  let data = null;
  try { data = await res.json(); } catch (e) {}
  if (!res.ok) throw new Error((data && (data.error || data.detail)) || `Request failed (${res.status})`);
  return data;
}

function busy(btn, on, label) {
  if (on) { btn.dataset.old = btn.innerHTML; btn.disabled = true; btn.innerHTML = `<span class="spinner"></span> ${label || ""}`; }
  else { btn.disabled = false; if (btn.dataset.old) btn.innerHTML = btn.dataset.old; }
}

/* =========================================================================
   navigation
   ========================================================================= */
function go(view) {
  if (!$("#" + view)) view = "home";
  $$(".view").forEach((v) => v.classList.toggle("active", v.id === view));
  $$("#tabs button").forEach((b) => b.classList.toggle("active", b.dataset.go === view));
  if (location.hash !== "#" + view) history.replaceState(null, "", "#" + view);
  window.scrollTo({ top: 0, behavior: "smooth" });
  if (view === "bench") { loadBench(); pollLive(); }
}
document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-go]");
  if (b) { e.preventDefault(); go(b.dataset.go); }
  const l = e.target.closest("[data-lang]");
  if (l) { LANG = l.dataset.lang; try { localStorage.setItem("lang", LANG); } catch (er) {} applyLang(); }
});

/* =========================================================================
   status
   ========================================================================= */
let STATUS = null;
async function loadStatus() {
  try { STATUS = await api("/api/status"); } catch (e) { STATUS = null; }
  renderStatus();
}
function renderStatus() {
  const pill = $("#statusPill .dot"), txt = $("#statusText");
  if (!STATUS) { txt.textContent = "Server offline"; pill.className = "dot"; return; }
  const m = STATUS.vision_mode;
  txt.textContent = t("mode_" + m) + " • offline";
  pill.className = "dot " + (m === "demo" ? "demo" : "ok");

  const chips = [];
  chips.push(`<span class="chip">⚙️ ${esc(t("mode_" + m))}</span>`);
  if (STATUS.model_sizes_mb.int8) chips.push(`<span class="chip">📦 INT8 <b>${STATUS.model_sizes_mb.int8} MB</b></span>`);
  if (STATUS.model_sizes_mb.fp32 && STATUS.model_sizes_mb.int8)
    chips.push(`<span class="chip">⬇️ <b>${(STATUS.model_sizes_mb.fp32 / STATUS.model_sizes_mb.int8).toFixed(1)}×</b> smaller</span>`);
  if (STATUS.yield_ready) chips.push(`<span class="chip">🌾 LightGBM ready</span>`);
  chips.push(`<span class="chip">📶 Offline</span>`);
  $("#homeChips").innerHTML = chips.join("");

  const demo = $("#demoBanner");
  if (m === "demo") {
    demo.classList.remove("hidden");
    demo.innerHTML = "<b>Demo mode:</b> no trained vision model was found in the <code>models/</code> folder, so results are only a rough colour check. " +
      "Follow the README (steps 3-5) to train, export and quantize the real model — the website will switch automatically.";
  } else demo.classList.add("hidden");

  const sb = $("#synthBanner");
  if (STATUS.yield_ready && STATUS.yield_synthetic) {
    sb.classList.remove("hidden");
    sb.innerHTML = "<b>Note:</b> this forecast model was trained on <u>synthetic</u> (simulated) data so the project works out of the box. " +
      "Replace <code>data/yield_data.csv</code> with real field data and retrain for real-world accuracy.";
  } else sb.classList.add("hidden");

  // model selector: disable unavailable
  $$("#modelSeg button").forEach((b) => {
    const v = b.dataset.v;
    b.disabled = v !== "auto" && STATUS.vision_mode !== "demo" && !STATUS.vision_models[v];
    b.style.opacity = b.disabled ? ".4" : "";
  });
  $("#cmpChk").disabled = !(STATUS.vision_models.int8 && STATUS.vision_models.fp32);
}

/* =========================================================================
   Leaf Doctor
   ========================================================================= */
let currentFile = null, modelChoice = "auto", lastDisease = null;
const drop = $("#drop"), fileInput = $("#fileInput");

function setFile(file) {
  if (!file) return;
  if (!file.type.startsWith("image/")) return toast("Please choose an image file (JPG or PNG).", true);
  currentFile = file;
  const url = URL.createObjectURL(file);
  const img = $("#preview");
  img.src = url; img.classList.remove("hidden");
  $("#dropHint").classList.add("hidden");
  $("#btnAnalyze").disabled = false;
}
drop.addEventListener("click", () => fileInput.click());
drop.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fileInput.click(); } });
$("#btnPick").addEventListener("click", () => fileInput.click());
fileInput.addEventListener("change", () => setFile(fileInput.files[0]));
["dragenter", "dragover"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add("over"); }));
["dragleave", "drop"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove("over"); }));
drop.addEventListener("drop", (e) => setFile(e.dataTransfer.files[0]));
$("#modelSeg").addEventListener("click", (e) => {
  const b = e.target.closest("button"); if (!b || b.disabled) return;
  modelChoice = b.dataset.v;
  $$("#modelSeg button").forEach((x) => x.classList.toggle("active", x === b));
});

/* camera */
let camStream = null;
async function openCam() {
  $("#camModal").classList.remove("hidden");
  $("#camErr").textContent = "";
  try {
    camStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: "environment" } }, audio: false });
    $("#camVideo").srcObject = camStream;
  } catch (e) {
    $("#camErr").textContent = "Camera not available (" + (e.name || "error") + "). Allow camera access or upload a photo instead.";
  }
}
function closeCam() {
  if (camStream) camStream.getTracks().forEach((tr) => tr.stop());
  camStream = null; $("#camModal").classList.add("hidden");
}
$("#btnCam").addEventListener("click", openCam);
$("#camClose").addEventListener("click", closeCam);
$("#camSnap").addEventListener("click", () => {
  const v = $("#camVideo"), c = $("#camCanvas");
  if (!v.videoWidth) return toast("Camera is not ready yet.", true);
  c.width = v.videoWidth; c.height = v.videoHeight;
  c.getContext("2d").drawImage(v, 0, 0);
  c.toBlob((blob) => { setFile(new File([blob], "capture.jpg", { type: "image/jpeg" })); closeCam(); }, "image/jpeg", 0.92);
});

async function analyze() {
  if (!currentFile) return;
  const btn = $("#btnAnalyze");
  busy(btn, true, t("d_analyzing"));
  $("#scanLine").classList.remove("hidden");
  const fd = new FormData();
  fd.append("file", currentFile);
  fd.append("model", modelChoice);
  fd.append("compare", $("#cmpChk").checked && !$("#cmpChk").disabled ? "true" : "false");
  try {
    const t0 = performance.now();
    const data = await api("/api/disease", { method: "POST", body: fd });
    data._roundtrip = Math.round(performance.now() - t0);
    lastDisease = data;
    renderDisease(data);
    addHistory(data);
  } catch (e) { toast(e.message, true); }
  finally { busy(btn, false); $("#scanLine").classList.add("hidden"); loadStatus(); }
}
$("#btnAnalyze").addEventListener("click", analyze);

const SEV_COLOR = { none: "#2f9e55", low: "#8bc34a", medium: "#f2b632", high: "#d9534f" };
function renderDisease(d) {
  const a = d.advice, top = d.predictions[0], conf = Math.round(top.confidence * 100);
  const sev = d.demo && !a.is_healthy ? "medium" : a.severity;
  const warns = d.warnings.map((w) => `<div class="alert warn">${esc(w)}</div>`).join("");
  const li = (arr) => arr.map((x) => `<li>${esc(x)}</li>`).join("");
  const others = d.predictions.map((p) =>
    `<div class="bar"><span>${esc(p.name)}</span><div class="track"><div class="fill" data-w="${(p.confidence * 100).toFixed(1)}"></div></div><b>${(p.confidence * 100).toFixed(1)}%</b></div>`).join("");

  let cmp = "";
  if (d.compare) {
    const c = d.compare;
    cmp = `<div class="box-sec"><h4>FP32 vs INT8 (this photo)</h4>
      <table class="tbl"><tr><th></th><th>FP32</th><th>INT8</th></tr>
      <tr><td>Prediction</td><td>${esc(c.fp32.label)}</td><td>${esc(c.int8.label)}</td></tr>
      <tr><td>Confidence</td><td>${(c.fp32.confidence * 100).toFixed(1)}%</td><td>${(c.int8.confidence * 100).toFixed(1)}%</td></tr>
      <tr><td>Inference</td><td>${c.fp32.inference_ms} ms</td><td class="win">${c.int8.inference_ms} ms</td></tr></table>
      <p class="sm muted" style="margin-top:8px">${c.agree ? "✅ Both models agree." : "⚠️ Models disagree on this image."} INT8 was <b>${c.speedup}×</b> the speed of FP32.</p></div>`;
  }

  $("#resEmpty").classList.add("hidden");
  const box = $("#resBox");
  box.classList.remove("hidden");
  box.innerHTML = `
    ${warns}
    <div class="res-top">
      <div class="ring" style="--p:0;--c:${SEV_COLOR[sev] || SEV_COLOR.medium}" data-p="${conf}"><span>${conf}%<em>${esc(t("d_conf"))}</em></span></div>
      <div class="res-title">
        <div class="cname">${esc(a.crop)}</div>
        <h3>${esc(a.title)}</h3>
        <span class="badge ${esc(sev)}">${esc(t("sev_" + sev))}</span>
      </div>
    </div>
    <p>${esc(a.summary)}</p>
    <div class="box-sec"><h4>🩺 ${esc(t("d_treat"))}</h4><ul>${li(a.treatment)}</ul></div>
    <div class="box-sec"><h4>🛡️ ${esc(t("d_prev"))}</h4><ul>${li(a.prevention)}</ul></div>
    <div class="box-sec"><h4>${esc(t("d_other"))}</h4><div class="bars">${others}</div></div>
    ${cmp}
    <div class="stats">
      <div class="stat">${esc(t("d_mode"))}<b>${esc(d.mode.toUpperCase())}</b></div>
      <div class="stat">${esc(t("d_pre"))}<b>${d.timing.preprocess_ms} ms</b></div>
      <div class="stat">${esc(t("d_inf"))}<b>${d.timing.inference_ms} ms</b></div>
      <div class="stat">${esc(t("d_fps"))}<b>${d.timing.fps}</b></div>
    </div>`;
  requestAnimationFrame(() => requestAnimationFrame(() => {
    $$(".fill[data-w]", box).forEach((f) => (f.style.width = f.dataset.w + "%"));
    const r = $(".ring", box); if (r) r.style.setProperty("--p", r.dataset.p);
  }));
  if (window.matchMedia("(max-width:960px)").matches) box.scrollIntoView({ behavior: "smooth", block: "start" });
}

/* history (kept only in this browser) */
function thumb(file) {
  return new Promise((res) => {
    const img = new Image();
    img.onload = () => {
      const c = document.createElement("canvas"); const s = 150 / Math.max(img.width, img.height);
      c.width = Math.round(img.width * s); c.height = Math.round(img.height * s);
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height); res(c.toDataURL("image/jpeg", 0.6));
    };
    img.onerror = () => res(""); img.src = URL.createObjectURL(file);
  });
}
function getHist() { try { return JSON.parse(localStorage.getItem("hist") || "[]"); } catch (e) { return []; } }
async function addHistory(d) {
  const h = getHist();
  h.unshift({ img: await thumb(currentFile), title: d.advice.title, crop: d.advice.crop, conf: Math.round(d.predictions[0].confidence * 100), at: new Date().toLocaleString() });
  try { localStorage.setItem("hist", JSON.stringify(h.slice(0, 8))); } catch (e) {}
  renderHistory();
}
function renderHistory() {
  const h = getHist(), box = $("#history");
  box.innerHTML = h.length
    ? h.map((x) => `<div class="hitem">${x.img ? `<img src="${x.img}" alt="">` : ""}<div><b>${esc(x.title)}</b>${esc(x.crop)} • ${x.conf}%<br><span class="muted">${esc(x.at)}</span></div></div>`).join("")
    : `<p class="muted">${esc(LANG === "kn" ? KN.hist_empty : "No scans yet.")}</p>`;
}
$("#clearHist").addEventListener("click", () => { try { localStorage.removeItem("hist"); } catch (e) {} renderHistory(); });

/* =========================================================================
   Yield forecast
   ========================================================================= */
const FIELDS = [
  { id: "N", key: "n", unit: "kg/ha", min: 0, max: 300, step: 1, def: 90 },
  { id: "P", key: "p", unit: "kg/ha", min: 0, max: 200, step: 1, def: 45 },
  { id: "K", key: "k", unit: "kg/ha", min: 0, max: 200, step: 1, def: 45 },
  { id: "pH", key: "ph", unit: "", min: 4, max: 9, step: 0.1, def: 6.5 },
  { id: "rainfall", key: "rain", unit: "mm", min: 100, max: 3000, step: 10, def: 800 },
  { id: "temperature", key: "temp", unit: "°C", min: 5, max: 42, step: 0.5, def: 26 },
  { id: "humidity", key: "hum", unit: "%", min: 20, max: 100, step: 1, def: 65 },
];
let CROPS = {}, selCrop = null, fieldVals = {}, lastYield = null;
FIELDS.forEach((f) => (fieldVals[f.id] = f.def));

async function loadCrops() {
  try { CROPS = (await api("/api/crops")).crops || {}; } catch (e) { CROPS = {}; }
  const names = sortCrops(Object.keys(CROPS));
  if (names.length && !selCrop) { selCrop = names.includes("Rice") ? "Rice" : names[0]; fillIdeal(); }
  buildCropGrid();
}
const CROP_ORDER = ["Rice", "Ragi", "Maize", "Jowar", "Wheat", "Cotton", "Sugarcane", "Tomato", "Potato"];
const sortCrops = (arr) => [...arr].sort((a, b) => (CROP_ORDER.indexOf(a) + 99) % 99 - (CROP_ORDER.indexOf(b) + 99) % 99 || a.localeCompare(b));
function buildCropGrid() {
  const g = $("#cropGrid");
  const names = sortCrops(Object.keys(CROPS));
  if (!names.length) { g.innerHTML = `<p class="muted">Yield model not found. Run <code>python tabular/train_lgbm.py</code></p>`; return; }
  g.innerHTML = names.map((c) => `<button type="button" class="crop ${c === selCrop ? "active" : ""}" data-crop="${esc(c)}"><span class="em">${CROP_EM[c] || "🌱"}</span>${esc(cropName(c))}</button>`).join("");
}
$("#cropGrid").addEventListener("click", (e) => {
  const b = e.target.closest("[data-crop]"); if (!b) return;
  selCrop = b.dataset.crop; buildCropGrid(); fillIdeal();
});
function buildSliders() {
  $("#sliders").innerHTML = FIELDS.map((f) => `
    <div class="srow">
      <div>
        <div class="top"><span>${esc(t(f.key))}</span><small>${f.unit}</small></div>
        <input type="range" id="r_${f.id}" min="${f.min}" max="${f.max}" step="${f.step}" value="${fieldVals[f.id]}">
      </div>
      <input class="inp" type="number" id="n_${f.id}" min="${f.min}" max="${f.max}" step="${f.step}" value="${fieldVals[f.id]}">
    </div>`).join("");
  FIELDS.forEach((f) => {
    const r = $("#r_" + f.id), n = $("#n_" + f.id);
    paint(r);
    r.addEventListener("input", () => { n.value = r.value; fieldVals[f.id] = +r.value; paint(r); });
    n.addEventListener("input", () => { r.value = n.value; fieldVals[f.id] = +n.value; paint(r); });
  });
}
function paint(r) { r.style.setProperty("--pct", ((r.value - r.min) / (r.max - r.min)) * 100 + "%"); }
function setField(id, v) {
  fieldVals[id] = v;
  const r = $("#r_" + id), n = $("#n_" + id);
  if (r) { r.value = v; n.value = v; paint(r); }
}
function fillIdeal() {
  const ideal = CROPS[selCrop] && CROPS[selCrop].ideal;
  if (!ideal) return;
  Object.entries(ideal).forEach(([k, v]) => setField(k, v));
}
$("#btnIdeal").addEventListener("click", () => { fillIdeal(); toast("Typical values for " + selCrop + " filled in."); });

$("#yieldForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!selCrop) return toast("Yield model is not available.", true);
  const btn = $("#btnYield"); busy(btn, true, "…");
  const body = { crop: selCrop, area_acres: +$("#area").value || 1 };
  FIELDS.forEach((f) => (body[f.id] = +fieldVals[f.id]));
  try { lastYield = await api("/api/yield", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }); renderYield(lastYield); }
  catch (err) { toast(err.message, true); }
  finally { busy(btn, false); }
});

const ICON = { ok: "✅", low: "⬇️", high: "⬆️" };
function renderYield(y) {
  $("#yEmpty").classList.add("hidden");
  const box = $("#yBox"); box.classList.remove("hidden");
  const pot = y.potential_per_acre, scaleMax = Math.max(y.typical_best || 0, pot || 0, y.range_per_acre[1]) * 1.05 || 1;
  const pct = (v) => Math.min(100, Math.max(0, (v / scaleMax) * 100));
  const gap = pot && pot > y.per_acre * 1.03 ? `<p class="sm">🌱 ${esc(t("y_pot"))}: <b>${pot}</b> ${esc(y.unit)} (+${(((pot - y.per_acre) / y.per_acre) * 100).toFixed(0)}%)</p>` : "";
  const adv = y.advice.map((a) => `<div class="factor ${a.status}"><span class="ic">${ICON[a.status]}</span><div><b>${esc(a.factor)}: ${a.value}${a.unit ? " " + esc(a.unit) : ""} <span class="muted">(ideal ≈ ${a.ideal}${a.unit ? " " + esc(a.unit) : ""})</span></b>${esc(a.message)}</div></div>`).join("");
  box.innerHTML = `
    <div class="muted">${esc(t("y_exp"))} — ${esc(cropName(y.crop))}</div>
    <div class="big-num">${y.per_acre} <small>${esc(y.unit)}</small></div>
    <div class="sm muted">${esc(t("y_peracre"))}${y.area_acres !== 1 ? ` • ${esc(t("y_total"))}: <b>${y.total}</b> (${y.area_acres} acres)` : ""}</div>
    <div class="rangebar">
      <div class="span" style="left:${pct(y.range_per_acre[0])}%;width:${Math.max(2, pct(y.range_per_acre[1]) - pct(y.range_per_acre[0]))}%"></div>
      <div class="mark" style="left:calc(${pct(y.per_acre)}% - 2px)"></div>
    </div>
    <div class="rangelbl"><span>0</span><span>${esc(t("y_range"))}: ${y.range_per_acre[0]} – ${y.range_per_acre[1]}</span><span>${scaleMax.toFixed(0)}</span></div>
    ${gap}
    <div class="box-sec"><h4>💡 ${esc(t("y_adv"))}</h4><div class="factors">${adv}</div></div>
    <div class="stats">
      <div class="stat">R²<b>${y.metrics.r2 ?? "-"}</b></div>
      <div class="stat">MAE<b>${y.metrics.mae ?? "-"}</b></div>
      <div class="stat">${esc(t("d_inf"))}<b>${y.latency_ms} ms</b></div>
    </div>`;
  if (window.matchMedia("(max-width:960px)").matches) box.scrollIntoView({ behavior: "smooth", block: "start" });
}

/* =========================================================================
   Benchmarks
   ========================================================================= */
let BENCH = null, liveTimer = null;
async function pollLive() {
  clearTimeout(liveTimer);
  if (!$("#bench").classList.contains("active")) return;
  try {
    const m = await api("/api/live-metrics");
    $("#liveGrid").innerHTML = [
      ["Server RAM", m.ram_mb, "MB"], ["CPU", m.cpu_percent, "%"],
      ["Leaf pipeline (avg)", m.disease_avg_ms ?? "–", m.disease_avg_ms != null ? "ms" : ""],
      ["Yield model (avg)", m.yield_avg_ms ?? "–", m.yield_avg_ms != null ? "ms" : ""],
    ].map(([k, v, u]) => `<div class="live"><div class="k">${esc(k)}</div><div class="v">${v} <small>${u}</small></div></div>`).join("");
  } catch (e) {}
  liveTimer = setTimeout(pollLive, 3000);
}

async function loadBench() {
  try { BENCH = await api("/api/benchmark"); } catch (e) { BENCH = { available: false }; }
  renderBench();
}
function renderBench() {
  const box = $("#benchBox");
  if (!BENCH || !BENCH.available) {
    box.innerHTML = `<div class="alert info" style="margin-top:14px">No benchmark results yet. Once a vision model is installed (README steps 3-5), press <b>Run benchmark</b> — or run <code>python benchmarks/benchmark.py</code>.</div>`;
    return;
  }
  const r = BENCH.results, a = r.fp32, b = r.int8, imp = BENCH.improvement;
  const metrics = [
    ["size", "size_mb", "MB", true], ["latency", "avg_ms", "ms", true],
    ["speed", "fps", "FPS", false], ["ram", "ram_mb", "MB", true], ["acc", "accuracy", "%", false],
  ];
  const fmt = (o, k) => (o && o[k] != null ? o[k] : "–");
  const better = (k, lower) => {
    if (!a || !b || a[k] == null || b[k] == null) return "";
    return (lower ? b[k] < a[k] : b[k] > a[k]) ? "int8" : (a[k] === b[k] ? "" : "fp32");
  };
  const rows = metrics.map(([key, k, unit, lower]) => {
    const w = better(k, lower);
    return `<tr><td>${esc(t(key))}</td><td class="${w === "fp32" ? "win" : ""}">${fmt(a, k)} ${a && a[k] != null ? unit : ""}</td><td class="${w === "int8" ? "win" : ""}">${fmt(b, k)} ${b && b[k] != null ? unit : ""}</td></tr>`;
  }).join("");

  const bar = (title, k, unit) => {
    if (!a && !b) return "";
    const max = Math.max(a?.[k] || 0, b?.[k] || 0) || 1;
    const line = (lbl, o, cls) => o && o[k] != null ? `<div class="line"><span>${lbl}</span><div class="track"><div class="fill ${cls}" style="width:${(o[k] / max) * 100}%"></div></div><b>${o[k]} ${unit}</b></div>` : "";
    return `<div class="cmpbar"><h4>${esc(title)}</h4>${line("FP32", a, "f32")}${line("INT8", b, "i8")}</div>`;
  };

  let gains = "";
  if (imp) {
    gains = `<div class="gains">
      <div class="gain"><b>${imp.size_x}×</b><span>smaller file</span></div>
      <div class="gain"><b>${imp.latency_x}×</b><span>faster inference</span></div>
      <div class="gain"><b>${imp.fps_x}×</b><span>more frames/second</span></div>
      ${imp.accuracy_drop != null ? `<div class="gain"><b>${imp.accuracy_drop}%</b><span>accuracy drop</span></div>` : ""}
    </div>`;
  }
  box.innerHTML = `${gains}
    <table class="tbl"><tr><th>Metric</th><th>FP32</th><th>INT8</th></tr>${rows}</table>
    <div class="cmp">
      <div>${bar(t("size"), "size_mb", "MB")}${bar(t("ram"), "ram_mb", "MB")}</div>
      <div>${bar(t("latency"), "avg_ms", "ms")}${bar(t("speed"), "fps", "FPS")}</div>
    </div>
    <p class="sm muted">Measured on this device (${BENCH.machine?.cpu_count || "?"} CPU threads), ${BENCH.runs} runs, batch size 1, preprocessing excluded. Results will differ on other hardware.</p>`;
}
$("#btnBench").addEventListener("click", async () => {
  const btn = $("#btnBench"); busy(btn, true, "Running…");
  try { BENCH = await api("/api/benchmark/run", { method: "POST" }); renderBench(); toast(t("saved")); }
  catch (e) { toast(e.message, true); }
  finally { busy(btn, false); }
});
$("#btnCopy").addEventListener("click", async () => {
  if (!BENCH || !BENCH.available) return toast("Nothing to copy yet - run the benchmark first.", true);
  const a = BENCH.results.fp32 || {}, b = BENCH.results.int8 || {};
  const rows = [["Model size (MB)", "size_mb"], ["Avg latency (ms)", "avg_ms"], ["p95 latency (ms)", "p95_ms"], ["Throughput (FPS)", "fps"], ["RAM after load (MB)", "ram_mb"], ["Accuracy (%)", "accuracy"]];
  const md = ["| Metric | FP32 | INT8 |", "|---|---|---|", ...rows.map(([l, k]) => `| ${l} | ${a[k] ?? "-"} | ${b[k] ?? "-"} |`)].join("\n");
  try { await navigator.clipboard.writeText(md); toast(t("copied")); }
  catch (e) { const ta = document.createElement("textarea"); ta.value = md; document.body.appendChild(ta); ta.select(); document.execCommand("copy"); ta.remove(); toast(t("copied")); }
});

/* =========================================================================
   boot
   ========================================================================= */
window.addEventListener("hashchange", () => go(location.hash.slice(1) || "home"));
(async function boot() {
  buildSliders();
  renderHistory();
  await Promise.all([loadStatus(), loadCrops()]);
  applyLang();
  go(location.hash.slice(1) || "home");
})();
