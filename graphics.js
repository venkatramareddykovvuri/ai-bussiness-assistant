
// AI BUSINESS ASSISTANT - GRAPHICS ENGINE

document.addEventListener("DOMContentLoaded", () => {

    // 1. Create particle background
    const canvas = document.createElement("canvas");
    canvas.id = "particleCanvas";
    document.body.prepend(canvas);

    const ctx = canvas.getContext("2d");

    let particles = [];

    function resizeCanvas() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }

    resizeCanvas();
    window.addEventListener("resize", resizeCanvas);

    class Particle {
        constructor() {
            this.x = Math.random() * canvas.width;
            this.y = Math.random() * canvas.height;
            this.size = Math.random() * 2 + 1;
            this.speedX = (Math.random() - 0.5) * 0.5;
            this.speedY = (Math.random() - 0.5) * 0.5;
        }

        update() {
            this.x += this.speedX;
            this.y += this.speedY;

            if (this.x < 0 || this.x > canvas.width) this.speedX *= -1;
            if (this.y < 0 || this.y > canvas.height) this.speedY *= -1;
        }

        draw() {
            ctx.fillStyle = "rgba(130, 100, 255, 0.8)";
            ctx.shadowBlur = 15;
            ctx.shadowColor = "#8b5cf6";

            ctx.beginPath();
            ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
            ctx.fill();
        }
    }

    for (let i = 0; i < 100; i++) {
        particles.push(new Particle());
    }

    function animateParticles() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        particles.forEach(particle => {
            particle.update();
            particle.draw();
        });

        requestAnimationFrame(animateParticles);
    }

    animateParticles();


    // 2. Mouse-following glow
    const glow = document.createElement("div");
    glow.className = "mouse-glow";
    document.body.appendChild(glow);

    document.addEventListener("mousemove", event => {
        glow.style.left = event.clientX + "px";
        glow.style.top = event.clientY + "px";
    });


    // 3. AI orb interaction
    const orb = document.querySelector(".ai-orb");

    if (orb) {
        orb.addEventListener("mousemove", event => {
            const rect = orb.getBoundingClientRect();

            const x = event.clientX - rect.left;
            const y = event.clientY - rect.top;

            const rotateY = (x / rect.width - 0.5) * 25;
            const rotateX = (0.5 - y / rect.height) * 25;

            orb.style.transform =
                `rotateX(${rotateX}deg) rotateY(${rotateY}deg)`;
        });

        orb.addEventListener("mouseleave", () => {
            orb.style.transform = "";
        });
    }

});
