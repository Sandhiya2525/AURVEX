
const skillDetails = {
    "Python": {
        title: "Python",
        description: "A versatile programming language used in automation, web development, data science and AI.",
        level: "Programming Foundation",
        next: "Practice functions, data structures and object-oriented programming."
    },

    "Artificial Intelligence": {
        title: "Artificial Intelligence",
        description: "A field focused on developing systems that perform tasks requiring intelligent decision-making.",
        level: "Advanced Technology",
        next: "Explore AI fundamentals, algorithms and machine learning."
    },

    "Web Development": {
        title: "Web Development",
        description: "The process of building websites and interactive web applications.",
        level: "Development",
        next: "Explore HTML, CSS, JavaScript and Flask."
    },

    "Data Science": {
        title: "Data Science",
        description: "A field that uses data analysis and computational methods to discover insights.",
        level: "Data Technology",
        next: "Learn Python, data analysis and visualization."
    },

    "Machine Learning": {
        title: "Machine Learning",
        description: "A branch of AI that enables systems to learn patterns from data.",
        level: "AI Technology",
        next: "Study datasets, algorithms and model evaluation."
    },

    "JavaScript": {
        title: "JavaScript",
        description: "A programming language used to create interactive and dynamic web experiences.",
        level: "Web Programming",
        next: "Practice functions, events and DOM manipulation."
    }
};

document.querySelectorAll("[data-skill]").forEach(planet => {

    planet.addEventListener("click", function () {

        const skillName = this.dataset.skill;
        const skill = skillDetails[skillName];
        const infoPanel = document.getElementById("skillInfo");

        if (!skill || !infoPanel) {
            return;
        }

        infoPanel.innerHTML = `
            <h2>${skill.title}</h2>
            <p>${skill.description}</p>
            <p><strong>Category:</strong> ${skill.level}</p>
            <p><strong>Next Step:</strong> ${skill.next}</p>
        `;
    });

});
