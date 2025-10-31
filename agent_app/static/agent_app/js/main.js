document.querySelectorAll('.blob').forEach((blob) => {
    // Random "center" position on the screen for each blob
    const centerX = Math.random() * window.innerWidth;
    const centerY = Math.random() * window.innerHeight;

    // Random radius for movement
    const radiusX = Math.random() * 200 + 50;
    const radiusY = Math.random() * 150 + 50;

    // Random speed for orbit
    const speed = Math.random() * 0.01 + 0.002;
    let angle = Math.random() * 2 * Math.PI;

    function move() {
        angle += speed;

        const x = centerX + radiusX * Math.cos(angle) - blob.offsetWidth / 2;
        const y = centerY + radiusY * Math.sin(angle) - blob.offsetHeight / 2;

        blob.style.transform = `translate(${x}px, ${y}px)`;

        requestAnimationFrame(move);
    }

    move();
});



// ==========================
// Card Hover Animation
// ==========================
const cards = document.querySelectorAll('.card');
cards.forEach(card => {
    card.addEventListener('mouseenter', () => {
        anime({
            targets: card,
            scale: 1.05,
            rotateY: 5,
            rotateX: 5,
            duration: 400,
            easing: 'easeOutQuad'
        });
    });
    card.addEventListener('mouseleave', () => {
        anime({
            targets: card,
            scale: 1,
            rotateY: 0,
            rotateX: 0,
            duration: 400,
            easing: 'easeOutQuad'
        });
    });
});
