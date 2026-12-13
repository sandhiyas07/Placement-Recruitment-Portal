
document.addEventListener("DOMContentLoaded", function () {

    // Student and company registration fields
    const roleSelect = document.getElementById("role");
    const studentFields = document.getElementById("studentFields");

    function updateRegistrationFields() {
        if (!roleSelect || !studentFields) return;

        const isStudent = roleSelect.value === "student";

        studentFields.style.display = isStudent ? "block" : "none";

        studentFields.querySelectorAll("input").forEach(input => {
            input.disabled = !isStudent;
        });
    }

    if (roleSelect) {
        roleSelect.addEventListener("change", updateRegistrationFields);
        updateRegistrationFields();
    }

    // Set minimum job deadline to today's date
    const deadline = document.getElementById("deadline");

    if (deadline) {
        const today = new Date();
        const localDate = new Date(
            today.getTime() - today.getTimezoneOffset() * 60000
        ).toISOString().split("T")[0];

        deadline.min = localDate;
    }

    // Confirmation before submitting an application
    document.querySelectorAll(
        'form[action*="/apply/"]'
    ).forEach(form => {
        form.addEventListener("submit", function (event) {
            const confirmed = confirm(
                "Are you sure you want to submit this application?"
            );

            if (!confirmed) {
                event.preventDefault();
            }
        });
    });

});
