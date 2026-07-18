// TrueHire -- vanilla JS, no external libraries.

document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("scanForm");
    const textarea = document.getElementById("job_text");
    const submitBtn = document.getElementById("scanBtn");
    const loader = document.getElementById("scanLoader");

    if (form) {
        form.addEventListener("submit", (e) => {
            if (!textarea.value.trim()) {
                e.preventDefault();
                alert("Please paste a job description before running the analysis.");
                return;
            }
            submitBtn.style.display = "none";
            loader.style.display = "flex";
        });
    }

    // Hand-built canvas donut chart -- no Chart.js
    const canvas = document.getElementById("breakdownChart");
    if (canvas) {
        const real = parseInt(canvas.dataset.real, 10);
        const fake = parseInt(canvas.dataset.fake, 10);
        drawDonut(canvas, real, fake);
    }
});

function drawDonut(canvas, real, fake) {
    const ctx = canvas.getContext("2d");
    const total = real + fake;
    if (total === 0) return;

    const dpr = window.devicePixelRatio || 1;
    const size = canvas.clientWidth;
    canvas.width = size * dpr;
    canvas.height = size * dpr;
    ctx.scale(dpr, dpr);

    const cx = size / 2, cy = size / 2;
    const outerR = size / 2 - 6;
    const innerR = outerR * 0.62;

    const segments = [
        { value: real, color: "#6FA87C" },
        { value: fake, color: "#D9694F" },
    ];

    let startAngle = -Math.PI / 2;
    segments.forEach((seg) => {
        const sliceAngle = (seg.value / total) * Math.PI * 2;
        if (seg.value === 0) return;
        ctx.beginPath();
        ctx.arc(cx, cy, outerR, startAngle, startAngle + sliceAngle);
        ctx.arc(cx, cy, innerR, startAngle + sliceAngle, startAngle, true);
        ctx.closePath();
        ctx.fillStyle = seg.color;
        ctx.fill();
        startAngle += sliceAngle;
    });
}
