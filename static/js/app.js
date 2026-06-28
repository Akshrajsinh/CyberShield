/* Global app behaviour: mobile sidebar toggle + flash auto-dismiss. */
document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.getElementById("menu-toggle");
  const sidebar = document.getElementById("sidebar");
  const overlay = document.getElementById("sidebar-overlay");

  function openSidebar() {
    sidebar?.classList.add("open");
    overlay?.classList.add("open");
    document.body.classList.add("no-scroll");
  }
  function closeSidebar() {
    sidebar?.classList.remove("open");
    overlay?.classList.remove("open");
    document.body.classList.remove("no-scroll");
  }

  if (toggle && sidebar) {
    toggle.addEventListener("click", () => {
      sidebar.classList.contains("open") ? closeSidebar() : openSidebar();
    });
  }
  overlay?.addEventListener("click", closeSidebar);

  // Tapping a nav link on mobile should close the drawer (the page navigates
  // away anyway, but this avoids a flash of the open drawer mid-transition).
  sidebar?.querySelectorAll(".nav-link").forEach((link) => {
    link.addEventListener("click", closeSidebar);
  });

  // If the viewport is resized back to desktop width, make sure the
  // drawer/overlay state doesn't get stuck open.
  window.addEventListener("resize", () => {
    if (window.innerWidth > 900) closeSidebar();
  });

  document.querySelectorAll(".flash").forEach((flash) => {
    setTimeout(() => {
      flash.style.transition = "opacity .4s ease";
      flash.style.opacity = "0";
      setTimeout(() => flash.remove(), 400);
    }, 4500);
  });
});
