// The form is one page with three visible steps. Values stay in the form.
const form = document.querySelector("#crop-form");
const steps = Array.from(document.querySelectorAll(".form-step"));
const indicators = Array.from(document.querySelectorAll("#step-indicators li"));
const back = document.querySelector("#back");
const next = document.querySelector("#next");
const submit = document.querySelector("#submit");
const errorBox = document.querySelector("#form-error");
const results = document.querySelector("#recommendations");
const artworks = new Map(
  Array.from(
    document.querySelector("#crop-artwork").content.children,
    (art) => [art.dataset.crop, art],
  ),
);
const arabic = document.documentElement.lang === "ar";
const text = (en, ar) => (arabic ? ar : en);
let step = 0;
let busy = false;
const unavailable = submit.disabled;

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = !message;
}

function showStep(index) {
  step = index;
  steps.forEach((section, i) => {
    section.hidden = i !== step;
  });
  indicators.forEach((item, i) => {
    item.classList.toggle("current", i === step);
    item.classList.toggle("done", i < step);
    if (i === step) item.setAttribute("aria-current", "step");
    else item.removeAttribute("aria-current");
  });
  const percent = Math.round(((step + 1) / steps.length) * 100);
  document.querySelector("#step-count").textContent =
    String(step + 1).padStart(2, "0") +
    " / " +
    String(steps.length).padStart(2, "0");
  document.querySelector("#progress-text").textContent = percent + "%";
  document.querySelector("#progress-fill").style.width = percent + "%";
  document
    .querySelector(".progress-track")
    .setAttribute("aria-valuenow", percent);
  back.hidden = step === 0;
  next.hidden = step === steps.length - 1;
  submit.hidden = step !== steps.length - 1;
  showError("");
  steps[step].querySelector("h2").focus();
}

// Validate the active step before moving on.
function validStep() {
  for (const input of steps[step].querySelectorAll("input, select")) {
    if (!input.checkValidity()) {
      showError(
        text(
          "Please answer the required questions and check the sunlight value (0–24).",
          "جاوب على الأسئلة المطلوبة وتأكد من ساعات الشمس (٠–٢٤).",
        ),
      );
      input.focus();
      return false;
    }
  }
  return true;
}

next.addEventListener("click", () => {
  if (validStep()) showStep(step + 1);
});
back.addEventListener("click", () => {
  if (!busy) showStep(step - 1);
});

function element(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}

function renderResults(data) {
  const cards = document.querySelector("#result-cards");
  cards.replaceChildren();
  document.querySelector("#used-model").textContent = data.model.replaceAll(
    "_",
    " ",
  );
  data.recommendations.forEach((crop, i) => {
    const card = element("article", "result-card");
    const artwork = artworks.get(crop.crop).cloneNode(true);
    const details = element("div");
    const rank = element(
      "span",
      "rank-label",
      text("Recommendation ", "التوصية "),
    );
    rank.append(element("bdi", "", String(i + 1).padStart(2, "0")));
    details.append(rank);
    details.append(element("h3", "", crop.name));
    const score = element("div", "result-score");
    const track = element("div", "bar-track");
    track.setAttribute("aria-hidden", "true");
    const bar = element("i");
    bar.style.width = Math.max(0, Math.min(100, crop.score)) + "%";
    track.append(bar);
    const label = element("span", "", text("Model score: ", "درجة النموذج: "));
    label.append(element("bdi", "", crop.score.toFixed(1) + "%"));
    score.append(track, label);
    details.append(score);
    card.append(artwork, details);
    cards.append(card);
  });
  form.hidden = true;
  results.hidden = false;
  indicators.forEach((item) => {
    item.classList.remove("current");
    item.classList.add("done");
    item.removeAttribute("aria-current");
  });
  results.querySelector("h2").focus();
}

// Send only the nine canonical feature values and the selected model.
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (busy || !validStep()) return;
  if (step < steps.length - 1) {
    showStep(step + 1);
    return;
  }
  if (unavailable) return;
  busy = true;
  submit.disabled = true;
  back.disabled = true;
  const submitLabel = submit.querySelector("span");
  const oldText = submitLabel.textContent;
  submitLabel.textContent = text("Analyzing…", "جاري التحليل…");
  showError("");
  try {
    const response = await fetch(form.dataset.endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    const data = await response.json();
    if (!response.ok) {
      const messages = {
        invalid_input:
          text("Please check the inputs: ", "راجع المدخلات: ") +
          (data.field || ""),
        invalid_model: text(
          "Please select a valid model.",
          "اختر نموذجًا صالحًا.",
        ),
        models_unavailable: text(
          "Saved models are missing. Run notebooks 02–04 first.",
          "النماذج المحفوظة غير موجودة. شغّل النوتبوكس 02–04 أولًا.",
        ),
        prediction_failed: text(
          "Prediction could not run. Check the saved models and Python environment.",
          "تعذّر التنبؤ. تحقق من النماذج المحفوظة وبيئة بايثون.",
        ),
      };
      showError(
        messages[data.error] || text("Something went wrong.", "حدث خطأ."),
      );
    } else renderResults(data);
  } catch (error) {
    showError(
      text(
        "Could not connect to Flask. Try again.",
        "تعذر الاتصال بـ Flask. حاول مجددًا.",
      ),
    );
  } finally {
    busy = false;
    submit.disabled = unavailable;
    back.disabled = false;
    submitLabel.textContent = oldText;
  }
});

document.querySelector("#edit-inputs").addEventListener("click", () => {
  results.hidden = true;
  form.hidden = false;
  showStep(0);
});
document.querySelector("#reset-form").addEventListener("click", () => {
  form.reset();
  form.querySelector(".advanced").open = false;
  results.hidden = true;
  form.hidden = false;
  showStep(0);
});
