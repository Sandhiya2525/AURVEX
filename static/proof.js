
const proofForm = document.getElementById("proofForm");
const proofResult = document.getElementById("proofResult");

proofForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const projectName = document.getElementById("projectName").value.trim();
    const skillName = document.getElementById("skillName").value;
    const description = document.getElementById("projectDescription").value.trim();
    const projectLink = document.getElementById("projectLink").value.trim();

    if (!projectName || !skillName || !description) {
        proofResult.textContent = "Please complete all required fields.";
        return;
    }

    proofResult.textContent = "Saving your project evidence...";

    try {
        const response = await fetch("/api/submit-proof", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                projectName,
                skillName,
                description,
                projectLink
            })
        });

        const result = await response.json();

        proofResult.textContent = result.message;

        if (result.success) {
            proofForm.reset();
        }

    } catch (error) {
        proofResult.textContent =
            "Unable to save your submission. Please try again.";
    }
});
