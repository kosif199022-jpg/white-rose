// Bundled TypeScript drawing recipe. No project imports, I/O or network.
type Point = readonly [number, number];
type Ink = { color: string; radius: number; start: number; end: number; points: Point[] };

function emit(ink: Ink): void {
    const values = [ink.radius, ink.start, ink.end, ...ink.points.flat()];
    process.stdout.write(ink.color + " " + values.map(v => v.toFixed(5)).join(" ") + "\n");
}

const seed: number = Number(process.argv[2]);
const phase: number = (seed % 991) / 991 * Math.PI * 2;
const palette: string[] = ["#264766", "#285b70", "#357c81", "#52a89c", "#84c698", "#b8dfa0"];
for (let i=0; i<18; i++) {
    const points: Point[] = [];
    for (let j=0; j<=32; j++) {
        const x = 4 + (172 * j / 32);
        const y = 82 + i*2.55 + (22+3*Math.sin(i))*Math.sin(x*.038 + phase + i*.045)
                   + 7*Math.sin(x*.087 - phase*.9);
        points.push([x, y]);
    }
    emit({color:palette[Math.floor(i/3)], radius:1.45, start:.025*i, end:.46+.026*i, points});
}
