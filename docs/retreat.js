// Sends a registration to the private Sheet. It only says "registered" when the Sheet has answered.
const form = document.getElementById("reg"), told = document.getElementById("told"), done = document.getElementById("done");
const EDITIONS = [["2026-12-30", "Following Jesus, 28 to 30 December 2026"], ["2027-01-27", "Following Jesus: January Edition, 25 to 27 January 2027"], ["2027-02-24", "Following Jesus: February Edition, 22 to 24 February 2027"]];
// each one closes at 7 pm Nigerian time on its last day. shortcut: ends with February, add March when its dates are known
const next = EDITIONS.find(([day]) => new Date(day + "T19:00+01:00") > new Date());
if (next) document.getElementById("for").textContent = form.edition.value = next[1];
else { form.hidden = true; form.insertAdjacentHTML("afterend", "<p>Registration for the next edition will open here soon.</p>"); }
if (next !== EDITIONS[0]) { // the first edition is over, and the six meetings were its own
  document.getElementById("which").textContent = next ? next[1] : "Every month";
  document.getElementById("six").hidden = true;
}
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
