import { NextRequest, NextResponse } from "next/server";

const BACKEND = "http://localhost:8000";

async function handler(req: NextRequest, { params }: { params: { path: string[] } }) {
  const path = params.path.join("/");
  const url = `${BACKEND}/api/${path}`;

  const headers: Record<string, string> = {};
  req.headers.forEach((v, k) => {
    if (k !== "host") headers[k] = v;
  });

  const body = req.method !== "GET" && req.method !== "HEAD"
    ? await req.arrayBuffer()
    : undefined;

  const res = await fetch(url, {
    method: req.method,
    headers,
    body: body ? Buffer.from(body) : undefined,
  });

  const data = await res.arrayBuffer();
  const contentType = res.headers.get("content-type") || "application/json";

  return new NextResponse(data, {
    status: res.status,
    headers: { "content-type": contentType },
  });
}

export const GET = handler;
export const POST = handler;
