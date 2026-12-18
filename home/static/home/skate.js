const park = document.querySelector('.skatepark');
const pawn = park.querySelector('.skater');
const board = pawn.querySelector('.board');
const rider = pawn.querySelector('.rider');
const label = park.querySelector('.trick');
const control = document.querySelector('#ride');
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const tricks = ['Kickflip', 'Lazer flip', 'Casper flip', 'Heelflip', 'Tre flip'];

let width, x = 35, direction = 1, facing = 1, kickturn = true;
let paused = motion.matches, visible = false, previous = 0, frame;
let trickIndex = -1, move = null;
let pendingTurn = false;
const margin = 31;

// Use the same curve for the road and the two wheel contact points.
function height(x) {
    const t = x / width;
    return 127 + 7 * Math.sin(t * Math.PI * 3) - 5 * Math.cos(t * Math.PI * 5);
}

function resize() {
    const fraction = width ? x / width : 0;
    width = document.documentElement.clientWidth;
    park.style.setProperty('--road-width', width + 'px');
    x = Math.max(margin, Math.min(width - margin, fraction * width));
    let path = 'M0 ' + height(0);
    for (let i = 3; i < width; i += 3) path += ' L' + i + ' ' + height(i);
    for (const line of park.querySelectorAll('.road path')) {
        line.setAttribute('d', path + ' L' + width + ' ' + height(width));
    }
    draw();
}

function draw() {
    const left = height(x - 12), right = height(x + 12);
    const slope = Math.atan2(right - left, 24);
    let lift = 0, pitch = 0, yaw = 0, roll = 0, tuck = 0;
    if (move) {
        const t = move.elapsed / move.duration;
        const arc = 4 * t * (1 - t);
        const spin = t * t * (3 - 2 * t);
        if (move.name === 'turn') {
            yaw = 180 * spin;
            pitch = -22 * arc;
            lift = 5 * arc;
        } else {
            lift = 31 * arc;
            tuck = 9 * arc;
            pitch = -12 * Math.sin(2 * Math.PI * t);
            roll = 360 * spin;
            switch (move.name) {
                case 'Heelflip': roll *= -1; break;
                case 'Lazer flip': yaw = 360 * spin; roll *= -1; break;
                case 'Tre flip': yaw = -360 * spin; break;
                case 'Casper flip':
                    roll = 180 * Math.min(1, t * 3, (1 - t) * 3);
                    pitch = -36 * arc;
                    yaw = 360 * Math.max(0, (t - .5) * 2);
                    break;
            }
        }
    }
    pawn.style.transform = `translate(${x - 25}px,${(left + right) / 2 - 50 - lift}px) rotate(${slope}rad) scaleX(${facing})`;
    board.style.transform = `rotate(${pitch}deg) rotateY(${yaw}deg) rotateX(${roll}deg)`;
    rider.style.transform = move?.name === 'turn'
        ? `rotate(${pitch}deg) rotateY(${yaw}deg)`
        : `translateY(${-tuck}px) rotate(${pitch / 3}deg)`;
    label.style.left = Math.max(0, Math.min(width - 108, x - 54)) + 'px';
}

function tick(now) {
    frame = null;
    const dt = Math.min(40, now - previous);
    previous = now;
    if (move) {
        move.elapsed += dt;
        if (move.elapsed >= move.duration) {
            if (move.name === 'turn') facing *= -1;
            move = null;
        }
    }
    if (!paused && move?.name !== 'turn') {
        const speed = Math.min(94, Math.max(50, width / 13));
        x += direction * dt * speed / 1000;
        if (x >= width - margin || x <= margin) {
            x = direction > 0 ? width - margin : margin;
            direction *= -1;
            pendingTurn = kickturn;
            kickturn = !kickturn;
        }
    }
    if (pendingTurn && !move) {
        move = { name: 'turn', elapsed: 0, duration: 480 };
        pendingTurn = false;
    }
    draw();
    schedule();
}

function schedule() {
    if (visible && !frame && (!paused || move)) frame = requestAnimationFrame(tick);
}

function setPaused(value) {
    paused = value;
    control.textContent = paused ? '▷ Play skating' : 'Ⅱ Pause skating';
    schedule();
}

let clearLabel;
pawn.addEventListener('click', () => {
    if (move?.name === 'turn') pendingTurn = true;
    trickIndex = (trickIndex + 1) % tricks.length;
    label.textContent = tricks[trickIndex];
    clearTimeout(clearLabel);
    clearLabel = setTimeout(() => { label.textContent = ''; }, 1300);
    move = { name: tricks[trickIndex], elapsed: 0, duration: 890 };
    schedule();
});
control.addEventListener('click', () => setPaused(!paused));
motion.addEventListener('change', () => setPaused(motion.matches));
window.addEventListener('resize', resize);
pawn.hidden = control.hidden = false;
resize();
setPaused(paused);
new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    schedule();
}).observe(park);
