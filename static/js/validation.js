/* Lightweight client-side validation for the registration form.
   The server (services/authentication_service.py) re-validates everything
   regardless -- this is just for instant feedback / fewer round trips. */
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("register-form");
  if (!form) return;

  form.addEventListener("submit", (e) => {
    const password = document.getElementById("password").value;
    const confirm = document.getElementById("confirm_password").value;
    const username = document.getElementById("username").value;

    const errors = [];
    if (password !== confirm) errors.push("Passwords do not match.");
    if (!/^[A-Za-z0-9_]{3,20}$/.test(username)) errors.push("Username must be 3-20 letters/numbers/underscore.");
    if (password.length < 6) errors.push("Password must be at least 6 characters.");

    if (errors.length) {
      e.preventDefault();
      alert(errors.join("\n"));
    }
  });
});
