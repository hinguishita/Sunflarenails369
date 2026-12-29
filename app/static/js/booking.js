const form = document.getElementById("bookingForm");
const { service, day } = form.elements;
const grid = document.getElementById("slotsGrid");
const statusText = document.getElementById("slotStatus");
const banner = document.getElementById("confirmation");
const submit = form.querySelector("button[type=submit]");
let selected = null;
let latest = 0;   // ignores slow, out-of-date replies

// "Book This Service" links arrive as /book?service=nail_art
const wanted = new URLSearchParams(location.search).get("service");
if ([...service.options].some((o) => o.value === wanted)) service.value = wanted;

// Dates use the visitor's own timezone. Start with tomorrow.
function localDate(offset) {
  const d = new Date();
  d.setDate(d.getDate() + offset);
  return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
}
day.min = localDate(0);
day.value = localDate(1);

function show(message) {
  banner.textContent = message;
  banner.classList.remove("hidden");
}

async function loadSlots() {
  const request = ++latest;
  selected = null;
  grid.replaceChildren();
  if (!day.value) return;
  statusText.textContent = "Loading...";
  try {
    const res = await fetch(`/api/slots?date=${day.value}&service=${service.value}`);
    if (!res.ok) throw new Error();
    const data = await res.json();
    if (request !== latest) return;
    statusText.textContent = `${data.slots.length} of ${data.all.length} open`;
    data.all.forEach((time) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "slot-btn";
      button.textContent = time;
      button.disabled = !data.slots.includes(time);
      button.addEventListener("click", () => {
        selected = time;
        grid.querySelectorAll(".slot-btn").forEach((b) => b.classList.toggle("is-selected", b === button));
      });
      grid.appendChild(button);
    });
  } catch {
    if (request === latest) statusText.textContent = "Could not load times. Please try again.";
  }
}

function confetti() {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const colors = ["#F7C52B", "#F2B517", "#5F7444", "#6E4310"];
  for (let i = 0; i < 28; i++) {
    const piece = document.createElement("span");
    const angle = Math.random() * Math.PI * 2;
    const distance = 80 + Math.random() * 140;
    piece.className = "confetti-piece";
    piece.style.left = innerWidth / 2 + "px";
    piece.style.top = innerHeight * 0.42 + "px";
    piece.style.backgroundColor = colors[i % colors.length];
    piece.style.setProperty("--dx", Math.cos(angle) * distance + "px");
    piece.style.setProperty("--dy", Math.sin(angle) * distance + 60 + "px");
    piece.style.setProperty("--rot", (Math.random() - 0.5) * 520 + "deg");
    document.body.appendChild(piece);
    setTimeout(() => piece.remove(), 1450);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!selected) return show("Please choose a time slot first.");
  submit.disabled = true;
  try {
    const res = await fetch("/api/bookings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...Object.fromEntries(new FormData(form)), time: selected }),
    });
    const data = await res.json();
    if (res.ok) {
      show(data.message);
      confetti();
    } else {
      show(typeof data.detail === "string" ? data.detail : "Please check your details.");
    }
    if (res.ok || res.status === 409) await loadSlots();
  } catch {
    show("Something went wrong. Please try again.");
  }
  submit.disabled = false;
});

day.addEventListener("change", loadSlots);
service.addEventListener("change", loadSlots);
loadSlots();
