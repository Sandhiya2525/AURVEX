
const careerSkills = {
    python: ["Python", "Data Analysis"],
    ai: ["Python", "AI", "Machine Learning"],
    web: ["HTML", "CSS", "JavaScript"],
    data: ["Python", "Data Analysis"]
};

document.getElementById("scanButton").addEventListener("click", function () {

    const career = document.getElementById("careerSelect").value;

    const selectedSkills = Array.from(
        document.querySelectorAll('input[type="checkbox"]:checked')
    ).map(skill => skill.value);

    const result = document.getElementById("scanResult");

    if (!career) {
        result.innerHTML = "<p>Please select a career first.</p>";
        return;
    }

    const required = careerSkills[career];

    const matched = required.filter(skill =>
        selectedSkills.includes(skill)
    );

    const missing = required.filter(skill =>
        !selectedSkills.includes(skill)
    );

    const percentage = Math.round(
        (matched.length / required.length) * 100
    );

    let recommendation = "";

    if (percentage === 100) {
        recommendation = "Excellent! You have matched all the skills in this checklist.";
    } else if (percentage >= 50) {
        recommendation = "Good progress! Focus on developing your remaining skills.";
    } else {
        recommendation = "Start with the fundamentals and build your skills step by step.";
    }

    result.innerHTML = `
        <h2>YOUR SKILL SCAN RESULTS</h2>

        <h3>${percentage}% Skill Match</h3>

        <div style="
            width:100%;
            height:12px;
            background:#292747;
            border-radius:20px;
            overflow:hidden;
            margin:15px 0;
        ">
            <div style="
                width:${percentage}%;
                height:100%;
                background:linear-gradient(90deg,#9675ff,#42dfff);
                border-radius:20px;
            "></div>
        </div>

        <p>Required Skills: ${required.length}</p>
        <p>Matched Skills: ${matched.length}</p>
        <p>Missing Skills: ${missing.length}</p>

        <h3>Skills You Have</h3>
        <p>${matched.join(", ") || "None yet"}</p>

        <h3>Skills to Develop</h3>
        <p>${missing.join(", ") || "All listed skills matched!"}</p>

        <h3>Career Recommendation</h3>
        <p>${recommendation}</p>

        <p style="font-size:12px;color:#aaa8c8;margin-top:15px;">
            This result is based on a predefined skill checklist,
            not an AI assessment or professional qualification.
        </p>
    `;
});
