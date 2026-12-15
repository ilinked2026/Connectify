
document.addEventListener("DOMContentLoaded", function () {

    // Automatically hide notification messages
    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(function (alert) {
        setTimeout(function () {
            alert.style.opacity = "0";
            alert.style.transition = "opacity 0.5s";

            setTimeout(function () {
                alert.remove();
            }, 500);

        }, 4000);
    });

    // Confirm logout
    const logoutLinks = document.querySelectorAll(".logout-link");

    logoutLinks.forEach(function (link) {
        link.addEventListener("click", function (event) {
            const confirmLogout = confirm(
                "Are you sure you want to logout?"
            );

            if (!confirmLogout) {
                event.preventDefault();
            }
        });
    });

    // Image preview before uploading
    const imageInputs = document.querySelectorAll(
        'input[type="file"][accept*="image"]'
    );

    imageInputs.forEach(function (input) {
        input.addEventListener("change", function () {
            const file = this.files[0];

            if (!file) return;

            if (file.size > 5 * 1024 * 1024) {
                alert("Image size must be less than 5 MB.");
                this.value = "";
                return;
            }

            const preview = document.getElementById("imagePreview");

            if (preview) {
                preview.src = URL.createObjectURL(file);
                preview.style.display = "block";
            }
        });
    });

    // Auto-scroll chat to latest message
    const chatBox = document.getElementById("chatMessages");

    if (chatBox) {
        chatBox.scrollTop = chatBox.scrollHeight;
    }

});
