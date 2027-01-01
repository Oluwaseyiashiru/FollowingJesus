// Sends a registration to the private Sheet. It only says "registered" when the Sheet has answered.
const form = document.getElementById("reg"), told = document.getElementById("told"), done = document.getElementById("done");
const EDITIONS = [["2026-12-30", "Following Jesus, 28 to 30 December 2026"], ["2027-01-27", "In His Steps: January Edition, 25 to 27 January 2027"], ["2027-02-24", "Following Jesus: February Edition, 22 to 24 February 2027"]];
// each one closes at 7 pm Nigerian time on its last day. shortcut: ends with February, add March when its dates are known. Its meetings go in retreat() in tools/site_pages.py
const next = EDITIONS.find(([day]) => new Date(day + "T19:00+01:00") > new Date());
if (next) document.getElementById("for").textContent = form.edition.value = next[1];
else { form.hidden = true; form.insertAdjacentHTML("afterend", "<p>Registration for the next edition will open here soon.</p>"); }
// each edition's six meetings are on the page, marked with its last day. Show the next edition's, with its dates and verse at the top
const six = [...document.querySelectorAll(".six[data-day]")], mine = next && six.find((s) => s.dataset.day === next[0]);
six.forEach((s) => s.hidden = s !== mine);
if (mine) {
  document.getElementById("which").textContent = mine.dataset.which;
  document.getElementById("verse").textContent = mine.dataset.v;
  document.getElementById("ref").textContent = mine.dataset.r;
} else document.getElementById("which").textContent = next ? next[1] : "Every month"; // no meetings written yet for this edition
// "Mark your calendar" lists only the editions after the next one
document.querySelectorAll(".ahead li[data-day]").forEach((li) => li.hidden = !next || li.dataset.day <= next[0]);
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const button = form.querySelector("button");
  button.disabled = true;
  told.textContent = "Sending your registration.";
  try {
    const res = await fetch(form.action, { method: "POST", body: new URLSearchParams(new FormData(form)) });
    if (!res.ok || await res.text() !== "ok") throw Error();
    form.hidden = true;
    done.hidden = false;
    done.scrollIntoView();
    done.focus();
  } catch {
    told.textContent = "Your registration did not go through. Your answers are still here. Check your internet and press Register again.";
  }
  button.disabled = false;
});
