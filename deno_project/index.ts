import "jsr:@supabase/functions-js/edge-runtime.d.ts";

function hello_world(req: Request): Response {
  const url = new URL(req.url);
  const params = url.searchParams;
  const name = params.get("name") || "noname";

  const data = {
    message: `Hello, ${name}!`,
  };

  return new Response(
    JSON.stringify(data),
    { headers: { "Content-Type": "application/json" } },
  );
}

Deno.serve(hello_world);
