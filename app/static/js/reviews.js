const reviewForm = document.getElementById("reviewForm");
const list = document.getElementById("reviewList");
const message = document.getElementById("reviewMsg");

function add(parent, tag, text, className) {
  const el = document.createElement(tag);
  el.textContent = text;          // textContent: typed HTML is never run
  if (className) el.className = className;
  parent.appendChild(el);
  return el;
}

async function loadReviews() {
  try {
    const res = await fetch(`/api/reviews?ts=${Date.now()}`, { cache: "no-store" });
    if (!res.ok) throw new Error();
    const data = await res.json();
    document.getElementById("statReviews").textContent = data.count;
    list.replaceChildren();
    if (!data.reviews.length) add(list, "p", "No reviews yet. Be the first!", "review");
    data.reviews.forEach((r) => {
      const card = add(list, "article", "", "review");
      add(card, "p", r.text);
      add(card, "strong", r.name);
    });
  } catch {
    message.textContent = "Reviews could not be loaded.";
  }
}

reviewForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const entry = Object.fromEntries(new FormData(reviewForm));
  try {
    const res = await fetch("/api/reviews", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(entry),
    });
    const data = await res.json();
    if (!res.ok) {
      message.textContent = typeof data.detail === "string" ? data.detail : "Please check your details.";
      return;
    }
    reviewForm.reset();
    message.textContent = "Thank you for your review!";
    loadReviews();
  } catch {
    message.textContent = "Could not post. Please try again.";
  }
});

loadReviews();
reviewForm.reset();
