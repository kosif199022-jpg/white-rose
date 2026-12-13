"use strict";
// Same validated geometry for a browser Canvas or a native Node.js smoke probe.
(function(root) {
    const int = (x, low, high) => Number.isSafeInteger(x) && x >= low && x <= high;
    const rgb = x => Array.isArray(x) && x.length === 3 && x.every(n => int(n, 0, 255));
    function validate(p) {
        if (!p || p.schema !== "living-pen.stroke-frame.v1" || p.coordinate_unit !== "millipixel" ||
            p.axes !== "x-right,y-down" || !int(p.width,32,768) || !int(p.height,32,768) ||
            !rgb(p.background) || !Array.isArray(p.paths) || !int(p.paths.length,0,128)) {
            throw Error("invalid stroke-frame header");
        }
        const seen = new Set();
        let count = 0;
        for (const row of p.paths) {
            if (!row || typeof row.id !== "string" || !/^[\p{L}\p{N}_-]{1,64}$/u.test(row.id) ||
                seen.has(row.id) || !rgb(row.color) || !int(row.width_mpx,1000,32000) ||
                !int(row.opacity_permille,10,1000) || !Array.isArray(row.points) ||
                !int(row.points.length,2,20000) || (count += row.points.length) > 25000 ||
                !row.points.every(q => Array.isArray(q) && q.length === 2 && q.every(n => int(n,-2000000000,2000000000)))) {
                throw Error("invalid stroke-frame path");
            }
            seen.add(row.id);
        }
        return p;
    }
    function draw(canvas, packet) {
        const p = validate(packet);
        canvas.width = p.width; canvas.height = p.height;
        const c = canvas.getContext("2d");
        if (!c) throw Error("Canvas 2D unavailable");
        c.globalAlpha = 1;
        c.fillStyle = "rgb(" + p.background.join(",") + ")";
        c.fillRect(0, 0, p.width, p.height);
        c.lineCap = c.lineJoin = "round";
        for (const row of p.paths) {
            c.beginPath();
            c.globalAlpha = row.opacity_permille / 1000;
            c.lineWidth = row.width_mpx / 1000;
            c.strokeStyle = "rgb(" + row.color.join(",") + ")";
            row.points.forEach(([x, y], i) => c[i ? "lineTo" : "moveTo"](x / 1000, y / 1000));
            c.stroke();
        }
        c.globalAlpha = 1;
        return p.paths.length;
    }
    if (typeof module === "object" && module.exports) {
        module.exports = {validate, draw};
        if (require.main === module) {
            try {
                const {readSync} = require("node:fs");
                const max = 2_000_000, bytes = Buffer.alloc(max + 1);
                let size = 0, n;
                while (size <= max && (n = readSync(0, bytes, size, bytes.length - size, null))) size += n;
                if (size > max) throw Error("packet exceeds 2 MB");
                let firstPoint;
                const ctx = {fillRect(){}, beginPath(){}, moveTo(x,y){firstPoint ??= [x,y];}, lineTo(){}, stroke(){}};
                const canvas = {getContext: () => ctx};
                const strokes = draw(canvas, JSON.parse(bytes.subarray(0,size)));
                process.stdout.write(JSON.stringify({width:canvas.width,height:canvas.height,strokes,firstPoint}));
            } catch (e) { process.stderr.write(e.message + "\n"); process.exitCode = 1; }
        }
    } else {
        root.LivingPenStrokeFrame = {validate, draw};
    }
})(globalThis);
