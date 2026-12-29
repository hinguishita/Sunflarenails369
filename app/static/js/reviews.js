const reviewForm = document.getElementById("reviewForm");
const list = document.getElementById("reviewList");
const message = document.getElementById("reviewMsg");
const ratingInputs = [...reviewForm.querySelectorAll('input[name="rating"]')];

function highlightRating(rating) {
  ratingInputs.forEach((input) => {
    input.nextElementSibling.classList.toggle("selected", Number(input.value) <= rating);
  });
}

ratingInputs.forEach((input) => {
  input.addEventListener("change", () => highlightRating(Number(input.value)));
  input.nextElementSibling.addEventListener("mouseenter", () => highlightRating(Number(input.value)));
  input.nextElementSibling.addEventListener("mouseleave", () => {
    const checked = reviewForm.querySelector('input[name="rating"]:checked');
    highlightRating(checked ? Number(checked.value) : 0);
  });
});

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
    document.getElementById("statRating").textContent = data.count ? data.average.toFixed(1) : "–";
    list.replaceChildren();
    if (!data.reviews.length) add(list, "p", "No reviews yet. Be the first!", "review");
    data.reviews.forEach((r) => {
      const card = add(list, "article", "", "review");
      add(card, "div", "★".repeat(r.rating) + "☆".repeat(5 - r.rating), "stars");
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
  entry.rating = Number(entry.rating);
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
    highlightRating(0);
    message.textContent = "Thank you for your review!";
    loadReviews();
  } catch {
    message.textContent = "Could not post. Please try again.";
  }
});

loadReviews();
reviewForm.reset();
highlightRating(0);
