import type { NextRequest } from "next/server";
import { hostedDemoOnly } from "../hosting";
import fixtures from "../demo.json";

type Context = { params: Promise<{ path: string[] }> };

async function proxy(request: NextRequest, { params }: Context) {
  const path = (await params).path.join("/");
  const generate = request.method === "POST" && path === "generate";
  const media = request.method === "GET" && /^media\/[a-f0-9]{32}\/(Derivatives|Pythagorean|Vectors)\.mp4$/.test(path);
  if (!generate && !media) return new Response(null, { status: 404 });
  if (generate && hostedDemoOnly()) {
    const input = await request.json().catch(() => null);
    const key = `${input?.example}-${input?.language}-${input?.duration}`;
    if (Object.hasOwn(fixtures, key)) return Response.json(fixtures[key as keyof typeof fixtures]);
    return Response.json({ detail: "This deployment offers prerecorded demo lessons. Live generation requires a Teachmi rendering backend." }, { status: 503 });
  }
  const headers = new Headers();
  if (generate) headers.set("Content-Type", "application/json");
  const range = request.headers.get("Range");
  if (media && range) headers.set("Range", range);
  try {
    const response = await fetch(`${process.env.TEACHMI_BACKEND_URL || "http://127.0.0.1:8000"}/${path}`, {
      method: request.method,
      headers,
      body: generate ? await request.text() : undefined,
      cache: "no-store",
    });
    return new Response(response.body, { status: response.status, headers: response.headers });
  } catch {
    return Response.json({ detail: "The rendering backend is unavailable. Start FastAPI to generate a lesson." }, { status: 503 });
  }
}

export const GET = proxy;
export const POST = proxy;
export const maxDuration = 150;
