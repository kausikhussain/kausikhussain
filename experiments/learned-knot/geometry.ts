// geometry.ts — Builds a closed 3D trefoil tube frame from predicted centerline coordinates.
export type Vec3 = [number, number, number];

const norm = ([x, y, z]: Vec3): Vec3 => {
  const m = Math.hypot(x, y, z) || 1;
  return [x / m, y / m, z / m];
};
const sub = (a: Vec3, b: Vec3): Vec3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const cross = (a: Vec3, b: Vec3): Vec3 => [
  a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0],
];

export function buildTubeRings(centerline: Vec3[], radius = 0.34, sides = 10): Vec3[][] {
  const n = centerline.length;
  return centerline.map((p, i) => {
    const tangent = norm(sub(centerline[(i + 1) % n], centerline[(i - 1 + n) % n]));
    const up: Vec3 = Math.abs(tangent[2]) < 0.9 ? [0, 0, 1] : [0, 1, 0];
    const normal = norm(cross(tangent, up));
    const binormal = cross(tangent, normal);
    return Array.from({ length: sides }, (_, s) => {
      const a = (2 * Math.PI * s) / sides;
      const c = Math.cos(a) * radius, sn = Math.sin(a) * radius;
      return [
        p[0] + normal[0] * c + binormal[0] * sn,
        p[1] + normal[1] * c + binormal[1] * sn,
        p[2] + normal[2] * c + binormal[2] * sn,
      ] as Vec3;
    });
  });
}
