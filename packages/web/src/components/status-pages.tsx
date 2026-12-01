// Router-wide fallback pages: the 404 shown for unmatched URLs (and any `notFound()` a route
// throws) and the error page shown when a route's loader or component throws. Both render
// inside the root shell, and inside any layout that matched (e.g. /authorized's nav).
import { Link, useRouter } from "@tanstack/react-router";
import { Button } from "@alignment-hive/ui";
import { ArrowLeft, RotateCw } from "lucide-react";
import type { ReactNode } from "react";

function StatusPage({
  code,
  title,
  description,
  children,
}: {
  code: string;
  title: string;
  description: ReactNode;
  children?: ReactNode;
}) {
  return (
    <main className="mx-auto w-full max-w-xl px-6 py-[clamp(4rem,14vh,8rem)]">
      <p className="font-mono text-sm text-muted-foreground">{code}</p>
      <h1 className="mt-2 text-3xl font-semibold tracking-tight text-foreground">
        {title}
      </h1>
      <div className="mt-4 text-muted-foreground">{description}</div>
      {children}
    </main>
  );
}

export function NotFoundPage() {
  return (
    <StatusPage
      code="404"
      title="Page not found"
      description="The page you're looking for doesn't exist or has moved. Check the URL, or head back to the home page."
    >
      <div className="mt-8 flex flex-wrap gap-3">
        <Button asChild>
          <Link to="/">
            <ArrowLeft />
            Back to home
          </Link>
        </Button>
      </div>
    </StatusPage>
  );
}

export function ErrorPage({
  error: thrown,
  reset,
}: {
  error: unknown;
  // Undefined during SSR; the client's error boundary supplies it after hydration.
  reset?: () => void;
}) {
  const router = useRouter();
  const isDev = process.env.NODE_ENV === "development";
  const error = thrown instanceof Error ? thrown : new Error(String(thrown));

  const retry = () => {
    // reset() clears the error boundary (render errors); invalidate() re-runs
    // the loaders, without which a loader error would just be thrown again.
    reset?.();
    void router.invalidate();
  };

  return (
    <StatusPage
      code="Error"
      title="Something went wrong"
      description="An unexpected error occurred. Trying again often fixes it; if it keeps happening, let us know what you were doing."
    >
      <div className="mt-8 flex flex-wrap gap-3">
        <Button onClick={retry}>
          <RotateCw />
          Try again
        </Button>
        <Button variant="outline" asChild>
          {/* A plain anchor, not <Link>: a full page load recovers even when
              the client router itself is in a bad state. */}
          <a href="/">Back to home</a>
        </Button>
      </div>
      {/* The message is shown in production too: a failure that only
          reproduces on a phone is otherwise undiagnosable (no devtools).
          The stack stays dev-only. */}
      <details className="mt-8" open={isDev}>
        <summary className="cursor-pointer text-sm text-muted-foreground">
          Error details
        </summary>
        <pre className="mt-2 overflow-auto whitespace-pre-wrap rounded-md bg-muted p-4 text-sm">
          {isDev ? error.stack || error.message : `${error.name}: ${error.message}`}
        </pre>
      </details>
    </StatusPage>
  );
}
