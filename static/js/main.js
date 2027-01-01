function togglePassword(inputId, button) {
    const passwordInput = document.getElementById(inputId);
    if (!passwordInput) return;

    const isHidden = passwordInput.type === "password";
    passwordInput.type = isHidden ? "text" : "password";
    button.textContent = isHidden ? "Hide" : "Show";
    button.setAttribute("aria-label", isHidden ? "Hide password" : "Show password");
}

document.addEventListener("DOMContentLoaded", () => {
    const menuBtn = document.getElementById("mobileMenuBtn");
    const navDrawer = document.getElementById("navDrawer");
    if (menuBtn && navDrawer) {
        menuBtn.addEventListener("click", () => {
            const isOpen = navDrawer.classList.toggle("open");
            menuBtn.classList.toggle("is-open", isOpen);
            menuBtn.setAttribute("aria-expanded", String(isOpen));
        });

        document.addEventListener("click", (e) => {
            if (
                navDrawer.classList.contains("open") &&
                !navDrawer.contains(e.target) &&
                !menuBtn.contains(e.target)
            ) {
                navDrawer.classList.remove("open");
                menuBtn.classList.remove("is-open");
                menuBtn.setAttribute("aria-expanded", "false");
            }
        });
    }

    const adminMenuBtn = document.getElementById("adminMenuBtn");
    const adminSidebar = document.getElementById("adminSidebar");
    if (adminMenuBtn && adminSidebar) {
        adminMenuBtn.addEventListener("click", () => {
            adminSidebar.classList.toggle("open");
        });
        document.addEventListener("click", (e) => {
            if (
                adminSidebar.classList.contains("open") &&
                !adminSidebar.contains(e.target) &&
                !adminMenuBtn.contains(e.target)
            ) {
                adminSidebar.classList.remove("open");
            }
        });
    }

    const profileDropdown = document.getElementById("profileDropdown");
    const profileDropdownBtn = document.getElementById("profileDropdownBtn");
    if (profileDropdown && profileDropdownBtn) {
        profileDropdownBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            const isOpen = profileDropdown.classList.toggle("open");
            profileDropdownBtn.setAttribute("aria-expanded", String(isOpen));
        });

        document.addEventListener("click", (e) => {
            if (!profileDropdown.contains(e.target)) {
                profileDropdown.classList.remove("open");
                profileDropdownBtn.setAttribute("aria-expanded", "false");
            }
        });

        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape") {
                profileDropdown.classList.remove("open");
                profileDropdownBtn.setAttribute("aria-expanded", "false");
            }
        });
    }

    document.querySelectorAll(".message-close").forEach((btn) => {
        btn.addEventListener("click", () => {
            const alert = btn.closest(".message, .validation-message");
            if (alert) {
                alert.style.opacity = "0";
                alert.style.transform = "translateY(-6px)";
                setTimeout(() => alert.remove(), 250);
            }
        });
    });

    document.querySelectorAll(".global-messages .message.success").forEach((alert) => {
        setTimeout(() => {
            if (!alert.isConnected) return;
            alert.style.opacity = "0";
            alert.style.transform = "translateY(-6px)";
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });

    const serviceSelect = document.getElementById("service_id");
    const qtyInput = document.getElementById("quantity");
    const amountInput = document.getElementById("total_amount");

    function updateOrderAmount() {
        if (!serviceSelect || !qtyInput || !amountInput) return;
        const selected = serviceSelect.options[serviceSelect.selectedIndex];
        const price = parseFloat(selected?.dataset?.price || "");
        const qty = Math.max(1, parseInt(qtyInput.value || "1", 10));
        if (!Number.isNaN(price)) {
            amountInput.value = (price * qty).toFixed(2);
            amountInput.readOnly = true;
        } else {
            amountInput.readOnly = false;
        }
    }

    if (serviceSelect && qtyInput && amountInput) {
        serviceSelect.addEventListener("change", updateOrderAmount);
        qtyInput.addEventListener("input", updateOrderAmount);
        updateOrderAmount();
    }
});
