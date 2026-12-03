import Link from "next/link";

export function Brand() {
  return <Link className="brand" href="/" aria-label="Teachmi home">
    <span className="brand-mark" aria-hidden="true"><i/><i/></span>
    <span>teachmi<span className="brand-dot">.</span></span>
  </Link>;
}

export const lessons = [
  { id: "derivatives", name: "Derivatives", field: "Calculus", summary: "See instantaneous rate of change as a tangent moves along a parabola.", prompt: "Jelaskan konsep turunan fungsi kuadrat secara visual." },
  { id: "pythagorean", name: "Pythagorean Theorem", field: "Geometry", summary: "Compare the areas of three squares built on a right triangle.", prompt: "Visualisasikan teorema Pythagoras dengan persegi pada sisi segitiga." },
  { id: "vectors", name: "3D Vectors", field: "Linear algebra", summary: "Rotate around a cube to reveal a vector’s three spatial components.", prompt: "Visualisasikan vektor diagonal pada kubus tiga dimensi." },
] as const;
