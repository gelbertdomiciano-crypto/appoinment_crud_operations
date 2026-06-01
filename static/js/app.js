/* ═══════════════════════════════════════════════════════════════════════════
   MediBook — Appointment Scheduling System
   Custom JavaScript
   ═══════════════════════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', function () {

    // ── Sidebar Toggle ─────────────────────────────────────────────────────
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebar = document.getElementById('sidebar');

    if (sidebarToggle && sidebar) {
        // Create overlay element
        const overlay = document.createElement('div');
        overlay.className = 'sidebar-overlay';
        document.body.appendChild(overlay);

        sidebarToggle.addEventListener('click', function () {
            sidebar.classList.toggle('show');
            overlay.classList.toggle('show');
        });

        overlay.addEventListener('click', function () {
            sidebar.classList.remove('show');
            overlay.classList.remove('show');
        });
    }


    // ── Clock ──────────────────────────────────────────────────────────────
    const currentTimeEl = document.getElementById('currentTime');
    if (currentTimeEl) {
        function updateTime() {
            const now = new Date();
            const options = {
                weekday: 'short',
                year: 'numeric',
                month: 'short',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit',
            };
            currentTimeEl.textContent = now.toLocaleDateString('en-US', options);
        }
        updateTime();
        setInterval(updateTime, 1000);
    }


    // ── Auto-dismiss alerts ────────────────────────────────────────────────
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) {
                bsAlert.close();
            }
        }, 5000);
    });


    // ── Animate stat cards on scroll ───────────────────────────────────────
    const statCards = document.querySelectorAll('.stat-card');
    if (statCards.length > 0) {
        const observer = new IntersectionObserver(
            function (entries) {
                entries.forEach(function (entry, index) {
                    if (entry.isIntersecting) {
                        entry.target.style.animationDelay = (index * 0.1) + 's';
                        entry.target.classList.add('fade-in');
                        observer.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.1 }
        );

        statCards.forEach(function (card) {
            observer.observe(card);
        });
    }


    // ── Confirm delete forms ───────────────────────────────────────────────
    const deleteForms = document.querySelectorAll('form[data-confirm]');
    deleteForms.forEach(function (form) {
        form.addEventListener('submit', function (e) {
            const message = form.getAttribute('data-confirm') || 'Are you sure you want to delete this?';
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });


    // ── Dynamic department auto-fill ───────────────────────────────────────
    const doctorSelect = document.querySelector('select[name="doctor"]');
    const departmentSelect = document.querySelector('select[name="department"]');

    if (doctorSelect && departmentSelect) {
        // Store doctor-department mapping from the DOM
        doctorSelect.addEventListener('change', function () {
            // The department auto-fill is handled server-side in the form
            // This provides a smooth UX hint
            const selectedOption = this.options[this.selectedIndex];
            if (selectedOption && selectedOption.dataset.department) {
                departmentSelect.value = selectedOption.dataset.department;
            }
        });
    }

});
